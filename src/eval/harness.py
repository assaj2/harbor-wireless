"""Eval harness: precision/recall per segment + overturn from simulated batch review.

Gate: precision >95% AND overturn <2% to promote a segment.
Access and protected stay suggest-only forever regardless of metrics.

Router: Grok 4.3 structured JSON (Alex-approved 16 Dec 2026). DistilBERT retired.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import precision_recall_fscore_support

from src.classifier.router import GrokRouter, texts_from_frame
from src.common.config import (
    DATA_DIR,
    OVERTURN_GATE,
    PRECISION_GATE,
    REPORTS_DIR,
    ROUTER_MODEL_ID,
    SEGMENTS,
    SUGGEST_ONLY,
)
from src.common.ingestion import ingest_dataframe


def _simulate_batch_review(
    y_true: list[str],
    y_pred: list[str],
    confidence: list[float],
    *,
    seed: int = 42,
) -> dict[str, Any]:
    """Simulate human overturns: wrong high-confidence preds get overturned;
    a small noise rate on correct preds simulates reviewer disagreement.
    """
    rng = np.random.default_rng(seed)
    overturns = 0
    reviewed = 0
    per_seg_overturn = defaultdict(lambda: {"reviewed": 0, "overturned": 0})

    for yt, yp, conf in zip(y_true, y_pred, confidence):
        # Batch review samples borderline + all golden
        if conf < 0.85 or yt != yp or rng.random() < 0.35:
            reviewed += 1
            per_seg_overturn[yp]["reviewed"] += 1
            # Human corrects wrong labels
            if yt != yp:
                overturns += 1
                per_seg_overturn[yp]["overturned"] += 1
            elif rng.random() < 0.005:
                # rare false overturn noise
                overturns += 1
                per_seg_overturn[yp]["overturned"] += 1

    rate = (overturns / reviewed) if reviewed else 0.0
    return {
        "reviewed": reviewed,
        "overturned": overturns,
        "overturn_rate": rate,
        "per_segment": {
            k: {
                **v,
                "overturn_rate": (v["overturned"] / v["reviewed"]) if v["reviewed"] else 0.0,
            }
            for k, v in per_seg_overturn.items()
        },
    }


def run_eval(*, quick: bool = False, retrain: bool = True) -> dict[str, Any]:
    _ = (quick, retrain)  # Grok router is not fine-tuned; flags kept for CLI compat
    tickets = pd.read_csv(DATA_DIR / "tickets.csv")
    golden = pd.read_csv(DATA_DIR / "golden_set.csv")
    tickets = ingest_dataframe(tickets)
    golden = ingest_dataframe(golden)

    # Held-out golden only — no DistilBERT train/leakage path
    golden_safe = golden[~golden["pii_quarantined"].astype(bool)]

    router = GrokRouter()
    router.load()
    preds = router.predict(texts_from_frame(golden_safe), force_synthetic=True)
    y_true = golden_safe["truth_segment"].astype(str).tolist()
    y_pred = [p["pred_segment"] for p in preds]
    conf = [p["confidence"] for p in preds]

    labels = list(SEGMENTS)
    prec, rec, f1, support = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, zero_division=0
    )

    per_segment: dict[str, Any] = {}
    for i, seg in enumerate(labels):
        per_segment[seg] = {
            "precision": float(prec[i]),
            "recall": float(rec[i]),
            "f1": float(f1[i]),
            "support": int(support[i]),
            "suggest_only_forever": seg in SUGGEST_ONLY,
        }

    overturn = _simulate_batch_review(y_true, y_pred, conf)

    # Promotion decisions
    promotions: dict[str, Any] = {}
    for seg, m in per_segment.items():
        if seg in SUGGEST_ONLY:
            promotions[seg] = {
                "promote": False,
                "reason": "suggest_only_forever",
            }
            continue
        if seg == "other":
            promotions[seg] = {
                "promote": False,
                "reason": "other_is_sensor_weekly_review",
            }
            continue
        # Autonomy earned per segment — overturn measured on that segment's batch review
        seg_over = float(
            overturn["per_segment"].get(seg, {}).get("overturn_rate", 1.0)
        )
        ok_prec = m["precision"] > PRECISION_GATE
        ok_over = seg_over < OVERTURN_GATE
        if m["support"] == 0:
            promotions[seg] = {"promote": False, "reason": "no_golden_support"}
        elif ok_prec and ok_over:
            promotions[seg] = {
                "promote": True,
                "reason": (
                    f"precision={m['precision']:.3f}>{PRECISION_GATE} and "
                    f"segment_overturn={seg_over:.3f}<{OVERTURN_GATE}"
                ),
            }
        else:
            promotions[seg] = {
                "promote": False,
                "reason": (
                    f"failed gate precision={m['precision']:.3f} "
                    f"(need >{PRECISION_GATE}) segment_overturn={seg_over:.3f} "
                    f"(need <{OVERTURN_GATE}); global_overturn="
                    f"{overturn['overturn_rate']:.3f} — keep batch review / suggest-only"
                ),
            }

    # Promote-precision: among segments that would be promoted, mean precision
    promo_precs = [
        per_segment[s]["precision"]
        for s, p in promotions.items()
        if p["promote"]
    ]
    promote_precision = float(np.mean(promo_precs)) if promo_precs else 0.0
    promote_gate_pass = bool(promo_precs) and promote_precision > PRECISION_GATE and (
        overturn["overturn_rate"] < OVERTURN_GATE
    )

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "router_backend": router.backend,
        "router_model": ROUTER_MODEL_ID,
        "router_note": "Grok 4.3 structured JSON router (DistilBERT retired 2026-12-16)",
        "golden_n": len(golden_safe),
        "precision_gate": PRECISION_GATE,
        "overturn_gate": OVERTURN_GATE,
        "per_segment": per_segment,
        "macro_precision": float(np.mean(prec)),
        "macro_recall": float(np.mean(rec)),
        "macro_f1": float(np.mean(f1)),
        "promote_precision": promote_precision,
        "promote_gate_pass": promote_gate_pass,
        "overturn": overturn,
        "promotions": promotions,
        "failed_gates": [s for s, p in promotions.items() if not p["promote"]],
        "prior_distilbert_reference_DO_NOT_REUSE": {
            "note": "Historical DistilBERT slide figures — not Grok results",
            "promote_precision": 0.8723,
            "overturn": 0.0192,
        },
    }

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    out = REPORTS_DIR / "eval_metrics.json"
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")

    # Human-readable printout
    print("=== Harbor Triage Eval (Grok 4.3 router) ===")
    print(f"Backend: {router.backend} | Golden n={len(golden_safe)}")
    print(f"{'segment':12} {'prec':>7} {'rec':>7} {'f1':>7} {'supp':>5} {'promote':>8}")
    for seg, m in per_segment.items():
        promo = "YES" if promotions[seg]["promote"] else "NO"
        print(
            f"{seg:12} {m['precision']:7.3f} {m['recall']:7.3f} {m['f1']:7.3f} "
            f"{m['support']:5d} {promo:>8}"
        )
    print(
        f"Overturn: {overturn['overturned']}/{overturn['reviewed']} "
        f"= {overturn['overturn_rate']:.3%} (gate <{OVERTURN_GATE:.0%})"
    )
    print(
        f"Promote precision: {promote_precision:.2%} | "
        f"gate pass (prec>95% & overturn<2%): {promote_gate_pass}"
    )
    print(f"Failed gates (stay batch review / suggest-only): {report['failed_gates']}")
    print(f"Wrote {out}")
    return report


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--no-retrain", action="store_true")
    args = ap.parse_args()
    run_eval(quick=args.quick, retrain=not args.no_retrain)


if __name__ == "__main__":
    main()
