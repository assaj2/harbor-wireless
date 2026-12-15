# Cursor Automation — Agent 1 Nightly Backlog (PROPOSAL)

> **PROPOSAL awaiting Alex confirm.** Create this Automation in the Cursor Automations UI
> (no create API from this agent). Do not enable write-back. Do not auto-merge PRs.

## Schedule
- Cadence: **nightly** (proposed)
- Batch size: **500** tickets (`--limit 500`)

## Prompt / command for the Automation

```text
You are Harbor Wireless Agent 1 (synthetic, read-only).
Working directory: the Harbor triage repo.
Run:
  python3 scripts/triage_backlog.py --limit 500
Do not merge any PR. Do not write to ServiceNow.
After the run, open or update a PR whose body is the ACTION_REPORT.md for that batch_id.
Commit batch manifest under batches/ and push the branch. Report batch_id and PR URL.
If anything fails, do not partially approve — leave the batch for human review.
```

## Reversal
```bash
python3 scripts/triage_backlog.py --reverse BATCH-YYYYMMDD-HHMMSS
```
Reverses **that batch_id only**.
