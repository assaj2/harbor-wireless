"""Stale ticket policy: 75d warn → 90d wait/close proposal (approval required)."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from src.common.config import STALE_DAYS, STALE_WARN_DAYS


def _age_days(created_at: str) -> float:
    ts = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
    return (datetime.now(timezone.utc) - ts).total_seconds() / 86400.0


def propose_stale_action(row: dict[str, Any]) -> dict[str, Any] | None:
    created = str(row.get("created_at") or "")
    if not created:
        return None
    age = _age_days(created)
    tid = str(row["ticket_id"])

    if age >= STALE_DAYS:
        return {
            "ticket_id": tid,
            "action": "propose_close_stale",
            "segment": "stale",
            "confidence": 0.9,
            "requires_approval": True,
            "proposed_text": (
                f"Ticket age {age:.0f}d ≥ {STALE_DAYS}d. Propose wait-then-close after "
                "final customer ping. Auto-close blocked until eval gate + Harbor write-back."
            ),
            "evidence": [f"age_days={age:.1f}", f"threshold={STALE_DAYS}"],
            "auto_close_eligible": False,
        }
    if age >= STALE_WARN_DAYS:
        return {
            "ticket_id": tid,
            "action": "warn_stale",
            "segment": "stale",
            "confidence": 0.88,
            "requires_approval": True,
            "proposed_text": (
                f"Ticket age {age:.0f}d approaching {STALE_DAYS}d stale threshold. "
                "Warn assignee / request update."
            ),
            "evidence": [f"age_days={age:.1f}", f"warn_at={STALE_WARN_DAYS}"],
            "auto_close_eligible": False,
        }
    return None
