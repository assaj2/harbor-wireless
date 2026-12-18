"""Structured intake + PII scrub before storage/models."""
from __future__ import annotations

from typing import Any

import pandas as pd

from src.pii.scrubber import CATCH_NET_MODEL_ID, scrub_text


def ingest_dataframe(
    df: pd.DataFrame,
    *,
    catch_net_model: str = CATCH_NET_MODEL_ID,
    catch_net_call_as: str | None = None,
) -> pd.DataFrame:
    """Scrub subject/body; vault originals; quarantine high-confidence residual PII."""
    out = df.copy()
    scrubbed_bodies: list[str] = []
    scrubbed_subjects: list[str] = []
    vault_ids: list[str] = []
    quarantined: list[bool] = []
    finding_counts: list[int] = []
    layer_1_models: list[str | None] = []
    layer_1b_models: list[str | None] = []

    for _, row in out.iterrows():
        tid = str(row["ticket_id"])
        sub = scrub_text(
            str(row.get("subject") or ""),
            ticket_id=tid,
            catch_net_model=catch_net_model,
            catch_net_call_as=catch_net_call_as,
        )
        body = scrub_text(
            str(row.get("body") or ""),
            ticket_id=tid,
            catch_net_model=catch_net_model,
            catch_net_call_as=catch_net_call_as,
        )
        # Prefer body vault as canonical
        scrubbed_subjects.append(sub.scrubbed)
        scrubbed_bodies.append(body.scrubbed)
        vault_ids.append(body.vault_id)
        quarantined.append(bool(sub.quarantined or body.quarantined))
        finding_counts.append(len(sub.findings) + len(body.findings))
        layer_1_models.append(None)  # Layer 1 — no model
        layer_1b_models.append(body.layer_1b_model or sub.layer_1b_model)

    out["subject_raw"] = out["subject"]
    out["body_raw"] = out["body"]
    out["subject"] = scrubbed_subjects
    out["body"] = scrubbed_bodies
    out["vault_id"] = vault_ids
    out["pii_quarantined"] = quarantined
    out["pii_finding_count"] = finding_counts
    out["pii_layer_1_model"] = layer_1_models
    out["pii_layer_1b_model"] = layer_1b_models
    return out


def structured_from_slack(payload: dict[str, Any]) -> dict[str, Any]:
    """Agent 2: Slack-style or portal JSON → structured ticket fields (pre-scrub).

    Slack payloads use ``text`` / ``user``. Portal webhooks use ``subject`` /
    ``body`` / ``requester``. Explicit subject/body win when present so a portal
    ticket is not replaced with the empty-text placeholder ``Slack intake``.
    """
    text = str(payload.get("text") or "")
    subject = str(payload.get("subject") or "")
    body = str(payload.get("body") or "")
    user = str(payload.get("user") or payload.get("requester") or "unknown")
    channel = str(payload.get("channel") or "slack")
    ts = str(payload.get("ts") or "")
    if not subject and not body:
        subject = text[:80] or "Slack intake"
        body = text
    else:
        if not subject:
            subject = (text or body)[:80] or "Slack intake"
        if not body:
            body = text or subject
    source = "portal_webhook" if (payload.get("subject") or payload.get("body")) else "slack_webhook"
    return {
        "source": source,
        "requester": user,
        "channel": channel,
        "slack_ts": ts,
        "subject": subject,
        "body": body,
        "system": str(payload.get("system") or ""),
        "error_code": str(payload.get("error_code") or ""),
        "related_ticket": str(payload.get("related_ticket") or ""),
    }
