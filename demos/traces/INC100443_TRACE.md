# Input→output TRACE — `INC100443`

Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.

**ticket_id:** `INC100443`  
**batch_id:** `BATCH-20261219-020324`  
**batch manifest:** [`batches/BATCH-20261219-020324.manifest.json`](../../batches/BATCH-20261219-020324.manifest.json)  
**approval queue:** [`approval_queue/BATCH-20261219-020324/`](../../approval_queue/BATCH-20261219-020324/)  
**human approval status:** `OPEN_AWAITING_HUMAN`

## 0. Model pinning (exact model used per step)

- **pii_scrub_layer_1:** `deterministic_regex` (pinned: `null`)
- **pii_catch_net_layer_1b:** `grok-4.1-fast-reasoning` (pinned: `grok-4.1-fast-reasoning`)
- **router_layer_2:** `grok-4.3` (pinned: `grok-4.3`)
- **triage_layer_3:** `not_called` (pinned: `synthetic_grok_v1`)
- **automation_runner:** `UI-only: Grok 4.7 High Fast` (not in config/model_allowlist.json)

## 1. Intake source and timestamp

- **intake_source:** `/agent/repos/harbor-wireless/data/tickets.csv`
- **intake_timestamp:** `2026-12-19T02:03:24.670331+00:00`

## 2. PII scrub result

- **subject scrubbed:** `Routine IT request`
- **body scrubbed:** `ROUTINE HOWTO: Outlook profile repair — cannot send mail. Error ERR-SAP-RFC on ServiceNow.`
- **vault_id:** `vault_56ecca30a8b664c1`
- **findings:** 0
- **quarantined:** `False`
- **layer_1_model:** `null`
- **layer_1b_model:** `grok-4.1-fast-reasoning`

## 3. Deterministic rules checked

- duplicate_rule=matched

## 4. Grok 4.3 router decision and confidence

- **pred_segment:** `routine`
- **confidence:** `0.9900`
- **route:** `model`
- **backend / model:** `grok-4.3`
- **structured:** `{}`

## 5. Grok triage assist call (Layer 3, if any)

- **eligible / called:** `False`
- **model:** `null`
- **detail:** `{"eligible": false, "reason": "rules_or_router_resolved_without_assist", "pinned_model": "synthetic_grok_v1"}`

## 6. Proposed action + confidence + batch_id

```json
{
  "ticket_id": "INC100443",
  "action": "reply_and_link",
  "segment": "duplicate",
  "confidence": 0.97,
  "requires_approval": true,
  "proposed_text": "Linking to parent INC100444. Same ERR-SAP-RFC on ServiceNow. Tracking under parent.",
  "evidence": [
    "same error_code=ERR-SAP-RFC",
    "same system=ServiceNow",
    "within 24h window",
    "cluster_size=2",
    "parent=INC100444",
    "reply_on=INC100443"
  ],
  "auto_close_eligible": false,
  "batch_id": "BATCH-20261219-020324"
}
```

- **action:** `reply_and_link`
- **confidence:** `0.9700`
- **batch_id:** `BATCH-20261219-020324`
- **human_approval_status:** `OPEN_AWAITING_HUMAN`

## 7. Links back to original set of tasks

- Ticket ID: `INC100443`
- Batch ID: `BATCH-20261219-020324`
- Manifest: `batches/BATCH-20261219-020324.manifest.json`
- Approval queue: `approval_queue/BATCH-20261219-020324/` (ACTION_REPORT.md + actions.json)
