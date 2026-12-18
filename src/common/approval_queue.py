"""PR-as-approval-queue for Agent 1 and Agent 2 proposed actions.

Read-only by design: nothing writes back to ServiceNow in v1.
"""
from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.common.config import APPROVAL_DIR, ROOT, SUGGEST_ONLY


def _slug(run_id: str) -> str:
    return "".join(c if c.isalnum() or c in "-_" else "-" for c in run_id)


def enqueue_actions(
    actions: list[dict[str, Any]],
    *,
    agent: str,
    run_id: str,
    title: str,
    failed_tickets: list[dict[str, Any]] | None = None,
    total_tickets: int | None = None,
    succeeded_count: int | None = None,
    failed_count: int | None = None,
    trace_index: list[dict[str, Any]] | None = None,
) -> Path:
    """Write a PR-shaped approval packet (Markdown report + JSON actions)."""
    APPROVAL_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    folder = APPROVAL_DIR / f"{_slug(agent)}_{_slug(run_id)}_{stamp}"
    folder.mkdir(parents=True, exist_ok=True)

    failed_tickets = failed_tickets or []
    total = int(total_tickets if total_tickets is not None else len(actions))
    failed_n = int(failed_count if failed_count is not None else len(failed_tickets))
    succeeded_n = int(
        succeeded_count if succeeded_count is not None else max(0, total - failed_n)
    )
    trace_index = trace_index or []

    # Enforce suggest-only forever for access/protected
    normalized = []
    for a in actions:
        item = dict(a)
        seg = str(item.get("segment") or "")
        if seg in SUGGEST_ONLY:
            item["requires_approval"] = True
            item["auto_close_eligible"] = False
            item["autonomy"] = "suggest_only_forever"
        else:
            item.setdefault("autonomy", "batch_review")
            item["auto_close_eligible"] = False  # v1: never auto-close
        item["agent"] = agent
        item["run_id"] = run_id
        normalized.append(item)

    (folder / "actions.json").write_text(
        json.dumps(normalized, indent=2), encoding="utf-8"
    )

    md = _render_markdown(
        title=title,
        agent=agent,
        run_id=run_id,
        actions=normalized,
        failed_tickets=failed_tickets,
        total_tickets=total,
        succeeded_count=succeeded_n,
        failed_count=failed_n,
        trace_index=trace_index,
    )
    (folder / "ACTION_REPORT.md").write_text(md, encoding="utf-8")

    # PR metadata stub — in CI this would open a real Origin/GitHub PR
    pr = {
        "title": title,
        "head_branch": f"triage/{agent}/{run_id}",
        "base": "main",
        "body_path": str(folder / "ACTION_REPORT.md"),
        "actions_path": str(folder / "actions.json"),
        "approval_required": True,
        "write_back": False,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "OPEN_AWAITING_HUMAN",
        "batch_id": run_id,
        "total_tickets": total,
        "succeeded_count": succeeded_n,
        "failed_count": failed_n,
    }
    (folder / "pr_meta.json").write_text(json.dumps(pr, indent=2), encoding="utf-8")

    # Stable path approval_queue/<batch_id>/ for trace links
    stable = APPROVAL_DIR / run_id
    if stable.exists():
        shutil.rmtree(stable)
    shutil.copytree(folder, stable)

    # Convenience copy under reports/
    reports = ROOT / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / f"action_report_{agent}_{run_id}.md").write_text(md, encoding="utf-8")
    return folder


def _render_markdown(
    *,
    title: str,
    agent: str,
    run_id: str,
    actions: list[dict[str, Any]],
    failed_tickets: list[dict[str, Any]],
    total_tickets: int,
    succeeded_count: int,
    failed_count: int,
    trace_index: list[dict[str, Any]],
) -> str:
    lines = [
        f"# {title}",
        "",
        f"- **Agent:** {agent}",
        f"- **batch_id:** `{run_id}`",
        f"- **Write-back:** disabled (read-only v1)",
        f"- **total tickets:** {total_tickets}",
        f"- **succeeded count:** {succeeded_count}",
        f"- **failed count:** {failed_count}",
        f"- **Actions queued:** {len(actions)}",
        "",
        "## FAILED_TICKETS",
        "",
    ]
    if not failed_tickets:
        lines.append("_None — all tickets in this run completed without exception._")
        lines.append("")
    else:
        lines.append(
            "| Ticket ID | Failed step | Error type | Error message | Causing input | Human check |"
        )
        lines.append(
            "|-----------|-------------|------------|---------------|---------------|-------------|"
        )
        for f in failed_tickets:
            lines.append(
                f"| {f.get('ticket_id')} | {f.get('failed_step')} | {f.get('error_type')} | "
                f"{_cell(f.get('error_message'))} | {_cell(f.get('causing_input'))} | "
                f"{_cell(f.get('human_check'))} |"
            )
        lines.append("")
        for f in failed_tickets:
            lines.append(f"### FAILED — {f.get('ticket_id')}")
            lines.append("")
            lines.append(f"- **failed_step:** `{f.get('failed_step')}`")
            lines.append(f"- **error_type:** `{f.get('error_type')}`")
            lines.append(f"- **error_message:** {f.get('error_message')}")
            lines.append(f"- **causing_input:** `{f.get('causing_input')}`")
            lines.append(f"- **human_check:** {f.get('human_check')}")
            lines.append("")

    lines.extend(
        [
            "## Trace index (one line per task)",
            "",
            "| Ticket ID | Trace file | Proposed action | Status | Failure |",
            "|-----------|------------|-----------------|--------|---------|",
        ]
    )
    if not trace_index:
        for a in actions:
            tid = str(a.get("ticket_id"))
            status = "failed" if a.get("status") == "FAILED" else "succeeded"
            fail = a.get("failure_summary") or ""
            lines.append(
                f"| {tid} | `demos/traces/{tid}_TRACE.md` | {a.get('action')} | {status} | {fail} |"
            )
    else:
        for t in trace_index:
            lines.append(
                f"| {t.get('ticket_id')} | `{t.get('trace_path')}` | {t.get('proposed_action')} | "
                f"{t.get('status')} | {_cell(t.get('failure'))} |"
            )
    lines.append("")

    lines.extend(
        [
            "## Proposed actions (human approval required)",
            "",
            "| Ticket | Action | Segment | Confidence | Autonomy |",
            "|--------|--------|---------|------------|----------|",
        ]
    )
    for a in actions:
        lines.append(
            f"| {a.get('ticket_id')} | {a.get('action')} | {a.get('segment')} | "
            f"{float(a.get('confidence', 0)):.2f} | {a.get('autonomy')} |"
        )
    lines.extend(["", "## Evidence detail", ""])
    for a in actions:
        lines.append(f"### {a.get('ticket_id')} — {a.get('action')}")
        lines.append("")
        lines.append(str(a.get("proposed_text") or ""))
        lines.append("")
        if a.get("description"):
            lines.append(f"Description: {a.get('description')}")
            lines.append("")
        if a.get("status"):
            lines.append(f"Status: `{a.get('status')}`")
            lines.append("")
        ev = a.get("evidence") or []
        if ev:
            lines.append("Evidence:")
            for e in ev:
                lines.append(f"- {e}")
            lines.append("")
    lines.extend(
        [
            "## Gate reminder",
            "",
            "- Promote segment autonomy only if precision >95% on golden set AND overturn <2%.",
            "- Access and protected remain suggest-only forever.",
            "- Auto-close requires eval gate **and** Harbor write-back approval.",
            "",
        ]
    )
    return "\n".join(lines)


def _cell(value: Any) -> str:
    text = "" if value is None else str(value)
    return text.replace("|", "/").replace("\n", " ")
