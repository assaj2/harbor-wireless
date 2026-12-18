#!/usr/bin/env python3
"""Agent 2 — new-ticket inbox triage (Slack-style JSON payload).

One ticket → structured → shared engine → PR approval queue (no auto-merge).
"""
from __future__ import annotations

import argparse
import json
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.triage_engine import new_batch_id, triage_frame  # noqa: E402
from src.common.ingestion import structured_from_slack  # noqa: E402
from src.pii.scrubber import scrub_text  # noqa: E402


def payload_to_frame(payload: dict) -> pd.DataFrame:
    structured = structured_from_slack(payload)
    ticket_id = str(payload.get("ticket_id") or f"INC-SLACK-{uuid.uuid4().hex[:8].upper()}")
    # Requester is not sent to the router, but it is stored on the row.
    # Scrub it here so an address never sits in the frame or the results CSV.
    requester = scrub_text(
        str(structured.get("requester") or ""),
        ticket_id=ticket_id,
    ).scrubbed
    row = {
        "ticket_id": ticket_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "requester": requester,
        "channel": structured.get("channel", "slack"),
        "system": structured.get("system", ""),
        "error_code": structured.get("error_code", ""),
        "related_ticket": structured.get("related_ticket", ""),
        "subject": structured.get("subject", ""),
        "body": structured.get("body", ""),
        "priority": payload.get("priority", "medium"),
        "truth_segment": payload.get("truth_segment", ""),
        "truth_is_duplicate": False,
        "truth_duplicate_of": "",
        "truth_is_stale": False,
        "truth_other_intent": "",
        "truth_status_live": payload.get("truth_status_live", ""),
        "truth_cluster_id": "",
        "is_golden": False,
    }
    return pd.DataFrame([row])


def main() -> None:
    ap = argparse.ArgumentParser(description="Agent 2 inbox triage")
    ap.add_argument("--payload", type=Path, required=False, help="Path to Slack-style JSON payload")
    ap.add_argument("--stdin", action="store_true", help="Read JSON payload from stdin")
    ap.add_argument("--batch-id", type=str, default="")
    ap.add_argument("--train-router", action="store_true")
    args = ap.parse_args()

    if args.stdin:
        payload = json.load(sys.stdin)
    elif args.payload:
        payload = json.loads(args.payload.read_text(encoding="utf-8"))
    else:
        ap.error("Provide --payload or --stdin")

    frame = payload_to_frame(payload)
    batch_id = args.batch_id or new_batch_id("INBOX")
    intake = str(args.payload) if args.payload else "stdin"
    result = triage_frame(
        frame,
        batch_id=batch_id,
        agent="agent2",
        train_router=args.train_router,
        intake_source=intake,
    )
    out = {k: v for k, v in result.items() if k not in ("work", "actions_list")}
    out["ticket_id"] = str(frame.iloc[0]["ticket_id"])
    out["auto_merge"] = False
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
