# Harbor Wireless Ticket Triage — v1 Scope

**Engagement:** VP of IT Operations / CIO review (six weeks)  
**Mode:** Synthetic data only · read-only by design · no ServiceNow write-back  
**Decisions below locked by Alex (2026-12-15). Documentation only.**

## Five decisions (locked)

1. **Read-only by design.** Proposed actions → human approval queue. Auto-close gated on eval gate **and** Harbor approving write-back.
2. **Rules first, model second.** **Grok 4.3** is the Layer-2 router (Alex-approved 16 Dec 2026; DistilBERT retired). Structured JSON, one category from the fixed taxonomy. Layer-3 Grok assist only for ambiguous/low-confidence, on scrubbed fields only.
3. **The 40% "other" bucket is P0.** Cluster ~200 synthetic other tickets → top 8–12 intents. Other = sensor with weekly review.
4. **Autonomy earned per segment, never by date.** Promote only when precision >95% on segment golden set **and** overturn <2% in batch review. **Access** and **protected** stay suggest-only forever. **Promote path does NOT yet pass the gate** (10 Dec promote precision **87.23%** &lt; 95%) — remain **suggest-only for promote** until the gate is met. Rule precision **100%** does.
5. **Two automations; PR is the approval queue.** Agent 1: backlog batch → triage + Markdown action report as PR-shaped artifact. Agent 2: new-ticket webhook-pattern intake → structured ticket + proposed action queued. **Real Cursor Automations + real Origin PR are DEFERRED** (not abandoned) until a connected single-repo exists — see below.

## Alex decisions (2026-12-15) — locked

### Agent 1 batch — CONFIRMED (v1 pilot only, not final pace)

| Knob | Confirmed |
|------|-----------|
| Batch size | **500 tickets** per run |
| Cadence | **Once nightly** |
| Identity | Every run gets a `batch_id` |
| Logging | Batch manifest: ticket IDs, start/end, action summary path |
| Reversal | Reverse / reject **by `batch_id` only** |
| Approval | PR-shaped queue; **no auto-merge** |

**Ramp plan (gate-gated):**
- **Week 1:** shadow  
- **Week 2:** 500/night  
- **Weeks 3–4:** ramp to **1,000/night** only if promote precision stays **>95%** and overturn stays **&lt;2%**  
- **Weeks 5–6:** ramp to **1,500/night** only if the gate still holds; otherwise **hold or demote**

**Pace maths (plain):**
- 500/night ≈ **3,500/week**  
- Inflow: **4,000 new/week** ≈ **571/day** (Pt. 1)  
- **500/night is below inflow** — does not keep pace with new tickets  
- **Agent 1 = backlog burn-down only**; **Agent 2 owns new tickets**  
- Clearing **80,000** at 500/night ≈ **160 nights** before counting inflow

### Slack — CUT from v1

Real Slack connection is **out of v1**. Agent 2 intake is **webhook pattern + synthetic Slack-shaped payloads** only (per Cursor docs: no native ServiceNow trigger; Slack triggers see public channels only). Real Slack bridge = **Week 3 FDE step**, not v1.

### Harbor File Browser — DROP from v1 demo

**Parked / unpublished.** Do **not** delete. Per Alex: no CIO value; would dilute the 25-minute demo. Do **not** publish.

### Origin draft, Automations, real PR — DEFERRED (not abandoned)

Harbor repo is Origin draft `agent_temp`, not a connected single-repo. Real Cursor Automations and a real PR need that connection. **Publishing Origin draft / connecting GitHub is deferred** to the 4-week plan **Week 2** as explicit FDE handover work. Stubs ready at `.cursor/automations/agent1-nightly-backlog.md` and `.cursor/automations/agent2-new-ticket.md`. Friday demo = on-demand Cloud Agent dry run + local `approval_queue/BATCH-DEMO-FRI18/` PR-shaped artifact + stubs (trigger, command, reversal by `batch_id`).

## In scope (v1)

| Area | Detail |
|------|--------|
| Synthetic backlog | 500 tickets with hidden truth labels + golden subset (**104** golden rows — not 100) |
| PII chain | Structured intake → deterministic scrub → vault → second-detector → quarantine / model-boundary block |
| Rules | Exact duplicate merge (ticket ID / error code / system within 24h); status with real status only; stale 90-day warn/wait/close |
| Grok 4.3 router | Layer-2 structured JSON classifier (DistilBERT retired); low-confidence → human |
| Other clustering | Top 8–12 intents from ~200 other tickets |
| Agent 1 | Confirmed 500/nightly pilot batches + ramp plan above |
| Agent 2 | Webhook-pattern + **synthetic** Slack-shaped payloads only |
| Eval harness | Precision/recall per segment + overturn; gate >95% precision and &lt;2% overturn |
| Demo pack | Backlog **80,000** (Pt. 1); reducible **~21k–30k/year** in `reports/backlog_reduction.md`; **not** the retired 16k–24k band |

## Out of scope (v1)

- Any write-back to ServiceNow / production ITSM  
- Training on real Harbor ticket data  
- Auto-close without eval gate + Harbor write-back approval  
- Promoting access or protected segments to auto-act  
- **Real Slack connection** (CUT — Week 3 FDE)  
- **Harbor File Browser in the CIO demo** (DROP / parked / unpublished — do not delete)  
- **Publishing Origin draft / connecting GitHub / creating real Automations or real PRs** (DEFERRED to Week 2 FDE handover)  
- DistilBERT as router (retired 16 Dec 2026 — pin is `grok-4.3`)  
- Claiming promote autonomy while promote precision remains below 95%

## Autonomy matrix

| Segment | v1 posture |
|---------|------------|
| status | Suggest-only until promote gate met (10 Dec promote precision 87.23% &lt; 95%) |
| routine | Suggest-only until promote gate met |
| new | Suggest-only until promote gate met |
| complex | Suggest-only until promote gate met |
| other | Sensor / weekly review — never auto-close |
| access | **Suggest-only forever** |
| protected | **Suggest-only forever** |

**Rules path:** exact-match rules reported at **100%** precision on the demo path — still human-approved; no write-back.

## PII policy (non-negotiable)

Emails, phones, cards, national IDs, IPs, passwords, API keys/tokens/private keys scrubbed deterministically. NER placeholders for names/addresses/orgs/DOB (`Email_1`, `Phone_1`, `Password_redacted`, …). Originals vaulted. Second detector catch net; high-confidence PII quarantined; blocked at model boundary.

## Authoritative figures (Friday)

| Topic | Figure | Source |
|-------|------:|--------|
| Open backlog | **80,000** | Pt. 1 |
| New / week | **4,000** (~571/day) | Pt. 1 |
| Avg close | ~14 days | Pt. 1 |
| CIO window | six weeks | Pt. 1 |
| Golden set | **104** rows | `data/golden_set.csv` |
| Lead overturn (slides) | **1.92%** (2/104) | 10 Dec demo |
| Duplicate clusters | **38** | rule engine — drop 37 |
| Annual reducible | **~21k–30k** | `reports/backlog_reduction.md` |
| Retired band | ~~16k–24k~~ | **bad arithmetic — do not use** |

See also: `reports/eval_report.md`, `reports/backlog_reduction.md`.
