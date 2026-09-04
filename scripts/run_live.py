#!/usr/bin/env python3
# Copyright (c) 2026 Martial Systems LLC
"""Live IDEM quarterly XLSX, MSW column only. Empty cores stop. Stage 0 first."""

from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO), str(REPO / "src")]

from inbound.errors import FetchError, StageOrderError  # noqa: E402
from inbound.pipeline import run_live  # noqa: E402


def main() -> int:
    dest = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "logs" / "in_live"
    cache = Path(sys.argv[2]) if len(sys.argv) > 2 else REPO / "data" / "raw"
    try:
        report = run_live(dest, cache_dir=cache)
    except (FetchError, StageOrderError) as exc:
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "fetch_stop.txt").write_text(str(exc) + "\n", encoding="utf-8")
        print(exc)
        return 2
    print(report["question"])
    hold = report["holdout"]
    print(
        "last-year RMSE",
        round(hold["last_year"]["rmse_tons"], 3),
        "bar",
        round(hold["bar"]["rmse_tons"], 3),
        "beats",
        report["last_year_beats_bar"],
    )
    print(
        "facility-total last-year RMSE",
        hold["facility_total"]["last_year_rmse"],
        "bar",
        hold["facility_total"]["bar_rmse"],
    )
    print("top10 share", report.get("top10_share"), "pop_cancels", report.get("origin_pop_cancels"))
    print("n_i", report["n_origins_i"], "n_j", report["n_facilities_j"], "n_holdout", report["n_holdout"])
    print(report["figures"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
