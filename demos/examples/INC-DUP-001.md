# INC-DUP-001 — Email is down again??

**Illustrative V1 example — not a recorded run.** This file is a realistic example ticket and its proposed resolution, for the Harbor Wireless dashboard. It was not recorded from a live batch.

## Before — as received

- **Subject:** Email is down again??
- **Channel:** email
- **Priority:** medium

> Hi, Outlook won't send any of my emails this morning, I keep getting the same error as everyone else in my team. Is email down again?

Classification: none yet — unclassified. Proposed action: none yet.

## After — triaged

- **Segment / use case:** duplicate
- **Headline:** "Email is down again??" — duplicate of this morning's Outlook outage
- **Proposed action:** `link_duplicate`
- **Confidence:** 97% — same error, same morning, colleagues affected: the same outage reported twice, not a new fault.
- **Human approval:** required (merge)

### Recommendation, in plain language

This matches the parent Outlook outage ticket, so do not open a second investigation. Merge this report into the parent ticket and send the user the parent status update, so they follow one fix instead of two. A human approves the merge.

### Evidence

- Same Outlook send error as colleagues.
- Second report of the same problem this morning.
- Matches the parent outage ticket already being worked.

**What changed / value added:** a second 'email is down' report was recognised as the same outage and merged, instead of starting a duplicate investigation.
