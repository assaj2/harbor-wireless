# Input→output TRACE — `INC-LOWCONF-DEMO`

Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.

**ticket_id:** `INC-LOWCONF-DEMO`  
**batch_id:** `INBOX-PIN-LOWCONF`  
**batch manifest:** [`batches/INBOX-PIN-LOWCONF.manifest.json`](../../batches/INBOX-PIN-LOWCONF.manifest.json)  
**approval queue:** [`approval_queue/INBOX-PIN-LOWCONF/`](../../approval_queue/INBOX-PIN-LOWCONF/)  
**human approval status:** `OPEN_AWAITING_HUMAN`

## 0. Model pinning (exact model used per step)

- **pii_scrub_layer_1:** `deterministic_regex` (pinned: `null`)
- **pii_catch_net_layer_1b:** `grok-4.1-fast-reasoning` (pinned: `grok-4.1-fast-reasoning`)
- **router_layer_2:** `distilbert` (pinned: `distilbert`)
- **triage_layer_3:** `synthetic_grok_v1` (pinned: `synthetic_grok_v1`)
- **automation_runner:** `UI-only: Grok 4.7 High Fast` (not in config/model_allowlist.json)

## 1. Intake source and timestamp

- **intake_source:** `demos/payloads/lowconf.json`
- **intake_timestamp:** `2026-12-16T15:03:07.769033+00:00`

## 2. PII scrub result

- **subject scrubbed:** `Need something regarding the thing from before about access or maybe status of t`
- **body scrubbed:** `Need something regarding the thing from before about access or maybe status of the wifi cafeteria?`
- **vault_id:** `vault_3f8f557c0ba3e28a`
- **findings:** 0
- **quarantined:** `False`
- **layer_1_model:** `null`
- **layer_1b_model:** `grok-4.1-fast-reasoning`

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
- **backend / model:** `distilbert`

## 5. Grok call (if any)

- **eligible / called:** `True`
- **model:** `synthetic_grok_v1`
- **detail:** `{"eligible": true, "backend": "synthetic_grok_v1", "model": "synthetic_grok_v1", "pinned_model": "synthetic_grok_v1", "draft": "[Synthetic Grok draft] Ticket INC-LOWCONF-DEMO looks ambiguous (router segment=status, conf=0.37). Suggested clarifying questions for the requester based on scrubbed text: subject='Need something regarding the thing from before about access '; body='Need something regarding the thing from before about access or maybe status of the wifi cafeteria?'. Do not auto-act \u2014 queue for human review.", "used_as_primary_classifier": false}`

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
    "batch_id=INBOX-PIN-LOWCONF",
    "grok=synthetic_grok_v1"
  ],
  "auto_close_eligible": false,
  "batch_id": "INBOX-PIN-LOWCONF",
  "grok": {
    "eligible": true,
    "backend": "synthetic_grok_v1",
    "model": "synthetic_grok_v1",
    "pinned_model": "synthetic_grok_v1",
    "draft": "[Synthetic Grok draft] Ticket INC-LOWCONF-DEMO looks ambiguous (router segment=status, conf=0.37). Suggested clarifying questions for the requester based on scrubbed text: subject='Need something regarding the thing from before about access '; body='Need something regarding the thing from before about access or maybe status of the wifi cafeteria?'. Do not auto-act \u2014 queue for human review.",
    "used_as_primary_classifier": false
  }
}
```

- **action:** `human_review`
- **confidence:** `0.3740`
- **batch_id:** `INBOX-PIN-LOWCONF`
- **human_approval_status:** `OPEN_AWAITING_HUMAN`

## 7. Links back to original set of tasks

- Ticket ID: `INC-LOWCONF-DEMO`
- Batch ID: `INBOX-PIN-LOWCONF`
- Manifest: `batches/INBOX-PIN-LOWCONF.manifest.json`
- Approval queue: `approval_queue/INBOX-PIN-LOWCONF/` (ACTION_REPORT.md + actions.json)
