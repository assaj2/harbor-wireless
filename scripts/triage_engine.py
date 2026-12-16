#!/usr/bin/env python3
"""Shared triage engine for Agent 1 (backlog batch) and Agent 2 (inbox).

Synthetic / read-only. PR is the approval queue — never auto-merges.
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

from src.classifier.router import DistilBERTRouter, texts_from_frame
from src.common.approval_queue import enqueue_actions
from src.common.config import DATA_DIR, MODEL_DIR, REPORTS_DIR, SUGGEST_ONLY
from src.common.grok_assist import grok_eligible, propose_grok_draft
from src.common.ingestion import ingest_dataframe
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


def triage_frame(
    df: pd.DataFrame,
    *,
    batch_id: str,
    agent: str,
    train_router: bool = False,
) -> dict[str, Any]:
    """Run scrub → rules → DistilBERT → approval packet for a ticket frame."""
    BATCH_DIR.mkdir(parents=True, exist_ok=True)
    raw = df.copy()
    ticket_ids = raw["ticket_id"].astype(str).tolist()

    manifest = {
        "batch_id": batch_id,
        "agent": agent,
        "status": "RUNNING",
        "created_at": _now(),
        "ticket_ids": ticket_ids,
        "ticket_count": len(ticket_ids),
        "reversed": False,
        "reversal": None,
    }
    manifest_path = BATCH_DIR / f"{batch_id}.manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    _audit("batch_start", batch_id=batch_id, agent=agent, n=len(ticket_ids))

    work = ingest_dataframe(raw)
    # Seed status cache from full catalog when available
    if (DATA_DIR / "tickets.csv").exists():
        load_live_status_from_truth(ingest_dataframe(pd.read_csv(DATA_DIR / "tickets.csv")))
    else:
        load_live_status_from_truth(work)

    router = load_router(train_if_missing=train_router or not (MODEL_DIR / "meta.json").exists())

    preds: list[dict[str, Any]] = []
    safe_texts: list[str] = []
    safe_slots: list[int] = []
    for i, row in work.iterrows():
        if bool(row.get("pii_quarantined")):
            preds.append(
                {
                    "pred_segment": "human_review",
                    "confidence": 0.0,
                    "route": "pii_quarantine_block",
                    "backend": "blocked",
                }
            )
        else:
            preds.append({})
            safe_slots.append(len(preds) - 1)
            safe_texts.append(f"{row['subject']} \n {row['body']}")
    if safe_texts:
        model_preds = router.predict(safe_texts)
        for slot, mp in zip(safe_slots, model_preds):
            preds[slot] = mp
    for col in ("pred_segment", "confidence", "route", "backend"):
        work[col] = [p.get(col) for p in preds]
    work["batch_id"] = batch_id

    actions: list[dict[str, Any]] = []
    claimed: set[str] = set()

    # Duplicate rules over this slice (+ optional related parents already in slice)
    for cl in find_duplicate_clusters(work):
        for a in propose_duplicate_actions(cl):
            a["batch_id"] = batch_id
            actions.append(a)
            claimed.add(str(a["ticket_id"]))

    for _, row in work.iterrows():
        tid = str(row["ticket_id"])
        if tid in claimed:
            continue
        r = row.to_dict()
        seg = str(r.get("pred_segment") or r.get("truth_segment") or "other")
        conf = float(r.get("confidence") or 0)
        route = str(r.get("route") or "")

        # Status rule only when router/truth say status — not keyword false positives
        # on low-confidence ambiguous text (those go to human_review + Grok assist).
        truth_seg = str(r.get("truth_segment") or "").strip().lower()
        if truth_seg == "nan":
            truth_seg = ""
        if seg == "status" or truth_seg == "status":
            # Skip status rule when router already flagged low/borderline confidence
            # unless truth explicitly labels status (demo status checks).
            if truth_seg == "status" or (
                route not in ("human_low_confidence", "human_borderline") and conf >= 0.55
            ):
                sa = propose_status_action({**r, "pred_segment": "status"})
                if sa:
                    sa["batch_id"] = batch_id
                    actions.append(sa)
                    claimed.add(tid)
                    continue

        stale = propose_stale_action(r)
        if stale and seg not in ("protected",):
            stale["batch_id"] = batch_id
            actions.append(stale)
            claimed.add(tid)
            continue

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
            actions.append(action_rec)
            claimed.add(tid)
            continue

        action_name = "suggest_triage"
        if seg in SUGGEST_ONLY:
            action_name = "suggest_only"
        elif seg == "other":
            action_name = "other_sensor_weekly_review"
        actions.append(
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
            }
        )
        claimed.add(tid)

    pr_dir = enqueue_actions(
        actions,
        agent=agent,
        run_id=batch_id,
        title=f"{agent} triage {batch_id} ({len(ticket_ids)} tickets) — approval required, no auto-merge",
    )

    results_csv = REPORTS_DIR / f"triage_results_{batch_id}.csv"
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    work.to_csv(results_csv, index=False)

    manifest.update(
        {
            "status": "FINISHED",
            "finished_at": _now(),
            "actions_count": len(actions),
            "approval_dir": str(pr_dir),
            "results_csv": str(results_csv),
            "auto_merge": False,
        }
    )
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (BATCH_DIR / f"{batch_id}.actions.json").write_text(
        json.dumps(actions, indent=2), encoding="utf-8"
    )
    _audit("batch_finished", batch_id=batch_id, actions=len(actions), approval_dir=str(pr_dir))

    return {
        "batch_id": batch_id,
        "agent": agent,
        "tickets": len(ticket_ids),
        "actions": len(actions),
        "approval_dir": str(pr_dir),
        "manifest": str(manifest_path),
        "results_csv": str(results_csv),
        "auto_merge": False,
        "status": "FINISHED",
        "work": work,
        "actions_list": actions,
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

    # Mark approval packet if present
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

    manifest["reversed"] = True
    manifest["status"] = "REVERSED"
    manifest["reversal"] = {"at": _now(), "reason": reason, "ticket_count": manifest.get("ticket_count")}
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    _audit("batch_reversed", batch_id=batch_id, reason=reason, n=manifest.get("ticket_count"))
    return {
        "batch_id": batch_id,
        "status": "REVERSED",
        "ticket_ids": manifest.get("ticket_ids", []),
        "manifest": str(manifest_path),
    }
