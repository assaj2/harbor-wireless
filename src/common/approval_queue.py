"""PR-as-approval-queue for Agent 1 and Agent 2 proposed actions.

Read-only by design: nothing writes back to ServiceNow in v1.
"""
from __future__ import annotations

import json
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
) -> Path:
    """Write a PR-shaped approval packet (Markdown report + JSON actions)."""
    APPROVAL_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    folder = APPROVAL_DIR / f"{_slug(agent)}_{_slug(run_id)}_{stamp}"
    folder.mkdir(parents=True, exist_ok=True)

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

    md = _render_markdown(title=title, agent=agent, run_id=run_id, actions=normalized)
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
    }
    (folder / "pr_meta.json").write_text(json.dumps(pr, indent=2), encoding="utf-8")

    # Convenience copy under reports/
    reports = ROOT / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / f"action_report_{agent}_{run_id}.md").write_text(md, encoding="utf-8")
    return folder


def _render_markdown(
    *, title: str, agent: str, run_id: str, actions: list[dict[str, Any]]
) -> str:
    lines = [
        f"# {title}",
        "",
        f"- **Agent:** {agent}",
        f"- **Run:** {run_id}",
        f"- **Write-back:** disabled (read-only v1)",
        f"- **Actions queued:** {len(actions)}",
        "",
        "## Proposed actions (human approval required)",
        "",
        "| Ticket | Action | Segment | Confidence | Autonomy |",
        "|--------|--------|---------|------------|----------|",
    ]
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
