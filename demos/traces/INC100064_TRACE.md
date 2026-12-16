# Input→output TRACE — `INC100064`

Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.

**ticket_id:** `INC100064`  
**batch_id:** `BATCH-DRYRUN-FAIL25`  
**batch manifest:** [`batches/BATCH-DRYRUN-FAIL25.manifest.json`](../../batches/BATCH-DRYRUN-FAIL25.manifest.json)  
**approval queue:** [`approval_queue/BATCH-DRYRUN-FAIL25/`](../../approval_queue/BATCH-DRYRUN-FAIL25/)  
**human approval status:** `OPEN_AWAITING_HUMAN`

## 1. Intake source and timestamp

- **intake_source:** `/tmp/harbor_dryrun_fail25.csv`
- **intake_timestamp:** `2026-12-16T14:59:22.118704+00:00`

## 2. PII scrub result

- **subject scrubbed:** `[Other] Parking Permit`
- **body scrubbed:** `Need replacement parking permit sticker for lot C.`
- **vault_id:** `vault_529b13e722671ba9`
- **findings:** 0
- **quarantined:** `False`

## 3. Deterministic rules checked

- status_rule
- stale_rule
- stale_rule=matched

## 4. DistilBERT router decision and confidence

- **pred_segment:** `access`
- **confidence:** `0.1752`
- **route:** `human_low_confidence`
- **backend:** `distilbert`

## 5. Grok call (if any)

- **eligible / called:** `False`
- **detail:** `{"eligible": false, "reason": "rules_or_router_resolved_without_assist"}`

## 6. Proposed action + confidence + batch_id

```json
{
  "ticket_id": "INC100064",
  "action": "propose_close_stale",
  "segment": "stale",
  "confidence": 0.9,
  "requires_approval": true,
  "proposed_text": "Ticket age 188d \u2265 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.",
  "evidence": [
    "age_days=187.7",
    "threshold=90"
  ],
  "auto_close_eligible": false,
  "batch_id": "BATCH-DRYRUN-FAIL25"
}
```

- **action:** `propose_close_stale`
- **confidence:** `0.9000`
- **batch_id:** `BATCH-DRYRUN-FAIL25`
- **human_approval_status:** `OPEN_AWAITING_HUMAN`

## 7. Links back to original set of tasks

- Ticket ID: `INC100064`
- Batch ID: `BATCH-DRYRUN-FAIL25`
- Manifest: `batches/BATCH-DRYRUN-FAIL25.manifest.json`
- Approval queue: `approval_queue/BATCH-DRYRUN-FAIL25/` (ACTION_REPORT.md + actions.json)
