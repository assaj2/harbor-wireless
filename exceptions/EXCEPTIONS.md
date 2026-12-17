# Exceptions queue — Harbor Wireless

**Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.**

This is the **separate** exceptions queue. It is deliberately **not** mixed into
the normal approval-queue results (`ACTION_REPORT.md` / `actions.json`).
Anything the pipeline could not handle, could not classify confidently, or
flagged as risky lands here, in its own bucket, with a named human next step.

**Status of every entry below: `OPEN_AWAITING_HUMAN` unless stated otherwise.**

## How to read an entry

Each entry has: ticket id, bucket, why it failed / why it is risky, the step
that failed (if any), what a human must do next, and a link to its trace.

## Bucket A — Malformed / failed (the pipeline could not process the ticket)

| Ticket | Failed step | Why it failed | Human next step | Trace |
|---|---|---|---|---|
| `INC-MALFORMED-001` | `rules_and_action` | `ValueError: hour must be in 0..23` — `created_at='2026-06-15T99:99:99+00:00'` is not a valid timestamp | Inspect the ticket's `created_at` field, fix or discard the malformed value, then re-queue **this ticket alone** for human review. Do **not** re-run the whole batch. | [`demos/traces/INC-MALFORMED-001_TRACE.md`](../demos/traces/INC-MALFORMED-001_TRACE.md) |

Details, from the committed trace:

- **Batch:** `BATCH-DRYRUN-FAIL25` — 24 of 25 tickets ran, 1 failed, the batch
  continued (per-ticket failure isolation; the failure did not block the rest).
- **Subject:** `Malformed synthetic ticket for per-ticket failure dry run`
- **PII scrub:** 0 findings, not quarantined.
- **Router:** did not run for this ticket — it failed at `rules_and_action`
  before routing (`eligible: false`, `reason: not_called_failed_at_rules_and_action`).
- **Proposed action:** `human_review`, confidence `0.0`, `auto_close_eligible: false`.
- **Note:** the `BATCH-DRYRUN-FAIL25` manifest and approval-queue folder were
  never committed to the repo — only this trace was. This exceptions file is
  the first committed record of that batch's failure.

**Checked, not failed:** `BATCH-EXEC-500` (511 actions) and `BATCH-GROK25`
(25 actions) contain **zero** `FAILED` actions in their committed
`actions.json` files. The malformed ticket above is the only failed ticket in
the committed repo.

## Bucket B — LLM could-not-do / low confidence (routed to a human)

These tickets were processed, but the pipeline would not act on them — the
router confidence was too low, so they go to a human with a draft instead of
an action.

| Ticket | Confidence | Why it is here | Human next step | Trace |
|---|---|---|---|---|
| `INC-LOWCONF-DEMO` | 0.37 | Router segment `status`, route `human_low_confidence`. Synthetic triage draft asked clarifying questions instead of acting. | Read the draft clarifying questions in the trace, ask the requester, then re-triage by hand. | [`demos/traces/INC-LOWCONF-DEMO_TRACE.md`](../demos/traces/INC-LOWCONF-DEMO_TRACE.md) |
| `INC100148` | 0.18 | Lowest-confidence tickets in `BATCH-EXEC-500`, segment `access`, action `human_review`. | Manual triage — confirm what access is actually being asked for. | Batch: `batches/BATCH-EXEC-500.actions.json` |
| `INC100114` | 0.18 | Lowest-confidence tickets in `BATCH-EXEC-500`, segment `new`, action `human_review`. | Manual triage — confirm what new thing is being requested. | Batch: `batches/BATCH-EXEC-500.actions.json` |
| `INC100166` | 0.16 | Lowest-confidence ticket in `BATCH-EXEC-500`, segment `new`, action `human_review`. | Manual triage — confirm what new thing is being requested. | Batch: `batches/BATCH-EXEC-500.actions.json` |

**Honesty note:** Layer 3 triage drafts are `synthetic_grok_v1`, and Layer 2
without an `XAI_API_KEY` in the environment uses the repo's synthetic keyword
router while still reporting model `grok-4.3` (see
`src/classifier/router.py`). So "could-not-do" here means the pipeline routed
the ticket to a human — it is **not** a live-model refusal. No live Grok call
was made to produce this queue.

## Bucket C — Other / unclassified

**No live entries yet in the committed batches.**

- `BATCH-EXEC-500`: 0 tickets with segment `other`.
- `BATCH-GROK25`: 0 tickets with segment `other`.
- The golden eval set has 24 `other` tickets, but that is eval data, not a
  live queue entry.

**Rule when one lands here:** the router returns `other`, the ticket goes to
`human_review`, and is **never** auto-routed or auto-closed. A human names the
intent or adds it to the taxonomy (active-learning loop — proposed, not built).
That decision is recorded here, not silently applied.

## Bucket D — Critical / risky: protected tickets and PII hits

### Protected tickets (20 in `BATCH-EXEC-500`, all `suggest_only`)

| Ticket | Confidence | Why it is here | Human next step |
|---|---|---|---|
| `INC100201` | 0.86 | Segment `protected`, action `suggest_only`. | A human decides. Never auto-close, never auto-act. Route to the protected channel. |
| `INC100219` | 0.87 | Segment `protected`, action `suggest_only`. | A human decides. Never auto-close, never auto-act. Route to the protected channel. |
| 18 more protected tickets in `BATCH-EXEC-500` | — | Same rule: `suggest_only`, human decides. | See `batches/BATCH-EXEC-500.actions.json` for the full list. |

### PII hits / quarantined tickets

**No live entries yet in the committed batches.** The two traced demo tickets
had 0 scrub findings and were not quarantined.

**Rule when one lands here:** deterministic regex scrub runs first, the
Grok 4.1 Fast catch-net can only flag (never release), and a quarantined
ticket lands in this bucket. A human reviews the vault entry before anything
else proceeds. The scrubbed original is never shown in this queue.

## Queue rules

1. **Separate by design.** Normal results live in `approval_queue/<batch>/`;
   exceptions live here. A ticket is never in both places as a normal result.
2. **Fail closed.** A failure sends one ticket to a human and the batch
   continues. Nothing retries the model silently, nothing auto-closes.
3. **One human owner per entry.** Every entry names what the human must do
   next; an entry leaves this queue only when a human records the decision.
4. **Re-run rule.** To reproduce the malformed failure, build a CSV with the
   `INC-MALFORMED-001` row plus valid rows and run
   `python3 scripts/triage_backlog.py --tickets <csv> --limit 25 --batch-id BATCH-DRYRUN-FAIL25`.
   Expect 24 to succeed and 1 to fail at `rules_and_action`. Without an
   `XAI_API_KEY` the router step is synthetic (see the honesty note in
   Bucket B) — a live Grok run needs the key in the environment, never
   committed, and is **not** verified here.

## Sources (all committed in this repo)

- `demos/traces/INC-MALFORMED-001_TRACE.md`
- `demos/traces/INC-LOWCONF-DEMO_TRACE.md`
- `batches/BATCH-EXEC-500.actions.json` (511 actions, 0 failed)
- `batches/BATCH-GROK25.actions.json` (25 actions, 0 failed)
- `config/model_allowlist.json` (pinned models)
- `src/classifier/router.py` (synthetic router when no API key)
