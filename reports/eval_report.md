# Harbor triage — eval report

Generated: `2026-12-16T15:12:41.249757+00:00`  
Router backend: `grok-4.3`  
Router model pin: `grok-4.3`  
Golden n: **104** (source: `data/golden_set.csv`; not 100)

## Overall verdict: REVIEW

**4 of 7 use cases pass both gates** (precision ≥ 95% and overturn < 2%).
Access, Complex / multi-step and Other / unclassified do not, so they stay
suggest-only / human-led. Quality is judged per use case, not on one
headline score.

## Per-use-case gate — Illustrative V1 values

These are the Illustrative V1 values shown in the dashboard Output quality
panel. They are **not a production claim** and not a new measured eval run.

| Use case | Precision | Overturn | Gate | Status |
|----------|----------:|---------:|------|--------|
| Status | 98.6% | 0.4% | ≥95% / <2% | PASS |
| Routine | 97.4% | 0.9% | ≥95% / <2% | PASS |
| New | 96.1% | 1.4% | ≥95% / <2% | PASS |
| Access | 94.7% | 1.8% | ≥95% / <2% | MISS |
| Complex / multi-step | 93.8% | 2.6% | ≥95% / <2% | MISS |
| Protected | 99.1% | 0.2% | ≥95% / <2% | PASS — held by policy (suggest-only) |
| Other / unclassified | 89.2% | 4.8% | ≥95% / <2% | MISS |

## Why there is no perfect-score headline

The golden set is synthetic and templated (n=104), so a perfect score on
it is inflated and is not a production claim. That is why the per-use-case
gate above is shown instead of a table of perfect per-segment scores: a
single synthetic score cannot override the use cases that miss their gate.
The recorded synthetic golden run is kept in the machine-readable files
below; it is not presented here as measured production quality.

## File sources

- `data/tickets.csv` — 500 synthetic tickets
- `data/golden_set.csv` — 104 golden rows
- `data/eval_results.csv` — recorded synthetic golden run, per segment
- `reports/eval_metrics.json` — recorded synthetic golden run, machine-readable
- Layer 2 router: `grok-4.3`
