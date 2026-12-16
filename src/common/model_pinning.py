"""Load and enforce config/model_allowlist.json — fail closed, no silent fallback."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.common.config import ROOT

ALLOWLIST_PATH = ROOT / "config" / "model_allowlist.json"

REQUIRED_STEPS = (
    "pii_scrub_layer_1",
    "pii_catch_net_layer_1b",
    "router_layer_2",
    "triage_layer_3",
)


class ModelAllowlistError(RuntimeError):
    """Allow-list missing or incomplete — refuse the whole run."""


class ModelMismatchError(RuntimeError):
    """Configured/returned model differs from the pin for a step — fail the ticket."""


def load_model_allowlist(path: Path | None = None) -> dict[str, Any]:
    """Load allow-list at start of each run. Fail the run if missing/incomplete."""
    allow_path = path or ALLOWLIST_PATH
    if not allow_path.exists():
        raise ModelAllowlistError(
            f"Model allow-list missing at {allow_path}. "
            "Refuse to run with unpinned models."
        )
    data = json.loads(allow_path.read_text(encoding="utf-8"))
    steps = data.get("steps")
    if not isinstance(steps, dict):
        raise ModelAllowlistError(
            f"Model allow-list at {allow_path} has no 'steps' object. "
            "Refuse to run with unpinned models."
        )
    for step in REQUIRED_STEPS:
        if step not in steps:
            raise ModelAllowlistError(
                f"Step '{step}' has no pinned entry in {allow_path}. "
                "Refuse to run with an unpinned model."
            )
        entry = steps[step]
        if not isinstance(entry, dict) or "model" not in entry:
            raise ModelAllowlistError(
                f"Step '{step}' is missing required 'model' field in {allow_path}. "
                "Refuse to run with an unpinned model."
            )
        # Layer 1 may be null (no model). All other steps need a non-empty string pin.
        if step != "pii_scrub_layer_1":
            model = entry.get("model")
            if model is None or str(model).strip() == "":
                raise ModelAllowlistError(
                    f"Step '{step}' has no pinned model in {allow_path}. "
                    "Refuse to run with an unpinned model."
                )
    return data


def pinned_model(allowlist: dict[str, Any], step: str) -> str | None:
    return allowlist["steps"][step].get("model")


def verify_model_used(
    *,
    step: str,
    expected: str | None,
    actual: str | None,
    ticket_id: str = "",
) -> str:
    """Return actual if it matches the pin; else raise ModelMismatchError (fail ticket)."""
    if step == "pii_scrub_layer_1":
        # Layer 1 is deterministic regex — actual must be null/none/deterministic_regex
        ok = actual in (None, "", "none", "deterministic_regex", "null")
        if expected is not None:
            ok = False
        if not ok:
            raise ModelMismatchError(
                f"model mismatch at {step} for ticket {ticket_id or '?'}: "
                f"expected no model (null), got {actual!r}"
            )
        return "deterministic_regex"

    exp = None if expected is None else str(expected)
    act = None if actual is None else str(actual)
    if not exp:
        raise ModelMismatchError(
            f"model mismatch at {step} for ticket {ticket_id or '?'}: "
            f"pin missing; refuse unpinned model (got {act!r})"
        )
    if not act:
        raise ModelMismatchError(
            f"model mismatch at {step} for ticket {ticket_id or '?'}: "
            f"expected {exp!r}, got missing/empty model"
        )
    if act != exp:
        raise ModelMismatchError(
            f"model mismatch at {step} for ticket {ticket_id or '?'}: "
            f"expected {exp!r}, got {act!r} — fail closed to human_review, no silent fallback"
        )
    return act
