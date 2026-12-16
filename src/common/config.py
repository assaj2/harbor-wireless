"""Shared paths and thresholds for Harbor triage v1."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
REPORTS_DIR = ROOT / "reports"
VAULT_DIR = ROOT / "vault"
APPROVAL_DIR = ROOT / "approval_queue"
DEMOS_DIR = ROOT / "demos"
# Legacy DistilBERT artifact dir (RETIRED — Layer 2 is Grok 4.3; do not load for routing)
MODEL_DIR = ROOT / "models" / "distilbert_router"
ROUTER_MODEL_ID = "grok-4.3"

SEGMENTS = (
    "status",
    "routine",
    "access",
    "new",
    "complex",
    "other",
    "protected",
)

# Suggest-only forever — never auto-promote
SUGGEST_ONLY = frozenset({"access", "protected"})

# Eval gates (decision 4)
PRECISION_GATE = 0.95
OVERTURN_GATE = 0.02

# Confidence routing
LOW_CONFIDENCE = 0.55
HUMAN_REVIEW_CONFIDENCE = 0.70

# Stale policy
STALE_DAYS = 90
STALE_WARN_DAYS = 75

# Duplicate window
DUPLICATE_WINDOW_HOURS = 24

# Other sensor
OTHER_TOP_INTENTS = 10
