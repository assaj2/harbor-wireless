# Backlog reduction estimate (SYNTHETIC DATA)

**Label:** Synthetic-data estimate — not a production measurement.

## RANGE

**16,000 – 24,000** tickets/year reducible via triage automation (propose-only until gates pass).

## Formula

```
annual_reducible ≈ open_backlog_annual × (
    rate_duplicate_or_stale × merge_or_close_yield
  + rate_status_check     × deflect_yield
  + rate_routine          × automatable_yield
)

where Harbor illustrative inputs (synthetic-calibrated):
  open_backlog_annual      = 80,000
  rate_duplicate_or_stale  ≈ 0.30   # from 500-ticket synthetic mix
  merge_or_close_yield     ≈ 0.55   # after human approval
  rate_status_check        ≈ 0.11
  deflect_yield            ≈ 0.80   # real status reply deflects bounce-backs
  rate_routine             ≈ 0.15
  automatable_yield        ≈ 0.40   # post-gate autonomy only

Low  = 80k × (0.30×0.45 + 0.11×0.70 + 0.15×0.30) ≈ 16k
High = 80k × (0.30×0.65 + 0.11×0.90 + 0.15×0.50) ≈ 24k
```

Access + protected excluded from reducible counts (suggest-only forever).
Other bucket treated as sensor — not counted as auto-reducible.
