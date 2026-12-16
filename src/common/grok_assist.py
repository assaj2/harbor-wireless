"""Synthetic Grok assist — drafting only on scrubbed text after rules/router.

Eligible only when the ticket is ambiguous / low-confidence (not rule-resolved,
not suggest-only forever, not PII-quarantined). Never primary classification.
No external API call in v1 — deterministic synthetic draft for demos.

Layer 3 model id is synthetic_grok_v1 (exact backend string this module returns).
That is NOT the same pin as Layer 1b (grok-4.1-fast-reasoning).
"""
from __future__ import annotations

from typing import Any

# Exact model string returned by this assist path (must match allow-list triage_layer_3)
TRIAGE_LAYER_3_MODEL_ID = "synthetic_grok_v1"


def grok_eligible(row: dict[str, Any], *, action: str, route: str) -> bool:
    """Grok drafts only for ambiguous/low-conf human_review paths."""
    if bool(row.get("pii_quarantined")):
        return False
    if action in ("reply_with_status", "merge_duplicate", "close_duplicate", "stale_warn", "stale_wait_close"):
        return False
    if action == "suggest_only":
        return False
    if action != "human_review" and route not in (
        "human_low_confidence",
        "human_borderline",
    ):
        return False
    return True


def propose_grok_draft(
    row: dict[str, Any],
    *,
    segment: str,
    confidence: float,
    pinned_model: str = TRIAGE_LAYER_3_MODEL_ID,
    call_as_model: str | None = None,
) -> dict[str, Any]:
    """Return a synthetic Grok proposal draft (scrubbed fields only).

    Reports `model` / `backend` as the model the call used (default synthetic_grok_v1).
    `call_as_model` overrides the reported model for mismatch fail-closed tests.
    """
    model_used = call_as_model if call_as_model is not None else pinned_model
    subject = str(row.get("subject") or "")
    body = str(row.get("body") or "")
    tid = str(row.get("ticket_id") or "")
    draft = (
        f"[Synthetic Grok draft] Ticket {tid} looks ambiguous "
        f"(router segment={segment}, conf={confidence:.2f}). "
        f"Suggested clarifying questions for the requester based on scrubbed text: "
        f"subject='{subject[:60]}'; body='{body[:120]}'. "
        "Do not auto-act — queue for human review."
    )
    return {
        "eligible": True,
        "backend": model_used,
        "model": model_used,
        "pinned_model": pinned_model,
        "draft": draft,
        "used_as_primary_classifier": False,
    }
