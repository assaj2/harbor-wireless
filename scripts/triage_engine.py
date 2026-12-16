#!/usr/bin/env python3
"""Shared triage engine for Agent 1 (backlog batch) and Agent 2 (inbox).

Synthetic / read-only. PR is the approval queue — never auto-merges.
Fail per ticket, not per batch. One execution TRACE per ticket.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.ticket_trace import write_ticket_trace  # noqa: E402
from src.classifier.router import DistilBERTRouter, texts_from_frame
from src.common.approval_queue import enqueue_actions
from src.common.config import DATA_DIR, MODEL_DIR, REPORTS_DIR, SUGGEST_ONLY
from src.common.grok_assist import grok_eligible, propose_grok_draft
from src.common.ingestion import ingest_dataframe
from src.pii.scrubber import scrub_text
from src.rules.duplicates import find_duplicate_clusters, propose_duplicate_actions
from src.rules.status import load_live_status_from_truth, propose_status_action
from src.rules.stale import propose_stale_action

BATCH_DIR = ROOT / "batches"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_batch_id(prefix: str = "BATCH") -> str:
    return f"{prefix}-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}"


def _audit(event: str, **payload: Any) -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    with (REPORTS_DIR / "audit_log.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": _now(), "event": event, **payload}) + "\n")


def load_router(*, train_if_missing: bool = True) -> DistilBERTRouter:
    router = DistilBERTRouter()
    if (MODEL_DIR / "meta.json").exists():
        try:
            return router.load()
        except Exception:  # noqa: BLE001
            pass
    if not train_if_missing:
        raise FileNotFoundError("No router model; run scripts/run_eval.py first")
    raw = ingest_dataframe(pd.read_csv(DATA_DIR / "tickets.csv"))
    train = raw[~raw["pii_quarantined"].astype(bool)]
    router.fit(texts_from_frame(train), train["truth_segment"].astype(str).tolist(), epochs=2)
    return router


def _failure_record(
    *,
    ticket_id: str,
    failed_step: str,
    exc: BaseException,
    causing_input: str,
    human_check: str,
) -> dict[str, Any]:
    return {
        "ticket_id": ticket_id,
        "failed_step": failed_step,
        "error_type": type(exc).__name__,
        "error_message": str(exc),
        "causing_input": causing_input,
        "human_check": human_check,
    }


def _propose_action_for_row(
    r: dict[str, Any],
    *,
    batch_id: str,
    claimed: set[str],
) -> tuple[dict[str, Any] | None, list[str], dict[str, Any]]:
    """Deterministic rules + router path for one ticket. May raise."""
    tid = str(r["ticket_id"])
    if tid in claimed:
        return None, ["duplicate_cluster_already_claimed"], {
            "eligible": False,
            "reason": "claimed_by_duplicate_rule",
        }

    rules_checked: list[str] = []
    seg = str(r.get("pred_segment") or r.get("truth_segment") or "other")
    conf = float(r.get("confidence") or 0)
    route = str(r.get("route") or "")
    grok: dict[str, Any] = {"eligible": False, "reason": "not_reached"}

    truth_seg = str(r.get("truth_segment") or "").strip().lower()
    if truth_seg == "nan":
        truth_seg = ""

    rules_checked.append("status_rule")
    if seg == "status" or truth_seg == "status":
        if truth_seg == "status" or (
            route not in ("human_low_confidence", "human_borderline") and conf >= 0.55
        ):
            sa = propose_status_action({**r, "pred_segment": "status"})
            if sa:
                sa["batch_id"] = batch_id
                grok = {
                    "eligible": False,
                    "reason": "rules_or_router_resolved_without_assist",
                }
                rules_checked.append("status_rule=matched")
                return sa, rules_checked, grok
        rules_checked.append("status_rule=skipped_low_conf")

    rules_checked.append("stale_rule")
    stale = propose_stale_action(r)
    if stale and seg not in ("protected",):
        stale["batch_id"] = batch_id
        grok = {"eligible": False, "reason": "rules_or_router_resolved_without_assist"}
        rules_checked.append("stale_rule=matched")
        return stale, rules_checked, grok

    rules_checked.append("low_confidence_human_review")
    if (
        route in ("human_low_confidence", "human_borderline", "pii_quarantine_block")
        or seg == "human_review"
        or conf < 0.55
    ):
        action_rec: dict[str, Any] = {
            "ticket_id": tid,
            "action": "human_review",
            "segment": seg,
            "confidence": conf,
            "requires_approval": True,
            "proposed_text": "Low/borderline confidence or quarantine — human review.",
            "evidence": [f"route={route}", f"batch_id={batch_id}"],
            "auto_close_eligible": False,
            "batch_id": batch_id,
            "grok": {"eligible": False, "reason": "pii_or_blocked"},
        }
        if grok_eligible(r, action="human_review", route=route):
            action_rec["grok"] = propose_grok_draft(r, segment=seg, confidence=conf)
            action_rec["proposed_text"] = (
                "Low/borderline confidence — human review. "
                + str(action_rec["grok"]["draft"])
            )
            action_rec["evidence"].append("grok=synthetic_draft_assist")
            grok = action_rec["grok"]
        else:
            grok = action_rec["grok"]
        rules_checked.append("human_review=matched")
        return action_rec, rules_checked, grok

    rules_checked.append("suggest_triage_default")
    action_name = "suggest_triage"
    if seg in SUGGEST_ONLY:
        action_name = "suggest_only"
    elif seg == "other":
        action_name = "other_sensor_weekly_review"
    grok = {"eligible": False, "reason": "rules_or_router_resolved_without_assist"}
    return (
        {
            "ticket_id": tid,
            "action": action_name,
            "segment": seg,
            "confidence": conf,
            "requires_approval": True,
            "proposed_text": f"Route to {seg} (confidence={conf:.2f}).",
            "evidence": [f"router={r.get('backend')}", f"batch_id={batch_id}"],
            "auto_close_eligible": False,
            "batch_id": batch_id,
        },
        rules_checked,
        grok,
    )


def triage_frame(
    df: pd.DataFrame,
    *,
    batch_id: str,
    agent: str,
    train_router: bool = False,
    intake_source: str = "tickets.csv",
) -> dict[str, Any]:
    """Run scrub → rules → DistilBERT → approval packet for a ticket frame."""
    BATCH_DIR.mkdir(parents=True, exist_ok=True)
    raw = df.copy()
    ticket_ids = raw["ticket_id"].astype(str).tolist()
    intake_ts = _now()

    manifest: dict[str, Any] = {
        "batch_id": batch_id,
        "agent": agent,
        "status": "RUNNING",
        "created_at": intake_ts,
        "ticket_ids": ticket_ids,
        "ticket_count": len(ticket_ids),
        "total_tickets": len(ticket_ids),
        "succeeded_count": 0,
        "failed_count": 0,
        "failed_tickets": [],
        "reversed": False,
        "reversal": None,
    }
    manifest_path = BATCH_DIR / f"{batch_id}.manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    _audit("batch_start", batch_id=batch_id, agent=agent, n=len(ticket_ids))

    # Seed status cache from full catalog when available
    if (DATA_DIR / "tickets.csv").exists():
        load_live_status_from_truth(ingest_dataframe(pd.read_csv(DATA_DIR / "tickets.csv")))

    router = load_router(train_if_missing=train_router or not (MODEL_DIR / "meta.json").exists())

    actions: list[dict[str, Any]] = []
    failed_tickets: list[dict[str, Any]] = []
    trace_index: list[dict[str, Any]] = []
    claimed: set[str] = set()
    work_rows: list[dict[str, Any]] = []

    # Per-ticket scrub + router (failures do not stop the batch)
    scrubbed_frames: list[pd.DataFrame] = []
    for _, raw_row in raw.iterrows():
        tid = str(raw_row.get("ticket_id") or "UNKNOWN")
        step = "pii_scrub"
        try:
            single = pd.DataFrame([raw_row.to_dict()])
            scrubbed = ingest_dataframe(single)
            row = scrubbed.iloc[0].to_dict()
            step = "distilbert_router"
            if bool(row.get("pii_quarantined")):
                pred = {
                    "pred_segment": "human_review",
                    "confidence": 0.0,
                    "route": "pii_quarantine_block",
                    "backend": "blocked",
                }
            else:
                pred = router.predict([f"{row['subject']} \n {row['body']}"])[0]
            for k, v in pred.items():
                row[k] = v
            row["batch_id"] = batch_id
            scrubbed_frames.append(pd.DataFrame([row]))
            work_rows.append(row)
        except Exception as exc:  # noqa: BLE001 — per-ticket failure isolation
            failure = _failure_record(
                ticket_id=tid,
                failed_step=step,
                exc=exc,
                causing_input=f"ticket_id={tid}; subject={raw_row.get('subject')!r}; "
                f"created_at={raw_row.get('created_at')!r}",
                human_check=(
                    f"Inspect ticket {tid} at step '{step}'. Fix the causing input, "
                    "then re-queue this ticket alone for human review."
                ),
            )
            failed_tickets.append(failure)
            action = {
                "ticket_id": tid,
                "action": "human_review",
                "segment": "human_review",
                "confidence": 0.0,
                "requires_approval": True,
                "proposed_text": (
                    f"FAILED at {step}: {type(exc).__name__}: {exc}. "
                    "Ticket alone sent to human review; batch continued."
                ),
                "evidence": [f"failed_step={step}", f"batch_id={batch_id}"],
                "auto_close_eligible": False,
                "batch_id": batch_id,
                "status": "FAILED",
                "failure_summary": f"{step}: {type(exc).__name__}",
            }
            actions.append(action)
            claimed.add(tid)
            scrub_info = {
                "subject_scrubbed": "",
                "body_scrubbed": "",
                "vault_id": "",
                "findings": 0,
                "quarantined": False,
            }
            trace_path = write_ticket_trace(
                ticket_id=tid,
                batch_id=batch_id,
                intake_source=intake_source,
                intake_timestamp=intake_ts,
                scrub=scrub_info,
                rules_checked=[],
                router={},
                grok={"eligible": False, "reason": f"not_called_failed_at_{step}"},
                action=action,
                human_approval_status="OPEN_AWAITING_HUMAN",
                failure=failure,
            )
            trace_index.append(
                {
                    "ticket_id": tid,
                    "trace_path": trace_path,
                    "proposed_action": "human_review",
                    "status": "failed",
                    "failure": f"{step}: {type(exc).__name__}: {exc}",
                }
            )

    work = pd.concat(scrubbed_frames, ignore_index=True) if scrubbed_frames else pd.DataFrame()

    # Duplicate rules over successfully scrubbed slice
    if not work.empty:
        try:
            for cl in find_duplicate_clusters(work):
                for a in propose_duplicate_actions(cl):
                    a["batch_id"] = batch_id
                    actions.append(a)
                    claimed.add(str(a["ticket_id"]))
        except Exception as exc:  # noqa: BLE001
            _audit("duplicate_rule_error", batch_id=batch_id, error=str(exc))

    for row in work_rows:
        tid = str(row["ticket_id"])
        if tid in claimed and not any(
            str(a.get("ticket_id")) == tid and a.get("status") == "FAILED" for a in actions
        ):
            # Already claimed by duplicate rule — still write a success trace
            dup_action = next((a for a in actions if str(a.get("ticket_id")) == tid), None)
            if dup_action and not any(t["ticket_id"] == tid for t in trace_index):
                sub = scrub_text(str(row.get("subject_raw") or row.get("subject") or ""), ticket_id=tid)
                body = scrub_text(str(row.get("body_raw") or row.get("body") or ""), ticket_id=tid)
                trace_path = write_ticket_trace(
                    ticket_id=tid,
                    batch_id=batch_id,
                    intake_source=intake_source,
                    intake_timestamp=intake_ts,
                    scrub={
                        "subject_scrubbed": sub.scrubbed,
                        "body_scrubbed": body.scrubbed,
                        "vault_id": body.vault_id,
                        "findings": len(sub.findings) + len(body.findings),
                        "quarantined": bool(sub.quarantined or body.quarantined),
                    },
                    rules_checked=["duplicate_rule=matched"],
                    router={
                        "pred_segment": row.get("pred_segment"),
                        "confidence": row.get("confidence"),
                        "route": row.get("route"),
                        "backend": row.get("backend"),
                    },
                    grok={"eligible": False, "reason": "rules_or_router_resolved_without_assist"},
                    action=dup_action,
                    human_approval_status="OPEN_AWAITING_HUMAN",
                )
                trace_index.append(
                    {
                        "ticket_id": tid,
                        "trace_path": trace_path,
                        "proposed_action": dup_action.get("action"),
                        "status": "succeeded",
                        "failure": "",
                    }
                )
            continue

        if tid in claimed:
            continue

        step = "rules_and_action"
        try:
            action, rules_checked, grok = _propose_action_for_row(
                row, batch_id=batch_id, claimed=claimed
            )
            if action is None:
                continue
            actions.append(action)
            claimed.add(tid)
            sub = scrub_text(str(row.get("subject_raw") or row.get("subject") or ""), ticket_id=tid)
            body = scrub_text(str(row.get("body_raw") or row.get("body") or ""), ticket_id=tid)
            trace_path = write_ticket_trace(
                ticket_id=tid,
                batch_id=batch_id,
                intake_source=intake_source,
                intake_timestamp=intake_ts,
                scrub={
                    "subject_scrubbed": sub.scrubbed,
                    "body_scrubbed": body.scrubbed,
                    "vault_id": body.vault_id,
                    "findings": len(sub.findings) + len(body.findings),
                    "quarantined": bool(sub.quarantined or body.quarantined),
                },
                rules_checked=rules_checked,
                router={
                    "pred_segment": row.get("pred_segment"),
                    "confidence": row.get("confidence"),
                    "route": row.get("route"),
                    "backend": row.get("backend"),
                },
                grok=grok,
                action=action,
                human_approval_status="OPEN_AWAITING_HUMAN",
            )
            trace_index.append(
                {
                    "ticket_id": tid,
                    "trace_path": trace_path,
                    "proposed_action": action.get("action"),
                    "status": "succeeded",
                    "failure": "",
                }
            )
        except Exception as exc:  # noqa: BLE001 — per-ticket failure isolation
            causing = (
                f"ticket_id={tid}; created_at={row.get('created_at')!r}; "
                f"subject={row.get('subject')!r}; pred_segment={row.get('pred_segment')!r}"
            )
            failure = _failure_record(
                ticket_id=tid,
                failed_step=step,
                exc=exc,
                causing_input=causing,
                human_check=(
                    f"Inspect ticket {tid} at step '{step}'. Verify created_at / fields, "
                    "then re-queue this ticket alone for human review. Other tickets in the "
                    "batch were not blocked."
                ),
            )
            failed_tickets.append(failure)
            action = {
                "ticket_id": tid,
                "action": "human_review",
                "segment": str(row.get("pred_segment") or "human_review"),
                "confidence": 0.0,
                "requires_approval": True,
                "proposed_text": (
                    f"FAILED at {step}: {type(exc).__name__}: {exc}. "
                    "Ticket alone sent to human review; batch continued."
                ),
                "evidence": [f"failed_step={step}", f"batch_id={batch_id}", causing],
                "auto_close_eligible": False,
                "batch_id": batch_id,
                "status": "FAILED",
                "failure_summary": f"{step}: {type(exc).__name__}",
            }
            actions.append(action)
            claimed.add(tid)
            sub = scrub_text(str(row.get("subject_raw") or row.get("subject") or ""), ticket_id=tid)
            body = scrub_text(str(row.get("body_raw") or row.get("body") or ""), ticket_id=tid)
            trace_path = write_ticket_trace(
                ticket_id=tid,
                batch_id=batch_id,
                intake_source=intake_source,
                intake_timestamp=intake_ts,
                scrub={
                    "subject_scrubbed": sub.scrubbed,
                    "body_scrubbed": body.scrubbed,
                    "vault_id": body.vault_id,
                    "findings": len(sub.findings) + len(body.findings),
                    "quarantined": bool(sub.quarantined or body.quarantined),
                },
                rules_checked=["rules_and_action=EXCEPTION"],
                router={
                    "pred_segment": row.get("pred_segment"),
                    "confidence": row.get("confidence"),
                    "route": row.get("route"),
                    "backend": row.get("backend"),
                },
                grok={"eligible": False, "reason": f"not_called_failed_at_{step}"},
                action=action,
                human_approval_status="OPEN_AWAITING_HUMAN",
                failure=failure,
            )
            trace_index.append(
                {
                    "ticket_id": tid,
                    "trace_path": trace_path,
                    "proposed_action": "human_review",
                    "status": "failed",
                    "failure": f"{step}: {type(exc).__name__}: {exc}",
                }
            )

    total = len(ticket_ids)
    failed_n = len(failed_tickets)
    succeeded_n = total - failed_n

    pr_dir = enqueue_actions(
        actions,
        agent=agent,
        run_id=batch_id,
        title=f"{agent} triage {batch_id} ({total} tickets) — approval required, no auto-merge",
        failed_tickets=failed_tickets,
        total_tickets=total,
        succeeded_count=succeeded_n,
        failed_count=failed_n,
        trace_index=trace_index,
    )

    results_csv = REPORTS_DIR / f"triage_results_{batch_id}.csv"
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    if not work.empty:
        work.to_csv(results_csv, index=False)

    manifest.update(
        {
            "status": "FINISHED",
            "finished_at": _now(),
            "actions_count": len(actions),
            "approval_dir": str(pr_dir),
            "approval_queue_stable": f"approval_queue/{batch_id}/",
            "results_csv": str(results_csv),
            "auto_merge": False,
            "total_tickets": total,
            "succeeded_count": succeeded_n,
            "failed_count": failed_n,
            "failed_tickets": failed_tickets,
            "trace_index": trace_index,
        }
    )
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (BATCH_DIR / f"{batch_id}.actions.json").write_text(
        json.dumps(actions, indent=2), encoding="utf-8"
    )
    _audit(
        "batch_finished",
        batch_id=batch_id,
        actions=len(actions),
        succeeded=succeeded_n,
        failed=failed_n,
        approval_dir=str(pr_dir),
    )

    return {
        "batch_id": batch_id,
        "agent": agent,
        "tickets": total,
        "total_tickets": total,
        "succeeded_count": succeeded_n,
        "failed_count": failed_n,
        "failed_tickets": failed_tickets,
        "actions": len(actions),
        "approval_dir": str(pr_dir),
        "approval_queue_stable": f"approval_queue/{batch_id}/",
        "manifest": str(manifest_path),
        "results_csv": str(results_csv),
        "auto_merge": False,
        "status": "FINISHED",
        "work": work,
        "actions_list": actions,
        "trace_index": trace_index,
    }


def reverse_batch(batch_id: str, *, reason: str = "operator_reverse") -> dict[str, Any]:
    """Reverse a finished batch by batch_id only — marks actions voided; does not touch other batches."""
    manifest_path = BATCH_DIR / f"{batch_id}.manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"No manifest for {batch_id}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("reversed"):
        return {"batch_id": batch_id, "status": "ALREADY_REVERSED", "manifest": manifest}

    actions_path = BATCH_DIR / f"{batch_id}.actions.json"
    actions = []
    if actions_path.exists():
        actions = json.loads(actions_path.read_text(encoding="utf-8"))
        for a in actions:
            a["status"] = "REVERSED"
            a["reversed_at"] = _now()
            a["reversal_reason"] = reason
        actions_path.write_text(json.dumps(actions, indent=2), encoding="utf-8")

    approval = manifest.get("approval_dir")
    if approval:
        ap = Path(approval)
        if ap.exists():
            (ap / "REVERSED.json").write_text(
                json.dumps(
                    {
                        "batch_id": batch_id,
                        "reversed_at": _now(),
                        "reason": reason,
                        "ticket_ids": manifest.get("ticket_ids", []),
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )
    stable = ROOT / "approval_queue" / batch_id
    if stable.exists():
        (stable / "REVERSED.json").write_text(
            json.dumps(
                {
                    "batch_id": batch_id,
                    "reversed_at": _now(),
                    "reason": reason,
                    "ticket_ids": manifest.get("ticket_ids", []),
                },
                indent=2,
            ),
            encoding="utf-8",
        )

    manifest["reversed"] = True
    manifest["status"] = "REVERSED"
    manifest["reversal"] = {
        "at": _now(),
        "reason": reason,
        "ticket_count": manifest.get("ticket_count"),
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    _audit("batch_reversed", batch_id=batch_id, reason=reason, n=manifest.get("ticket_count"))
    return {
        "batch_id": batch_id,
        "status": "REVERSED",
        "ticket_ids": manifest.get("ticket_ids", []),
        "manifest": str(manifest_path),
    }
