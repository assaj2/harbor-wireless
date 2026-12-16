# Input→output TRACE — `INC-LOWCONF-DEMO`

Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.

**ticket_id:** `INC-LOWCONF-DEMO`  
**batch_id:** `INBOX-DRYRUN-LOWCONF-FAIL`  
**batch manifest:** [`batches/INBOX-DRYRUN-LOWCONF-FAIL.manifest.json`](../../batches/INBOX-DRYRUN-LOWCONF-FAIL.manifest.json)  
**approval queue:** [`approval_queue/INBOX-DRYRUN-LOWCONF-FAIL/`](../../approval_queue/INBOX-DRYRUN-LOWCONF-FAIL/)  
**human approval status:** `OPEN_AWAITING_HUMAN`

## 1. Intake source and timestamp

- **intake_source:** `demos/payloads/lowconf.json`
- **intake_timestamp:** `2026-12-16T14:58:53.922246+00:00`

## 2. PII scrub result

- **subject scrubbed:** `Need something regarding the thing from before about access or maybe status of t`
- **body scrubbed:** `Need something regarding the thing from before about access or maybe status of the wifi cafeteria?`
- **vault_id:** `vault_3f8f557c0ba3e28a`
- **findings:** 0
- **quarantined:** `False`

## 3. Deterministic rules checked

- status_rule
- status_rule=skipped_low_conf
- stale_rule
- low_confidence_human_review
- human_review=matched

## 4. DistilBERT router decision and confidence

- **pred_segment:** `status`
- **confidence:** `0.3740`
- **route:** `human_low_confidence`
- **backend:** `distilbert`

## 5. Grok call (if any)

- **eligible / called:** `True`
- **detail:** `{"eligible": true, "backend": "synthetic_grok_v1", "draft": "[Synthetic Grok draft] Ticket INC-LOWCONF-DEMO looks ambiguous (router segment=status, conf=0.37). Suggested clarifying questions for the requester based on scrubbed text: subject='Need something regarding the thing from before about access '; body='Need something regarding the thing from before about access or maybe status of the wifi cafeteria?'. Do not auto-act \u2014 queue for human review.", "used_as_primary_classifier": false}`

## 6. Proposed action + confidence + batch_id

```json
{
  "ticket_id": "INC-LOWCONF-DEMO",
  "action": "human_review",
  "segment": "status",
  "confidence": 0.3740335702896118,
  "requires_approval": true,
  "proposed_text": "Low/borderline confidence \u2014 human review. [Synthetic Grok draft] Ticket INC-LOWCONF-DEMO looks ambiguous (router segment=status, conf=0.37). Suggested clarifying questions for the requester based on scrubbed text: subject='Need something regarding the thing from before about access '; body='Need something regarding the thing from before about access or maybe status of the wifi cafeteria?'. Do not auto-act \u2014 queue for human review.",
  "evidence": [
    "route=human_low_confidence",
    "batch_id=INBOX-DRYRUN-LOWCONF-FAIL",
    "grok=synthetic_draft_assist"
  ],
  "auto_close_eligible": false,
  "batch_id": "INBOX-DRYRUN-LOWCONF-FAIL",
  "grok": {
    "eligible": true,
    "backend": "synthetic_grok_v1",
    "draft": "[Synthetic Grok draft] Ticket INC-LOWCONF-DEMO looks ambiguous (router segment=status, conf=0.37). Suggested clarifying questions for the requester based on scrubbed text: subject='Need something regarding the thing from before about access '; body='Need something regarding the thing from before about access or maybe status of the wifi cafeteria?'. Do not auto-act \u2014 queue for human review.",
    "used_as_primary_classifier": false
  }
}
```

- **action:** `human_review`
- **confidence:** `0.3740`
- **batch_id:** `INBOX-DRYRUN-LOWCONF-FAIL`
- **human_approval_status:** `OPEN_AWAITING_HUMAN`

## 7. Links back to original set of tasks

- Ticket ID: `INC-LOWCONF-DEMO`
- Batch ID: `INBOX-DRYRUN-LOWCONF-FAIL`
- Manifest: `batches/INBOX-DRYRUN-LOWCONF-FAIL.manifest.json`
- Approval queue: `approval_queue/INBOX-DRYRUN-LOWCONF-FAIL/` (ACTION_REPORT.md + actions.json)
