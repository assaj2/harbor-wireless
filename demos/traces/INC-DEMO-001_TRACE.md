# Input→output TRACE — `INC-DEMO-001`

Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.

**ticket_id:** `INC-DEMO-001`  
**batch_id:** `INBOX-20261218-144920`  
**batch manifest:** [`batches/INBOX-20261218-144920.manifest.json`](../../batches/INBOX-20261218-144920.manifest.json)  
**approval queue:** [`approval_queue/INBOX-20261218-144920/`](../../approval_queue/INBOX-20261218-144920/)  
**human approval status:** `OPEN_AWAITING_HUMAN`

## 0. Model pinning (exact model used per step)

- **pii_scrub_layer_1:** `deterministic_regex` (pinned: `null`)
- **pii_catch_net_layer_1b:** `grok-4.1-fast-reasoning` (pinned: `grok-4.1-fast-reasoning`)
- **router_layer_2:** `grok-4.3` (pinned: `grok-4.3`)
- **triage_layer_3:** `not_called` (pinned: `synthetic_grok_v1`)
- **automation_runner:** `UI-only: Grok 4.7 High Fast` (not in config/model_allowlist.json)

## 1. Intake source and timestamp

- **intake_source:** `demos/payloads/inc_demo_001.json`
- **intake_timestamp:** `2026-12-18T14:49:20.079008+00:00`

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
- routine_known_fix
- routine_known_fix=matched_vpn_stale_cached_credential

## 4. Grok 4.3 router decision and confidence

- **pred_segment:** `routine`
- **confidence:** `0.9600`
- **route:** `model`
- **backend / model:** `grok-4.3`
- **structured:** `{"category": "routine", "confidence": 0.96, "rationale": "Known fix: VPN/GlobalProtect drops or disconnects after a password change with authentication failed \u2014 stale cached credential."}`

## 5. Grok triage assist call (Layer 3, if any)

- **eligible / called:** `False`
- **model:** `null`
- **detail:** `{"eligible": false, "reason": "Layer-3 Grok not called: deterministic known-fix rule matched VPN/GlobalProtect drops after password change with authentication failed (stale cached credential). Router category is routine.", "model": null, "pinned_model": "synthetic_grok_v1"}`

## 6. Proposed action + confidence + batch_id

```json
{
  "ticket_id": "INC-DEMO-001",
  "action": "propose_routine_plan",
  "segment": "routine",
  "confidence": 0.96,
  "requires_approval": true,
  "status": "OPEN_AWAITING_HUMAN",
  "description": "GlobalProtect VPN disconnects about a minute after a password change with authentication failed. Email sign-in still works.",
  "proposed_text": "This is the known stale cached credential issue. 1. Clear the saved VPN credentials. 2. Sign in again with the new password. 3. Reconnect and test that the connection stays up. A human approves this plan before it is sent.",
  "evidence": [
    "VPN/GlobalProtect disconnects after about a minute",
    "error is authentication failed",
    "started after a password change",
    "email sign-in still works",
    "known fix is a stale cached VPN credential",
    "pattern=vpn_globalprotect_drops_after_password_change_authentication_failed",
    "cause=stale_cached_credential",
    "golden=demos/golden/INC-DEMO-001.json",
    "human_approval=required"
  ],
  "auto_close_eligible": false,
  "batch_id": "INBOX-20261218-144920"
}
```

- **action:** `propose_routine_plan`
- **confidence:** `0.9600`
- **batch_id:** `INBOX-20261218-144920`
- **human_approval_status:** `OPEN_AWAITING_HUMAN`

## 7. Links back to original set of tasks

- Ticket ID: `INC-DEMO-001`
- Batch ID: `INBOX-20261218-144920`
- Manifest: `batches/INBOX-20261218-144920.manifest.json`
- Approval queue: `approval_queue/INBOX-20261218-144920/` (ACTION_REPORT.md + actions.json)
