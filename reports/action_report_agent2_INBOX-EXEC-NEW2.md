# agent2 triage INBOX-EXEC-NEW2 (1 tickets) — approval required, no auto-merge

- **Agent:** agent2
- **Run:** INBOX-EXEC-NEW2
- **Write-back:** disabled (read-only v1)
- **Actions queued:** 1

## Proposed actions (human approval required)

| Ticket | Action | Segment | Confidence | Autonomy |
|--------|--------|---------|------------|----------|
| INC-NEW-EXEC-001 | reply_with_status | status | 0.93 | batch_review |

## Evidence detail

### INC-NEW-EXEC-001 — reply_with_status

Current authoritative status for INC900000: **Resolved**. (Read-only lookup; no write-back.)

Evidence:
- live_status=Resolved
- source=readonly_cache

## Gate reminder

- Promote segment autonomy only if precision >95% on golden set AND overturn <2%.
- Access and protected remain suggest-only forever.
- Auto-close requires eval gate **and** Harbor write-back approval.
