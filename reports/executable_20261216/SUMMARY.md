# Executable run summary — 2026-12-16

Synthetic only. No write-back. No auto-merge.

## Scripts run

| Script | Result |
|--------|--------|
| `scripts/run_eval.py --quick` | OK — golden n=104, backend=distilbert |
| `scripts/triage_backlog.py --limit 500 --batch-id BATCH-EXEC-500` | OK — 500 tickets, 511 actions |
| `scripts/triage_backlog.py --limit 25 --batch-id BATCH-DRYRUN-A1-EXEC` | OK — Agent 1 dry run |
| `scripts/triage_inbox.py` (INC-NEW-EXEC-001) | OK — `reply_with_status` → Resolved |
| `scripts/write_ticket_trace.py` | OK — wrote `demos/traces/INC100261_TRACE.md` |

## Proposed actions (samples)

### Agent 1 dry run (`BATCH-DRYRUN-A1-EXEC`) — first actions
See `batches/BATCH-DRYRUN-A1-EXEC.actions.json` (25 actions: stale close proposals, status replies, etc.)

### Agent 2 new ticket (`INBOX-EXEC-NEW2`)
- INC-NEW-EXEC-001 → `reply_with_status` for INC900000 = **Resolved**

### Demo packet `BATCH-DEMO-FRI18`
- INC100261 → `reply_with_status` (Resolved)
- INC100201 → `suggest_only` (protected)
- INC-LOWCONF-DEMO → `human_review` + synthetic Grok draft

## TRACE
`/agent/repos/tmp-eb43bff448da2f0e/demos/traces/INC100261_TRACE.md`

## Automations
Markdown specs updated under `.cursor/automations/`. No create-automation API; Origin `list_repositories` empty for namespace (draft). Live Automations / GitHub Confirm access **blocked for Alex**.
