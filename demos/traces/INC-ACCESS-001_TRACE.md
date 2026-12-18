# Illustrative TRACE — `INC-ACCESS-001` — Can't open the Finance shared drive

**Illustrative V1 example trace — not a recorded run.** This file walks the
layer-by-layer trace for the realistic example ticket in
[`demos/examples/INC-ACCESS-001.md`](../examples/INC-ACCESS-001.md), so the presenter can walk
the trace for any ticket clicked in the dashboard. No batch ran this ticket;
there is no recorded timestamp, vault id, or approval packet for it.

Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.

**ticket_id:** `INC-ACCESS-001`  
**batch_id:** — illustrative, no batch  
**human approval status:** Human approval required (access) (illustrative)

## 1. Intake (example ticket, as received)

| Field | Value |
|-------|-------|
| ticket_id | `INC-ACCESS-001` |
| created_at | Illustrative example — no recorded date |
| requester | Illustrative example requester |
| channel | `portal` |
| subject | Can't open the Finance shared drive |
| body | Hi, I joined the Finance team last week and I get 'Access denied' when I try to open \\harbor\finance\invoices. My manager has approved it in this thread and everyone else on the team can open it. Please can I have access? |
| priority | `medium` |
| classification | None yet — unclassified |
| proposed action | None yet |

## 2. PII scrub (Layer 1)

- Deterministic regex scrub runs first on subject and body; originals go to the vault, placeholders go downstream.
- In this example no PII or protected data is present in the ticket text, so nothing is quarantined. (Illustrative — no recorded findings count or vault id.)
- Layer 1b catch-net (Grok 4.1 Fast Reasoning) can only flag and tighten, never release a quarantined ticket. (Illustrative walk-through.)

## 3. Deterministic rules

Access segment is suggest-only by policy: no deterministic rule grants access. Manager approval in the thread must be checked by a human.

## 4. Router decision and confidence (Layer 2)

- **pred_segment:** `access`
- **confidence:** `0.94` (illustrative)
- **route:** `suggest_only (illustrative)`
- **backend / model in the current build:** Grok 4.3 structured-JSON router, one category from the fixed taxonomy. (Illustrative — no recorded router call for this ticket.)

## 5. Triage proposal (Layer 3)

Drafts the diagnosis: user is missing from the Finance-Readers group. Grant itself is a human decision.

## 6. Proposed action + human approval (Layer 4)

- **action:** `suggest_only`
- **segment:** `access`
- **confidence:** `0.94` (illustrative)
- **requires_approval:** `True`
- **auto_close_eligible:** `False`
- **human_approval_status:** Human approval required (access)

**Recommendation, in plain language:** Add the user to the Finance-Readers group after checking the manager approval in the thread, then ask them to sign out, sign back in, and test the drive. Access is never granted automatically.

Nothing executes automatically: the proposed action sits in the approval queue
until a human approves, edits, or rejects it.

## 7. Links

- Example ticket and resolution: [`demos/examples/INC-ACCESS-001.md`](../examples/INC-ACCESS-001.md)
- Dashboard ticket: `https://assaj2.github.io/harbor-wireless/monitoring/#ticket/inc-access-001`
