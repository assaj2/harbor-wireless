# Input→output TRACE — `INC100114`

Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.

> Individual trace created 18 Dec 2026 from recorded repo evidence only, because this
> ticket previously had no individual trace file — it appeared only inside its batch
> ACTION_REPORT. Every value below is copied from the sources listed in §7; anything
> not in those sources is marked "not recorded for this ticket".

**ticket_id:** `INC100114`  
**batch_id:** `BATCH-EXEC-500`  
**batch manifest:** [`batches/BATCH-EXEC-500.manifest.json`](../../batches/BATCH-EXEC-500.manifest.json)  
**approval queue:** [`approval_queue/agent1_BATCH-EXEC-500_20261216T124601Z/`](../../approval_queue/agent1_BATCH-EXEC-500_20261216T124601Z/)  
**human approval status:** `OPEN_AWAITING_HUMAN` (approval packet `pr_meta.json`, created `2026-12-16T12:46:01.489326+00:00`)

## 1. Intake

| Field | Value |
|-------|-------|
| ticket_id | `INC100114` |
| created_at | `2026-10-04T08:29:04.780146+00:00` |
| requester | `user564@harbor-wireless.example` |
| channel | `slack` |
| system | `SAP` |
| error_code | `` |
| related_ticket | `` |
| subject | [Other] Executive Travel Kit |
| body | Travel kit (MiFi + spare charger) for VP trip to Austin. |
| priority | `medium` |
| truth_segment | `other` |
| truth_status_live | `` |
| is_golden | `False` |

Intake timestamp for the run: approval packet created `2026-12-16T12:46:01.489326+00:00`.
Per-ticket intake timestamp: not recorded for this ticket.

## 2. PII scrub (Layer 1)

- **subject scrubbed:** `[Other] Executive Travel Kit`
- **body scrubbed:** `Travel kit (MiFi + spare charger) for VP trip to Austin.`
- **vault_id:** `vault_94ca44d42e5e5ae1`
- **findings:** 0
- **quarantined:** `False`
- Layer 1b catch-net result for this ticket: not recorded for this ticket.

## 3. Deterministic rules

- Route recorded as `human_low_confidence`; proposed action `human_review`.
- Individual deterministic-rules checklist: not recorded for this ticket.

## 4. Router decision and confidence (Layer 2)

- **pred_segment:** `new`
- **confidence:** `0.1796741485595703`
- **route:** `human_low_confidence`
- **backend / model recorded for this run:** `distilbert`

Note: this batch was recorded with the `distilbert` router backend. The
Grok 4.3 structured-JSON router replaced DistilBERT later (16 Dec); do not
present this ticket's recorded routing as a Grok 4.3 call.

## 5. Triage / Grok proposal (Layer 3, if eligible)

- **eligible / called:** `True`
- **backend / model:** `synthetic_grok_v1`
- **draft:** [Synthetic Grok draft] Ticket INC100114 looks ambiguous (router segment=new, conf=0.18). Suggested clarifying questions for the requester based on scrubbed text: subject='[Other] Executive Travel Kit'; body='Travel kit (MiFi + spare charger) for VP trip to Austin.'. Do not auto-act — queue for human review.
- **used_as_primary_classifier:** `False`

## 6. Proposed action + confidence + batch_id (Layer 4: human approval)

```json
{
  "ticket_id": "INC100114",
  "action": "human_review",
  "segment": "new",
  "confidence": 0.1796741485595703,
  "requires_approval": true,
  "proposed_text": "Low/borderline confidence \u2014 human review. [Synthetic Grok draft] Ticket INC100114 looks ambiguous (router segment=new, conf=0.18). Suggested clarifying questions for the requester based on scrubbed text: subject='[Other] Executive Travel Kit'; body='Travel kit (MiFi + spare charger) for VP trip to Austin.'. Do not auto-act \u2014 queue for human review.",
  "evidence": [
    "route=human_low_confidence",
    "batch_id=BATCH-EXEC-500",
    "grok=synthetic_draft_assist"
  ],
  "auto_close_eligible": false,
  "batch_id": "BATCH-EXEC-500",
  "grok": {
    "eligible": true,
    "backend": "synthetic_grok_v1",
    "draft": "[Synthetic Grok draft] Ticket INC100114 looks ambiguous (router segment=new, conf=0.18). Suggested clarifying questions for the requester based on scrubbed text: subject='[Other] Executive Travel Kit'; body='Travel kit (MiFi + spare charger) for VP trip to Austin.'. Do not auto-act \u2014 queue for human review.",
    "used_as_primary_classifier": false
  },
  "autonomy": "batch_review",
  "agent": "agent1",
  "run_id": "BATCH-EXEC-500"
}
```

- **action:** `human_review`
- **segment:** `new`
- **confidence:** `0.1796741485595703`
- **requires_approval:** `True`
- **auto_close_eligible:** `False`
- **batch_id:** `BATCH-EXEC-500`
- **human_approval_status:** `OPEN_AWAITING_HUMAN`

## 7. Sources and links back to original set of tasks

- Batch results row: `reports/triage_results_BATCH-EXEC-500.csv` (ticket `INC100114`)
- Proposed action: `approval_queue/agent1_BATCH-EXEC-500_20261216T124601Z/actions.json`
- Finished-result packet: `approval_queue/agent1_BATCH-EXEC-500_20261216T124601Z/ACTION_REPORT.md`
- Approval packet metadata: `approval_queue/agent1_BATCH-EXEC-500_20261216T124601Z/pr_meta.json`
- Batch manifest: `batches/BATCH-EXEC-500.manifest.json`
- Ticket ID: `INC100114` · Batch ID: `BATCH-EXEC-500`
