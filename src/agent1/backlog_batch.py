"""Agent 1: backlog batch → triage results + Markdown action report as PR."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from src.classifier.router import DistilBERTRouter, texts_from_frame
from src.common.approval_queue import enqueue_actions
from src.common.config import DATA_DIR, MODEL_DIR, REPORTS_DIR, SUGGEST_ONLY
from src.common.ingestion import ingest_dataframe
from src.other.cluster import cluster_other_intents
from src.rules.duplicates import find_duplicate_clusters, propose_duplicate_actions
from src.rules.status import load_live_status_from_truth, propose_status_action
from src.rules.stale import propose_stale_action


def _audit(event: str, **payload: Any) -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    path = REPORTS_DIR / "audit_log.jsonl"
    rec = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "agent": "agent1",
        "event": event,
        **payload,
    }
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def run_backlog_batch(
    tickets_csv: Path | None = None,
    *,
    run_id: str | None = None,
    train_router: bool = True,
) -> dict[str, Any]:
    run_id = run_id or datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    path = tickets_csv or (DATA_DIR / "tickets.csv")
    raw = pd.read_csv(path)
    _audit("batch_start", run_id=run_id, rows=len(raw))

    # PII scrub at ingestion
    df = ingest_dataframe(raw)
    load_live_status_from_truth(df)

    # Fit / load DistilBERT router on scrubbed text (exclude quarantined from training)
    train_df = df[~df["pii_quarantined"].astype(bool)].copy()
    router = DistilBERTRouter()
    if train_router or not (MODEL_DIR / "meta.json").exists():
        texts = texts_from_frame(train_df)
        labels = train_df["truth_segment"].astype(str).tolist()
        router.fit(texts, labels, epochs=2)
    else:
        router.load()

    # Model boundary: quarantined tickets never go to model
    preds: list[dict[str, Any]] = []
    safe_idx = []
    safe_texts = []
    for i, row in df.iterrows():
        if bool(row["pii_quarantined"]):
            preds.append(
                {
                    "pred_segment": "human_review",
                    "confidence": 0.0,
                    "route": "pii_quarantine_block",
                    "backend": "blocked",
                }
            )
        else:
            safe_idx.append(len(preds))
            preds.append({})  # placeholder
            safe_texts.append(
                f"{row['subject']} \n {row['body']}"
            )
    if safe_texts:
        model_preds = router.predict(safe_texts)
        mi = 0
        for j in range(len(preds)):
            if not preds[j]:
                preds[j] = model_preds[mi]
                mi += 1

    for col in ("pred_segment", "confidence", "route", "backend"):
        df[col] = [p.get(col) for p in preds]

    # Rules first overlays
    actions: list[dict[str, Any]] = []
    claimed: set[str] = set()

    clusters = find_duplicate_clusters(df)
    for cl in clusters:
        for a in propose_duplicate_actions(cl):
            actions.append(a)
            claimed.add(str(a["ticket_id"]))
    _audit("duplicates", clusters=len(clusters), actions=len(actions))

    for _, row in df.iterrows():
        tid = str(row["ticket_id"])
        if tid in claimed:
            continue
        r = row.to_dict()
        # Status rule
        if str(r.get("pred_segment")) == "status" or str(r.get("truth_segment")) == "status":
            sa = propose_status_action({**r, "pred_segment": "status"})
            if sa:
                actions.append(sa)
                claimed.add(tid)
                continue
        # Stale rule
        stale = propose_stale_action(r)
        if stale and str(r.get("pred_segment")) not in ("protected",):
            actions.append(stale)
            claimed.add(tid)
            continue
        # Model-routed proposals
        seg = str(r.get("pred_segment") or "other")
        conf = float(r.get("confidence") or 0)
        route = str(r.get("route") or "")
        if route in ("human_low_confidence", "human_borderline", "pii_quarantine_block") or seg == "human_review":
            actions.append(
                {
                    "ticket_id": tid,
                    "action": "human_review",
                    "segment": seg,
                    "confidence": conf,
                    "requires_approval": True,
                    "proposed_text": (
                        "Low/borderline confidence or PII quarantine — queue for human. "
                        "LLM may draft extraction notes only after scrub."
                    ),
                    "evidence": [f"route={route}", f"backend={r.get('backend')}"],
                    "auto_close_eligible": False,
                }
            )
            claimed.add(tid)
            continue

        action_name = "suggest_triage"
        if seg in SUGGEST_ONLY:
            action_name = "suggest_only"
        elif seg == "other":
            action_name = "other_sensor_weekly_review"
        actions.append(
            {
                "ticket_id": tid,
                "action": action_name,
                "segment": seg,
                "confidence": conf,
                "requires_approval": True,
                "proposed_text": f"Route to {seg} queue (confidence={conf:.2f}).",
                "evidence": [f"router={r.get('backend')}", f"route={route}"],
                "auto_close_eligible": False,
            }
        )
        claimed.add(tid)

    # Other sensor clustering
    other_report = cluster_other_intents(df)

    # Persist triage results
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out_csv = REPORTS_DIR / f"triage_results_{run_id}.csv"
    df.to_csv(out_csv, index=False)

    pr_dir = enqueue_actions(
        actions,
        agent="agent1",
        run_id=run_id,
        title=f"Agent 1 backlog triage {run_id}",
    )
    _audit("batch_complete", run_id=run_id, actions=len(actions), pr_dir=str(pr_dir))

    return {
        "run_id": run_id,
        "tickets": len(df),
        "actions": len(actions),
        "clusters": len(clusters),
        "other_intents": other_report,
        "triage_csv": str(out_csv),
        "approval_dir": str(pr_dir),
        "router_backend": router.backend,
        "segment_counts": df["pred_segment"].value_counts().to_dict(),
        "truth_segment_counts": df["truth_segment"].value_counts().to_dict(),
    }
