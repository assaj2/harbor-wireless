#!/usr/bin/env python3
"""Write one per-ticket execution TRACE under demos/traces/<ticket_id>_TRACE.md."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.common.config import DEMOS_DIR, ROOT


def _clean(value: object) -> str:
    text = "" if value is None else str(value)
    return "" if text.lower() == "nan" else text


def write_ticket_trace(
    *,
    ticket_id: str,
    batch_id: str,
    intake_source: str,
    intake_timestamp: str,
    scrub: dict[str, Any],
    rules_checked: list[str],
    router: dict[str, Any],
    grok: dict[str, Any],
    action: dict[str, Any] | None,
    human_approval_status: str,
    failure: dict[str, Any] | None = None,
) -> str:
    """Write demos/traces/<ticket_id>_TRACE.md and return the relative path."""
    rel = f"demos/traces/{ticket_id}_TRACE.md"
    out = ROOT / rel
    out.parent.mkdir(parents=True, exist_ok=True)

    manifest_rel = f"batches/{batch_id}.manifest.json"
    approval_rel = f"approval_queue/{batch_id}/"
    action_name = (action or {}).get("action") or ("FAILED" if failure else "")
    conf = float((action or {}).get("confidence") or router.get("confidence") or 0)

    lines: list[str] = []
    if failure:
        lines.extend(
            [
                f"# FAILURE — TRACE `{ticket_id}`",
                "",
                f"**FAILED at step:** `{failure.get('failed_step')}`  ",
                f"**error_type:** `{failure.get('error_type')}`  ",
                f"**error_message:** {failure.get('error_message')}  ",
                f"**causing_input:** `{failure.get('causing_input')}`  ",
                f"**human_check:** {failure.get('human_check')}",
                "",
                "---",
                "",
            ]
        )

    lines.extend(
        [
            f"# Input→output TRACE — `{ticket_id}`",
            "",
            "Synthetic only. Read-only. No ServiceNow write-back. No auto-merge.",
            "",
            f"**ticket_id:** `{ticket_id}`  ",
            f"**batch_id:** `{batch_id}`  ",
            f"**batch manifest:** [`{manifest_rel}`](../../{manifest_rel})  ",
            f"**approval queue:** [`{approval_rel}`](../../{approval_rel})  ",
            f"**human approval status:** `{human_approval_status}`",
            "",
            "## 1. Intake source and timestamp",
            "",
            f"- **intake_source:** `{intake_source}`",
            f"- **intake_timestamp:** `{intake_timestamp}`",
            "",
            "## 2. PII scrub result",
            "",
            f"- **subject scrubbed:** `{_clean(scrub.get('subject_scrubbed'))}`",
            f"- **body scrubbed:** `{_clean(scrub.get('body_scrubbed'))}`",
            f"- **vault_id:** `{_clean(scrub.get('vault_id'))}`",
            f"- **findings:** {scrub.get('findings', 0)}",
            f"- **quarantined:** `{scrub.get('quarantined', False)}`",
            "",
            "## 3. Deterministic rules checked",
            "",
        ]
    )
    if rules_checked:
        for rule in rules_checked:
            lines.append(f"- {rule}")
    else:
        lines.append("- _(none recorded — failed before rules or no rule applied)_")
    lines.extend(
        [
            "",
            "## 4. DistilBERT router decision and confidence",
            "",
            f"- **pred_segment:** `{_clean(router.get('pred_segment'))}`",
            f"- **confidence:** `{float(router.get('confidence') or 0):.4f}`",
            f"- **route:** `{_clean(router.get('route'))}`",
            f"- **backend:** `{_clean(router.get('backend'))}`",
            "",
            "## 5. Grok call (if any)",
            "",
            f"- **eligible / called:** `{grok.get('eligible', False)}`",
            f"- **detail:** `{json.dumps(grok)}`",
            "",
            "## 6. Proposed action + confidence + batch_id",
            "",
            "```json",
            json.dumps(action or {}, indent=2),
            "```",
            "",
            f"- **action:** `{action_name}`",
            f"- **confidence:** `{conf:.4f}`",
            f"- **batch_id:** `{batch_id}`",
            f"- **human_approval_status:** `{human_approval_status}`",
            "",
            "## 7. Links back to original set of tasks",
            "",
            f"- Ticket ID: `{ticket_id}`",
            f"- Batch ID: `{batch_id}`",
            f"- Manifest: `{manifest_rel}`",
            f"- Approval queue: `{approval_rel}` (ACTION_REPORT.md + actions.json)",
            "",
        ]
    )
    out.write_text("\n".join(lines), encoding="utf-8")
    # Keep DEMOS_DIR import used for clarity / future helpers
    _ = DEMOS_DIR
    return rel
