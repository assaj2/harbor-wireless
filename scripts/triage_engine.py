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
from src.classifier.router import GrokRouter
from src.common.approval_queue import enqueue_actions
from src.common.config import DATA_DIR, REPORTS_DIR, ROUTER_MODEL_ID, SUGGEST_ONLY
from src.common.grok_assist import grok_eligible, propose_grok_draft
from src.common.ingestion import ingest_dataframe
from src.common.model_pinning import (
    ModelAllowlistError,
    ModelMismatchError,
    load_model_allowlist,
    pinned_model,
    verify_model_used,
)
from src.pii.scrubber import scrub_text
from src.rules.known_patterns import match_vpn_password_change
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


def load_router(*, train_if_missing: bool = True) -> GrokRouter:
    """Load the pinned Grok 4.3 structured JSON router."""
    _ = train_if_missing  # no fine-tune path for Grok Layer 2
    router = GrokRouter()
    router.load()
    if router.backend != ROUTER_MODEL_ID:
        raise ModelMismatchError(
            f"router load reported {router.backend!r}, expected {ROUTER_MODEL_ID!r}"
        )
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
    allowlist: dict[str, Any],
) -> tuple[dict[str, Any] | None, list[str], dict[str, Any], str | None]:
    """Deterministic rules + router path for one ticket. May raise ModelMismatchError."""
    tid = str(r["ticket_id"])
    layer3_pin = pinned_model(allowlist, "triage_layer_3")
    if tid in claimed:
        return (
            None,
            ["duplicate_cluster_already_claimed"],
            {"eligible": False, "reason": "claimed_by_duplicate_rule"},
            None,
        )

    rules_checked: list[str] = []
    seg = str(r.get("pred_segment") or r.get("truth_segment") or "other")
    conf = float(r.get("confidence") or 0)
    route = str(r.get("route") or "")
    grok: dict[str, Any] = {
        "eligible": False,
        "reason": "not_reached",
        "model": None,
        "pinned_model": layer3_pin,
    }
    layer3_used: str | None = None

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
                    "model": None,
                    "pinned_model": layer3_pin,
                }
                rules_checked.append("status_rule=matched")
                return sa, rules_checked, grok, None
        rules_checked.append("status_rule=skipped_low_conf")

    rules_checked.append("stale_rule")
    stale = propose_stale_action(r)
    if stale and seg not in ("protected",):
        stale["batch_id"] = batch_id
        grok = {
            "eligible": False,
            "reason": "rules_or_router_resolved_without_assist",
            "model": None,
            "pinned_model": layer3_pin,
        }
        rules_checked.append("stale_rule=matched")
        return stale, rules_checked, grok, None

    rules_checked.append("known_pattern_vpn_password_change")
    known = match_vpn_password_change(f"{r.get('subject','')} \n {r.get('body','')}")
    if known and seg == "routine":
        rules_checked.append("known_pattern=matched")
        return (
            {
                "ticket_id": tid,
                "action": known["proposed_action"],
                "segment": known["segment"],
                "confidence": known["confidence"],
                "requires_approval": True,
                "headline": known["headline"],
                "description": known["description"],
                "recommendation": known["recommendation"],
                "proposed_text": known["recommendation"],
                "evidence": known["evidence"],
                "confidence_reason": known["confidence_reason"],
                "next_owner": known["next_owner"],
                "human_approval_status": "OPEN_AWAITING_HUMAN",
                "status": "OPEN_AWAITING_HUMAN",
                "auto_close_eligible": False,
                "batch_id": batch_id,
                "pattern": known["pattern"],
            },
            rules_checked,
            {"eligible": False, "reason": "known_pattern_resolved_without_assist", "model": None, "pinned_model": layer3_pin},
            None,
        )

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
            "grok": {"eligible": False, "reason": "pii_or_blocked", "pinned_model": layer3_pin},
        }
        if grok_eligible(r, action="human_review", route=route):
            draft = propose_grok_draft(
                r,
                segment=seg,
                confidence=conf,
                pinned_model=str(layer3_pin),
            )
            # Fail closed if assist returned a different model than the pin
            layer3_used = verify_model_used(
                step="triage_layer_3",
                expected=layer3_pin,
                actual=draft.get("model") or draft.get("backend"),
                ticket_id=tid,
            )
            action_rec["grok"] = draft
            action_rec["proposed_text"] = (
                "Low/borderline confidence — human review. " + str(draft["draft"])
            )
            action_rec["evidence"].append(f"grok={layer3_used}")
            grok = draft
        else:
            grok = action_rec["grok"]
        rules_checked.append("human_review=matched")
        return action_rec, rules_checked, grok, layer3_used

    rules_checked.append("suggest_triage_default")
    action_name = "suggest_triage"
    if seg in SUGGEST_ONLY:
        action_name = "suggest_only"
    elif seg == "other":
        action_name = "other_sensor_weekly_review"
    grok = {
        "eligible": False,
        "reason": "rules_or_router_resolved_without_assist",
        "model": None,
        "pinned_model": layer3_pin,
    }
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
        None,
    )


def _models_used_dict(
    allowlist: dict[str, Any],
    *,
    layer1: str | None,
    layer1b: str | None,
    router: str | None,
    layer3: str | None,
) -> dict[str, Any]:
    return {
        "pii_scrub_layer_1": layer1 if layer1 is not None else "deterministic_regex",
        "pinned_pii_scrub_layer_1": pinned_model(allowlist, "pii_scrub_layer_1"),
        "pii_catch_net_layer_1b": layer1b,
        "pinned_pii_catch_net_layer_1b": pinned_model(allowlist, "pii_catch_net_layer_1b"),
        "router_layer_2": router,
        "pinned_router_layer_2": pinned_model(allowlist, "router_layer_2"),
        "triage_layer_3": layer3 if layer3 is not None else "not_called",
        "pinned_triage_layer_3": pinned_model(allowlist, "triage_layer_3"),
        "automation_runner": "UI-only: Grok 4.7 High Fast",
    }


def triage_frame(
    df: pd.DataFrame,
    *,
    batch_id: str,
    agent: str,
    train_router: bool = False,
    intake_source: str = "tickets.csv",
) -> dict[str, Any]:
    """Run scrub → rules → Grok 4.3 router → approval packet for a ticket frame."""
    # Fail the whole run if allow-list is missing or a step has no pin
    try:
        allowlist = load_model_allowlist()
    except ModelAllowlistError as exc:
        raise SystemExit(f"FATAL model allow-list: {exc}") from exc

    pin_1b = str(pinned_model(allowlist, "pii_catch_net_layer_1b"))
    pin_router = str(pinned_model(allowlist, "router_layer_2"))
    pin_layer3 = str(pinned_model(allowlist, "triage_layer_3"))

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
        "model_allowlist": str(ROOT / "config" / "model_allowlist.json"),
        "model_pins": {
            "pii_scrub_layer_1": pinned_model(allowlist, "pii_scrub_layer_1"),
            "pii_catch_net_layer_1b": pin_1b,
            "router_layer_2": pin_router,
            "triage_layer_3": pin_layer3,
            "automation_runner": "UI-only: Grok 4.7 High Fast",
        },
        "reversed": False,
        "reversal": None,
    }
    manifest_path = BATCH_DIR / f"{batch_id}.manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    _audit("batch_start", batch_id=batch_id, agent=agent, n=len(ticket_ids))

    # Seed status cache from full catalog when available
    if (DATA_DIR / "tickets.csv").exists():
        load_live_status_from_truth(
            ingest_dataframe(
                pd.read_csv(DATA_DIR / "tickets.csv"),
                catch_net_model=pin_1b,
            )
        )

    _ = train_router
    router = load_router()

    actions: list[dict[str, Any]] = []
    failed_tickets: list[dict[str, Any]] = []
    trace_index: list[dict[str, Any]] = []
    claimed: set[str] = set()
    work_rows: list[dict[str, Any]] = []

    # Per-ticket scrub + Grok 4.3 router (failures do not stop the batch)
    scrubbed_frames: list[pd.DataFrame] = []
    for _, raw_row in raw.iterrows():
        tid = str(raw_row.get("ticket_id") or "UNKNOWN")
        step = "pii_scrub"
        models_partial: dict[str, Any] = _models_used_dict(
            allowlist, layer1=None, layer1b=None, router=None, layer3=None
        )
        try:
            single = pd.DataFrame([raw_row.to_dict()])
            scrubbed = ingest_dataframe(single, catch_net_model=pin_1b)
            row = scrubbed.iloc[0].to_dict()
            # Verify Layer 1 (no model) and Layer 1b pin
            verify_model_used(
                step="pii_scrub_layer_1",
                expected=pinned_model(allowlist, "pii_scrub_layer_1"),
                actual=row.get("pii_layer_1_model"),
                ticket_id=tid,
            )
            layer1b_used = verify_model_used(
                step="pii_catch_net_layer_1b",
                expected=pin_1b,
                actual=row.get("pii_layer_1b_model"),
                ticket_id=tid,
            )
            step = "grok_router"
            if bool(row.get("pii_quarantined")):
                # Quarantine blocks model — record pin check as not_called / blocked
                pred = {
                    "pred_segment": "human_review",
                    "confidence": 0.0,
                    "route": "pii_quarantine_block",
                    "backend": "blocked",
                    "model": None,
                }
                router_used = None
            else:
                pred = router.predict(
                    [f"{row['subject']} \n {row['body']}"],
                    force_synthetic=True,
                )[0]
                router_used = verify_model_used(
                    step="router_layer_2",
                    expected=pin_router,
                    actual=pred.get("backend") or pred.get("model"),
                    ticket_id=tid,
                )
            for k, v in pred.items():
                row[k] = v
            row["batch_id"] = batch_id
            row["_layer1b_used"] = layer1b_used
            row["_router_used"] = router_used
            scrubbed_frames.append(pd.DataFrame([row]))
            work_rows.append(row)
        except Exception as exc:  # noqa: BLE001 — per-ticket failure isolation
            failed_step = (
                "model_mismatch"
                if isinstance(exc, ModelMismatchError)
                else step
            )
            failure = _failure_record(
                ticket_id=tid,
                failed_step=failed_step,
                exc=exc,
                causing_input=f"ticket_id={tid}; subject={raw_row.get('subject')!r}; "
                f"created_at={raw_row.get('created_at')!r}",
                human_check=(
                    f"Inspect ticket {tid} at step '{failed_step}'. "
                    "If model mismatch: fix allow-list / model call — fail closed, "
                    "no silent fallback. Re-queue this ticket alone for human review."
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
                    f"FAILED at {failed_step}: {type(exc).__name__}: {exc}. "
                    "Ticket alone sent to human review; batch continued."
                ),
                "evidence": [f"failed_step={failed_step}", f"batch_id={batch_id}"],
                "auto_close_eligible": False,
                "batch_id": batch_id,
                "status": "FAILED",
                "failure_summary": f"{failed_step}: {type(exc).__name__}",
            }
            actions.append(action)
            claimed.add(tid)
            scrub_info = {
                "subject_scrubbed": "",
                "body_scrubbed": "",
                "vault_id": "",
                "findings": 0,
                "quarantined": False,
                "layer_1_model": None,
                "layer_1b_model": None,
            }
            trace_path = write_ticket_trace(
                ticket_id=tid,
                batch_id=batch_id,
                intake_source=intake_source,
                intake_timestamp=intake_ts,
                scrub=scrub_info,
                rules_checked=[],
                router={},
                grok={"eligible": False, "reason": f"not_called_failed_at_{failed_step}"},
                action=action,
                human_approval_status="OPEN_AWAITING_HUMAN",
                failure=failure,
                models_used=models_partial,
            )
            trace_index.append(
                {
                    "ticket_id": tid,
                    "trace_path": trace_path,
                    "proposed_action": "human_review",
                    "status": "failed",
                    "failure": f"{failed_step}: {type(exc).__name__}: {exc}",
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
        layer1b_used = row.get("_layer1b_used")
        router_used = row.get("_router_used")

        def _scrub_info_from_row() -> dict[str, Any]:
            sub = scrub_text(
                str(row.get("subject_raw") or row.get("subject") or ""),
                ticket_id=tid,
                catch_net_model=pin_1b,
            )
            body = scrub_text(
                str(row.get("body_raw") or row.get("body") or ""),
                ticket_id=tid,
                catch_net_model=pin_1b,
            )
            return {
                "subject_scrubbed": sub.scrubbed,
                "body_scrubbed": body.scrubbed,
                "vault_id": body.vault_id,
                "findings": len(sub.findings) + len(body.findings),
                "quarantined": bool(sub.quarantined or body.quarantined),
                "layer_1_model": None,
                "layer_1b_model": body.layer_1b_model,
            }

        if tid in claimed and not any(
            str(a.get("ticket_id")) == tid and a.get("status") == "FAILED" for a in actions
        ):
            dup_action = next((a for a in actions if str(a.get("ticket_id")) == tid), None)
            if dup_action and not any(t["ticket_id"] == tid for t in trace_index):
                scrub_info = _scrub_info_from_row()
                models_used = _models_used_dict(
                    allowlist,
                    layer1="deterministic_regex",
                    layer1b=layer1b_used or scrub_info.get("layer_1b_model"),
                    router=router_used or row.get("backend"),
                    layer3=None,
                )
                trace_path = write_ticket_trace(
                    ticket_id=tid,
                    batch_id=batch_id,
                    intake_source=intake_source,
                    intake_timestamp=intake_ts,
                    scrub=scrub_info,
                    rules_checked=["duplicate_rule=matched"],
                    router={
                        "pred_segment": row.get("pred_segment"),
                        "confidence": row.get("confidence"),
                        "route": row.get("route"),
                        "backend": row.get("backend"),
                    },
                    grok={
                        "eligible": False,
                        "reason": "rules_or_router_resolved_without_assist",
                        "pinned_model": pin_layer3,
                    },
                    action=dup_action,
                    human_approval_status="OPEN_AWAITING_HUMAN",
                    models_used=models_used,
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
            action, rules_checked, grok, layer3_used = _propose_action_for_row(
                row, batch_id=batch_id, claimed=claimed, allowlist=allowlist
            )
            if action is None:
                continue
            actions.append(action)
            claimed.add(tid)
            scrub_info = _scrub_info_from_row()
            models_used = _models_used_dict(
                allowlist,
                layer1="deterministic_regex",
                layer1b=layer1b_used or scrub_info.get("layer_1b_model"),
                router=router_used or row.get("backend"),
                layer3=layer3_used,
            )
            trace_path = write_ticket_trace(
                ticket_id=tid,
                batch_id=batch_id,
                intake_source=intake_source,
                intake_timestamp=intake_ts,
                scrub=scrub_info,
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
                models_used=models_used,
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
            failed_step = (
                "model_mismatch"
                if isinstance(exc, ModelMismatchError)
                else step
            )
            causing = (
                f"ticket_id={tid}; created_at={row.get('created_at')!r}; "
                f"subject={row.get('subject')!r}; pred_segment={row.get('pred_segment')!r}"
            )
            failure = _failure_record(
                ticket_id=tid,
                failed_step=failed_step,
                exc=exc,
                causing_input=causing,
                human_check=(
                    f"Inspect ticket {tid} at step '{failed_step}'. "
                    "If model mismatch: fix pin/call — fail closed to human_review, "
                    "no silent fallback. Other tickets in the batch were not blocked."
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
                    f"FAILED at {failed_step}: {type(exc).__name__}: {exc}. "
                    "Ticket alone sent to human review; batch continued."
                ),
                "evidence": [f"failed_step={failed_step}", f"batch_id={batch_id}", causing],
                "auto_close_eligible": False,
                "batch_id": batch_id,
                "status": "FAILED",
                "failure_summary": f"{failed_step}: {type(exc).__name__}",
            }
            actions.append(action)
            claimed.add(tid)
            scrub_info = _scrub_info_from_row()
            models_used = _models_used_dict(
                allowlist,
                layer1="deterministic_regex",
                layer1b=layer1b_used or scrub_info.get("layer_1b_model"),
                router=router_used or row.get("backend"),
                layer3=None,
            )
            trace_path = write_ticket_trace(
                ticket_id=tid,
                batch_id=batch_id,
                intake_source=intake_source,
                intake_timestamp=intake_ts,
                scrub=scrub_info,
                rules_checked=["rules_and_action=EXCEPTION"],
                router={
                    "pred_segment": row.get("pred_segment"),
                    "confidence": row.get("confidence"),
                    "route": row.get("route"),
                    "backend": row.get("backend"),
                },
                grok={"eligible": False, "reason": f"not_called_failed_at_{failed_step}"},
                action=action,
                human_approval_status="OPEN_AWAITING_HUMAN",
                failure=failure,
                models_used=models_used,
            )
            trace_index.append(
                {
                    "ticket_id": tid,
                    "trace_path": trace_path,
                    "proposed_action": "human_review",
                    "status": "failed",
                    "failure": f"{failed_step}: {type(exc).__name__}: {exc}",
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
