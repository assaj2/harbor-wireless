# Harbor triage — reconciled eval report

Generated: `2026-12-16T15:12:41.249757+00:00`  
Router backend: `grok-4.3`  
Router model pin: `grok-4.3`  
Golden n: **104** (source: `data/golden_set.csv`; not 100)

## Grok 4.3 vs prior DistilBERT (do not mix)

| Router | Promote precision | Overturn | Notes |
|--------|------------------:|---------:|-------|
| **Grok 4.3 (this run)** | **100.00%** | **0.00%** (0/35) | Gate pass: `True` |
| DistilBERT (historical — DO NOT REUSE as Grok) | 87.23% | 1.92% (2/104) | Retired 2026-12-16 |

## Per-segment metrics (golden, Grok 4.3)

| Segment | Precision | Recall | F1 | Support | Seg overturn | Promote? |
|---------|----------:|-------:|---:|--------:|-------------:|----------|
| status | 1.000 | 1.000 | 1.000 | 16 | 0.000 | YES — precision=1.000>0.95 and segment_overturn=0.000<0.02 |
| routine | 1.000 | 1.000 | 1.000 | 20 | 0.000 | YES — precision=1.000>0.95 and segment_overturn=0.000<0.02 |
| access | 1.000 | 1.000 | 1.000 | 12 | 0.000 | NO — suggest_only_forever |
| new | 1.000 | 1.000 | 1.000 | 12 | 0.000 | YES — precision=1.000>0.95 and segment_overturn=0.000<0.02 |
| complex | 1.000 | 1.000 | 1.000 | 12 | 0.000 | YES — precision=1.000>0.95 and segment_overturn=0.000<0.02 |
| other | 1.000 | 1.000 | 1.000 | 24 | 0.000 | NO — other_is_sensor_weekly_review |
| protected | 1.000 | 1.000 | 1.000 | 8 | 0.000 | NO — suggest_only_forever |

Failed gates (stay batch review / suggest-only / sensor): `['access', 'other', 'protected']`

## File sources

- `data/tickets.csv` — 500 synthetic tickets
- `data/golden_set.csv` — 104 golden rows
- `data/eval_results.csv` — per-segment table from this run
- `reports/eval_metrics.json` — machine-readable twin of this report
- Layer 2 router: `grok-4.3` (DistilBERT retired)
