# Harbor backlog reduction — reconciled (Alex-locked 2026-12-15)

**Label:** Synthetic-data rates applied to Harbor operational facts. Not a production measurement.  
**Documentation update only.**

## Authoritative backlog base (Pt. 1)

| Claim | Figure | Source | Status |
|-------|------:|--------|--------|
| **Open backlog** | **80,000** | Pt. 1 transcript | **AUTHORITATIVE** |
| New tickets / week | **4,000** (≈ **571/day**) | Pt. 1 | AUTHORITATIVE inflow |
| Average close | ~14 days | Pt. 1 | Context |
| CIO review horizon | **six weeks** | Pt. 1 / engagement | Context |
| “Backlog 20,000–25,000” | 20k–25k | Misread / conflation with reducible | **NOT backlog size — do not use as backlog** |

## Synthetic rates (`data/tickets.csv`, n=500)

| Rate | Value | Definition |
|------|------:|------------|
| duplicate OR stale | **0.30** | 150 / 500 |
| status | **0.11** | 55 / 500 |
| routine | **0.22** | 110 / 500 |

Access + protected excluded (suggest-only forever). Other (~40%) is a sensor — not auto-reducible.

## Authoritative annual reducible band: ~21,000–30,000 / year

```
annual_reducible ≈ 80,000 × (
    rate_dup_or_stale × merge_or_close_yield
  + rate_status      × deflect_yield
  + rate_routine     × automatable_yield
)

Low  = 80,000 × 0.257 ≈ 20,560  → ~21,000
High = 80,000 × 0.369 ≈ 29,520  → ~30,000
```

(Yield mix that produces the 0.257 / 0.369 factors is the locked synthetic-calibrated pair used for Friday.)

**Slide language:**  
“At an **80,000** open backlog (Harbor ops), synthetic-calibrated triage suggests on the order of **~21k–30k tickets/year** addressable via propose-only automation — not auto-close until gates + write-back approval.”

### Retired band — do not use

| Retired figure | Status |
|----------------|--------|
| **16,000–24,000** | **BAD ARITHMETIC** — removed everywhere in these locked docs. **Do not put on slides.** |

## Keep pilot delivery separate from annualised potential

| Horizon | Figure | How to read it |
|---------|------:|----------------|
| **6-week pilot delivery** (500/night × 42 nights) | **≈ 21,000 processed** | Tickets **touched / proposed** in the pilot window — **not** “cleared forever” |
| **Annualised reducible potential** | **~21,000–30,000 / year** | Upper-bound addressable volume at 80k scale with synthetic rates |

**Do not let a slide be read as promising 21k–30k cleared in six weeks.** Say: six-week pilot processes ~21k at 500/night; annualised potential is a separate ~21k–30k/year band.

## Inflow vs confirmed 500/night pilot

- Inflow: **4,000 new/week** ≈ **571/day**  
- Confirmed Agent 1: **500/night** ≈ **3,500/week** (v1 pilot only — not final pace)  
- **Below inflow** — Agent 1 is **backlog burn-down only**; Agent 2 owns new tickets  
- **80,000 / 500 ≈ 160 nights** to walk the open pile once **before counting inflow**  
- Ramp (gate-gated): Week 1 shadow → Week 2 500/night → Weeks 3–4 up to 1,000/night if promote precision >95% and overturn &lt;2% → Weeks 5–6 up to 1,500/night if gate holds, else hold/demote  

## Sources

- Pt. 1: 80k backlog, 4k new/week, ~14-day close, six-week CIO window  
- Synthetic mix: `data/tickets.csv`  
- Eval twin: `reports/eval_report.md`
