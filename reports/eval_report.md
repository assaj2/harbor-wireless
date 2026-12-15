# Harbor triage — reconciled eval report

**Alex decisions locked 2026-12-15 (documentation update only).**  
Golden n: **104** (source: `data/golden_set.csv` — **never 100**)

## Raw file verification

| File | Note | Actual | Status |
|------|------|-------:|--------|
| `data/tickets.csv` | 500 synthetic tickets | **500** | OK |
| `data/golden_set.csv` | Some briefs said “100” | **104** | OK — **104 is source of truth** |
| `data/eval_results.csv` | Per-segment table | present | OK |

Correct every “100 golden” mention: the golden set is **104 rows**.

## Overturn — slide lead vs footnote

| Figure | Value | Denominator | Status |
|-------|------:|-------------|--------|
| **Lead slide figure** | **1.92%** | **2 of 104** | **USE ON SLIDES** — **10 Dec demo** |
| Footnote only (15 Dec synthetic re-run) | 0.00% | **0 of 64** | Synthetic only — **not a production claim**. Denominator **64 of 104 unexplained** — **needs verification before Friday**. Do not lead with this. |
| Mid-build weak fit | 11.34% | 11/97 | Historical only — **not for slides** |
| Rounded prior | ~11.0% | informal | Historical only — **not for slides** |

**Do not mix these.** Lead with **1.92% (2/104, 10 Dec)**. Footnote today’s 0% re-run only with the verification caveat.

## Promote gate — does NOT pass yet

| Metric | Value | Gate | Result |
|--------|------:|------|--------|
| **Promote precision (10 Dec run)** | **87.23%** | >95% | **FAIL — promote does NOT pass** |
| Rule precision (demo rules path) | **100%** | — | Rules path OK; still human-approved / no write-back |
| Overturn lead (10 Dec) | **1.92%** | &lt;2% | Meets overturn band on that demo run |
| Access / protected | — | policy | Suggest-only **forever** |
| Other | — | policy | Sensor / weekly review — never auto-close |

**Recorded decision:** do **not** claim the promote gate is passed. Remain **suggest-only for promote** until promote precision >95% **and** overturn &lt;2% on the agreed golden review.

## Duplicate clusters

| Figure | Value | Status |
|-------|------:|--------|
| **Authoritative rule clusters** | **38** | **USE THIS** |
| “37 rule TPs” | 37 | **Dropped** — not reproducible |

## 15 Dec synthetic re-run (footnote context only)

Full DistilBERT retrain produced perfect synthetic segment scores and 0% overturn on a **64**-row review subset. That run is **synthetic-only**, not a production Harbor claim, and the **64/104** review denominator is unexplained pending verification. **Do not use it as the lead slide figure.**

## File sources

- `data/tickets.csv` — 500 synthetic tickets  
- `data/golden_set.csv` — **104** golden rows  
- `data/eval_results.csv` — per-segment table  
- `reports/eval_metrics.json` — machine-readable twin of the latest harness run  
- Backlog math twin: `reports/backlog_reduction.md`
