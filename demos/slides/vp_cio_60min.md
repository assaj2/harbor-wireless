# Harbor Wireless — Ticket Triage VP/CIO Review (60 min)

Timing box: **5 / 25 / 20 / 10**

## 0–5 min — Frame

- Pain: noisy backlog, 40% "other", duplicate storms, risk of wrong automation
- Promise: rules-first triage, DistilBERT router, human approval PR queue, **read-only v1**
- Non-negotiables: synthetic-only today; no ServiceNow write-back; PII scrubbed before models

## 5–30 min — System (25)

1. Decision stack (5 locked decisions)
2. PII chain + vault + quarantine
3. Rules: duplicates / status-with-real-status / stale 90d
4. DistilBERT router + low-confidence → human
5. Other sensor: cluster → top 8–12 intents, weekly review
6. Autonomy earned per segment (precision >95%, overturn <2%); access/protected forever suggest-only
7. Live: Agent 1 scheduled backlog batch (500/night pilot) + Agent 2 synthetic webhook intake (real Slack CUT from v1)

## 30–50 min — Walkthroughs + numbers (20)

- Walkthrough A: 14-ticket VPN duplicate cluster (parent / reply / close-with-evidence) — **38** rule clusters authoritative
- Walkthrough B: low-confidence → human
- Eval: golden **104**; lead overturn **1.92% (2/104)** 10 Dec; promote precision **87.23%** — gate **not** passed (suggest-only for promote). Footnote only: 0% (0/64) synthetic re-run
- Backlog **80,000**; reducible **~21k–30k/year** (20,560–29,520). ~~16k–24k~~ bad arithmetic — do not use. Separate: 6-week pilot ≈21k **processed** at 500×42 nights ≠ annualised band
- Failure modes: wrong merge, urgent auto-closed, confident wrong category

## 50–60 min — Ask (10)

- Approve write-back design review only after gates pass on named segments
- Weekly Other-intent review owners
- CIO: confirm access/protected remain suggest-only
- Next: expand golden sets (**104** today); still no training on real ticket text until DLP sign-off

