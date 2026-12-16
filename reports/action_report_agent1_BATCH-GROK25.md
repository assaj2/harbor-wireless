# agent1 triage BATCH-GROK25 (25 tickets) — approval required, no auto-merge

- **Agent:** agent1
- **batch_id:** `BATCH-GROK25`
- **Write-back:** disabled (read-only v1)
- **total tickets:** 25
- **succeeded count:** 25
- **failed count:** 0
- **Actions queued:** 25

## FAILED_TICKETS

_None — all tickets in this run completed without exception._

## Trace index (one line per task)

| Ticket ID | Trace file | Proposed action | Status | Failure |
|-----------|------------|-----------------|--------|---------|
| INC100335 | `demos/traces/INC100335_TRACE.md` | propose_close_stale | succeeded |  |
| INC100256 | `demos/traces/INC100256_TRACE.md` | propose_close_stale | succeeded |  |
| INC100291 | `demos/traces/INC100291_TRACE.md` | reply_with_status | succeeded |  |
| INC100021 | `demos/traces/INC100021_TRACE.md` | propose_close_stale | succeeded |  |
| INC100366 | `demos/traces/INC100366_TRACE.md` | propose_close_stale | succeeded |  |
| INC100423 | `demos/traces/INC100423_TRACE.md` | propose_close_stale | succeeded |  |
| INC100317 | `demos/traces/INC100317_TRACE.md` | propose_close_stale | succeeded |  |
| INC100389 | `demos/traces/INC100389_TRACE.md` | propose_close_stale | succeeded |  |
| INC100381 | `demos/traces/INC100381_TRACE.md` | propose_close_stale | succeeded |  |
| INC100196 | `demos/traces/INC100196_TRACE.md` | propose_close_stale | succeeded |  |
| INC100356 | `demos/traces/INC100356_TRACE.md` | propose_close_stale | succeeded |  |
| INC100131 | `demos/traces/INC100131_TRACE.md` | propose_close_stale | succeeded |  |
| INC100364 | `demos/traces/INC100364_TRACE.md` | propose_close_stale | succeeded |  |
| INC100254 | `demos/traces/INC100254_TRACE.md` | propose_close_stale | succeeded |  |
| INC100064 | `demos/traces/INC100064_TRACE.md` | propose_close_stale | succeeded |  |
| INC100142 | `demos/traces/INC100142_TRACE.md` | propose_close_stale | succeeded |  |
| INC100367 | `demos/traces/INC100367_TRACE.md` | propose_close_stale | succeeded |  |
| INC100094 | `demos/traces/INC100094_TRACE.md` | propose_close_stale | succeeded |  |
| INC100435 | `demos/traces/INC100435_TRACE.md` | propose_close_stale | succeeded |  |
| INC100400 | `demos/traces/INC100400_TRACE.md` | propose_close_stale | succeeded |  |
| INC100467 | `demos/traces/INC100467_TRACE.md` | propose_close_stale | succeeded |  |
| INC100333 | `demos/traces/INC100333_TRACE.md` | propose_close_stale | succeeded |  |
| INC100373 | `demos/traces/INC100373_TRACE.md` | propose_close_stale | succeeded |  |
| INC100061 | `demos/traces/INC100061_TRACE.md` | propose_close_stale | succeeded |  |
| INC100119 | `demos/traces/INC100119_TRACE.md` | propose_close_stale | succeeded |  |

## Proposed actions (human approval required)

| Ticket | Action | Segment | Confidence | Autonomy |
|--------|--------|---------|------------|----------|
| INC100335 | propose_close_stale | stale | 0.90 | batch_review |
| INC100256 | propose_close_stale | stale | 0.90 | batch_review |
| INC100291 | reply_with_status | status | 0.93 | batch_review |
| INC100021 | propose_close_stale | stale | 0.90 | batch_review |
| INC100366 | propose_close_stale | stale | 0.90 | batch_review |
| INC100423 | propose_close_stale | stale | 0.90 | batch_review |
| INC100317 | propose_close_stale | stale | 0.90 | batch_review |
| INC100389 | propose_close_stale | stale | 0.90 | batch_review |
| INC100381 | propose_close_stale | stale | 0.90 | batch_review |
| INC100196 | propose_close_stale | stale | 0.90 | batch_review |
| INC100356 | propose_close_stale | stale | 0.90 | batch_review |
| INC100131 | propose_close_stale | stale | 0.90 | batch_review |
| INC100364 | propose_close_stale | stale | 0.90 | batch_review |
| INC100254 | propose_close_stale | stale | 0.90 | batch_review |
| INC100064 | propose_close_stale | stale | 0.90 | batch_review |
| INC100142 | propose_close_stale | stale | 0.90 | batch_review |
| INC100367 | propose_close_stale | stale | 0.90 | batch_review |
| INC100094 | propose_close_stale | stale | 0.90 | batch_review |
| INC100435 | propose_close_stale | stale | 0.90 | batch_review |
| INC100400 | propose_close_stale | stale | 0.90 | batch_review |
| INC100467 | propose_close_stale | stale | 0.90 | batch_review |
| INC100333 | propose_close_stale | stale | 0.90 | batch_review |
| INC100373 | propose_close_stale | stale | 0.90 | batch_review |
| INC100061 | propose_close_stale | stale | 0.90 | batch_review |
| INC100119 | propose_close_stale | stale | 0.90 | batch_review |

## Evidence detail

### INC100335 — propose_close_stale

Ticket age 205d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=204.5
- threshold=90

### INC100256 — propose_close_stale

Ticket age 203d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=202.6
- threshold=90

### INC100291 — reply_with_status

Current authoritative status for INC900030: **On Hold**. (Read-only lookup; no write-back.)

Evidence:
- live_status=On Hold
- source=readonly_cache

### INC100021 — propose_close_stale

Ticket age 199d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=199.5
- threshold=90

### INC100366 — propose_close_stale

Ticket age 195d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=195.4
- threshold=90

### INC100423 — propose_close_stale

Ticket age 195d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=194.8
- threshold=90

### INC100317 — propose_close_stale

Ticket age 195d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=194.8
- threshold=90

### INC100389 — propose_close_stale

Ticket age 195d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=194.6
- threshold=90

### INC100381 — propose_close_stale

Ticket age 194d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=194.4
- threshold=90

### INC100196 — propose_close_stale

Ticket age 194d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=193.5
- threshold=90

### INC100356 — propose_close_stale

Ticket age 193d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=192.8
- threshold=90

### INC100131 — propose_close_stale

Ticket age 192d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=192.3
- threshold=90

### INC100364 — propose_close_stale

Ticket age 192d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=191.6
- threshold=90

### INC100254 — propose_close_stale

Ticket age 190d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=189.6
- threshold=90

### INC100064 — propose_close_stale

Ticket age 188d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=187.7
- threshold=90

### INC100142 — propose_close_stale

Ticket age 188d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=187.6
- threshold=90

### INC100367 — propose_close_stale

Ticket age 188d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=187.6
- threshold=90

### INC100094 — propose_close_stale

Ticket age 187d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=187.2
- threshold=90

### INC100435 — propose_close_stale

Ticket age 187d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=186.7
- threshold=90

### INC100400 — propose_close_stale

Ticket age 187d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=186.6
- threshold=90

### INC100467 — propose_close_stale

Ticket age 185d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=184.8
- threshold=90

### INC100333 — propose_close_stale

Ticket age 184d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=183.9
- threshold=90

### INC100373 — propose_close_stale

Ticket age 183d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=182.5
- threshold=90

### INC100061 — propose_close_stale

Ticket age 181d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=181.3
- threshold=90

### INC100119 — propose_close_stale

Ticket age 180d ≥ 90d. Propose wait-then-close after final customer ping. Auto-close blocked until eval gate + Harbor write-back.

Evidence:
- age_days=179.5
- threshold=90

## Gate reminder

- Promote segment autonomy only if precision >95% on golden set AND overturn <2%.
- Access and protected remain suggest-only forever.
- Auto-close requires eval gate **and** Harbor write-back approval.
