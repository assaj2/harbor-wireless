# Input→output TRACE — `INC100261`

Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.

**batch_id:** `BATCH-DEMO-FRI18`  
**Approval packet:** `approval_queue/BATCH-DEMO-FRI18/` (ACTION_REPORT.md + actions.json)  
**Engine approval dir:** `/agent/repos/tmp-eb43bff448da2f0e/approval_queue/BATCH-DEMO-FRI18`

## 1. Input fields

| Field | Value |
|-------|-------|
| ticket_id | `INC100261` |
| created_at | `2026-11-11T03:04:37.482129+00:00` |
| requester | `user905@harbor-wireless.example` |
| channel | `email` |
| system | `Exchange` |
| error_code | `` |
| related_ticket | `INC900000` |
| subject | Status check INC900000 |
| body | STATUS CHECK: What is the status of ticket INC900000? |
| priority | `medium` |
| truth_segment | `status` |
| truth_status_live | `Resolved` |

## 2. Scrubbed (PII chain)

- **subject scrubbed:** `Status check INC900000`
- **body scrubbed:** `STATUS CHECK: What is the status of ticket INC900000?`
- **vault_id (body):** `vault_8ef5968c3354054d`
- **findings:** 0
- **quarantined:** `False`

## 3. Rules / DistilBERT

- **pred_segment:** `status`
- **confidence:** `0.6973`
- **route:** `human_borderline`
- **router backend:** `distilbert`
- **rules path:** status rule → `reply_with_status` (live status for `INC900000`)

## 4. Grok proposal (if eligible)

- **eligible:** `False`
- **detail:** `{"eligible": false, "reason": "rules_or_router_resolved_without_assist"}`

INC100261 is resolved by the **status rule** with authoritative live status, so Grok assist is **not** invoked (rules first; LLM only for ambiguous/low-conf).

## 5. Final proposed action

```json
{
  "ticket_id": "INC100261",
  "action": "reply_with_status",
  "segment": "status",
  "confidence": 0.93,
  "requires_approval": true,
  "proposed_text": "Current authoritative status for INC900000: **Resolved**. (Read-only lookup; no write-back.)",
  "evidence": [
    "live_status=Resolved",
    "source=readonly_cache"
  ],
  "auto_close_eligible": false,
  "batch_id": "BATCH-DEMO-FRI18",
  "autonomy": "batch_review",
  "agent": "agent1",
  "run_id": "BATCH-DEMO-FRI18"
}
```

- **action:** `reply_with_status`
- **batch_id:** `BATCH-DEMO-FRI18`
- **requires_approval:** `True`
- **auto_close_eligible:** `False`

## 6. Approval queue artifacts

- `approval_queue/BATCH-DEMO-FRI18/ACTION_REPORT.md`
- `approval_queue/BATCH-DEMO-FRI18/actions.json`
- `batches/BATCH-DEMO-FRI18.manifest.json`
