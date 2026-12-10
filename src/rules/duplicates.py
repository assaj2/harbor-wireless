"""Exact-ish duplicate merge rules: ticket ID / error code / system within 24h."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import pandas as pd

from src.common.config import DUPLICATE_WINDOW_HOURS


def _parse_ts(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


@dataclass
class DuplicateCluster:
    cluster_id: str
    parent_id: str
    member_ids: list[str]
    system: str
    error_code: str
    evidence: list[str]


def find_duplicate_clusters(df: pd.DataFrame) -> list[DuplicateCluster]:
    """Group tickets sharing error_code+system within 24h, or explicit related_ticket."""
    clusters: list[DuplicateCluster] = []
    seen: set[str] = set()

    # Explicit related_ticket edges
    by_related: dict[str, list[str]] = defaultdict(list)
    for _, row in df.iterrows():
        rel = str(row.get("related_ticket") or "").strip()
        tid = str(row["ticket_id"])
        if rel:
            by_related[rel].append(tid)

    for parent, members in by_related.items():
        if parent not in set(df["ticket_id"].astype(str)):
            # status-check style refs — skip as duplicate cluster
            continue
        all_ids = [parent] + [m for m in members if m != parent]
        key = tuple(sorted(all_ids))
        if key in seen or len(all_ids) < 2:
            continue
        seen.add(str(key))
        parent_row = df[df["ticket_id"].astype(str) == parent].iloc[0]
        clusters.append(
            DuplicateCluster(
                cluster_id=f"REL-{parent}",
                parent_id=parent,
                member_ids=all_ids,
                system=str(parent_row.get("system") or ""),
                error_code=str(parent_row.get("error_code") or ""),
                evidence=[
                    f"related_ticket linkage to parent {parent}",
                    f"members={len(all_ids)}",
                ],
            )
        )

    # error_code + system within 24h window
    keyed = df[
        (df["error_code"].astype(str).str.len() > 0)
        & (df["system"].astype(str).str.len() > 0)
    ].copy()
    groups = keyed.groupby(["error_code", "system"], dropna=False)
    for (err, system), g in groups:
        g = g.sort_values("created_at")
        bucket: list[dict[str, Any]] = []
        for _, row in g.iterrows():
            ts = _parse_ts(str(row["created_at"]))
            if not bucket:
                bucket = [row.to_dict()]
                continue
            anchor = _parse_ts(str(bucket[0]["created_at"]))
            hours = abs((ts - anchor).total_seconds()) / 3600.0
            if hours <= DUPLICATE_WINDOW_HOURS:
                bucket.append(row.to_dict())
            else:
                _flush_bucket(bucket, err, system, clusters, seen)
                bucket = [row.to_dict()]
        _flush_bucket(bucket, err, system, clusters, seen)

    return clusters


def _flush_bucket(
    bucket: list[dict[str, Any]],
    err: str,
    system: str,
    clusters: list[DuplicateCluster],
    seen: set[str],
) -> None:
    if len(bucket) < 2:
        return
    ids = [str(r["ticket_id"]) for r in bucket]
    key = tuple(sorted(ids))
    if str(key) in seen:
        return
    seen.add(str(key))
    # Prefer earliest as parent
    parent = min(bucket, key=lambda r: str(r["created_at"]))["ticket_id"]
    clusters.append(
        DuplicateCluster(
            cluster_id=f"ERR-{err}-{system}-{parent}",
            parent_id=str(parent),
            member_ids=ids,
            system=str(system),
            error_code=str(err),
            evidence=[
                f"same error_code={err}",
                f"same system={system}",
                f"within {DUPLICATE_WINDOW_HOURS}h window",
                f"cluster_size={len(ids)}",
            ],
        )
    )


def propose_duplicate_actions(cluster: DuplicateCluster) -> list[dict[str, Any]]:
    """Propose: keep parent, reply on one child, close others with evidence — human approval."""
    actions: list[dict[str, Any]] = []
    members = [m for m in cluster.member_ids if m != cluster.parent_id]
    if not members:
        return actions

    reply_ticket = members[0]
    actions.append(
        {
            "ticket_id": reply_ticket,
            "action": "reply_and_link",
            "segment": "duplicate",
            "confidence": 0.97,
            "requires_approval": True,
            "proposed_text": (
                f"Linking to parent {cluster.parent_id}. Same {cluster.error_code} "
                f"on {cluster.system}. Tracking under parent."
            ),
            "evidence": cluster.evidence
            + [f"parent={cluster.parent_id}", f"reply_on={reply_ticket}"],
            "auto_close_eligible": False,
        }
    )
    for tid in members[1:]:
        actions.append(
            {
                "ticket_id": tid,
                "action": "close_as_duplicate",
                "segment": "duplicate",
                "confidence": 0.96,
                "requires_approval": True,
                "proposed_text": (
                    f"Propose close as duplicate of {cluster.parent_id}. "
                    f"Evidence: {'; '.join(cluster.evidence)}"
                ),
                "evidence": cluster.evidence + [f"duplicate_of={cluster.parent_id}"],
                "auto_close_eligible": False,  # gated on eval + Harbor write-back
            }
        )
    actions.insert(
        0,
        {
            "ticket_id": cluster.parent_id,
            "action": "keep_as_parent",
            "segment": "duplicate",
            "confidence": 0.99,
            "requires_approval": True,
            "proposed_text": f"Keep {cluster.parent_id} as parent of cluster {cluster.cluster_id}",
            "evidence": cluster.evidence,
            "auto_close_eligible": False,
        },
    )
    return actions
