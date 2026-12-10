# Harbor Wireless — Ticket Triage (v1)

Synthetic-only, read-only ticket triage demo for VP/IT Ops + CIO review.

## Locked decisions

1. Read-only — proposed actions → PR approval queue (no ServiceNow write-back)
2. Rules first, DistilBERT second — LLM only for ambiguous/low-confidence assist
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
| `data/golden_set.csv` | Golden subset for gates |
| `src/pii/` | Deterministic scrub + vault + quarantine |
| `src/rules/` | Duplicates / status / stale |
| `src/classifier/` | DistilBERT router |
| `src/agent1/` | Backlog batch → PR |
| `src/agent2/` | Slack-style webhook → PR |
| `src/eval/` | Precision/recall + overturn harness |
| `approval_queue/` | PR-shaped approval packets |
| `demos/` | Slides, walkthroughs, backlog formula, dry-run |
| `vault/` | Scrubbed originals (synthetic) |

## Demo artifacts

- Backlog reduction RANGE **16k–24k** (synthetic-data estimate): `demos/backlog_reduction.md`
- 60-min slides (5/25/20/10): `demos/slides/vp_cio_60min.md`
- Walkthroughs: `demos/walkthroughs/`
