# agent1 triage BATCH-DEMO-FRI18 (3 tickets) — approval required, no auto-merge

- **Agent:** agent1
- **Run:** BATCH-DEMO-FRI18
- **Write-back:** disabled (read-only v1)
- **Actions queued:** 3

## Proposed actions (human approval required)

| Ticket | Action | Segment | Confidence | Autonomy |
|--------|--------|---------|------------|----------|
| INC100261 | reply_with_status | status | 0.93 | batch_review |
| INC100201 | suggest_only | protected | 0.86 | suggest_only_forever |
| INC-LOWCONF-DEMO | human_review | status | 0.35 | batch_review |

## Evidence detail

### INC100261 — reply_with_status

Current authoritative status for INC900000: **Resolved**. (Read-only lookup; no write-back.)

Evidence:
- live_status=Resolved
- source=readonly_cache

### INC100201 — suggest_only

Route to protected (confidence=0.86).

Evidence:
- router=recorded_router
- batch_id=BATCH-DEMO-FRI18

### INC-LOWCONF-DEMO — human_review

Low/borderline confidence — human review. [Synthetic Grok draft] Ticket INC-LOWCONF-DEMO looks ambiguous (router segment=status, conf=0.35). Suggested clarifying questions for the requester based on scrubbed text: subject='unclear ask about maybe wifi or access or cafeteria status?'; body='Need something regarding the thing from before about access or maybe status of the wifi cafeteria?'. Do not auto-act — queue for human review.

Evidence:
- route=human_low_confidence
- batch_id=BATCH-DEMO-FRI18
- grok=synthetic_draft_assist

## Gate reminder

- Promote segment autonomy only if precision >95% on golden set AND overturn <2%.
- Access and protected remain suggest-only forever.
- Auto-close requires eval gate **and** Harbor write-back approval.
