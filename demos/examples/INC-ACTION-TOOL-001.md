# INC-ACTION-TOOL-001 — Action flow: one tool call

**Illustrative V1 example — not a recorded run.** This task result was generated as an example, not by running the automation live. It shows the clean single-tool path of the action flow (`scripts/action_flow.py`, definition `.cursor/automations/action-flow.md`): no duplicate, so the action plan is one allowlisted tool call a human approves. Mostly one tool is enough; a tool set is allowed only when one tool cannot complete the action. No real PII; requester details are placeholders.

## Before — as received

- **Ticket ID:** INC-ACTION-TOOL-001
- **Subject:** VPN keeps dropping since I changed my password
- **Channel:** portal
- **Priority:** medium
- **Requester:** illustrative example requester (placeholder, scrubbed)

> Hi, since I changed my password yesterday GlobalProtect connects and then drops after about a minute saying authentication failed. It worked fine before. Can you fix it?

Classification: none yet — unclassified. Proposed action: none yet.

## After — triaged, action plan proposed

- **Segment / use case:** routine
- **Headline:** VPN drops after password change — reset stale cached credential
- **Proposed action:** `action_flow_tool_call`
- **Confidence:** 96% — GlobalProtect drops about a minute after sign-in with authentication failed, started right after a password change: stale cached credential, known fix.
- **Human approval:** required (V1 suggest-only)
- **Status:** `OPEN_AWAITING_HUMAN` — nothing has executed
- **Next owner:** human approver

### Recommendation, in plain language

The VPN client is still presenting the old cached credential after the password change. Clear the stale cached credential with one tool call, the user signs in fresh, and the drops stop. This never touches the user's password itself. A human approves before the tool runs.

## Action plan

One step, one tool. Nothing executes before human approval in V1. The step has a deterministic idempotency key, so a re-run does not reset twice.

### Step 1 — tool_call: reset_cached_credentials

- **Action type:** `tool_call`
- **Target:** requester of INC-ACTION-TOOL-001 (placeholder, scrubbed)
- **Tool name:** `reset_cached_credentials` (allowlisted; one tool is enough here)
- **Arguments (scrubbed, no PII, no passwords):** `ticket_id: INC-ACTION-TOOL-001`, `account: requester_placeholder`, `reason: stale cached credential after password change`
- **Preconditions:** tool is on the allowlist; arguments are scrubbed fields only, no PII, passwords or tokens; Layer 1 security scrub passed on the task; known-fix match for this error pattern
- **Human approval gate:** required, suggest-only in V1 until the routine use case passes its own gate (95% precision, under 2% overturn)
- **Expected result:** stale cached credential cleared; next sign-in succeeds and the VPN stays connected
- **Rollback / undo:** user signs in again and a fresh credential is cached; no data is lost
- **Failure handling:** exception queue, human decides, no retry loop beyond 1 attempt; if the reset does not fix it, the task goes back to a human with the trace attached
- **Idempotency key:** `INC-ACTION-TOOL-001:step1:tool_call:bf72644837f38f83`

## Result — ticket-format JSON

```json
{
  "ticket_id": "INC-ACTION-TOOL-001",
  "segment": "routine",
  "status": "OPEN_AWAITING_HUMAN",
  "illustrative": true,
  "headline": "VPN drops after password change — reset stale cached credential",
  "proposed_action": "action_flow_tool_call",
  "action_plan": [
    {
      "step": 1,
      "action_type": "tool_call",
      "target": "requester_placeholder",
      "tool": "reset_cached_credentials",
      "arguments": {
        "ticket_id": "INC-ACTION-TOOL-001",
        "account": "requester_placeholder",
        "reason": "stale cached credential after password change"
      },
      "preconditions": [
        "tool is on the allowlist",
        "arguments are scrubbed fields only, no PII, passwords or tokens",
        "Layer 1 security scrub passed on the task"
      ],
      "human_approval_gate": "required, suggest-only in V1 until the use case passes its own gate (95% precision, under 2% overturn)",
      "expected_result": "Stale cached credential cleared; next sign-in succeeds.",
      "rollback": "User signs in again and a fresh credential is cached; no data is lost.",
      "failure_handling": "exception queue, human decides, no retry loop beyond 1 attempt",
      "idempotency_key": "INC-ACTION-TOOL-001:step1:tool_call:bf72644837f38f83"
    }
  ],
  "confidence": 0.96,
  "confidence_reason": "GlobalProtect drops about a minute after sign-in with authentication failed, started right after a password change: stale cached credential, known fix.",
  "next_owner": "human approver",
  "evidence": [
    "Drops ~1 minute after connecting",
    "Authentication failed",
    "Started after password change"
  ]
}
```

**What changed / value added:** a vague "VPN keeps dropping" report became a specific diagnosis and one approved tool call instead of a back-and-forth thread: clear the stale cached credential, user signs in fresh. The human approves, code executes only the approved step, and the step is logged, idempotent and reversible.
