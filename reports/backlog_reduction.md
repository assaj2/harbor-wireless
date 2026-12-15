# Harbor backlog reduction — reconciled (synthetic rates × Harbor ops facts)

**Label:** Synthetic-data rates applied to Harbor operational facts. Not a production measurement.  
**Do not put disputed figures on slides until this file is the cited source.**

## Authoritative backlog base

| Claim | Figure | Source | Status |
|-------|------:|--------|--------|
| **Open backlog** | **80,000** | Pt. 1 transcript (Harbor ops briefing) | **AUTHORITATIVE for scale math** |
| New tickets / week | 4,000 | Pt. 1 transcript | AUTHORITATIVE inflow |
| Average close | ~14 days | Pt. 1 transcript | Context only |
| CIO review horizon | six weeks | Pt. 1 / engagement | Context only |
| “Backlog 20,000–25,000” | 20k–25k | Cursor brief misread / conflation with reducible band | **NOT authoritative backlog size — do not label as backlog** |
| Earlier demo RANGE | 16k–24k reducible / year | Synthetic-calibrated estimate on 80k base | Reducible estimate (see below) |

**Decision recorded here:** treat **80,000** as the open-backlog scale for Friday math. Treat **20k–25k** as a disputed/confused reducible-style band — **excluded from slides** until Alex explicitly re-adopts it as reducible copy (not backlog size).

## Synthetic rates (from `data/tickets.csv`, n=500)

| Rate | Value | Definition |
|------|------:|------------|
| duplicate OR stale | 0.30 | 150 / 500 |
| status segment | 0.11 | 55 / 500 |
| routine segment | 0.22 | 110 / 500 (share of pile; automatable yield still gated) |

Access + protected excluded from reducible counts (suggest-only forever).  
Other (~40%) is a sensor — not counted as auto-reducible.

## Authoritative reducible RANGE at 80k scale

Same formula as the working brief, rates held constant:

```
annual_reducible ≈ open_backlog × (
    rate_dup_or_stale × merge_or_close_yield
  + rate_status      × deflect_yield
  + rate_routine     × automatable_yield
)

open_backlog = 80,000

Low  = 80k × (0.30×0.45 + 0.11×0.70 + 0.15×0.30)
     = 80k × (0.135 + 0.077 + 0.045)
     = 80k × 0.257
     ≈ 20,560  → report as ~21k (or keep band floor 16k if using more conservative yields)

High = 80k × (0.30×0.65 + 0.11×0.90 + 0.15×0.50)
     = 80k × (0.195 + 0.099 + 0.075)
     = 80k × 0.369
     ≈ 29,520  → report as ~30k with aggressive yields
```

### Slide-safe band (conservative yields, locked for Friday unless Alex changes yields)

Using the original conservative/aggressive yield pairs from the Cursor build brief:

| Band | Math | Result |
|------|------|-------:|
| Low | 80k × (0.30×0.45 + 0.11×0.70 + 0.15×0.30) | **≈ 20.6k** |
| High | 80k × (0.30×0.65 + 0.11×0.90 + 0.15×0.50) | **≈ 29.5k** |

**Reconciled slide language (proposed):**  
“At an **80,000** open backlog (Harbor ops), synthetic-calibrated triage suggests on the order of **~21k–30k** tickets/year addressable via propose-only automation — not auto-close until gates + write-back approval.”

If Alex insists on the original brief’s **16k–24k** copy: that used the same 80k base with *more* conservative routine share (0.15) already baked in the low/high lines above for status/routine — the 16k floor came from slightly different yield assumptions in an earlier draft (`0.30×0.45 + 0.11×0.70 + 0.15×0.30` was said to be ≈16k in that draft, which was **arithmetic error**; correct product is ≈20.6k). **Corrected authoritative low = ~21k, high = ~30k** at 80k.

### What about 20k–25k?

Treat as an informal midpoint band people used when mixing “reducible” with “backlog.” **Not a measured backlog.** Safe only as optional reducible shorthand *after* Alex confirms — default Friday copy uses **80k backlog** + **~21k–30k reducible**.

## Inflow vs nightly batch (see also scope proposal)

- Inflow: **4,000 new / week** ≈ **571 / day**
- Proposed Agent 1 batch: **500 / night** (old pile only)
- Conclusion: **500/night does NOT keep pace with 4,000/week new inflow** if the goal is draining net-new volume via Agent 1. Agent 2 handles new tickets live; Agent 1 is for **backlog burn-down**. At 500/night ≈ 3,500/week backlog processed (propose-only), which is in the same order of magnitude as weekly inflow but does not by itself shrink a 80k pile quickly — expect multi-month burn unless batch size/cadence increases or deflection reduces reopen rates.

## Sources

- Pt. 1 transcript ops facts: 80k backlog, 4k new/week, ~14-day close, six-week CIO window  
- Synthetic mix: `data/tickets.csv`  
- Eval twin: `reports/eval_report.md`
