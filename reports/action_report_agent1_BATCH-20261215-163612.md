# agent1 triage BATCH-20261215-163612 (5 tickets) — approval required, no auto-merge

- **Agent:** agent1
- **Run:** BATCH-20261215-163612
- **Write-back:** disabled (read-only v1)
- **Actions queued:** 5

## Proposed actions (human approval required)

| Ticket | Action | Segment | Confidence | Autonomy |
|--------|--------|---------|------------|----------|
| INC100335 | propose_close_stale | stale | 0.90 | batch_review |
| INC100256 | propose_close_stale | stale | 0.90 | batch_review |
| INC100291 | reply_with_status | status | 0.93 | batch_review |
| INC100021 | propose_close_stale | stale | 0.90 | batch_review |
| INC100366 | propose_close_stale | stale | 0.90 | batch_review |

## Evidence detail

### INC100335 — propose_close_stale

Ticket age 204d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=203.6
- threshold=90

### INC100256 — propose_close_stale

Ticket age 202d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=201.7
- threshold=90

### INC100291 — reply_with_status

Current authoritative status for INC900030: **On Hold**. (Read-only lookup; no write-back.)

Evidence:
- live_status=On Hold
- source=readonly_cache

### INC100021 — propose_close_stale

Ticket age 199d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=198.5
- threshold=90

### INC100366 — propose_close_stale

Ticket age 194d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=194.4
- threshold=90

## Gate reminder

- Promote segment autonomy only if precision >95% on golden set AND overturn <2%.
- Access and protected remain suggest-only forever.
- Auto-close requires eval gate **and** Harbor write-back approval.
