# Agent 2 new ticket INC-LOWCONF-001

- **Agent:** agent2
- **Run:** lowconf
- **Write-back:** disabled (read-only v1)
- **Actions queued:** 1

## Proposed actions (human approval required)

| Ticket | Action | Segment | Confidence | Autonomy |
|--------|--------|---------|------------|----------|
| INC-LOWCONF-001 | human_review | status | 0.40 | batch_review |

## Evidence detail

### INC-LOWCONF-001 — human_review

Status check detected but no authoritative live status available. Do not invent status — escalate to human.

Evidence:
- missing_live_status
- related_ticket=n/a

## Gate reminder

- Promote segment autonomy only if precision >95% on golden set AND overturn <2%.
- Access and protected remain suggest-only forever.
- Auto-close requires eval gate **and** Harbor write-back approval.
