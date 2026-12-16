# Input→output TRACE — `INC100291`

Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.

**ticket_id:** `INC100291`  
**batch_id:** `BATCH-DRYRUN-FAIL25`  
**batch manifest:** [`batches/BATCH-DRYRUN-FAIL25.manifest.json`](../../batches/BATCH-DRYRUN-FAIL25.manifest.json)  
**approval queue:** [`approval_queue/BATCH-DRYRUN-FAIL25/`](../../approval_queue/BATCH-DRYRUN-FAIL25/)  
**human approval status:** `OPEN_AWAITING_HUMAN`

## 1. Intake source and timestamp

- **intake_source:** `/tmp/harbor_dryrun_fail25.csv`
- **intake_timestamp:** `2026-12-16T14:59:22.118704+00:00`

## 2. PII scrub result

- **subject scrubbed:** `Status check INC900030`
- **body scrubbed:** `STATUS CHECK: Any update on INC900030 for M365?`
- **vault_id:** `vault_ba0241b21c7678dd`
- **findings:** 0
- **quarantined:** `False`

## 3. Deterministic rules checked

- status_rule
- status_rule=matched

## 4. DistilBERT router decision and confidence

- **pred_segment:** `status`
- **confidence:** `0.7015`
- **route:** `model`
- **backend:** `distilbert`

## 5. Grok call (if any)

- **eligible / called:** `False`
- **detail:** `{"eligible": false, "reason": "rules_or_router_resolved_without_assist"}`

## 6. Proposed action + confidence + batch_id

```json
{
  "ticket_id": "INC100291",
  "action": "reply_with_status",
  "segment": "status",
  "confidence": 0.93,
  "requires_approval": true,
  "proposed_text": "Current authoritative status for INC900030: **On Hold**. (Read-only lookup; no write-back.)",
  "evidence": [
    "live_status=On Hold",
    "source=readonly_cache"
  ],
  "auto_close_eligible": false,
  "batch_id": "BATCH-DRYRUN-FAIL25"
}
```

- **action:** `reply_with_status`
- **confidence:** `0.9300`
- **batch_id:** `BATCH-DRYRUN-FAIL25`
- **human_approval_status:** `OPEN_AWAITING_HUMAN`

## 7. Links back to original set of tasks

- Ticket ID: `INC100291`
- Batch ID: `BATCH-DRYRUN-FAIL25`
- Manifest: `batches/BATCH-DRYRUN-FAIL25.manifest.json`
- Approval queue: `approval_queue/BATCH-DRYRUN-FAIL25/` (ACTION_REPORT.md + actions.json)
