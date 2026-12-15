# agent2 triage INBOX-DRYRUN-LOWCONF (1 tickets) — approval required, no auto-merge

- **Agent:** agent2
- **Run:** INBOX-DRYRUN-LOWCONF
- **Write-back:** disabled (read-only v1)
- **Actions queued:** 1

## Proposed actions (human approval required)

| Ticket | Action | Segment | Confidence | Autonomy |
|--------|--------|---------|------------|----------|
| INC-LOWCONF-DEMO | human_review | routine | 0.26 | batch_review |

## Evidence detail

### INC-LOWCONF-DEMO — human_review

Low/borderline confidence or quarantine — human review.

Evidence:
- route=human_low_confidence
- batch_id=INBOX-DRYRUN-LOWCONF

## Gate reminder

- Promote segment autonomy only if precision >95% on golden set AND overturn <2%.
- Access and protected remain suggest-only forever.
- Auto-close requires eval gate **and** Harbor write-back approval.
