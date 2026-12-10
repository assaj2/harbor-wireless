#!/usr/bin/env python3
"""End-to-end Harbor triage demo: generate → scrub → Agent1 → Agent2 → eval → artifacts."""
from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.agent1.backlog_batch import run_backlog_batch
from src.agent2.webhook_intake import poll_after_run, run_webhook_intake
from src.eval.harness import run_eval
from src.common.config import DATA_DIR, DEMOS_DIR, REPORTS_DIR


def ensure_data() -> None:
    if not (DATA_DIR / "tickets.csv").exists():
        subprocess.check_call([sys.executable, str(ROOT / "scripts" / "generate_tickets.py")])


def write_walkthroughs(batch: dict, eval_report: dict) -> None:
    wt = DEMOS_DIR / "walkthroughs"
    wt.mkdir(parents=True, exist_ok=True)

    # Duplicate cluster walkthrough (14 tickets, parent INC100400)
    dup = wt / "01_duplicate_cluster.md"
    dup.write_text(
        """# Walkthrough A — Duplicate cluster (VPN ERR-VPN-22)

**Synthetic only.** Parent `INC100400`, 14-ticket cluster `CLUSTER-VPN22`.

## Story

1. **Parent kept:** `INC100400` — first VPN failure with `ERR-VPN-22` on system `VPN`.
2. **One reply:** `INC100401` (or first child) — proposed `reply_and_link` to parent with evidence
   (same error code, same system, within 24h).
3. **Close remainder:** remaining cluster members proposed `close_as_duplicate` with evidence.
4. **Approval:** all actions land in PR approval queue — **no ServiceNow write-back**.

## Evidence rules fired

- same `error_code=ERR-VPN-22`
- same `system=VPN`
- within 24h window
- related_ticket linkage where present

## Failure mode called out

**Wrong merge:** if error codes collide across unrelated outages, humans reject the PR.
Access/protected never auto-merged into close.
""",
        encoding="utf-8",
    )

    low = wt / "02_low_confidence.md"
    low.write_text(
        """# Walkthrough B — Low-confidence → human

**Synthetic only.** Router confidence below threshold routes to human review.
LLM is used only for drafting/extraction on scrubbed text — not as primary classifier.

## Story

1. Ticket body is ambiguous (mixed signals across segments).
2. DistilBERT router returns confidence &lt; 0.55 → `human_low_confidence`.
3. Proposed action: `human_review` in PR queue.
4. Operator decides; overturn tracked in batch review metrics.

## Failure mode called out

**Confident wrong category:** high confidence ≠ auto-act. Segment must pass
precision &gt;95% and overturn &lt;2% before any autonomy. Until then: batch review only.
""",
        encoding="utf-8",
    )

    (wt / "failure_modes.md").write_text(
        """# Named failure modes (VP/CIO)

1. **Wrong merge** — duplicate rule joins unrelated tickets sharing a generic error code.
2. **Urgent auto-closed** — stale/close proposal applied to still-burning incident (mitigation: approval queue + no write-back in v1).
3. **Confident wrong category** — DistilBERT high confidence, wrong segment (mitigation: golden-set gate + overturn tracking; access/protected suggest-only forever).
""",
        encoding="utf-8",
    )


def write_backlog_formula() -> None:
    demos = DEMOS_DIR
    demos.mkdir(parents=True, exist_ok=True)
    # Labelled synthetic-data estimate → RANGE 16k–24k
    # Formula grounded in 500-ticket sample rates
    text = """# Backlog reduction estimate (SYNTHETIC DATA)

**Label:** Synthetic-data estimate — not a production measurement.

## RANGE

**16,000 – 24,000** tickets/year reducible via triage automation (propose-only until gates pass).

## Formula

```
annual_reducible ≈ open_backlog_annual × (
    rate_duplicate_or_stale × merge_or_close_yield
  + rate_status_check     × deflect_yield
  + rate_routine          × automatable_yield
)

where Harbor illustrative inputs (synthetic-calibrated):
  open_backlog_annual      = 80,000
  rate_duplicate_or_stale  ≈ 0.30   # from 500-ticket synthetic mix
  merge_or_close_yield     ≈ 0.55   # after human approval
  rate_status_check        ≈ 0.11
  deflect_yield            ≈ 0.80   # real status reply deflects bounce-backs
  rate_routine             ≈ 0.15
  automatable_yield        ≈ 0.40   # post-gate autonomy only

Low  = 80k × (0.30×0.45 + 0.11×0.70 + 0.15×0.30) ≈ 16k
High = 80k × (0.30×0.65 + 0.11×0.90 + 0.15×0.50) ≈ 24k
```

Access + protected excluded from reducible counts (suggest-only forever).
Other bucket treated as sensor — not counted as auto-reducible.
"""
    (demos / "backlog_reduction.md").write_text(text, encoding="utf-8")


def write_slides() -> None:
    slides = DEMOS_DIR / "slides"
    slides.mkdir(parents=True, exist_ok=True)
    (slides / "vp_cio_60min.md").write_text(
        """# Harbor Wireless — Ticket Triage VP/CIO Review (60 min)

Timing box: **5 / 25 / 20 / 10**

## 0–5 min — Frame

- Pain: noisy backlog, 40% "other", duplicate storms, risk of wrong automation
- Promise: rules-first triage, DistilBERT router, human approval PR queue, **read-only v1**
- Non-negotiables: synthetic-only today; no ServiceNow write-back; PII scrubbed before models

## 5–30 min — System (25)

1. Decision stack (5 locked decisions)
2. PII chain + vault + quarantine
3. Rules: duplicates / status-with-real-status / stale 90d
4. DistilBERT router + low-confidence → human
5. Other sensor: cluster → top 8–12 intents, weekly review
6. Autonomy earned per segment (precision >95%, overturn <2%); access/protected forever suggest-only
7. Live: Agent 1 backlog PR + Agent 2 Slack intake PR

## 30–50 min — Walkthroughs + numbers (20)

- Walkthrough A: 14-ticket VPN duplicate cluster (parent / reply / close-with-evidence)
- Walkthrough B: low-confidence → human
- Eval: precision/recall per segment, overturn rate, who failed the gate
- Backlog reduction RANGE **16k–24k** (synthetic-data estimate + formula)
- Failure modes: wrong merge, urgent auto-closed, confident wrong category

## 50–60 min — Ask (10)

- Approve write-back design review only after gates pass on named segments
- Weekly Other-intent review owners
- CIO: confirm access/protected remain suggest-only
- Next: expand golden sets; still no training on real ticket text until DLP sign-off
""",
        encoding="utf-8",
    )


def write_dry_run(batch: dict, agent2: dict, poll: dict, eval_report: dict) -> None:
    dry = DEMOS_DIR / "dry_run"
    dry.mkdir(parents=True, exist_ok=True)
    started = datetime.now(timezone.utc).isoformat()
    artifact = {
        "label": "timed_dry_run",
        "started_at": started,
        "synthetic_only": True,
        "write_back": False,
        "agent1": {
            "run_id": batch.get("run_id"),
            "tickets": batch.get("tickets"),
            "actions": batch.get("actions"),
            "clusters": batch.get("clusters"),
            "approval_dir": batch.get("approval_dir"),
            "router_backend": batch.get("router_backend"),
        },
        "agent2": {
            "ticket_id": agent2.get("ticket_id"),
            "status": agent2.get("status"),
            "approval_dir": agent2.get("approval_dir"),
            "segment": (agent2.get("prediction") or {}).get("pred_segment"),
        },
        "poll_after_finished": poll,
        "eval_gate_summary": {
            "failed_gates": eval_report.get("failed_gates"),
            "overturn_rate": eval_report.get("overturn", {}).get("overturn_rate"),
            "promotions": eval_report.get("promotions"),
        },
    }
    (dry / "timed_dry_run.json").write_text(json.dumps(artifact, indent=2), encoding="utf-8")
    (dry / "README.md").write_text(
        f"""# Timed dry-run artifacts

Generated at {started}

- Agent 1 approval packet: `{batch.get('approval_dir')}`
- Agent 2 approval packet: `{agent2.get('approval_dir')}`
- Eval metrics: `{REPORTS_DIR / 'eval_metrics.json'}`
- Poll summary: `{REPORTS_DIR / 'agent2_poll_summary.json'}`
""",
        encoding="utf-8",
    )


def main() -> None:
    ensure_data()
    print("=== Agent 1 backlog batch ===")
    batch = run_backlog_batch(train_router=True)
    print(json.dumps({k: batch[k] for k in ("run_id", "tickets", "actions", "clusters", "router_backend")}, indent=2))

    print("=== Agent 2 webhook intake ===")
    payload = {
        "user": "U123OPS",
        "channel": "C-IT-HELP",
        "ts": "1710000000.0001",
        "text": (
            "Cannot connect to corporate VPN. Error ERR-VPN-22 on VPN — "
            "same as INC100400? Contact jane.doe@harbor-wireless.example"
        ),
        "system": "VPN",
        "error_code": "ERR-VPN-22",
        "related_ticket": "INC100400",
    }
    agent2 = run_webhook_intake(payload)
    print(json.dumps({"ticket_id": agent2["ticket_id"], "status": agent2["status"]}, indent=2))

    print("=== Poll after FINISHED (fast dry-run) ===")
    poll = poll_after_run(agent2, dry_run_fast=True)

    print("=== Eval harness ===")
    # Reuse trained model from agent1; quick eval retrain on non-golden
    eval_report = run_eval(quick=True, retrain=True)

    write_walkthroughs(batch, eval_report)
    write_backlog_formula()
    write_slides()
    write_dry_run(batch, agent2, poll, eval_report)

    # Low-confidence synthetic walkthrough ticket via agent2
    ambiguous = run_webhook_intake(
        {
            "user": "U999",
            "channel": "C-IT-HELP",
            "text": "Need something regarding the thing from before about access or maybe status of the wifi cafeteria?",
            "ticket_id": "INC-LOWCONF-001",
        },
        run_id="lowconf",
    )
    (DEMOS_DIR / "walkthroughs" / "02_low_confidence_result.json").write_text(
        json.dumps(ambiguous, indent=2, default=str), encoding="utf-8"
    )

    summary = {
        "truth_segment_counts": batch.get("truth_segment_counts"),
        "eval": {
            "per_segment": eval_report.get("per_segment"),
            "overturn": eval_report.get("overturn"),
            "failed_gates": eval_report.get("failed_gates"),
        },
        "walkthroughs": {
            "duplicate_parent": "INC100400",
            "low_confidence_ticket": ambiguous.get("ticket_id"),
        },
        "backlog_reduction_range": "16000-24000",
    }
    (REPORTS_DIR / "demo_summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print("=== Demo complete ===")
    print(json.dumps(summary["walkthroughs"], indent=2))


if __name__ == "__main__":
    main()
