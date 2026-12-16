#!/usr/bin/env python3
"""Write a single visible input→output TRACE for one ticket (default INC100261).

Shows: input fields → scrubbed → rules/DistilBERT → Grok if eligible →
final proposed action + batch_id, and points at approval_queue artifacts.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.triage_engine import triage_frame  # noqa: E402
from src.common.config import DATA_DIR, DEMOS_DIR  # noqa: E402
from src.common.grok_assist import grok_eligible  # noqa: E402
from src.common.ingestion import ingest_dataframe  # noqa: E402
from src.pii.scrubber import scrub_text  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticket-id", default="INC100261")
    ap.add_argument("--batch-id", default="BATCH-DEMO-FRI18")
    ap.add_argument(
        "--out",
        type=Path,
        default=DEMOS_DIR / "traces" / "INC100261_TRACE.md",
    )
    args = ap.parse_args()

    tickets = pd.read_csv(DATA_DIR / "tickets.csv")
    row_df = tickets[tickets["ticket_id"].astype(str) == args.ticket_id]
    if row_df.empty:
        print(json.dumps({"error": "ticket_not_found", "ticket_id": args.ticket_id}))
        sys.exit(1)

    raw = row_df.iloc[0].to_dict()
    sub_scrub = scrub_text(str(raw.get("subject") or ""), ticket_id=args.ticket_id)
    body_scrub = scrub_text(str(raw.get("body") or ""), ticket_id=args.ticket_id)

    # Prefer reading the existing demo approval packet when present so we do not
    # overwrite a multi-ticket BATCH-DEMO-FRI18 with a single-ticket re-run.
    demo_packet = ROOT / "approval_queue" / "BATCH-DEMO-FRI18"
    actions_path = demo_packet / "actions.json"
    results_csv = ROOT / "reports" / f"triage_results_{args.batch_id}.csv"
    action: dict = {}
    work: dict = {}
    approval_dir = demo_packet

    if actions_path.exists():
        packed = json.loads(actions_path.read_text(encoding="utf-8"))
        action = next((a for a in packed if str(a.get("ticket_id")) == args.ticket_id), {})
        if results_csv.exists():
            rdf = pd.read_csv(results_csv)
            hit = rdf[rdf["ticket_id"].astype(str) == args.ticket_id]
            if not hit.empty:
                work = hit.iloc[0].to_dict()
        result = {
            "approval_dir": str(demo_packet),
            "batch_id": args.batch_id,
        }
    else:
        result = triage_frame(
            row_df.copy(),
            batch_id=args.batch_id,
            agent="agent1",
            train_router=False,
        )
        actions = result["actions_list"]
        action = next(
            (a for a in actions if str(a.get("ticket_id")) == args.ticket_id),
            actions[0] if actions else {},
        )
        work = result["work"].iloc[0].to_dict()
        approval_dir = Path(result["approval_dir"])

    route = str(work.get("route") or "")
    seg = str(work.get("pred_segment") or "")
    conf = float(work.get("confidence") or 0)
    action_name = str(action.get("action") or "")
    eligible = grok_eligible(work, action=action_name, route=route) if work else False
    grok_block = action.get("grok") or {
        "eligible": False,
        "reason": "rules_or_router_resolved_without_assist"
        if action_name != "human_review"
        else "not_attached",
    }

    def _clean(value: object) -> str:
        text = "" if value is None else str(value)
        return "" if text.lower() == "nan" else text

    lines = [
        f"# Input→output TRACE — `{args.ticket_id}`",
        "",
        "Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.",
        "",
        f"**batch_id:** `{args.batch_id}`  ",
        f"**Approval packet:** `approval_queue/BATCH-DEMO-FRI18/` "
        f"(ACTION_REPORT.md + actions.json)  ",
        f"**Engine approval dir:** `{result['approval_dir']}`",
        "",
        "## 1. Input fields",
        "",
        "| Field | Value |",
        "|-------|-------|",
        f"| ticket_id | `{_clean(raw.get('ticket_id'))}` |",
        f"| created_at | `{_clean(raw.get('created_at'))}` |",
        f"| requester | `{_clean(raw.get('requester'))}` |",
        f"| channel | `{_clean(raw.get('channel'))}` |",
        f"| system | `{_clean(raw.get('system'))}` |",
        f"| error_code | `{_clean(raw.get('error_code'))}` |",
        f"| related_ticket | `{_clean(raw.get('related_ticket'))}` |",
        f"| subject | {_clean(raw.get('subject'))} |",
        f"| body | {_clean(raw.get('body'))} |",
        f"| priority | `{_clean(raw.get('priority'))}` |",
        f"| truth_segment | `{_clean(raw.get('truth_segment'))}` |",
        f"| truth_status_live | `{_clean(raw.get('truth_status_live'))}` |",
        "",
        "## 2. Scrubbed (PII chain)",
        "",
        f"- **subject scrubbed:** `{sub_scrub.scrubbed}`",
        f"- **body scrubbed:** `{body_scrub.scrubbed}`",
        f"- **vault_id (body):** `{body_scrub.vault_id}`",
        f"- **findings:** {len(sub_scrub.findings) + len(body_scrub.findings)}",
        f"- **quarantined:** `{bool(sub_scrub.quarantined or body_scrub.quarantined)}`",
        "",
        "## 3. Rules / DistilBERT",
        "",
        f"- **pred_segment:** `{seg}`",
        f"- **confidence:** `{conf:.4f}`",
        f"- **route:** `{route}`",
        f"- **router backend:** `{work.get('backend')}`",
        f"- **rules path:** status rule → `{action_name}` "
        f"(live status for `{raw.get('related_ticket')}`)",
        "",
        "## 4. Grok proposal (if eligible)",
        "",
        f"- **eligible:** `{eligible}`",
        f"- **detail:** `{json.dumps(grok_block)}`",
        "",
        "INC100261 is resolved by the **status rule** with authoritative live status, "
        "so Grok assist is **not** invoked (rules first; LLM only for ambiguous/low-conf).",
        "",
        "## 5. Final proposed action",
        "",
        "```json",
        json.dumps(action, indent=2),
        "```",
        "",
        f"- **action:** `{action_name}`",
        f"- **batch_id:** `{args.batch_id}`",
        f"- **requires_approval:** `{action.get('requires_approval', True)}`",
        f"- **auto_close_eligible:** `{action.get('auto_close_eligible', False)}`",
        "",
        "## 6. Approval queue artifacts",
        "",
        "- `approval_queue/BATCH-DEMO-FRI18/ACTION_REPORT.md`",
        "- `approval_queue/BATCH-DEMO-FRI18/actions.json`",
        f"- `batches/{args.batch_id}.manifest.json`",
        "",
    ]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"wrote": str(args.out), "batch_id": args.batch_id, "action": action_name}))


if __name__ == "__main__":
    main()
