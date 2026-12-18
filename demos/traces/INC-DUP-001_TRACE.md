# Illustrative TRACE — `INC-DUP-001` — "Email is down again??" — duplicate Outlook outage

**Illustrative V1 example trace — not a recorded run.** This file walks the
layer-by-layer trace for the realistic example ticket in
[`demos/examples/INC-DUP-001.md`](../examples/INC-DUP-001.md), so the presenter can walk
the trace for any ticket clicked in the dashboard. No batch ran this ticket;
there is no recorded timestamp, vault id, or approval packet for it.

Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.

**ticket_id:** `INC-DUP-001`  
**batch_id:** — illustrative, no batch  
**human approval status:** Human approval required (merge) (illustrative)

## 1. Intake (example ticket, as received)

| Field | Value |
|-------|-------|
| ticket_id | `INC-DUP-001` |
| created_at | Illustrative example — no recorded date |
| requester | Illustrative example requester |
| channel | `email` |
| subject | Email is down again?? |
| body | Hi, Outlook won't send any of my emails this morning, I keep getting the same error as everyone else in my team. Is email down again? |
| priority | `medium` |
| classification | None yet — unclassified |
| proposed action | None yet |

## 2. PII scrub (Layer 1)

- Deterministic regex scrub runs first on subject and body; originals go to the vault, placeholders go downstream.
- In this example no PII or protected data is present in the ticket text, so nothing is quarantined. (Illustrative — no recorded findings count or vault id.)
- Layer 1b catch-net (Grok 4.1 Fast Reasoning) can only flag and tighten, never release a quarantined ticket. (Illustrative walk-through.)

## 3. Deterministic rules

Duplicate check matches the parent Outlook outage already being worked this morning (same error, colleagues affected).

## 4. Router decision and confidence (Layer 2)

- **pred_segment:** `duplicate`
- **confidence:** `0.97` (illustrative)
- **route:** `model (illustrative)`
- **backend / model in the current build:** Grok 4.3 structured-JSON router, one category from the fixed taxonomy. (Illustrative — no recorded router call for this ticket.)

## 5. Triage proposal (Layer 3)

Drafts the merge proposal and the parent status update for the user. A human approves the merge.

## 6. Proposed action + human approval (Layer 4)

- **action:** `link_duplicate`
- **segment:** `duplicate`
- **confidence:** `0.97` (illustrative)
- **requires_approval:** `True`
- **auto_close_eligible:** `False`
- **human_approval_status:** Human approval required (merge)

**Recommendation, in plain language:** Merge into the parent outage ticket and send the user the parent status update, so they follow one fix instead of two. Do not open a second investigation.

Nothing executes automatically: the proposed action sits in the approval queue
until a human approves, edits, or rejects it.

## 7. Links

- Example ticket and resolution: [`demos/examples/INC-DUP-001.md`](../examples/INC-DUP-001.md)
- Dashboard ticket: `https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc-dup-001`
