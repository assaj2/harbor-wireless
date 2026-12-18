# INC-ROUTINE-001 — VPN drops after password change

**Illustrative V1 example — not a recorded run.** This file is a realistic example ticket and its proposed resolution, for the Harbor Wireless dashboard. It was not recorded from a live batch.

## Before — as received

- **Subject:** VPN keeps dropping after I changed my password
- **Channel:** portal
- **Priority:** medium

> Hi, I changed my domain password yesterday and since then the GlobalProtect VPN connects and then drops after about a minute with 'authentication failed'. I'm on my Windows laptop at home. It worked fine before I changed the password. Can you help?

Classification: none yet — unclassified. Proposed action: none yet.

## After — triaged

- **Segment / use case:** routine
- **Headline:** VPN drops after password change — known fix proposed
- **Proposed action:** `propose_routine_plan`
- **Confidence:** 96% — password change yesterday, then authentication failures on VPN: the textbook stale cached credential pattern.
- **Human approval:** required

### Recommendation, in plain language

This is the known stale cached credential issue. The VPN is still trying the old password it saved before the change, so it connects, then fails authentication about a minute later.

1. Clear the saved VPN credentials.
2. Sign in again with the new domain password.
3. Reconnect and test that the connection stays up.

A human approves this plan before it is sent to the user.

### Evidence

- Started right after a domain password change.
- Error is 'authentication failed' about a minute after connecting.
- Worked fine before the password change — matches the stale cached credential playbook.
- No PII found, no protected data involved.

**What changed / value added:** a vague 'VPN keeps dropping' report became a named cause with a step-by-step fix a human approves before sending.
