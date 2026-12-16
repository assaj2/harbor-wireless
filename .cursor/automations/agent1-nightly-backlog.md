# Cursor Automation — Agent 1 Nightly Backlog

> **Commands confirmed** (Alex 2026-12-15/16): 500 tickets, once nightly, reverse by `batch_id`.
> This file is the automation **spec**. Creating the live Automation requires the Cursor
> Automations UI (no create API from this agent). Do **not** enable write-back. Do **not** auto-merge.
> Origin draft / GitHub connect: stop at Confirm access / sudo-mode — Alex must confirm.

## Schedule
- Cadence: **nightly**
- Batch size: **500** tickets (`--limit 500`)

## Prompt / command for the Automation

```text
You are Harbor Wireless Agent 1 (synthetic, read-only).
Working directory: the Harbor triage repo.
Run:
  python3 scripts/triage_backlog.py --limit 500
Do not merge any PR. Do not write to ServiceNow.
After the run, open or update a PR-shaped approval packet whose body is the ACTION_REPORT.md for that batch_id (local approval_queue/ is enough until Origin is connected).
Commit batch manifest under batches/ and push the branch only when a connected repo exists.
Report batch_id and approval path.
If anything fails, do not partially approve — leave the batch for human review.
```

## Reversal
```bash
python3 scripts/triage_backlog.py --reverse BATCH-YYYYMMDD-HHMMSS
```
Reverses **that batch_id only**.
