# INC-ACTION-DUP-001 — Action flow: duplicate merged into an in-process task

**Illustrative V1 example — not a recorded run.** This task result was generated as an example, not by running the automation live. It shows the clean duplicate path of the action flow (`scripts/action_flow.py`, definition `.cursor/automations/action-flow.md`): a duplicate task merged into a parent task already in process, under one action plan a human approves. No real PII; requester details are placeholders.

## Before — as received

- **Ticket ID:** INC-ACTION-DUP-001
- **Subject:** Email is down again??
- **Channel:** email
- **Priority:** medium
- **Requester:** illustrative example requester (placeholder, scrubbed)

> Hi, Outlook won't send any of my emails this morning, I keep getting the same error as everyone else in my team. Is email down again?

Classification: none yet — unclassified. Proposed action: none yet.

**In-process parent task:** INC-PARENT-OUTLOOK (illustrative), "Outlook send failures, whole team", status in process, fix being worked, ETA in the parent status update.

## After — triaged, action plan proposed

- **Segment / use case:** duplicate
- **Headline:** "Email is down again??" — duplicate of the in-process Outlook outage, merge into parent
- **Proposed action:** `action_flow_merge_then_tool_call`
- **Confidence:** 97% — same Outlook send error, same morning, colleagues affected, parent already in process: the same outage reported twice, not a new fault.
- **Human approval:** required for every step (V1 suggest-only)
- **Status:** `OPEN_AWAITING_HUMAN` — merged is proposed, awaiting human approval; nothing has executed
- **Next owner:** human approver

### Recommendation, in plain language

Do not open a second investigation. Merge this report into the in-process parent Outlook outage task, then send the requester the parent status update with the ETA, so they follow one fix instead of two. A human approves the whole plan before anything runs.

## Action plan

Duplicate check first, hard-coded order. Nothing executes before human approval in V1. Each step has a deterministic idempotency key, so a re-run does not double-merge or double-send.

### Step 1 — merge_duplicate

- **Action type:** `merge_duplicate`
- **Target:** INC-ACTION-DUP-001 merges into parent task INC-PARENT-OUTLOOK (in process)
- **Tool:** none, this is a task operation, not a tool call
- **Arguments:** `source_ticket_id: INC-ACTION-DUP-001`, `parent_ticket_id: INC-PARENT-OUTLOOK`, `merge_reason: same Outlook send error, same morning, colleagues affected`
- **Preconditions:** parent task open and in process; duplicate match confidence above threshold; no protected data in either task; Layer 1 security scrub passed on both tasks
- **Human approval gate:** required, suggest-only in V1 until the duplicate use case passes its own gate (95% precision, under 2% overturn). No auto-merge before that.
- **Expected result:** INC-ACTION-DUP-001 linked into INC-PARENT-OUTLOOK, requester follows the parent task, one investigation, one fix, one status thread
- **Rollback / undo:** unmerge restores INC-ACTION-DUP-001 as a standalone open task with its original fields; link and unmerge both logged
- **Failure handling:** exception queue, human decides, no retry loop beyond 1 attempt
- **Idempotency key:** `INC-ACTION-DUP-001:step1:merge_duplicate:4e45b04edbeb0ac9`

### Step 2 — tool_call: send_status_update

- **Action type:** `tool_call`
- **Target:** requester of INC-ACTION-DUP-001 (placeholder, scrubbed)
- **Tool name:** `send_status_update` (allowlisted; this is the only tool in the duplicate path, no other tools are proposed)
- **Arguments (scrubbed, no PII, no passwords):** `ticket_id: INC-PARENT-OUTLOOK`, `status: in_process`, `eta: from parent task status update`, `message_template: parent_status_update_v1`, `recipient: requester_placeholder`
- **Preconditions:** step 1 approved and completed, or approved in the same plan in order; parent status and ETA current; message contains no PII, IDs, passwords or tokens
- **Human approval gate:** required, suggest-only in V1 until the use case passes its own gate. The human sees the exact message before it is sent.
- **Expected result:** requester receives the parent status and ETA and follows the parent task instead of chasing a duplicate
- **Rollback / undo:** a sent message cannot be unsent; a correction message is proposed as a new step for human approval, never sent automatically
- **Failure handling:** exception queue, human decides, no retry loop beyond 1 attempt; the merge from step 1 stays unless a human unmerges
- **Idempotency key:** `INC-ACTION-DUP-001:step2:tool_call:ff1fbabe617bd536`

## Result — ticket-format JSON

```json
{
  "ticket_id": "INC-ACTION-DUP-001",
  "segment": "duplicate",
  "status": "OPEN_AWAITING_HUMAN",
  "illustrative": true,
  "headline": "\"Email is down again??\" — duplicate of the in-process Outlook outage, merge into parent",
  "proposed_action": "action_flow_merge_then_tool_call",
  "parent_ticket_id": "INC-PARENT-OUTLOOK",
  "action_plan": [
    {
      "step": 1,
      "action_type": "merge_duplicate",
      "target": "INC-PARENT-OUTLOOK",
      "tool": null,
      "arguments": {
        "source_ticket_id": "INC-ACTION-DUP-001",
        "parent_ticket_id": "INC-PARENT-OUTLOOK",
        "merge_reason": "same Outlook send error, same morning, colleagues affected"
      },
      "preconditions": [
        "parent task open and in process",
        "duplicate match confidence above threshold",
        "no protected data in either task",
        "Layer 1 security scrub passed on both tasks"
      ],
      "human_approval_gate": "required, suggest-only in V1 until the use case passes its own gate (95% precision, under 2% overturn)",
      "expected_result": "INC-ACTION-DUP-001 linked into INC-PARENT-OUTLOOK, requester follows the parent task, one investigation, one fix",
      "rollback": "unmerge restores INC-ACTION-DUP-001 as a standalone open task with its original fields; link and unmerge both logged",
      "failure_handling": "exception queue, human decides, no retry loop beyond 1 attempt",
      "idempotency_key": "INC-ACTION-DUP-001:step1:merge_duplicate:4e45b04edbeb0ac9"
    },
    {
      "step": 2,
      "action_type": "tool_call",
      "target": "requester_placeholder",
      "tool": "send_status_update",
      "arguments": {
        "ticket_id": "INC-PARENT-OUTLOOK",
        "status": "in_process",
        "eta": "from parent task status update",
        "message_template": "parent_status_update_v1",
        "recipient": "requester_placeholder"
      },
      "preconditions": [
        "step 1 approved and completed, or approved in the same plan in order",
        "tool is on the allowlist",
        "arguments are scrubbed fields only, no PII, passwords or tokens",
        "Layer 1 security scrub passed on the task"
      ],
      "human_approval_gate": "required, suggest-only in V1 until the use case passes its own gate (95% precision, under 2% overturn)",
      "expected_result": "Requester receives the current status and ETA.",
      "rollback": "Sent message cannot be unsent; a correction message is proposed as a new step for human approval, never sent automatically.",
      "failure_handling": "exception queue, human decides, no retry loop beyond 1 attempt",
      "idempotency_key": "INC-ACTION-DUP-001:step2:tool_call:ff1fbabe617bd536"
    }
  ],
  "confidence": 0.97,
  "confidence_reason": "Same Outlook send error, same morning, colleagues affected, parent already in process.",
  "next_owner": "human approver",
  "evidence": [
    "Same Outlook send error as colleagues",
    "Matches parent INC-PARENT-OUTLOOK in process"
  ]
}
```

**What changed / value added:** a second "email is down" report became one approved action plan instead of a duplicate investigation: merge into the in-process parent, then one tool call sends the parent status. The human approves, code executes only approved steps, every step logged, idempotent, reversible where reversal is possible.
