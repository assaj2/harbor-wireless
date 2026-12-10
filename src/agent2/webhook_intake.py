"""Agent 2: Slack-style webhook → structured ticket + proposed action + audit log.

After a run ends FINISHED/IDLE, keep polling ~10 minutes (simulated).
"""
from __future__ import annotations

import json
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from src.classifier.router import DistilBERTRouter
from src.common.approval_queue import enqueue_actions
from src.common.config import DATA_DIR, MODEL_DIR, REPORTS_DIR
from src.common.ingestion import ingest_dataframe, structured_from_slack
from src.pii.scrubber import scrub_text
from src.rules.duplicates import find_duplicate_clusters, propose_duplicate_actions
from src.rules.status import load_live_status_from_truth, propose_status_action
from src.rules.stale import propose_stale_action


def _audit(event: str, **payload: Any) -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    path = REPORTS_DIR / "audit_log.jsonl"
    rec = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "agent": "agent2",
        "event": event,
        **payload,
    }
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def _load_router() -> DistilBERTRouter:
    router = DistilBERTRouter()
    if (MODEL_DIR / "meta.json").exists():
        try:
            return router.load()
        except Exception:  # noqa: BLE001
            pass
    # Train quickly from synthetic backlog if needed
    df = pd.read_csv(DATA_DIR / "tickets.csv")
    df = ingest_dataframe(df)
    train = df[~df["pii_quarantined"].astype(bool)]
    texts = (train["subject"].astype(str) + " \n " + train["body"].astype(str)).tolist()
    labels = train["truth_segment"].astype(str).tolist()
    router.fit(texts, labels, epochs=1)
    return router


def run_webhook_intake(
    payload: dict[str, Any],
    *,
    run_id: str | None = None,
    backlog_csv: Path | None = None,
) -> dict[str, Any]:
    run_id = run_id or datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    _audit("webhook_received", run_id=run_id, payload_keys=list(payload.keys()))

    structured = structured_from_slack(payload)
    ticket_id = str(payload.get("ticket_id") or f"INC-SLACK-{uuid.uuid4().hex[:8].upper()}")
    structured["ticket_id"] = ticket_id
    structured["created_at"] = datetime.now(timezone.utc).isoformat()

    # Deterministic scrub before storage/models
    scrubbed_body = scrub_text(structured["body"], ticket_id=ticket_id)
    scrubbed_subj = scrub_text(structured["subject"], ticket_id=ticket_id)
    if scrubbed_body.quarantined or scrubbed_subj.quarantined:
        action = {
            "ticket_id": ticket_id,
            "action": "quarantine_human_review",
            "segment": "pii_quarantine",
            "confidence": 0.0,
            "requires_approval": True,
            "proposed_text": "High-confidence residual PII — blocked at model boundary.",
            "evidence": scrubbed_body.second_detector_hits
            + scrubbed_subj.second_detector_hits,
            "auto_close_eligible": False,
        }
        pr_dir = enqueue_actions(
            [action],
            agent="agent2",
            run_id=run_id,
            title=f"Agent 2 quarantine {ticket_id}",
        )
        _audit("quarantine", run_id=run_id, ticket_id=ticket_id)
        return {
            "status": "FINISHED",
            "ticket_id": ticket_id,
            "action": action,
            "approval_dir": str(pr_dir),
            "structured": {**structured, "body": scrubbed_body.scrubbed},
        }

    structured["subject"] = scrubbed_subj.scrubbed
    structured["body"] = scrubbed_body.scrubbed
    structured["vault_id"] = scrubbed_body.vault_id

    router = _load_router()
    pred = router.predict([f"{structured['subject']} \n {structured['body']}"])[0]
    structured["pred_segment"] = pred["pred_segment"]
    structured["confidence"] = pred["confidence"]
    structured["route"] = pred["route"]

    # Merge with backlog for duplicate detection
    backlog_path = backlog_csv or (DATA_DIR / "tickets.csv")
    backlog = ingest_dataframe(pd.read_csv(backlog_path))
    load_live_status_from_truth(backlog)
    new_row = {
        "ticket_id": ticket_id,
        "created_at": structured["created_at"],
        "system": structured.get("system") or "",
        "error_code": structured.get("error_code") or "",
        "related_ticket": structured.get("related_ticket") or "",
        "subject": structured["subject"],
        "body": structured["body"],
        "truth_segment": pred["pred_segment"],
        "truth_status_live": "",
        "pii_quarantined": False,
    }
    combined = pd.concat([backlog, pd.DataFrame([new_row])], ignore_index=True)

    actions: list[dict[str, Any]] = []
    # Duplicate rules
    for cl in find_duplicate_clusters(combined):
        if ticket_id in cl.member_ids:
            actions.extend(propose_duplicate_actions(cl))
            break

    if not actions:
        status_a = propose_status_action({**new_row, "pred_segment": pred["pred_segment"]})
        if status_a and pred["pred_segment"] == "status":
            actions.append(status_a)
        else:
            stale_a = propose_stale_action(new_row)
            if stale_a:
                actions.append(stale_a)
            elif pred["route"] in ("human_low_confidence", "human_borderline"):
                actions.append(
                    {
                        "ticket_id": ticket_id,
                        "action": "human_review",
                        "segment": pred["pred_segment"],
                        "confidence": pred["confidence"],
                        "requires_approval": True,
                        "proposed_text": (
                            "Ambiguous/low-confidence — queue human. "
                            "LLM drafting allowed only for extraction notes on scrubbed text."
                        ),
                        "evidence": [f"route={pred['route']}", f"backend={pred['backend']}"],
                        "auto_close_eligible": False,
                    }
                )
            else:
                actions.append(
                    {
                        "ticket_id": ticket_id,
                        "action": "suggest_triage",
                        "segment": pred["pred_segment"],
                        "confidence": pred["confidence"],
                        "requires_approval": True,
                        "proposed_text": (
                            f"New ticket routed to {pred['pred_segment']} "
                            f"(confidence={pred['confidence']:.2f})."
                        ),
                        "evidence": [f"backend={pred['backend']}"],
                        "auto_close_eligible": False,
                    }
                )

    pr_dir = enqueue_actions(
        actions,
        agent="agent2",
        run_id=run_id,
        title=f"Agent 2 new ticket {ticket_id}",
    )
    _audit(
        "proposed_action",
        run_id=run_id,
        ticket_id=ticket_id,
        actions=len(actions),
        segment=pred["pred_segment"],
    )

    result = {
        "status": "FINISHED",
        "ticket_id": ticket_id,
        "structured": structured,
        "prediction": pred,
        "actions": actions,
        "approval_dir": str(pr_dir),
    }
    out = REPORTS_DIR / f"agent2_intake_{run_id}.json"
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
    return result


def poll_after_run(
    result: dict[str, Any],
    *,
    duration_sec: float = 600.0,
    interval_sec: float = 30.0,
    dry_run_fast: bool = False,
) -> dict[str, Any]:
    """After FINISHED/IDLE, keep polling ~10 minutes for follow-up events."""
    status = str(result.get("status") or "")
    if status not in ("FINISHED", "IDLE"):
        return {"polled": False, "reason": f"status={status}"}

    # Fast mode for demos/CI: compress 10 min into a few ticks
    if dry_run_fast:
        duration_sec = 3.0
        interval_sec = 1.0

    _audit("poll_start", duration_sec=duration_sec, interval_sec=interval_sec)
    ticks = []
    start = time.time()
    while time.time() - start < duration_sec:
        time.sleep(interval_sec)
        tick = {
            "t": datetime.now(timezone.utc).isoformat(),
            "elapsed_sec": round(time.time() - start, 1),
            "queue_depth": 0,
            "state": "IDLE",
        }
        ticks.append(tick)
        _audit("poll_tick", **tick)
    summary = {
        "polled": True,
        "ticks": len(ticks),
        "duration_sec": duration_sec,
        "final_state": "IDLE",
    }
    _audit("poll_complete", **summary)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (REPORTS_DIR / "agent2_poll_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    return summary
