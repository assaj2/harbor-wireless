"""Structured intake + PII scrub before storage/models."""
from __future__ import annotations

from typing import Any

import pandas as pd

from src.pii.scrubber import scrub_text


def ingest_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Scrub subject/body; vault originals; quarantine high-confidence residual PII."""
    out = df.copy()
    scrubbed_bodies: list[str] = []
    scrubbed_subjects: list[str] = []
    vault_ids: list[str] = []
    quarantined: list[bool] = []
    finding_counts: list[int] = []

    for _, row in out.iterrows():
        tid = str(row["ticket_id"])
        sub = scrub_text(str(row.get("subject") or ""), ticket_id=tid)
        body = scrub_text(str(row.get("body") or ""), ticket_id=tid)
        # Prefer body vault as canonical
        scrubbed_subjects.append(sub.scrubbed)
        scrubbed_bodies.append(body.scrubbed)
        vault_ids.append(body.vault_id)
        quarantined.append(bool(sub.quarantined or body.quarantined))
        finding_counts.append(len(sub.findings) + len(body.findings))

    out["subject_raw"] = out["subject"]
    out["body_raw"] = out["body"]
    out["subject"] = scrubbed_subjects
    out["body"] = scrubbed_bodies
    out["vault_id"] = vault_ids
    out["pii_quarantined"] = quarantined
    out["pii_finding_count"] = finding_counts
    return out


def structured_from_slack(payload: dict[str, Any]) -> dict[str, Any]:
    """Agent 2: Slack-style message → structured ticket fields (pre-scrub)."""
    text = str(payload.get("text") or "")
    user = str(payload.get("user") or "unknown")
    channel = str(payload.get("channel") or "slack")
    ts = str(payload.get("ts") or "")
    return {
        "source": "slack_webhook",
        "requester": user,
        "channel": channel,
        "slack_ts": ts,
        "subject": text[:80] or "Slack intake",
        "body": text,
        "system": str(payload.get("system") or ""),
        "error_code": str(payload.get("error_code") or ""),
        "related_ticket": str(payload.get("related_ticket") or ""),
    }
