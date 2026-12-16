# FAILURE — TRACE `INC-MALFORMED-001`

**FAILED at step:** `rules_and_action`  
**error_type:** `ValueError`  
**error_message:** hour must be in 0..23  
**causing_input:** `ticket_id=INC-MALFORMED-001; created_at='2026-06-15T99:99:99+00:00'; subject='Malformed synthetic ticket for per-ticket failure dry run'; pred_segment='complex'`  
**human_check:** Inspect ticket INC-MALFORMED-001 at step 'rules_and_action'. Verify created_at / fields, then re-queue this ticket alone for human review. Other tickets in the batch were not blocked.

---

# Input→output TRACE — `INC-MALFORMED-001`

Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.

**ticket_id:** `INC-MALFORMED-001`  
**batch_id:** `BATCH-DRYRUN-FAIL25`  
**batch manifest:** [`batches/BATCH-DRYRUN-FAIL25.manifest.json`](../../batches/BATCH-DRYRUN-FAIL25.manifest.json)  
**approval queue:** [`approval_queue/BATCH-DRYRUN-FAIL25/`](../../approval_queue/BATCH-DRYRUN-FAIL25/)  
**human approval status:** `OPEN_AWAITING_HUMAN`

## 1. Intake source and timestamp

- **intake_source:** `/tmp/harbor_dryrun_fail25.csv`
- **intake_timestamp:** `2026-12-16T14:59:22.118704+00:00`

## 2. PII scrub result

- **subject scrubbed:** `Malformed synthetic ticket for per-ticket failure dry run`
- **body scrubbed:** `Invalid created_at hour; stale rule must raise; batch must continue.`
- **vault_id:** `vault_bca1ccfcec92090e`
- **findings:** 0
- **quarantined:** `False`

## 3. Deterministic rules checked

- rules_and_action=EXCEPTION

## 4. DistilBERT router decision and confidence

- **pred_segment:** `complex`
- **confidence:** `0.2686`
- **route:** `human_low_confidence`
- **backend:** `distilbert`

## 5. Grok call (if any)

- **eligible / called:** `False`
- **detail:** `{"eligible": false, "reason": "not_called_failed_at_rules_and_action"}`

## 6. Proposed action + confidence + batch_id

```json
{
  "ticket_id": "INC-MALFORMED-001",
  "action": "human_review",
  "segment": "complex",
  "confidence": 0.0,
  "requires_approval": true,
  "proposed_text": "FAILED at rules_and_action: ValueError: hour must be in 0..23. Ticket alone sent to human review; batch continued.",
  "evidence": [
    "failed_step=rules_and_action",
    "batch_id=BATCH-DRYRUN-FAIL25",
    "ticket_id=INC-MALFORMED-001; created_at='2026-06-15T99:99:99+00:00'; subject='Malformed synthetic ticket for per-ticket failure dry run'; pred_segment='complex'"
  ],
  "auto_close_eligible": false,
  "batch_id": "BATCH-DRYRUN-FAIL25",
  "status": "FAILED",
  "failure_summary": "rules_and_action: ValueError"
}
```

- **action:** `human_review`
- **confidence:** `0.2686`
- **batch_id:** `BATCH-DRYRUN-FAIL25`
- **human_approval_status:** `OPEN_AWAITING_HUMAN`

## 7. Links back to original set of tasks

- Ticket ID: `INC-MALFORMED-001`
- Batch ID: `BATCH-DRYRUN-FAIL25`
- Manifest: `batches/BATCH-DRYRUN-FAIL25.manifest.json`
- Approval queue: `approval_queue/BATCH-DRYRUN-FAIL25/` (ACTION_REPORT.md + actions.json)
