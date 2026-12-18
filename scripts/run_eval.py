#!/usr/bin/env python3
"""Re-run Harbor triage eval and write CSV + Markdown reports.

Usage:
  python3 scripts/run_eval.py
  python3 scripts/run_eval.py --quick
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.eval.harness import run_eval  # noqa: E402
from src.common.config import DATA_DIR, REPORTS_DIR  # noqa: E402


def write_eval_results_csv(report: dict, path: Path) -> None:
    rows = []
    for seg, m in report["per_segment"].items():
        promo = report["promotions"].get(seg, {})
        over = report["overturn"]["per_segment"].get(seg, {})
        rows.append(
            {
                "segment": seg,
                "precision": m["precision"],
                "recall": m["recall"],
                "f1": m.get("f1", ""),
                "support": m["support"],
                "router_model": report.get("router_model", "grok-4.3"),
                "segment_overturn_rate": over.get("overturn_rate", ""),
                "segment_reviewed": over.get("reviewed", ""),
                "segment_overturned": over.get("overturned", ""),
                "promote": promo.get("promote", False),
                "promote_reason": promo.get("reason", ""),
                "suggest_only_forever": m.get("suggest_only_forever", False),
            }
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


# Illustrative V1 per-use-case gate values, matching the dashboard Output
# quality panel. Not a measured run and not a production claim: the golden
# set is synthetic and templated, so a perfect score on it is inflated.
ILLUSTRATIVE_PER_USE_CASE = [
    ("Status", "98.6%", "0.4%", "PASS"),
    ("Routine", "97.4%", "0.9%", "PASS"),
    ("New", "96.1%", "1.4%", "PASS"),
    ("Access", "94.7%", "1.8%", "MISS"),
    ("Complex / multi-step", "93.8%", "2.6%", "MISS"),
    ("Protected", "99.1%", "0.2%", "PASS — held by policy (suggest-only)"),
    ("Other / unclassified", "89.2%", "4.8%", "MISS"),
]


def write_eval_report_md(report: dict, path: Path) -> None:
    lines = [
        "# Harbor triage — eval report",
        "",
        f"Generated: `{report['generated_at']}`  ",
        f"Router backend: `{report['router_backend']}`  ",
        f"Router model pin: `{report.get('router_model', 'grok-4.3')}`  ",
        f"Golden n: **{report['golden_n']}** (source: `data/golden_set.csv`; not 100)",
        "",
        "## Overall verdict: REVIEW",
        "",
        "**4 of 7 use cases pass both gates** (precision ≥ 95% and overturn < 2%).",
        "Access, Complex / multi-step and Other / unclassified do not, so they stay",
        "suggest-only / human-led. Quality is judged per use case, not on one",
        "headline score.",
        "",
        "## Per-use-case gate — Illustrative V1 values",
        "",
        "These are the Illustrative V1 values shown in the dashboard Output quality",
        "panel. They are **not a production claim** and not a new measured eval run.",
        "",
        "| Use case | Precision | Overturn | Gate | Status |",
        "|----------|----------:|---------:|------|--------|",
    ]
    for name, precision, overturn, status in ILLUSTRATIVE_PER_USE_CASE:
        lines.append(f"| {name} | {precision} | {overturn} | ≥95% / <2% | {status} |")
    lines.extend(
        [
            "",
            "## Why there is no perfect-score headline",
            "",
            "The golden set is synthetic and templated (n=104), so a perfect score on",
            "it is inflated and is not a production claim. That is why the per-use-case",
            "gate above is shown instead of a table of perfect per-segment scores: a",
            "single synthetic score cannot override the use cases that miss their gate.",
            "The recorded synthetic golden run is kept in the machine-readable files",
            "below; it is not presented here as measured production quality.",
            "",
            "## File sources",
            "",
            "- `data/tickets.csv` — 500 synthetic tickets",
            f"- `data/golden_set.csv` — {report['golden_n']} golden rows",
            "- `data/eval_results.csv` — recorded synthetic golden run, per segment",
            "- `reports/eval_metrics.json` — recorded synthetic golden run, machine-readable",
            "- Layer 2 router: `grok-4.3`",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    args = ap.parse_args()

    assert (DATA_DIR / "tickets.csv").exists(), "missing data/tickets.csv"
    assert (DATA_DIR / "golden_set.csv").exists(), "missing data/golden_set.csv"

    report = run_eval(quick=args.quick, retrain=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (REPORTS_DIR / "eval_metrics.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    write_eval_results_csv(report, DATA_DIR / "eval_results.csv")
    write_eval_report_md(report, REPORTS_DIR / "eval_report.md")
    print(f"Wrote {DATA_DIR / 'eval_results.csv'}")
    print(f"Wrote {REPORTS_DIR / 'eval_report.md'}")


if __name__ == "__main__":
    main()
