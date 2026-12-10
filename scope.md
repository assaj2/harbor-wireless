# Harbor Wireless Ticket Triage — v1 Scope

**Engagement:** VP of IT Operations / CIO review (six weeks)  
**Mode:** Synthetic data only · read-only by design · no ServiceNow write-back

## Five decisions (locked)

1. **Read-only by design.** Proposed actions → human approval queue. Auto-close gated on eval gate **and** Harbor approving write-back.
2. **Rules first, model second.** DistilBERT is the router. LLM only for ambiguous/low-confidence, extraction, drafting.
3. **The 40% "other" bucket is P0.** Cluster ~200 synthetic other tickets → top 8–12 intents. Other = sensor with weekly review.
4. **Autonomy earned per segment, never by date.** Promote only when precision >95% on segment golden set **and** overturn <2% in batch review. **Access** and **protected** stay suggest-only forever.
5. **Two automations; PR is the approval queue.** Agent 1: backlog batch → triage + Markdown action report as PR. Agent 2: new-ticket webhook → structured ticket + proposed action queued.

## In scope (v1)

| Area | Detail |
|------|--------|
| Synthetic backlog | 500 tickets with hidden truth labels + golden subset |
| PII chain | Structured intake → deterministic scrub → vault originals → second-detector catch net → quarantine / model-boundary block |
| Rules | Exact duplicate merge (ticket ID / error code / system within 24h); status checks with real status only; stale 90-day warn/wait/close |
| DistilBERT router | Primary classifier; low-confidence → human |
| Other clustering | Top 8–12 intents from ~200 other tickets |
| Agent 1 | Backlog batch triage + Markdown action report → PR |
| Agent 2 | Slack-style intake → structured ticket + proposed action + audit log |
| Eval harness | Precision/recall per segment + overturn from simulated batch review; gate >95% precision and <2% overturn |
| Demo pack | Backlog reduction RANGE 16k–24k (labelled estimate), 60-min slides, two walkthroughs, failure modes, timed dry-run |

## Out of scope (v1)

- Any write-back to ServiceNow / production ITSM
- Training on real Harbor ticket data
- Auto-close without eval gate + Harbor write-back approval
- Promoting access or protected segments to auto-act
- Live Slack / production webhook (Agent 2 uses synthetic Slack-style payloads)
- LLM as primary classifier

## Autonomy matrix

| Segment | v1 posture |
|---------|------------|
| status | Eligible for promote if gate passes |
| routine | Eligible for promote if gate passes |
| new | Eligible for promote if gate passes |
| complex | Batch review; promote only if gate passes |
| other | Sensor / weekly review — never auto-close |
| access | **Suggest-only forever** |
| protected | **Suggest-only forever** |

## PII policy (non-negotiable)

Emails, phones, cards, national IDs, IPs, passwords, API keys/tokens/private keys scrubbed deterministically. NER placeholders for names/addresses/orgs/DOB (`Email_1`, `Phone_1`, `Password_redacted`, …). Originals vaulted. Second detector catch net; high-confidence PII quarantined; blocked at model boundary.
