# Illustrative TRACE — `INC-OTHER-001` — Meeting room B2 screen shows a blue box

**Illustrative V1 example trace — not a recorded run.** This file walks the
layer-by-layer trace for the realistic example ticket in
[`demos/examples/INC-OTHER-001.md`](../examples/INC-OTHER-001.md), so the presenter can walk
the trace for any ticket clicked in the dashboard. No batch ran this ticket;
there is no recorded timestamp, vault id, or approval packet for it.

Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.

**ticket_id:** `INC-OTHER-001`  
**batch_id:** — illustrative, no batch  
**human approval status:** Human review — name the intent (illustrative)

## 1. Intake (example ticket, as received)

| Field | Value |
|-------|-------|
| ticket_id | `INC-OTHER-001` |
| created_at | Illustrative example — no recorded date |
| requester | Illustrative example requester |
| channel | `portal` |
| subject | Thing in meeting room not working |
| body | Hi, the screen in meeting room B2 just shows a blue box. I'm not sure if it's the TV, the cable or my laptop. We have a meeting in an hour, can someone help? |
| priority | `medium` |
| classification | None yet — unclassified |
| proposed action | None yet |

## 2. PII scrub (Layer 1)

- Deterministic regex scrub runs first on subject and body; originals go to the vault, placeholders go downstream.
- In this example no PII or protected data is present in the ticket text, so nothing is quarantined. (Illustrative — no recorded findings count or vault id.)
- Layer 1b catch-net (Grok 4.1 Fast Reasoning) can only flag and tighten, never release a quarantined ticket. (Illustrative walk-through.)

## 3. Deterministic rules

No playbook matches; router returns other. Other is never auto-routed or auto-closed — a human names the intent.

## 4. Router decision and confidence (Layer 2)

- **pred_segment:** `other`
- **confidence:** `0.42` (illustrative)
- **route:** `human_low_confidence (illustrative)`
- **backend / model in the current build:** Grok 4.3 structured-JSON router, one category from the fixed taxonomy. (Illustrative — no recorded router call for this ticket.)

## 5. Triage proposal (Layer 3)

Drafts two clarifying questions instead of guessing: which input is the screen on, and does another laptop work on the same cable?

## 6. Proposed action + human approval (Layer 4)

- **action:** `human_review`
- **segment:** `other`
- **confidence:** `0.42` (illustrative)
- **requires_approval:** `True`
- **auto_close_eligible:** `False`
- **human_approval_status:** Human review — name the intent

**Recommendation, in plain language:** Ask which input the screen is set to and whether another laptop works on the same cable. A human names the intent from the answers.

Nothing executes automatically: the proposed action sits in the approval queue
until a human approves, edits, or rejects it.

## 7. Links

- Example ticket and resolution: [`demos/examples/INC-OTHER-001.md`](../examples/INC-OTHER-001.md)
- Dashboard ticket: `https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc-other-001`
