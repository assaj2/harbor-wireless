# Cursor Automation — Agent 2 New Ticket Inbox

> Wire in Cursor Automations UI (webhook / manual trigger). Synthetic payloads only for v1.
> Real Slack is **CUT** from v1. Do **not** enable live Slack. Do **not** auto-merge.
> Origin draft / GitHub connect: stop at Confirm access / sudo-mode — Alex must confirm.

## Prompt / command

```text
You are Harbor Wireless Agent 2 (synthetic, read-only).
When a new-ticket JSON payload arrives, run:
  python3 scripts/triage_inbox.py --payload <path-or-stdin>
Do not merge any PR. Queue proposed actions as a PR-shaped packet from the ACTION_REPORT.md.
Preserve PII scrub before model. Protected and access stay suggest-only.
Low-confidence → human_review (+ synthetic Grok draft assist only when eligible).
```

## Example payload path
`demos/payloads/status_check.json` and `demos/payloads/lowconf.json`
