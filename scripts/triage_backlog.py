#!/usr/bin/env python3
"""Agent 1 — scheduled backlog batch triage.

Alex-confirmed v1 pilot: 500 tickets / nightly. Reverse with --reverse BATCH-ID.
Use --limit for smaller demo / dry-run batches.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.triage_engine import new_batch_id, reverse_batch, triage_frame  # noqa: E402
from src.common.config import DATA_DIR  # noqa: E402

# Alex-confirmed v1 pilot (2026-12-15): 500 / nightly
CONFIRMED_BATCH_SIZE = 500


def select_slice(df: pd.DataFrame, *, limit: int, offset: int = 0) -> pd.DataFrame:
    """Oldest-first fixed slice for backlog burn-down."""
    ordered = df.sort_values("created_at", ascending=True)
    return ordered.iloc[offset : offset + limit].copy()


def main() -> None:
    ap = argparse.ArgumentParser(description="Agent 1 backlog batch triage")
    ap.add_argument(
        "--limit",
        type=int,
        default=CONFIRMED_BATCH_SIZE,
        help="Fixed batch size (confirmed pilot default 500)",
    )
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--tickets", type=Path, default=DATA_DIR / "tickets.csv")
    ap.add_argument("--batch-id", type=str, default="")
    ap.add_argument("--reverse", type=str, default="", help="Reverse an existing batch_id only")
    ap.add_argument("--train-router", action="store_true")
    args = ap.parse_args()

    if args.reverse:
        result = reverse_batch(args.reverse)
        print(json.dumps(result, indent=2))
        return

    df = pd.read_csv(args.tickets)
    slice_df = select_slice(df, limit=args.limit, offset=args.offset)
    if slice_df.empty:
        print(json.dumps({"error": "empty_slice", "offset": args.offset, "limit": args.limit}))
        sys.exit(1)

    batch_id = args.batch_id or new_batch_id("BATCH")
    result = triage_frame(
        slice_df,
        batch_id=batch_id,
        agent="agent1",
        train_router=args.train_router,
        intake_source=str(args.tickets),
    )
    # Drop non-serializable
    out = {k: v for k, v in result.items() if k not in ("work", "actions_list")}
    out["pilot_note"] = (
        f"Confirmed pilot size={CONFIRMED_BATCH_SIZE}/nightly; this run used limit={args.limit}"
    )
    out["auto_merge"] = False
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
