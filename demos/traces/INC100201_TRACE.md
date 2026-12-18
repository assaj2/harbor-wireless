# Input→output TRACE — `INC100201`

Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.

> Individual trace created 18 Dec 2026 from recorded repo evidence only, because this
> ticket previously had no individual trace file — it appeared only inside its batch
> ACTION_REPORT. Every value below is copied from the sources listed in §7; anything
> not in those sources is marked "not recorded for this ticket".

**ticket_id:** `INC100201`  
**batch_id:** `BATCH-EXEC-500`  
**batch manifest:** [`batches/BATCH-EXEC-500.manifest.json`](../../batches/BATCH-EXEC-500.manifest.json)  
**approval queue:** [`approval_queue/agent1_BATCH-EXEC-500_20261216T124601Z/`](../../approval_queue/agent1_BATCH-EXEC-500_20261216T124601Z/)  
**human approval status:** `OPEN_AWAITING_HUMAN` (approval packet `pr_meta.json`, created `2026-12-16T12:46:01.489326+00:00`)

## 1. Intake

| Field | Value |
|-------|-------|
| ticket_id | `INC100201` |
| created_at | `2026-11-27T06:31:29.865756+00:00` |
| requester | `user540@harbor-wireless.example` |
| channel | `email` |
| system | `Exchange` |
| error_code | `` |
| related_ticket | `` |
| subject | Protected request |
| body | PROTECTED SENSITIVE: CISO privileged access review for domain admins — protected security channel. |
| priority | `high` |
| truth_segment | `protected` |
| truth_status_live | `` |
| is_golden | `True` |

Intake timestamp for the run: approval packet created `2026-12-16T12:46:01.489326+00:00`.
Per-ticket intake timestamp: not recorded for this ticket.

## 2. PII scrub (Layer 1)

- **subject scrubbed:** `Protected request`
- **body scrubbed:** `PROTECTED SENSITIVE: CISO privileged access review for domain admins — protected security channel.`
- **vault_id:** `vault_540ee7a0845cdeb4`
- **findings:** 0
- **quarantined:** `False`
- Layer 1b catch-net result for this ticket: not recorded for this ticket.

## 3. Deterministic rules

- Protected segment; autonomy `suggest_only_forever`; proposed action `suggest_only`. Never auto-close.
- Individual deterministic-rules checklist: not recorded for this ticket.

## 4. Router decision and confidence (Layer 2)

- **pred_segment:** `protected`
- **confidence:** `0.8599018454551697`
- **route:** `model`
- **backend / model recorded for this run:** `distilbert`

Note: this batch was recorded with the `distilbert` router backend. The
Grok 4.3 structured-JSON router replaced DistilBERT later (16 Dec); do not
present this ticket's recorded routing as a Grok 4.3 call.

## 5. Triage / Grok proposal (Layer 3, if eligible)

- **eligible / called:** not recorded for this ticket in actions.json (no `grok` field). No Grok triage draft is recorded for this ticket.

## 6. Proposed action + confidence + batch_id (Layer 4: human approval)

```json
{
  "ticket_id": "INC100201",
  "action": "suggest_only",
  "segment": "protected",
  "confidence": 0.8599018454551697,
  "requires_approval": true,
  "proposed_text": "Route to protected (confidence=0.86).",
  "evidence": [
    "router=distilbert",
    "batch_id=BATCH-EXEC-500"
  ],
  "auto_close_eligible": false,
  "batch_id": "BATCH-EXEC-500",
  "autonomy": "suggest_only_forever",
  "agent": "agent1",
  "run_id": "BATCH-EXEC-500"
}
```

- **action:** `suggest_only`
- **segment:** `protected`
- **confidence:** `0.8599018454551697`
- **requires_approval:** `True`
- **auto_close_eligible:** `False`
- **batch_id:** `BATCH-EXEC-500`
- **human_approval_status:** `OPEN_AWAITING_HUMAN`

## 7. Sources and links back to original set of tasks

- Batch results row: `reports/triage_results_BATCH-EXEC-500.csv` (ticket `INC100201`)
- Proposed action: `approval_queue/agent1_BATCH-EXEC-500_20261216T124601Z/actions.json`
- Finished-result packet: `approval_queue/agent1_BATCH-EXEC-500_20261216T124601Z/ACTION_REPORT.md`
- Approval packet metadata: `approval_queue/agent1_BATCH-EXEC-500_20261216T124601Z/pr_meta.json`
- Batch manifest: `batches/BATCH-EXEC-500.manifest.json`
- Ticket ID: `INC100201` · Batch ID: `BATCH-EXEC-500`
