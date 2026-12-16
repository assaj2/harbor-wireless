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


def write_eval_report_md(report: dict, path: Path) -> None:
    over = report["overturn"]
    lines = [
        "# Harbor triage — reconciled eval report",
        "",
        f"Generated: `{report['generated_at']}`  ",
        f"Router backend: `{report['router_backend']}`  ",
        f"Router model pin: `{report.get('router_model', 'grok-4.3')}`  ",
        f"Golden n: **{report['golden_n']}** (source: `data/golden_set.csv`; not 100)",
        "",
        "## Grok 4.3 vs prior DistilBERT (do not mix)",
        "",
        "| Router | Promote precision | Overturn | Notes |",
        "|--------|------------------:|---------:|-------|",
        f"| **Grok 4.3 (this run)** | **{report.get('promote_precision', 0):.2%}** | "
        f"**{over['overturn_rate']:.2%}** ({over['overturned']}/{over['reviewed']}) | "
        f"Gate pass: `{report.get('promote_gate_pass')}` |",
        "| DistilBERT (historical — DO NOT REUSE as Grok) | 87.23% | 1.92% (2/104) | Retired 2026-12-16 |",
        "",
        "## Per-segment metrics (golden, Grok 4.3)",
        "",
        "| Segment | Precision | Recall | F1 | Support | Seg overturn | Promote? |",
        "|---------|----------:|-------:|---:|--------:|-------------:|----------|",
    ]
    for seg, m in report["per_segment"].items():
        promo = report["promotions"][seg]
        so = report["overturn"]["per_segment"].get(seg, {}).get("overturn_rate", 0.0)
        flag = "YES" if promo["promote"] else "NO"
        lines.append(
            f"| {seg} | {m['precision']:.3f} | {m['recall']:.3f} | {m['f1']:.3f} | {m['support']} | "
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
            "- Layer 2 router: `grok-4.3` (DistilBERT retired)",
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
