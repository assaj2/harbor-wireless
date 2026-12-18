#!/usr/bin/env python3
"""Harbor Wireless action flow — one automation, hard-coded sequential flow.

Takes ONE triaged task (JSON file arg or stdin) and proposes an action plan:

  Step 1  Duplicate check first. If the task is a duplicate of a task already
          in process, the plan is: merge_duplicate into the parent, then an
          optional send_status_update tool call to the requester. Stop there,
          no other tools.
  Step 2  Otherwise, the plan is tool call(s) from the allowlist only.
          Mostly one tool; a list is supported when one tool is not enough.

The model proposes the plan upstream (triage); this script is the process.
It never chooses or reorders steps. Dry-run / suggest-only by default:
nothing executes without BOTH --execute-approved AND an approval record
(--approval-record <json file> with approved_by / approved_at / ticket_id
matching the task). Even then this build performs no live tool calls — it
emits the approved plan with execution marked not_run, because no live
ServiceNow / tool integration exists in V1. Fail closed, never fake a run.

Kill switch: set HARBOR_ACTION_FLOW_KILL_SWITCH=1 (or "kill_switch": true
in config/action_flow.json) and the flow refuses to propose or execute,
leaving the task OPEN_AWAITING_HUMAN for a human to pick up.

Access grants are never auto-granted: add_group_member_request only creates
a human-approved request; a human grants access.

Usage:
  python3 scripts/action_flow.py task.json
  cat task.json | python3 scripts/action_flow.py --stdin
  python3 scripts/action_flow.py task.json --execute-approved \
      --approval-record approval.json

Input fields (triaged task JSON):
  ticket_id            required
  segment / use_case   triage segment, e.g. duplicate, routine, access
  duplicate_of / parent_ticket_id   parent task id if duplicate
  parent_status        e.g. in_process (merge only into in-process parent)
  proposed_tool        {"tool": "...", "arguments": {...}} or
  proposed_tools       [ {...}, {...} ]   allowlisted tools only
  confidence, confidence_reason, headline, evidence   optional, passed through

Output: ticket-format JSON task result on stdout, status OPEN_AWAITING_HUMAN,
action_plan array with per-step approval gate, deterministic idempotency key,
expected result, rollback and failure handling.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "action_flow.json"

# Allowlisted tools only. Adding a tool is a config/code change with review,
# never a model decision. Access stays a human-approved request, never a grant.
DEFAULT_ALLOWLIST = {
    "send_status_update": {
        "description": "Send the requester a status update from a message template.",
        "rollback": "Sent message cannot be unsent; a correction message is "
                    "proposed as a new step for human approval, never sent automatically.",
        "expected_result": "Requester receives the current status and ETA.",
    },
    "send_fix_instructions": {
        "description": "Send the requester known-fix instructions from a template.",
        "rollback": "Sent message cannot be unsent; a correction message is "
                    "proposed as a new step for human approval, never sent automatically.",
        "expected_result": "Requester receives the known-fix steps and can self-serve.",
    },
    "reset_cached_credentials": {
        "description": "Clear the stale cached credential so the user signs in fresh. "
                       "Never touches the user's password itself.",
        "rollback": "User signs in again and a fresh credential is cached; "
                    "no data is lost.",
        "expected_result": "Stale cached credential cleared; next sign-in succeeds.",
    },
    "add_group_member_request": {
        "description": "Create a group-membership request for a human approver. "
                       "This never grants access itself.",
        "rollback": "Withdraw the request; no access was granted, nothing to revoke.",
        "expected_result": "Membership request queued for the group owner / manager; "
                           "a human grants or declines.",
    },
    "create_account_checklist": {
        "description": "Create the new-starter account/laptop checklist tasks.",
        "rollback": "Close the checklist tasks; no accounts are created by this tool.",
        "expected_result": "Checklist tasks exist for laptop, accounts and access requests.",
    },
    "escalate_to_team": {
        "description": "Escalate the task to a specialist team with the triage evidence attached.",
        "rollback": "De-escalate back to the original queue; the escalation is logged.",
        "expected_result": "Specialist team owns the task with evidence attached.",
    },
}

FAILURE_HANDLING = ("exception queue, human decides, no retry loop beyond 1 attempt")
APPROVAL_GATE = ("required, suggest-only in V1 until the use case passes its own "
                 "gate (95% precision, under 2% overturn)")


def load_config() -> dict:
    if CONFIG_PATH.exists():
        try:
            return json.loads(CONFIG_PATH.read_text())
        except json.JSONDecodeError:
            return {}
    return {}


def kill_switch_on(config: dict) -> bool:
    if os.environ.get("HARBOR_ACTION_FLOW_KILL_SWITCH", "").strip() in ("1", "true", "yes"):
        return True
    return bool(config.get("kill_switch"))


def idempotency_key(ticket_id: str, step: int, action_type: str, target: str) -> str:
    """Deterministic hash of ticket + step, so a re-run never double-executes."""
    raw = f"{ticket_id}:{step}:{action_type}:{target}"
    digest = hashlib.sha256(raw.encode()).hexdigest()[:16]
    return f"{ticket_id}:step{step}:{action_type}:{digest}"


def scrub_arguments(args: dict) -> dict:
    """Drop anything that looks like a secret; arguments must be scrubbed fields only."""
    banned = ("password", "token", "secret", "credential_value", "api_key")
    clean = {}
    for key, value in (args or {}).items():
        if any(word in key.lower() for word in banned):
            clean[key] = "[scrubbed]"
        else:
            clean[key] = value
    return clean


def tool_step(ticket_id: str, step: int, tool: str, arguments: dict,
              allowlist: dict, target: str) -> dict:
    meta = allowlist[tool]
    return {
        "step": step,
        "action_type": "tool_call",
        "target": target,
        "tool": tool,
        "arguments": scrub_arguments(arguments),
        "preconditions": [
            "tool is on the allowlist",
            "arguments are scrubbed fields only, no PII, passwords or tokens",
            "Layer 1 security scrub passed on the task",
        ],
        "human_approval_gate": APPROVAL_GATE,
        "expected_result": meta["expected_result"],
        "rollback": meta["rollback"],
        "failure_handling": FAILURE_HANDLING,
        "idempotency_key": idempotency_key(ticket_id, step, "tool_call", tool),
    }


def build_plan(task: dict, allowlist: dict) -> tuple[list[dict], str, list[str]]:
    """Hard-coded sequential flow. Returns (action_plan, proposed_action, notes)."""
    ticket_id = str(task["ticket_id"])
    parent = task.get("duplicate_of") or task.get("parent_ticket_id")
    parent_status = str(task.get("parent_status") or "").lower()
    notes: list[str] = []

    # Step 1 — duplicate check first. Merge into the in-process parent, then
    # optionally notify. Stop after the merge plan: no other tools.
    if parent and parent_status in ("in_process", "in process", "in_progress", ""):
        plan = [{
            "step": 1,
            "action_type": "merge_duplicate",
            "target": str(parent),
            "tool": None,
            "arguments": {
                "source_ticket_id": ticket_id,
                "parent_ticket_id": str(parent),
                "merge_reason": task.get("merge_reason")
                or "duplicate of a task already in process",
            },
            "preconditions": [
                "parent task open and in process",
                "duplicate match confidence above threshold",
                "no protected data in either task",
                "Layer 1 security scrub passed on both tasks",
            ],
            "human_approval_gate": APPROVAL_GATE,
            "expected_result": f"{ticket_id} linked into {parent}, requester follows "
                               "the parent task, one investigation, one fix",
            "rollback": f"unmerge restores {ticket_id} as a standalone open task "
                        "with its original fields; link and unmerge both logged",
            "failure_handling": FAILURE_HANDLING,
            "idempotency_key": idempotency_key(ticket_id, 1, "merge_duplicate", str(parent)),
        }]
        if task.get("notify_requester", True):
            plan.append(tool_step(
                ticket_id, 2, "send_status_update",
                {"ticket_id": str(parent), "status": "in_process",
                 "eta": "from parent task status update",
                 "message_template": "parent_status_update_v1",
                 "recipient": "requester_placeholder"},
                allowlist, "requester_placeholder"))
            plan[1]["preconditions"].insert(
                0, "step 1 approved and completed, or approved in the same plan in order")
        notes.append("Duplicate path: merge check first, no other tools proposed.")
        return plan, "action_flow_merge_then_tool_call", notes

    if parent and parent_status not in ("in_process", "in process", "in_progress", ""):
        notes.append(f"Parent {parent} is not in process (status: {parent_status}); "
                     "not merging, human decides.")

    # Step 2 — otherwise, allowlisted tool call(s). Mostly one tool.
    proposed = task.get("proposed_tools") or (
        [task["proposed_tool"]] if task.get("proposed_tool") else [])
    plan = []
    for item in proposed:
        tool = str(item.get("tool") or "")
        if tool not in allowlist:
            notes.append(f"Tool '{tool}' is not on the allowlist; not proposed. "
                         "Adding a tool is a config change with review.")
            continue
        plan.append(tool_step(ticket_id, len(plan) + 1, tool,
                              item.get("arguments") or {}, allowlist,
                              str(item.get("target") or "requester_placeholder")))
    if not plan:
        notes.append("No allowlisted tool proposed; task stays with a human.")
        return plan, "human_review", notes
    action = "action_flow_tool_call" if len(plan) == 1 else "action_flow_tool_set"
    return plan, action, notes


def main() -> int:
    ap = argparse.ArgumentParser(description="Harbor action flow (propose only by default)")
    ap.add_argument("task", nargs="?", type=Path, help="Triaged task JSON file")
    ap.add_argument("--stdin", action="store_true", help="Read task JSON from stdin")
    ap.add_argument("--execute-approved", action="store_true",
                    help="Execute approved steps (also needs --approval-record)")
    ap.add_argument("--approval-record", type=Path,
                    help="JSON with approved_by, approved_at, ticket_id")
    args = ap.parse_args()

    if args.stdin or not args.task:
        task = json.load(sys.stdin)
    else:
        task = json.loads(args.task.read_text())
    if not task.get("ticket_id"):
        print(json.dumps({"error": "ticket_id is required", "status": "FAILED"}))
        return 2

    config = load_config()
    allowlist = dict(DEFAULT_ALLOWLIST)
    for tool in config.get("allowlisted_tools", []):
        allowlist.setdefault(tool, {"description": "", "rollback": "see tool owner",
                                    "expected_result": "see tool owner"})

    result = {
        "ticket_id": str(task["ticket_id"]),
        "segment": task.get("segment") or task.get("use_case") or "unclassified",
        "status": "OPEN_AWAITING_HUMAN",
        "headline": task.get("headline", ""),
        "confidence": task.get("confidence"),
        "confidence_reason": task.get("confidence_reason", ""),
        "evidence": task.get("evidence", []),
        "next_owner": "human approver",
        "dry_run": True,
        "execution": "not_run",
    }

    if kill_switch_on(config):
        result.update({
            "proposed_action": "human_review",
            "action_plan": [],
            "notes": ["Kill switch is on: action flow refused to propose or execute. "
                      "Task left OPEN_AWAITING_HUMAN for a human to pick up."],
        })
        print(json.dumps(result, indent=2))
        return 0

    plan, proposed_action, notes = build_plan(task, allowlist)
    result.update({"proposed_action": proposed_action, "action_plan": plan, "notes": notes})
    if task.get("duplicate_of") or task.get("parent_ticket_id"):
        result["parent_ticket_id"] = task.get("duplicate_of") or task.get("parent_ticket_id")

    if args.execute_approved:
        # Both gates required: flag AND a matching approval record. Fail closed.
        approval = None
        if args.approval_record and args.approval_record.exists():
            approval = json.loads(args.approval_record.read_text())
        approved = bool(
            approval
            and approval.get("approved_by")
            and approval.get("approved_at")
            and str(approval.get("ticket_id")) == str(task["ticket_id"])
        )
        if not approved:
            result["notes"] = notes + [
                "--execute-approved given but no valid approval record "
                "(approved_by, approved_at, matching ticket_id). Nothing executed."]
        else:
            # V1 has no live tool integration: never fake a run.
            result["dry_run"] = False
            result["approval"] = {"approved_by": approval["approved_by"],
                                  "approved_at": approval["approved_at"]}
            result["execution"] = "not_run_no_live_integration_v1"
            result["notes"] = notes + [
                "Plan approved, but V1 has no live ServiceNow/tool integration, "
                "so no step was executed. Wire the approved plan to the real "
                "tools in the engagement; do not present this as a live run."]

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
