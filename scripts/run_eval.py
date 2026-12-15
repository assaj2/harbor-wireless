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
                "f1": m["f1"],
                "support": m["support"],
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


def write_eval_report_md(report: dict, path: Path) -> None:
    over = report["overturn"]
    lines = [
        "# Harbor triage — reconciled eval report",
        "",
        f"Generated: `{report['generated_at']}`  ",
        f"Router backend: `{report['router_backend']}`  ",
        f"Golden n: **{report['golden_n']}** (source: `data/golden_set.csv`; not 100)",
        "",
        "## Overturn denominators (reconciled)",
        "",
        "| Figure | Value | Denominator / definition | Status |",
        "|-------|------:|--------------------------|--------|",
        f"| **Authoritative (latest harness)** | **{over['overturn_rate']:.2%}** ({over['overturned']}/{over['reviewed']}) | Simulated batch review on golden set: overturns ÷ tickets reviewed | **USE THIS** |",
        "| Prior mid-build snapshot | 11.34% (11/97) | Same harness, earlier weaker DistilBERT fit (fewer epochs / different weights) | Historical only — do not put on slides |",
        "| Rounded prior | ~11.0% | Informal rounding of the 11.3% mid-build snapshot | Historical only — do not put on slides |",
        "",
        "Do not mix these. Slide copy must cite the authoritative row and the golden-reviewed denominator.",
        "",
        "## Duplicate clusters (reconciled)",
        "",
        "| Figure | Value | Definition | Status |",
        "|-------|------:|------------|--------|",
        "| **Authoritative rule clusters** | **38** | `find_duplicate_clusters()` on scrubbed `data/tickets.csv` | **USE THIS** |",
        "| Unverified “37 rule TPs” | 37 | Not reproducible against current data/rules | Do not use until re-derived |",
        "| Truth clusters (size ≥ 2) | 49 | Distinct `truth_cluster_id` with ≥2 members | Label set, not rule output |",
        "",
        "## Per-segment metrics (golden)",
        "",
        "| Segment | Precision | Recall | Support | Seg overturn | Promote? |",
        "|---------|----------:|-------:|--------:|-------------:|----------|",
    ]
    for seg, m in report["per_segment"].items():
        promo = report["promotions"][seg]
        so = report["overturn"]["per_segment"].get(seg, {}).get("overturn_rate", 0.0)
        flag = "YES" if promo["promote"] else "NO"
        lines.append(
            f"| {seg} | {m['precision']:.3f} | {m['recall']:.3f} | {m['support']} | "
            f"{float(so):.3f} | {flag} — {promo['reason']} |"
        )
    lines.extend(
        [
            "",
            f"Failed gates (stay batch review / suggest-only / sensor): `{report['failed_gates']}`",
            "",
            "## File sources",
            "",
            "- `data/tickets.csv` — 500 synthetic tickets",
            f"- `data/golden_set.csv` — {report['golden_n']} golden rows",
            "- `data/eval_results.csv` — per-segment table from this run",
            "- `reports/eval_metrics.json` — machine-readable twin of this report",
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
