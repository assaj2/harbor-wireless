"""Deterministic routine known-fix: VPN stale cached credential.

Golden fixture: demos/golden/INC-DEMO-001.json
VPN/GlobalProtect drops or disconnects after a password change with
authentication failed → routine, confidence 0.96, propose_routine_plan.
Not ambiguous and not other. Human approval required. No Layer-3 draft.
"""
from __future__ import annotations

import json
import re
from typing import Any

from src.common.config import ROOT

KNOWN_FIX_CONFIDENCE = 0.96
GOLDEN_FIXTURE = ROOT / "demos" / "golden" / "INC-DEMO-001.json"

_PASSWORD_CHANGE = (
    "password change",
    "changed my password",
    "changed my domain password",
    "changed password",
    "password changed",
    "after password",
)


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").lower()).strip()


def is_vpn_stale_cached_credential(text: str) -> bool:
    """True only for the golden VPN-after-password-change authentication-failed pattern."""
    t = _normalize(text)
    has_vpn = ("vpn" in t) or ("globalprotect" in t)
    has_password_change = any(phrase in t for phrase in _PASSWORD_CHANGE)
    has_auth_failed = ("authentication failed" in t) or ("authentication failure" in t)
    has_drop = any(word in t for word in ("disconnect", "drops", "dropping", "dropped"))
    return bool(has_vpn and has_password_change and has_auth_failed and has_drop)


def load_golden_routine_plan() -> dict[str, Any]:
    """Load the pinned golden fixture. Fail closed if it is missing or disagrees."""
    if not GOLDEN_FIXTURE.exists():
        raise FileNotFoundError(
            f"Golden known-fix fixture missing at {GOLDEN_FIXTURE}. "
            "Refusing to draft a routine plan without the pinned fixture."
        )
    data = json.loads(GOLDEN_FIXTURE.read_text(encoding="utf-8"))
    action = str(data.get("proposed_action") or "")
    if action != "propose_routine_plan":
        raise ValueError(
            f"Golden fixture proposed_action is {action!r}, expected 'propose_routine_plan'."
        )
    confidence = float(data.get("confidence"))
    if confidence != KNOWN_FIX_CONFIDENCE:
        raise ValueError(
            f"Golden fixture confidence is {confidence}, expected {KNOWN_FIX_CONFIDENCE}."
        )
    recommendation = str(data.get("recommendation") or "").strip()
    if not recommendation:
        raise ValueError("Golden fixture is missing recommendation text.")
    segment = str(data.get("segment") or "")
    if segment != "routine":
        raise ValueError(f"Golden fixture segment is {segment!r}, expected 'routine'.")
    return data


def propose_routine_vpn_plan(row: dict[str, Any]) -> dict[str, Any] | None:
    """Return the known-fix plan, or None when the pattern does not match."""
    text = f"{row.get('subject') or ''} \n {row.get('body') or ''}"
    if not is_vpn_stale_cached_credential(text):
        return None
    golden = load_golden_routine_plan()
    evidence = list(golden.get("evidence") or [])
    evidence.append("pattern=vpn_globalprotect_drops_after_password_change_authentication_failed")
    evidence.append("cause=stale_cached_credential")
    evidence.append("golden=demos/golden/INC-DEMO-001.json")
    evidence.append("human_approval=required")
    return {
        "ticket_id": str(row["ticket_id"]),
        "action": "propose_routine_plan",
        "segment": "routine",
        "confidence": KNOWN_FIX_CONFIDENCE,
        "requires_approval": True,
        "status": "OPEN_AWAITING_HUMAN",
        "description": str(golden.get("description") or ""),
        "proposed_text": str(golden["recommendation"]),
        "evidence": evidence,
        "auto_close_eligible": False,
    }
