# Input→output TRACE — `INC-DEMO-001`

Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.

**ticket_id:** `INC-DEMO-001`  
**batch_id:** `INBOX-20261218-142344`  
**batch manifest:** [`batches/INBOX-20261218-142344.manifest.json`](../../batches/INBOX-20261218-142344.manifest.json)  
**approval queue:** [`approval_queue/INBOX-20261218-142344/`](../../approval_queue/INBOX-20261218-142344/)  
**human approval status:** `OPEN_AWAITING_HUMAN`

## 0. Model pinning (exact model used per step)

- **pii_scrub_layer_1:** `deterministic_regex` (pinned: `null`)
- **pii_catch_net_layer_1b:** `grok-4.1-fast-reasoning` (pinned: `grok-4.1-fast-reasoning`)
- **router_layer_2:** `grok-4.3` (pinned: `grok-4.3`)
- **triage_layer_3:** `synthetic_grok_v1` (pinned: `synthetic_grok_v1`)
- **automation_runner:** `UI-only: Grok 4.7 High Fast` (not in config/model_allowlist.json)

## 1. Intake source and timestamp

- **intake_source:** `demos/payloads/INC-DEMO-001.json`
- **intake_timestamp:** `2026-12-18T14:23:44.094955+00:00`

## 2. PII scrub result

- **subject scrubbed:** `VPN drops after password change`
- **body scrubbed:** `Hi, I changed my password this morning and now GlobalProtect VPN disconnects after about a minute with authentication failed. I can sign in to email fine. Please help.`
- **vault_id:** `vault_38e37ecda5e4e002`
- **findings:** 0
- **quarantined:** `False`
- **layer_1_model:** `null`
- **layer_1b_model:** `grok-4.1-fast-reasoning`

## 3. Deterministic rules checked

- status_rule
- stale_rule
- low_confidence_human_review
- human_review=matched

## 4. Grok 4.3 router decision and confidence

- **pred_segment:** `other`
- **confidence:** `0.4200`
- **route:** `human_low_confidence`
- **backend / model:** `grok-4.3`
- **structured:** `{}`

## 5. Grok triage assist call (Layer 3, if any)

- **eligible / called:** `True`
- **model:** `synthetic_grok_v1`
- **detail:** `{"eligible": true, "backend": "synthetic_grok_v1", "model": "synthetic_grok_v1", "pinned_model": "synthetic_grok_v1", "draft": "[Synthetic Grok draft] Ticket INC-DEMO-001 looks ambiguous (router segment=other, conf=0.42). Suggested clarifying questions for the requester based on scrubbed text: subject='VPN drops after password change'; body='Hi, I changed my password this morning and now GlobalProtect VPN disconnects after about a minute with authentication fa'. Do not auto-act \u2014 queue for human review.", "used_as_primary_classifier": false}`

## 6. Proposed action + confidence + batch_id

```json
{
  "ticket_id": "INC-DEMO-001",
  "action": "human_review",
  "segment": "other",
  "confidence": 0.42,
  "requires_approval": true,
  "proposed_text": "Low/borderline confidence \u2014 human review. [Synthetic Grok draft] Ticket INC-DEMO-001 looks ambiguous (router segment=other, conf=0.42). Suggested clarifying questions for the requester based on scrubbed text: subject='VPN drops after password change'; body='Hi, I changed my password this morning and now GlobalProtect VPN disconnects after about a minute with authentication fa'. Do not auto-act \u2014 queue for human review.",
  "evidence": [
    "route=human_low_confidence",
    "batch_id=INBOX-20261218-142344",
    "grok=synthetic_grok_v1"
  ],
  "auto_close_eligible": false,
  "batch_id": "INBOX-20261218-142344",
  "grok": {
    "eligible": true,
    "backend": "synthetic_grok_v1",
    "model": "synthetic_grok_v1",
    "pinned_model": "synthetic_grok_v1",
    "draft": "[Synthetic Grok draft] Ticket INC-DEMO-001 looks ambiguous (router segment=other, conf=0.42). Suggested clarifying questions for the requester based on scrubbed text: subject='VPN drops after password change'; body='Hi, I changed my password this morning and now GlobalProtect VPN disconnects after about a minute with authentication fa'. Do not auto-act \u2014 queue for human review.",
    "used_as_primary_classifier": false
  }
}
```

- **action:** `human_review`
- **confidence:** `0.4200`
- **batch_id:** `INBOX-20261218-142344`
- **human_approval_status:** `OPEN_AWAITING_HUMAN`

## 7. Links back to original set of tasks

- Ticket ID: `INC-DEMO-001`
- Batch ID: `INBOX-20261218-142344`
- Manifest: `batches/INBOX-20261218-142344.manifest.json`
- Approval queue: `approval_queue/INBOX-20261218-142344/` (ACTION_REPORT.md + actions.json)
