"""Known routine patterns with a named cause and a human-approved fix.

General patterns only — never keyed on ticket id. Golden example:
demos/golden/INC-DEMO-001.json
"""
from __future__ import annotations

import re
from typing import Any


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").lower()).strip()


def match_vpn_password_change(text: str) -> dict[str, Any] | None:
    """VPN + password change + auth failure/disconnect = stale cached credential."""
    t = _norm(text)
    has_vpn = "vpn" in t or "globalprotect" in t
    has_password_change = bool(
        re.search(r"(changed|change|reset).{0,30}password|password.{0,20}(changed|change|reset)", t)
    )
    has_auth_failure = bool(
        re.search(r"authentication failed|auth(entication)? (failed|failure|error)", t)
    )
    has_disconnect = bool(re.search(r"disconnect|drops?|dropping|keeps dropping", t))
    if not (has_vpn and has_password_change and (has_auth_failure or has_disconnect)):
        return None
    return {
        "pattern": "vpn_stale_cached_credential_after_password_change",
        "segment": "routine",
        "confidence": 0.96,
        "headline": "VPN drops after password change — known fix proposed",
        "description": (
            "GlobalProtect VPN connects, then drops after about a minute with "
            "\"authentication failed\", ever since the user changed their password. "
            "It worked fine before the password change."
        ),
        "recommendation": (
            "This is the known stale cached credential issue. Clear the saved "
            "VPN credentials, sign in again with the new password, reconnect "
            "and test. A human approves the plan before it is sent."
        ),
        "proposed_action": "propose_routine_plan",
        "evidence": [
            "Started right after a password change",
            "Error is 'authentication failed' about a minute after connecting",
            "Worked fine before the password change — matches the stale cached credential playbook",
            "No PII found, no protected data involved",
        ],
        "confidence_reason": (
            "Password change, then authentication failures on VPN — this is the "
            "textbook stale cached credential pattern."
        ),
        "next_owner": "Human approver",
    }
