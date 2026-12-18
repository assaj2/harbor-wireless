# Input→output TRACE — `INC-DEMO-001`

Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.

**ticket_id:** `INC-DEMO-001`  
**batch_id:** `INBOX-20261218-171430`  
**batch manifest:** [`batches/INBOX-20261218-171430.manifest.json`](../../batches/INBOX-20261218-171430.manifest.json)  
**approval queue:** [`approval_queue/INBOX-20261218-171430/`](../../approval_queue/INBOX-20261218-171430/)  
**human approval status:** `OPEN_AWAITING_HUMAN`

## 0. Model pinning (exact model used per step)

- **pii_scrub_layer_1:** `deterministic_regex` (pinned: `null`)
- **pii_catch_net_layer_1b:** `grok-4.1-fast-reasoning` (pinned: `grok-4.1-fast-reasoning`)
- **router_layer_2:** `grok-4.3` (pinned: `grok-4.3`)
- **triage_layer_3:** `not_called` (pinned: `synthetic_grok_v1`)
- **automation_runner:** `UI-only: Grok 4.7 High Fast` (not in config/model_allowlist.json)

## 1. Intake source and timestamp

- **intake_source:** `demos/payloads/INC-DEMO-001.json`
- **intake_timestamp:** `2026-12-18T17:14:30.921526+00:00`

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
- known_pattern_vpn_password_change
- known_pattern=matched

## 4. Grok 4.3 router decision and confidence

- **pred_segment:** `routine`
- **confidence:** `0.9600`
- **route:** `model`
- **backend / model:** `grok-4.3`
- **structured:** `{}`

## 5. Grok triage assist call (Layer 3, if any)

- **eligible / called:** `False`
- **model:** `null`
- **detail:** `{"eligible": false, "reason": "known_pattern_resolved_without_assist", "model": null, "pinned_model": "synthetic_grok_v1"}`

## 6. Proposed action + confidence + batch_id

```json
{
  "ticket_id": "INC-DEMO-001",
  "action": "propose_routine_plan",
  "segment": "routine",
  "confidence": 0.96,
  "requires_approval": true,
  "headline": "VPN drops after password change \u2014 known fix proposed",
  "description": "GlobalProtect VPN connects, then drops after about a minute with \"authentication failed\", ever since the user changed their password. It worked fine before the password change.",
  "recommendation": "This is the known stale cached credential issue. Clear the saved VPN credentials, sign in again with the new password, reconnect and test. A human approves the plan before it is sent.",
  "proposed_text": "This is the known stale cached credential issue. Clear the saved VPN credentials, sign in again with the new password, reconnect and test. A human approves the plan before it is sent.",
  "evidence": [
    "Started right after a password change",
    "Error is 'authentication failed' about a minute after connecting",
    "Worked fine before the password change \u2014 matches the stale cached credential playbook",
    "No PII found, no protected data involved"
  ],
  "confidence_reason": "Password change, then authentication failures on VPN \u2014 this is the textbook stale cached credential pattern.",
  "next_owner": "Human approver",
  "human_approval_status": "OPEN_AWAITING_HUMAN",
  "status": "OPEN_AWAITING_HUMAN",
  "auto_close_eligible": false,
  "batch_id": "INBOX-20261218-171430",
  "pattern": "vpn_stale_cached_credential_after_password_change"
}
```

- **action:** `propose_routine_plan`
- **confidence:** `0.9600`
- **batch_id:** `INBOX-20261218-171430`
- **human_approval_status:** `OPEN_AWAITING_HUMAN`

## 7. Links back to original set of tasks

- Ticket ID: `INC-DEMO-001`
- Batch ID: `INBOX-20261218-171430`
- Manifest: `batches/INBOX-20261218-171430.manifest.json`
- Approval queue: `approval_queue/INBOX-20261218-171430/` (ACTION_REPORT.md + actions.json)
