# Illustrative TRACE — `INC-NEW-001` — New starter Monday 9am — laptop and accounts

**Illustrative V1 example trace — not a recorded run.** This file walks the
layer-by-layer trace for the realistic example ticket in
[`demos/examples/INC-NEW-001.md`](../examples/INC-NEW-001.md), so the presenter can walk
the trace for any ticket clicked in the dashboard. No batch ran this ticket;
there is no recorded timestamp, vault id, or approval packet for it.

Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.

**ticket_id:** `INC-NEW-001`  
**batch_id:** — illustrative, no batch  
**human approval status:** Human approval required (provisioning) (illustrative)

## 1. Intake (example ticket, as received)

| Field | Value |
|-------|-------|
| ticket_id | `INC-NEW-001` |
| created_at | Illustrative example — no recorded date |
| requester | Illustrative example requester |
| channel | `portal` |
| subject | New starter needs laptop and accounts for Monday |
| body | Hi, we have a new analyst starting Monday at 9am. They need a laptop, email, Teams, and access to the ticketing system. I'm their manager and they'll be sitting in the Finance desk area. Can everything be ready for Monday morning? |
| priority | `medium` |
| classification | None yet — unclassified |
| proposed action | None yet |

## 2. PII scrub (Layer 1)

- Deterministic regex scrub runs first on subject and body; originals go to the vault, placeholders go downstream.
- In this example no PII or protected data is present in the ticket text, so nothing is quarantined. (Illustrative — no recorded findings count or vault id.)
- Layer 1b catch-net (Grok 4.1 Fast Reasoning) can only flag and tighten, never release a quarantined ticket. (Illustrative walk-through.)

## 3. Deterministic rules

No deterministic rule creates accounts. Rules pass the complete, specific request to the router.

## 4. Router decision and confidence (Layer 2)

- **pred_segment:** `new`
- **confidence:** `0.88` (illustrative)
- **route:** `model (illustrative)`
- **backend / model in the current build:** Grok 4.3 structured-JSON router, one category from the fixed taxonomy. (Illustrative — no recorded router call for this ticket.)

## 5. Triage proposal (Layer 3)

Drafts the provisioning checklist. A human approves before anything is created.

## 6. Proposed action + human approval (Layer 4)

- **action:** `propose_action_plan`
- **segment:** `new`
- **confidence:** `0.88` (illustrative)
- **requires_approval:** `True`
- **auto_close_eligible:** `False`
- **human_approval_status:** Human approval required (provisioning)

**Recommendation, in plain language:** 1. Create email and Teams accounts. 2. Image a laptop. 3. Add standard analyst groups. 4. Grant ticketing-system access. 5. Book laptop collection for Monday morning.

Nothing executes automatically: the proposed action sits in the approval queue
until a human approves, edits, or rejects it.

## 7. Links

- Example ticket and resolution: [`demos/examples/INC-NEW-001.md`](../examples/INC-NEW-001.md)
- Dashboard ticket: `https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc-new-001`
