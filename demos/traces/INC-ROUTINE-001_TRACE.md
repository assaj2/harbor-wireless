# Illustrative TRACE — `INC-ROUTINE-001` — VPN drops after password change

**Illustrative V1 example trace — not a recorded run.** This file walks the
layer-by-layer trace for the realistic example ticket in
[`demos/examples/INC-ROUTINE-001.md`](../examples/INC-ROUTINE-001.md), so the presenter can walk
the trace for any ticket clicked in the dashboard. No batch ran this ticket;
there is no recorded timestamp, vault id, or approval packet for it.

Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.

**ticket_id:** `INC-ROUTINE-001`  
**batch_id:** — illustrative, no batch  
**human approval status:** Human approval required (illustrative)

## 1. Intake (example ticket, as received)

| Field | Value |
|-------|-------|
| ticket_id | `INC-ROUTINE-001` |
| created_at | Illustrative example — no recorded date |
| requester | Illustrative example requester |
| channel | `portal` |
| subject | VPN keeps dropping after I changed my password |
| body | Hi, I changed my domain password yesterday and since then the GlobalProtect VPN connects and then drops after about a minute with 'authentication failed'. I'm on my Windows laptop at home. It worked fine before I changed the password. Can you help? |
| priority | `medium` |
| classification | None yet — unclassified |
| proposed action | None yet |

## 2. PII scrub (Layer 1)

- Deterministic regex scrub runs first on subject and body; originals go to the vault, placeholders go downstream.
- In this example no PII or protected data is present in the ticket text, so nothing is quarantined. (Illustrative — no recorded findings count or vault id.)
- Layer 1b catch-net (Grok 4.1 Fast Reasoning) can only flag and tighten, never release a quarantined ticket. (Illustrative walk-through.)

## 3. Deterministic rules

No deterministic rule resolves this (not a status, duplicate, stale or protected ticket in the example). Rules pass it to the router.

## 4. Router decision and confidence (Layer 2)

- **pred_segment:** `routine`
- **confidence:** `0.96` (illustrative)
- **route:** `model (illustrative)`
- **backend / model in the current build:** Grok 4.3 structured-JSON router, one category from the fixed taxonomy. (Illustrative — no recorded router call for this ticket.)

## 5. Triage proposal (Layer 3)

Drafts the known-fix plan: clear saved VPN credentials, sign in with the new domain password, reconnect and test. Human approves before sending.

## 6. Proposed action + human approval (Layer 4)

- **action:** `propose_routine_plan`
- **segment:** `routine`
- **confidence:** `0.96` (illustrative)
- **requires_approval:** `True`
- **auto_close_eligible:** `False`
- **human_approval_status:** Human approval required

**Recommendation, in plain language:** This is the known stale cached credential issue. 1. Clear the saved VPN credentials. 2. Sign in again with the new domain password. 3. Reconnect and test that the connection stays up.

Nothing executes automatically: the proposed action sits in the approval queue
until a human approves, edits, or rejects it.

## 7. Links

- Example ticket and resolution: [`demos/examples/INC-ROUTINE-001.md`](../examples/INC-ROUTINE-001.md)
- Dashboard ticket: `https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc-routine-001`
