# Demo approval packet — BATCH-DEMO-FRI18

**No auto-merge. Human approval required. Read-only / no ServiceNow write-back.**

| Ticket | Expected behavior | Actual action |
|--------|-------------------|---------------|
| INC100261 | Status check with **real** live status only | `reply_with_status` → Resolved |
| INC100201 | Protected → suggest-only forever | `suggest_only` / protected |
| INC-LOWCONF-DEMO | Low confidence → human | `human_review` (conf≈0.25) |

Reverse this batch only: `python3 scripts/triage_backlog.py --reverse BATCH-DEMO-FRI18`
