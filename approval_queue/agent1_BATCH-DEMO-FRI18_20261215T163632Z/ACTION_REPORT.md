# agent1 triage BATCH-DEMO-FRI18 (3 tickets) — approval required, no auto-merge

- **Agent:** agent1
- **Run:** BATCH-DEMO-FRI18
- **Write-back:** disabled (read-only v1)
- **Actions queued:** 3

## Proposed actions (human approval required)

| Ticket | Action | Segment | Confidence | Autonomy |
|--------|--------|---------|------------|----------|
| INC100261 | reply_with_status | status | 0.93 | batch_review |
| INC-LOWCONF-DEMO | human_review | new | 0.25 | batch_review |
| INC100201 | suggest_only | protected | 0.95 | suggest_only_forever |

## Evidence detail

### INC100261 — reply_with_status

Current authoritative status for INC900000: **Resolved**. (Read-only lookup; no write-back.)

Evidence:
- live_status=Resolved
- source=readonly_cache

### INC-LOWCONF-DEMO — human_review

Low/borderline confidence or quarantine — human review.

Evidence:
- route=human_low_confidence
- batch_id=BATCH-DEMO-FRI18

### INC100201 — suggest_only

Route to protected (confidence=0.95).

Evidence:
- router=recorded_router
- batch_id=BATCH-DEMO-FRI18

## Gate reminder

- Promote segment autonomy only if precision >95% on golden set AND overturn <2%.
- Access and protected remain suggest-only forever.
- Auto-close requires eval gate **and** Harbor write-back approval.
