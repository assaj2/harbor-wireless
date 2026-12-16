#!/usr/bin/env python3
"""Write one per-ticket execution TRACE under demos/traces/<ticket_id>_TRACE.md."""
from __future__ import annotations

import json
from typing import Any

from src.common.config import DEMOS_DIR, ROOT


def _clean(value: object) -> str:
    if value is None:
        return "null"
    text = str(value)
    return "null" if text.lower() in ("nan", "none", "") else text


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
    models_used: dict[str, Any] | None = None,
) -> str:
    """Write demos/traces/<ticket_id>_TRACE.md and return the relative path."""
    rel = f"demos/traces/{ticket_id}_TRACE.md"
    out = ROOT / rel
    out.parent.mkdir(parents=True, exist_ok=True)

    manifest_rel = f"batches/{batch_id}.manifest.json"
    approval_rel = f"approval_queue/{batch_id}/"
    action_name = (action or {}).get("action") or ("FAILED" if failure else "")
    conf = float((action or {}).get("confidence") or router.get("confidence") or 0)
    models_used = models_used or {}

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
            "## 0. Model pinning (exact model used per step)",
            "",
            f"- **pii_scrub_layer_1:** `{_clean(models_used.get('pii_scrub_layer_1'))}` "
            f"(pinned: `{_clean(models_used.get('pinned_pii_scrub_layer_1'))}`)",
            f"- **pii_catch_net_layer_1b:** `{_clean(models_used.get('pii_catch_net_layer_1b'))}` "
            f"(pinned: `{_clean(models_used.get('pinned_pii_catch_net_layer_1b'))}`)",
            f"- **router_layer_2:** `{_clean(models_used.get('router_layer_2'))}` "
            f"(pinned: `{_clean(models_used.get('pinned_router_layer_2'))}`)",
            f"- **triage_layer_3:** `{_clean(models_used.get('triage_layer_3'))}` "
            f"(pinned: `{_clean(models_used.get('pinned_triage_layer_3'))}`)",
            f"- **automation_runner:** `{_clean(models_used.get('automation_runner', 'UI-only: Grok 4.7 High Fast'))}` "
            "(not in config/model_allowlist.json)",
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
            f"- **layer_1_model:** `{_clean(scrub.get('layer_1_model'))}`",
            f"- **layer_1b_model:** `{_clean(scrub.get('layer_1b_model'))}`",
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
            "## 4. Grok 4.3 router decision and confidence",
            "",
            f"- **pred_segment:** `{_clean(router.get('pred_segment'))}`",
            f"- **confidence:** `{float(router.get('confidence') or 0):.4f}`",
            f"- **route:** `{_clean(router.get('route'))}`",
            f"- **backend / model:** `{_clean(router.get('backend') or router.get('model'))}`",
            f"- **structured:** `{json.dumps(router.get('structured') or {})}`",
            "",
            "## 5. Grok triage assist call (Layer 3, if any)",
            "",
            f"- **eligible / called:** `{grok.get('eligible', False)}`",
            f"- **model:** `{_clean(grok.get('model') or grok.get('backend'))}`",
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
    _ = DEMOS_DIR
    return rel
