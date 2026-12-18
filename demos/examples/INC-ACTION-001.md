# INC-ACTION-001 — Action flow: merge duplicate, then call a tool

**Illustrative V1 example — not a recorded run.** This file is a realistic example task result for the Harbor Wireless dashboard, showing the action flow: merge a duplicate into an in-process task, then call a tool, under one action plan a human approves. It was not recorded from a live batch. No real PII is in this example; requester details are placeholders.

## One automation, one hard-coded flow

Yes, this is one automation, not two. The flow is hard-coded and sequential, the model never chooses the next step:

1. **Merge check first.** Is this task a duplicate of a task already in process? If yes, propose merging it into that parent task.
2. **Tool call second.** If an action is needed, propose calling an allowlisted tool, usually one tool, a set of tools only when one is not enough.
3. **Human approves the plan.** The model proposes the action plan, code executes only the steps a human approved. In V1 nothing executes before approval: suggest-only until the use case passes its own promotion gate (95% precision, under 2% overturn).

## Before — as received

- **Ticket ID:** INC-ACTION-001
- **Subject:** Email is down again??
- **Channel:** email
- **Priority:** medium
- **Requester:** illustrative example requester (placeholder, scrubbed)

> Hi, Outlook won't send any of my emails this morning, I keep getting the same error as everyone else in my team. Is email down again?

Classification: none yet — unclassified. Proposed action: none yet.

**In-process parent task:** INC-PARENT-OUTLOOK (illustrative), "Outlook send failures, whole team", status in process, fix being worked, ETA in the parent status update.

## After — triaged

- **Segment / use case:** duplicate
- **Headline:** "Email is down again??" — duplicate of the in-process Outlook outage, merge and send parent status
- **Proposed action:** `action_flow_merge_then_tool_call`
- **Confidence:** 97% — same Outlook send error, same morning, colleagues affected, matching parent task already in process: the same outage reported twice, not a new fault.
- **Human approval:** required for every step (V1 suggest-only)
- **Status:** `OPEN_AWAITING_HUMAN`
- **Next owner:** human approver

### Recommendation, in plain language

Do not open a second investigation. Merge this report into the in-process parent Outlook outage task, then send the requester the parent status update with the ETA, so they follow one fix instead of two. A human approves the whole plan before anything runs.

## Action plan

Ordered steps. Nothing executes before human approval in V1. Each step has an idempotency key, so a re-run does not double-merge or double-send. Every step is logged to the trace.

### Step 1 — merge_duplicate

- **Action type:** `merge_duplicate`
- **Target:** INC-ACTION-001 merges into parent task INC-PARENT-OUTLOOK (in process)
- **Tool:** none, this is a task operation, not a tool call
- **Arguments:** `source_ticket_id: INC-ACTION-001`, `parent_ticket_id: INC-PARENT-OUTLOOK`, `merge_reason: same Outlook send error, same morning, colleagues affected`
- **Preconditions:** parent task is open and in process; duplicate match confidence above threshold; no protected data in either task; Layer 1 security scrub passed on both tasks
- **Human approval gate:** required. Suggest-only in V1 until the duplicate use case passes its own gate (95% precision, under 2% overturn). No auto-merge before that.
- **Expected result:** INC-ACTION-001 is linked into INC-PARENT-OUTLOOK, requester added as a follower of the parent, one investigation, one fix, one status thread
- **Rollback / undo:** unmerge restores INC-ACTION-001 as a standalone open task with its original fields; the link and the unmerge are both logged
- **Failure handling:** if the merge fails, the step goes to the exception queue, a human decides, no retry loop beyond 1 attempt
- **Idempotency key:** `INC-ACTION-001:merge_duplicate:INC-PARENT-OUTLOOK`

### Step 2 — tool_call: send_status_update

- **Action type:** `tool_call`
- **Target:** requester of INC-ACTION-001 (placeholder, scrubbed)
- **Tool name:** `send_status_update` (allowlisted tool, one tool is enough here; a tool set is allowed only when one tool cannot complete the action, each tool in the set gets its own step, gate and idempotency key)
- **Arguments (scrubbed, no PII, no passwords):** `ticket_id: INC-PARENT-OUTLOOK`, `status: in_process`, `eta: from parent task status update`, `message_template: parent_status_update_v1`, `recipient: requester_placeholder`
- **Preconditions:** step 1 approved and completed, or approved to run in the same plan in order; parent status and ETA are current; message contains no PII, IDs, passwords or tokens
- **Human approval gate:** required. Suggest-only in V1 until the use case passes its own gate. The human sees the exact message before it is sent.
- **Expected result:** requester receives the parent status and ETA and follows the parent task instead of chasing a duplicate
- **Rollback / undo:** a sent message cannot be unsent; undo is a follow-up correction message, proposed as a new step for human approval, never sent automatically
- **Failure handling:** if the tool call fails, the step goes to the exception queue, a human decides, no retry loop beyond 1 attempt, and the merge from step 1 stays in place unless a human unmerges
- **Idempotency key:** `INC-ACTION-001:tool_call:send_status_update:INC-PARENT-OUTLOOK`

## Guardrails

- **One automation, hard-coded sequential flow:** merge check first, then tool call. The model proposes the plan, it never picks the next step or reorders steps.
- **Code executes only approved steps:** approval is per plan in V1, nothing runs on model output alone.
- **Allowlisted tools only:** a tool not on the allowlist cannot be proposed or called; adding a tool is a config change with review, not a model decision.
- **Idempotency key per step:** re-running the flow does not double-merge or double-send.
- **Every step logged to the trace:** proposed, approved or rejected, executed, failed, rolled back, with who approved and when.
- **Kill switch:** the automation can be stopped at once; stopping it leaves tasks untouched and plans in `OPEN_AWAITING_HUMAN` for a human to pick up.
- **Scrubbed arguments only:** tool arguments use scrubbed fields, no PII, passwords or tokens ever reach a tool call.

## Result — ticket-format JSON

```json
{
  "ticket_id": "INC-ACTION-001",
  "segment": "duplicate",
  "status": "OPEN_AWAITING_HUMAN",
  "illustrative": true,
  "headline": "\"Email is down again??\" — duplicate of the in-process Outlook outage, merge and send parent status",
  "proposed_action": "action_flow_merge_then_tool_call",
  "parent_ticket_id": "INC-PARENT-OUTLOOK",
  "action_plan": [
    {
      "step": 1,
      "action_type": "merge_duplicate",
      "target": "INC-PARENT-OUTLOOK",
      "tool": null,
      "arguments": {
        "source_ticket_id": "INC-ACTION-001",
        "parent_ticket_id": "INC-PARENT-OUTLOOK",
        "merge_reason": "same Outlook send error, same morning, colleagues affected"
      },
      "preconditions": [
        "parent task open and in process",
        "duplicate match confidence above threshold",
        "no protected data in either task",
        "Layer 1 security scrub passed on both tasks"
      ],
      "human_approval_gate": "required, suggest-only in V1 until duplicate use case passes its gate",
      "expected_result": "INC-ACTION-001 linked into INC-PARENT-OUTLOOK, requester follows the parent task",
      "rollback": "unmerge restores INC-ACTION-001 as a standalone open task",
      "failure_handling": "exception queue, human decides, no retry loop beyond 1 attempt",
      "idempotency_key": "INC-ACTION-001:merge_duplicate:INC-PARENT-OUTLOOK"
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
        "parent status and ETA current",
        "message contains no PII, IDs, passwords or tokens"
      ],
      "human_approval_gate": "required, suggest-only in V1 until the use case passes its gate",
      "expected_result": "requester receives parent status and ETA",
      "rollback": "sent message cannot be unsent; correction message proposed as a new approved step",
      "failure_handling": "exception queue, human decides, no retry loop beyond 1 attempt",
      "idempotency_key": "INC-ACTION-001:tool_call:send_status_update:INC-PARENT-OUTLOOK"
    }
  ],
  "confidence": 0.97,
  "confidence_reason": "Same Outlook send error, same morning, colleagues affected, matching parent task already in process: the same outage reported twice, not a new fault.",
  "next_owner": "human approver",
  "evidence": [
    "Same Outlook send error as colleagues",
    "Second report of the same problem this morning",
    "Matches parent task INC-PARENT-OUTLOOK already in process",
    "No PII found, no protected data involved"
  ]
}
```

## Evidence

- Same Outlook send error as colleagues.
- Second report of the same problem this morning.
- Matches the parent Outlook outage task already in process.
- No PII found, no protected data involved.

**What changed / value added:** a second "email is down" report became one approved action plan instead of a duplicate investigation: merge into the in-process parent task, then one tool call sends the requester the parent status and ETA. The human approves the plan, code executes only the approved steps, and every step is logged, idempotent and reversible where reversal is possible.
