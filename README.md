# Harbor Wireless — Ticket Triage (v1)

Synthetic-only, read-only ticket triage demo for VP/IT Ops + CIO review.

## Locked decisions

1. Read-only — proposed actions → PR approval queue (no ServiceNow write-back)
2. Rules first, Grok 4.3 router second (structured JSON) — Layer-3 Grok assist only for ambiguous/low-confidence
3. Other (~40%) is a sensor — cluster top intents, weekly review
4. Autonomy earned per segment (precision >95% and overturn <2%); access/protected suggest-only forever
5. Two agents; PR is the approval queue

See [scope.md](scope.md).

## Quick start

```bash
pip install -r requirements.txt
python scripts/generate_tickets.py
python scripts/run_demo.py
python -m src.eval.harness --quick
```

## Layout

| Path | Purpose |
|------|---------|
| `data/tickets.csv` | 500 synthetic tickets + hidden truth |
| `data/golden_set.csv` | Golden subset for gates (**104** rows, never 100) |
| `src/pii/` | Deterministic scrub + vault + quarantine |
| `src/rules/` | Duplicates / status / stale |
| `src/classifier/` | Grok 4.3 structured JSON router (DistilBERT retired) |
| `src/agent1/` | Backlog batch → PR |
| `src/agent2/` | Slack-style webhook → PR |
| `src/eval/` | Precision/recall + overturn harness |
| `approval_queue/` | PR-shaped approval packets |
| `demos/` | Slides, walkthroughs, backlog formula, dry-run |
| `vault/` | Scrubbed originals (synthetic) |

## Demo artifacts

- **INC100261 input→output TRACE:** [`demos/traces/INC100261_TRACE.md`](demos/traces/INC100261_TRACE.md) + approval packet [`approval_queue/BATCH-DEMO-FRI18/`](approval_queue/BATCH-DEMO-FRI18/)
- Backlog **80,000** (Pt. 1); reducible **~21k–30k/year** (≈20,560–29,520). ~~16k–24k~~ retired — bad arithmetic. See `demos/backlog_reduction.md` / `reports/backlog_reduction.md`
- 6-week pilot ≈**21,000 processed** at 500/night × 42 nights — keep separate from the annualised band
- Duplicate clusters: **38** authoritative; golden **104**; lead overturn **1.92% (2/104)** 10 Dec
- 60-min slides (5/25/20/10): `demos/slides/vp_cio_60min.md`
- Walkthroughs: `demos/walkthroughs/`
- Agent 1 confirmed pilot: `python3 scripts/triage_backlog.py --limit 500`
- Agent 2 inbox: `python3 scripts/triage_inbox.py --payload demos/payloads/status_check.json`

