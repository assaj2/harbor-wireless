# INC-DEMO-001 — VPN drops after password change

**Demo example**

## Processed task result

- **Ticket ID:** `INC-DEMO-001`
- **Type:** Other / unclassified
- **Status:** `OPEN_AWAITING_HUMAN`
- **Proposed action:** `human_review`
- **Confidence:** 0.42
- **Route:** `human_low_confidence`
- **Batch:** `INBOX-20261218-135422`
- **Pull request:** https://github.com/assaj2/harbor-wireless/pull/6
- **Branch:** `cursor/new-ticket-triage-automation-pipeline-9b73`
- **Human approval:** required
- **Write-back:** disabled — no write-back was performed

## Links to the actual run documents

These links point to documents created by the automation run on its branch:

- **Pull request:** https://github.com/assaj2/harbor-wireless/pull/6
- **Batch action report:** https://github.com/assaj2/harbor-wireless/blob/cursor/new-ticket-triage-automation-pipeline-9b73/approval_queue/INBOX-20261218-135422/ACTION_REPORT.md
- **Ticket trace:** https://github.com/assaj2/harbor-wireless/blob/cursor/new-ticket-triage-automation-pipeline-9b73/demos/traces/INC-DEMO-001_TRACE.md

> Note: the dashboard snapshot does not contain this ticket yet, so there is no dashboard deep link for `INC-DEMO-001`. Use the pull request, action report, and trace links above.

## Original task — as received

```json
{
  "ticket_id": "INC-DEMO-001",
  "subject": "VPN drops after password change",
  "body": "Hi, I changed my password this morning and now GlobalProtect VPN disconnects after about a minute with authentication failed. I can sign in to email fine. Please help.",
  "requester": "demo.user@harbor.example",
  "channel": "portal",
  "priority": "medium",
  "created_at": "2026-12-18T12:00:00Z"
}
```

After the security scrub, the requester was stored as the placeholder `Email_1`, not as the raw email address.

## Processed result

### Description

The user changed their password this morning. Since then, GlobalProtect VPN connects and then disconnects after about a minute with an "authentication failed" error. Email sign-in still works. The router could not classify this ticket confidently — it returned the `other` segment with confidence 0.42, below the threshold for an automated suggestion, so the ticket was routed to a human instead of being guessed at.

### Recommendation

Human review, because confidence is low (0.42). Do not auto-route, auto-reply, or auto-close this ticket. A human should review it and ask clarifying questions before proposing a fix, for example:

1. Which device and operating system are you connecting from?
2. What is the exact error message shown when the VPN disconnects?
3. Have you re-entered your new password in GlobalProtect since the change, or is it still using saved credentials?
4. Does the disconnect happen on every attempt, and always after about a minute?

Once the answers are in, a human names the intent and decides the next step.

### Proposed text

> This ticket needs a human review: the system could not classify it confidently (confidence 0.42, segment: other), so no automated reply or fix has been proposed. Please review the ticket, ask the requester the clarifying questions above, and decide the next step. Nothing has been sent to the requester and no write-back has been performed.

### Evidence

- **Route:** `human_low_confidence` — confidence 0.42 is below the threshold for an automated suggestion.
- **Batch:** `INBOX-20261218-135422`, recorded in the batch action report on the automation branch (link above).
- **Router:** Grok 4.3 returned segment `other` with confidence 0.42; no playbook matched confidently.
- **Scrub:** 0 findings, quarantined: false. The requester email was replaced with the placeholder `Email_1`.
- **Rules matched:** status, stale, and low_confidence rules were evaluated; the low_confidence rule routed the ticket to `human_review`.
- **Approval:** required. Status is `OPEN_AWAITING_HUMAN`; nothing runs without a human decision.
- **Write-back:** disabled — no write-back to any external system was performed.

### Models used

- **Layer 1 — security scrub:** deterministic regex (no model)
- **Layer 1b — catch-net:** `grok-4.1-fast-reasoning`
- **Layer 2 — router:** `grok-4.3`
- **Layer 3 — triage:** `synthetic_grok_v1`

### Scrub and rules detail

- **Scrub findings:** 0
- **Quarantined:** false
- **Requester after scrub:** `Email_1`
- **Rules matched:** status, stale, low_confidence
- **Outcome of rules:** low confidence → `human_review`, route `human_low_confidence`

## JSON result

```json
{
  "ticket_id": "INC-DEMO-001",
  "action": "human_review",
  "segment": "other",
  "confidence": 0.42,
  "route": "human_low_confidence",
  "status": "OPEN_AWAITING_HUMAN",
  "batch_id": "INBOX-20261218-135422",
  "requires_approval": true,
  "auto_close_eligible": false,
  "write_back": false
}
```

**What changed / value added:** the raw ticket was scrubbed (requester stored as `Email_1`), routed, and checked against the rules. Because confidence was low, the system did not guess a fix — it prepared a human-review result with clarifying questions, a full trace, and an approval-ready action report, and left the decision with a human.
