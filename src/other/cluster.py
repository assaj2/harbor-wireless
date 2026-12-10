"""Cluster the ~200 'other' tickets to discover top 8–12 intents.

Other is a sensor with weekly review — never auto-close.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer

from src.common.config import OTHER_TOP_INTENTS, REPORTS_DIR


def cluster_other_intents(
    df: pd.DataFrame,
    *,
    n_clusters: int = OTHER_TOP_INTENTS,
) -> dict[str, Any]:
    other = df[df["truth_segment"].astype(str) == "other"].copy()
    if other.empty:
        # fall back to predicted other if truth absent
        if "pred_segment" in df.columns:
            other = df[df["pred_segment"].astype(str) == "other"].copy()
    texts = (
        other["subject"].astype(str) + " " + other["body"].astype(str)
    ).tolist()
    if len(texts) < n_clusters:
        n_clusters = max(2, len(texts) // 2)

    vec = TfidfVectorizer(max_features=5000, ngram_range=(1, 2), min_df=1, stop_words="english")
    X = vec.fit_transform(texts)
    km = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = km.fit_predict(X)
    other = other.copy()
    other["cluster"] = labels

    terms = np.array(vec.get_feature_names_out())
    intents: list[dict[str, Any]] = []
    for c in range(n_clusters):
        center = km.cluster_centers_[c]
        top_idx = center.argsort()[::-1][:8]
        top_terms = terms[top_idx].tolist()
        members = other[other["cluster"] == c]
        # Prefer truth_other_intent mode if present
        truth_mode = ""
        if "truth_other_intent" in members.columns:
            counts = Counter(
                t for t in members["truth_other_intent"].astype(str) if t and t != "nan"
            )
            if counts:
                truth_mode = counts.most_common(1)[0][0]
        intents.append(
            {
                "cluster_id": c,
                "size": int(len(members)),
                "suggested_intent": truth_mode or "_".join(top_terms[:3]),
                "top_terms": top_terms,
                "sample_ticket_ids": members["ticket_id"].astype(str).head(5).tolist(),
                "weekly_review": True,
                "auto_close": False,
            }
        )

    intents.sort(key=lambda x: x["size"], reverse=True)
    report = {
        "sensor": "other",
        "ticket_count": int(len(other)),
        "n_clusters": n_clusters,
        "policy": "weekly_review_sensor_never_auto_close",
        "intents": intents,
    }
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out = REPORTS_DIR / "other_intent_clusters.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
