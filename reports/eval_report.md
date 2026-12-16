# Harbor triage — reconciled eval report

Generated: `2026-12-16T12:45:49.979229+00:00`  
Router backend: `distilbert`  
Golden n: **104** (source: `data/golden_set.csv`; not 100)

## Overturn denominators (reconciled)

| Figure | Value | Denominator / definition | Status |
|-------|------:|--------------------------|--------|
| **Authoritative (latest harness)** | **26.53%** (26/98) | Simulated batch review on golden set: overturns ÷ tickets reviewed | **USE THIS** |
| Prior mid-build snapshot | 11.34% (11/97) | Same harness, earlier weaker DistilBERT fit (fewer epochs / different weights) | Historical only — do not put on slides |
| Rounded prior | ~11.0% | Informal rounding of the 11.3% mid-build snapshot | Historical only — do not put on slides |

Do not mix these. Slide copy must cite the authoritative row and the golden-reviewed denominator.

## Duplicate clusters (reconciled)

| Figure | Value | Definition | Status |
|-------|------:|------------|--------|
| **Authoritative rule clusters** | **38** | `find_duplicate_clusters()` on scrubbed `data/tickets.csv` | **USE THIS** |
| Unverified “37 rule TPs” | 37 | Not reproducible against current data/rules | Do not use until re-derived |
| Truth clusters (size ≥ 2) | 49 | Distinct `truth_cluster_id` with ≥2 members | Label set, not rule output |

## Per-segment metrics (golden)

| Segment | Precision | Recall | Support | Seg overturn | Promote? |
|---------|----------:|-------:|--------:|-------------:|----------|
| status | 0.640 | 1.000 | 16 | 0.360 | NO — failed gate precision=0.640 (need >0.95) segment_overturn=0.360 (need <0.02); global_overturn=0.265 — keep batch review |
| routine | 1.000 | 0.900 | 20 | 0.000 | YES — precision=1.000>0.95 and segment_overturn=0.000<0.02 |
| access | 0.600 | 1.000 | 12 | 0.400 | NO — suggest_only_forever |
| new | 0.706 | 1.000 | 12 | 0.294 | NO — failed gate precision=0.706 (need >0.95) segment_overturn=0.294 (need <0.02); global_overturn=0.265 — keep batch review |
| complex | 0.750 | 1.000 | 12 | 0.250 | NO — failed gate precision=0.750 (need >0.95) segment_overturn=0.250 (need <0.02); global_overturn=0.265 — keep batch review |
| other | 0.000 | 0.000 | 24 | 0.000 | NO — other_is_sensor_weekly_review |
| protected | 1.000 | 1.000 | 8 | 0.000 | NO — suggest_only_forever |

Failed gates (stay batch review / suggest-only / sensor): `['status', 'access', 'new', 'complex', 'other', 'protected']`

## File sources

- `data/tickets.csv` — 500 synthetic tickets
- `data/golden_set.csv` — 104 golden rows
- `data/eval_results.csv` — per-segment table from this run
- `reports/eval_metrics.json` — machine-readable twin of this report
