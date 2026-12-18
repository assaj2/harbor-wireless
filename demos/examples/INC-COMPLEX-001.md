# INC-COMPLEX-001 — Office Wi-Fi drops for whole floor every afternoon

**Illustrative V1 example — not a recorded run.** This file is a realistic example ticket and its proposed resolution, for the Harbor Wireless dashboard. It was not recorded from a live batch.

## Before — as received

- **Subject:** Office Wi-Fi drops for whole floor every afternoon
- **Channel:** portal
- **Priority:** high

> Hi, the Wi-Fi on the 3rd floor drops for everyone around 2-3pm every day — it's been happening for a week. There are about 20 of us up here. Wired connections are fine and restarting our laptops doesn't help. Can someone look at it?

Classification: none yet — unclassified. Proposed action: none yet.

## After — triaged

- **Segment / use case:** complex
- **Headline:** Office Wi-Fi drops for the whole 3rd floor every afternoon
- **Proposed action:** `propose_action_plan`
- **Confidence:** 85% — the pattern is clear enough to plan the diagnosis, but the root cause needs access point logs.
- **Human approval:** required

### Recommendation, in plain language

Multi-step diagnosis, in order:

1. Check the 3rd-floor access point logs for 2-3pm.
2. Check channel congestion at that peak time — this looks like access point overload or interference.
3. Escalate to the network team with that evidence.

Do not auto-close; this needs a network engineer, not a script.

### Evidence

- Whole floor affected, about 20 people, same time daily (2-3pm).
- Wired connections fine, restarting laptops does not help.
- Pattern points to the access point, not individual laptops.

**What changed / value added:** 'Wi-Fi keeps dropping' became a diagnosis plan with evidence to collect, instead of guessing a fix.
