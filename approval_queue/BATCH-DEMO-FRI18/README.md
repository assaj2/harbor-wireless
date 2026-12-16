# Demo approval packet — BATCH-DEMO-FRI18

**No auto-merge. Human approval required. Read-only / no ServiceNow write-back.**

| Ticket | Expected behavior | Actual action |
|--------|-------------------|---------------|
| INC100261 | Status check with **real** live status only | `reply_with_status` → Resolved |
| INC-LOWCONF-DEMO | Low confidence → human | `human_review` (+ Grok draft if eligible) |
| INC100201 | Protected → suggest-only forever | `suggest_only` |

Full input→output TRACE for INC100261: `demos/traces/INC100261_TRACE.md`
