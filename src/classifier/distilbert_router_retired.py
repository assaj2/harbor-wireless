"""RETIRED — DistilBERT Layer-2 router (Alex approved 16 Dec 2026: replace with Grok 4.3).

Do NOT import this module for live routing. The live router is
`src.classifier.router.GrokRouter` (pinned model id: grok-4.3).

This stub exists so any leftover DistilBERT import fails loudly.
"""
from __future__ import annotations

raise ImportError(
    "DistilBERT router is RETIRED. Use src.classifier.router.GrokRouter "
    "(pinned model: grok-4.3). Do not call DistilBERT for Layer 2 routing."
)
