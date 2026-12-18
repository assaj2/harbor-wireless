# INC-ACCESS-001 — Can't open the Finance shared drive

**Illustrative V1 example — not a recorded run.** This file is a realistic example ticket and its proposed resolution, for the Harbor Wireless dashboard. It was not recorded from a live batch.

## Before — as received

- **Subject:** Can't open the Finance shared drive
- **Channel:** portal
- **Priority:** medium

> Hi, I joined the Finance team last week and I get 'Access denied' when I try to open \\harbor\finance\invoices. My manager has approved it in this thread and everyone else on the team can open it. Please can I have access?

Classification: none yet — unclassified. Proposed action: none yet.

## After — triaged

- **Segment / use case:** access
- **Headline:** Can't open the Finance shared drive — missing group membership
- **Proposed action:** `suggest_only`
- **Confidence:** 94% — new team member, access denied, colleagues unaffected: a missing group membership, but the grant itself is a human decision by policy.
- **Human approval:** required (access)

### Recommendation, in plain language

The user is missing from the Finance-Readers group. Add them to that group after checking the manager approval in the thread, then ask them to sign out, sign back in, and test the drive. Access is never granted automatically.

### Evidence

- Joined Finance team last week.
- 'Access denied' on \\harbor\finance\invoices, colleagues on the same team can open it.
- Manager approval is in the ticket thread — to be checked by the approver.

**What changed / value added:** 'Access denied' became a specific diagnosis, with the manager-approval check kept as a human step.
