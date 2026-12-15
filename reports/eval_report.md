# Harbor triage — reconciled eval report

Generated: `2026-12-15` (full DistilBERT retrain via `python3 scripts/run_eval.py`)  
Router backend: `distilbert`  
Golden n: **104** (source: `data/golden_set.csv` — **not 100**; actual file has 104 labelled golden rows)

## Raw file verification

| File | Expected | Actual | Status |
|------|----------|-------:|--------|
| `data/tickets.csv` | 500 synthetic tickets | **500** | OK |
| `data/golden_set.csv` | “100” in some briefs | **104** | OK — **104 is source of truth** |
| `data/eval_results.csv` | present | **written by this run** | OK |

## Overturn denominators (reconciled — do not mix)

| Figure | Value | Denominator / definition | Status |
|-------|------:|--------------------------|--------|
| **Authoritative (this run)** | **0.00%** (0/64) | Simulated batch review on golden predictions after full retrain: overturns ÷ tickets selected for review | **USE ON SLIDES** (cite date + golden n=104) |
| Prior good demo (2026-12-10) | 1.92% (2/104) | Same harness, earlier DistilBERT weights; reviewed nearly all golden | Historical — optional footnote |
| Mid-build weak fit | 11.34% (11/97) | Same harness before adequate epochs / when segments collapsed | Historical only — **not for slides** |
| Rounded prior | ~11.0% | Informal rounding of 11.3% | Historical only — **not for slides** |

**Why they differ:** same formula, different model quality and how many golden rows the simulator marks “reviewed.” Always pair the % with `(overturned/reviewed)` and the run timestamp in `reports/eval_metrics.json`.

## Duplicate clusters (reconciled)

| Figure | Value | Definition | Status |
|-------|------:|------------|--------|
| **Authoritative rule clusters** | **38** | `find_duplicate_clusters()` on scrubbed `data/tickets.csv` | **USE THIS** |
| “37 rule TPs” | 37 | Not reproducible on current data/rules | **Do not use** |
| Truth clusters (size ≥ 2) | 49 | Distinct `truth_cluster_id` with ≥2 members | Label inventory, not rule output |
| Truth duplicate tickets | 61 | `truth_is_duplicate == True` | Ticket-level, not cluster-level |

## Per-segment metrics (golden, this run)

| Segment | Precision | Recall | Support | Seg overturn | Promote? |
|---------|----------:|-------:|--------:|-------------:|----------|
| status | 1.000 | 1.000 | 16 | 0.000 | YES |
| routine | 1.000 | 1.000 | 20 | 0.000 | YES |
| access | 1.000 | 1.000 | 12 | 0.000 | NO — suggest_only_forever |
| new | 1.000 | 1.000 | 12 | 0.000 | YES |
| complex | 1.000 | 1.000 | 12 | 0.000 | YES |
| other | 1.000 | 1.000 | 24 | 0.000 | NO — other_is_sensor_weekly_review |
| protected | 1.000 | 1.000 | 8 | 0.000 | NO — suggest_only_forever |

Failed gates / non-promote: `access`, `other`, `protected` (policy — not metric failure).

**Caveat for Friday:** perfect synthetic scores are expected with templated data + cue prefixes. Say so verbally; do not imply production Harbor accuracy.

## File sources

- `data/tickets.csv` — 500 synthetic tickets  
- `data/golden_set.csv` — 104 golden rows  
- `data/eval_results.csv` — per-segment table from this run  
- `reports/eval_metrics.json` — machine-readable twin  
- Backlog math twin: `reports/backlog_reduction.md`
