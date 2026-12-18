# Illustrative TRACE — `INC-COMPLEX-001` — Office Wi-Fi drops for whole 3rd floor every afternoon

**Illustrative V1 example trace — not a recorded run.** This file walks the
layer-by-layer trace for the realistic example ticket in
[`demos/examples/INC-COMPLEX-001.md`](../examples/INC-COMPLEX-001.md), so the presenter can walk
the trace for any ticket clicked in the dashboard. No batch ran this ticket;
there is no recorded timestamp, vault id, or approval packet for it.

Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.

**ticket_id:** `INC-COMPLEX-001`  
**batch_id:** — illustrative, no batch  
**human approval status:** Human approval required (illustrative)

## 1. Intake (example ticket, as received)

| Field | Value |
|-------|-------|
| ticket_id | `INC-COMPLEX-001` |
| created_at | Illustrative example — no recorded date |
| requester | Illustrative example requester |
| channel | `portal` |
| subject | Office Wi-Fi drops for whole floor every afternoon |
| body | Hi, the Wi-Fi on the 3rd floor drops for everyone around 2-3pm every day — it's been happening for a week. There are about 20 of us up here. Wired connections are fine and restarting our laptops doesn't help. Can someone look at it? |
| priority | `high` |
| classification | None yet — unclassified |
| proposed action | None yet |

## 2. PII scrub (Layer 1)

- Deterministic regex scrub runs first on subject and body; originals go to the vault, placeholders go downstream.
- In this example no PII or protected data is present in the ticket text, so nothing is quarantined. (Illustrative — no recorded findings count or vault id.)
- Layer 1b catch-net (Grok 4.1 Fast Reasoning) can only flag and tighten, never release a quarantined ticket. (Illustrative walk-through.)

## 3. Deterministic rules

No deterministic rule resolves a whole-floor, time-pattern fault. Rules pass it to the router; do not auto-close.

## 4. Router decision and confidence (Layer 2)

- **pred_segment:** `complex`
- **confidence:** `0.85` (illustrative)
- **route:** `model (illustrative)`
- **backend / model in the current build:** Grok 4.3 structured-JSON router, one category from the fixed taxonomy. (Illustrative — no recorded router call for this ticket.)

## 5. Triage proposal (Layer 3)

Drafts a diagnosis plan, not a guessed fix: AP logs and channel congestion at peak, then escalate with evidence.

## 6. Proposed action + human approval (Layer 4)

- **action:** `propose_action_plan`
- **segment:** `complex`
- **confidence:** `0.85` (illustrative)
- **requires_approval:** `True`
- **auto_close_eligible:** `False`
- **human_approval_status:** Human approval required

**Recommendation, in plain language:** 1. Check 3rd-floor access point logs for 2-3pm. 2. Check channel congestion at peak — likely AP overload or interference. 3. Escalate to the network team with that evidence.

Nothing executes automatically: the proposed action sits in the approval queue
until a human approves, edits, or rejects it.

## 7. Links

- Example ticket and resolution: [`demos/examples/INC-COMPLEX-001.md`](../examples/INC-COMPLEX-001.md)
- Dashboard ticket: `https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc-complex-001`
