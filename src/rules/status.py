"""Status-check rules: reply only with real live status — never invent."""
from __future__ import annotations

from typing import Any

import pandas as pd


# Synthetic live status lookup (would be ServiceNow GET in production — read-only)
LIVE_STATUS_CACHE: dict[str, str] = {}


def _clean_token(value: object) -> str:
    text = str(value or "").strip()
    if text.lower() in ("", "nan", "none", "null"):
        return ""
    return text


def load_live_status_from_truth(df: pd.DataFrame) -> None:
    """Seed read-only status cache from synthetic truth columns."""
    for _, row in df.iterrows():
        rel = _clean_token(row.get("related_ticket"))
        live = _clean_token(row.get("truth_status_live"))
        if rel and live:
            LIVE_STATUS_CACHE[rel] = live
        tid = str(row["ticket_id"])
        if live:
            LIVE_STATUS_CACHE[tid] = live


def propose_status_action(row: dict[str, Any]) -> dict[str, Any] | None:
    if str(row.get("pred_segment") or row.get("truth_segment") or "") != "status":
        # Also allow subject heuristic when pred not set yet
        subject = str(row.get("subject") or "").lower()
        body = str(row.get("body") or "").lower()
        if "status" not in subject and "status" not in body and "update on" not in body:
            return None

    related = str(row.get("related_ticket") or "").strip()
    if related.lower() in ("", "nan", "none", "null"):
        related = ""
    live = LIVE_STATUS_CACHE.get(related) or LIVE_STATUS_CACHE.get(str(row["ticket_id"]))
    if live is not None:
        live = str(live).strip()
        if live.lower() in ("", "nan", "none", "null"):
            live = ""
    if not live:
        return {
            "ticket_id": str(row["ticket_id"]),
            "action": "human_review",
            "segment": "status",
            "confidence": 0.4,
            "requires_approval": True,
            "proposed_text": (
                "Status check detected but no authoritative live status available. "
                "Do not invent status — escalate to human."
            ),
            "evidence": ["missing_live_status", f"related_ticket={related or 'n/a'}"],
            "auto_close_eligible": False,
        }

    return {
        "ticket_id": str(row["ticket_id"]),
        "action": "reply_with_status",
        "segment": "status",
        "confidence": 0.93,
        "requires_approval": True,
        "proposed_text": (
            f"Current authoritative status for {related or row['ticket_id']}: **{live}**. "
            "(Read-only lookup; no write-back.)"
        ),
        "evidence": [f"live_status={live}", "source=readonly_cache"],
        "auto_close_eligible": False,
    }
