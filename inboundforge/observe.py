# Copyright (c) 2026 Martial Systems LLC
"""Read the research surfaces. GraphForge consumes the flags, not the RMSE theater."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from inbound.claims import scan_text
from inbound.config import (
    MSW_OUTBOUND_CITATION,
    MSW_OUTBOUND_LOCK,
    PARENT_CITATION,
    PARENT_LOCK,
    REPO_ROOT,
)
from inbound.qty import fmt_qty

_CLAIM_FLAGS = (
    "casualty",
    "climate_attr",
    "pop_at_risk",
    "logistics_opt",
    "truck_routing",
    "next_year_forecast",
)

_MSW_BITS = (
    "cell-by-cell assignment",
    "facility-quarter totals",
    "Restricted Waste Site Type I",
    "This object is MSW",
)


def answers_averaged(hold: dict[str, Any], beats: bool, prose: str) -> bool:
    ly = hold.get("last_year") or {}
    bar = hold.get("bar") or {}
    try:
        ly_rmse = float(ly["rmse_tons"])
        bar_rmse = float(bar["rmse_tons"])
    except (KeyError, TypeError, ValueError):
        return True
    cell_win = ly_rmse < bar_rmse
    if bool(beats) != cell_win:
        return True
    if hold.get("overall_rmse") is not None or hold.get("average_rmse") is not None:
        return True
    ot = hold.get("facility_total") or hold.get("origin_total") or {}
    if "bar_rmse" in ot and float(ot["bar_rmse"]) != 0.0:
        return True
    if not (prose or "").strip():
        return False
    if "Do not average" not in prose:
        return True
    if "wins" in prose and "loses" not in prose and "lose" not in prose:
        if cell_win:
            return True
    return False


def parent_restamped(text: str, live: dict[str, Any] | None) -> bool:
    if not (text or "").strip():
        return False
    if PARENT_LOCK not in text:
        return True
    cite = PARENT_CITATION
    if fmt_qty(cite["intersection_last_year_rmse"], ndigits=1) not in text:
        return True
    if fmt_qty(cite["intersection_bar_rmse"], ndigits=1) not in text:
        return True
    if live is not None and str(live.get("parent_lock") or "") not in ("", PARENT_LOCK):
        return True
    if MSW_OUTBOUND_LOCK not in text:
        return True
    msw = MSW_OUTBOUND_CITATION
    if fmt_qty(msw["intersection_last_year_rmse"], ndigits=1) not in text:
        return True
    return False


def msw_missing(text: str) -> bool:
    body = text or ""
    if not body.strip():
        return True
    return any(bit not in body for bit in _MSW_BITS)


def claim_flags(*texts: str) -> dict[str, bool]:
    hits: set[str] = set()
    for text in texts:
        hits.update(scan_text(text or ""))
    return {k: k in hits for k in _CLAIM_FLAGS}


def load_live(repo: Path) -> dict[str, Any] | None:
    path = repo / "logs" / "in_live" / "stage_c_report.json"
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def observe(
    repo: Path | None = None,
    *,
    live: dict[str, Any] | None = None,
    fixture: bool = False,
    overwrite_frozen_sheet: bool = False,
    stage0_ok: bool | None = None,
) -> dict[str, Any]:
    root = repo or REPO_ROOT
    readme_path = root / "README.md"
    readme = readme_path.read_text(encoding="utf-8") if readme_path.is_file() else ""
    frozen = live if live is not None else load_live(root)
    hold = (frozen or {}).get("holdout") or {}
    cover = str(hold.get("cover") or "")
    prose = cover + "\n" + readme
    stage0 = root / "logs" / "stage0_fixture" / "stage0_report.json"
    flags = {
        "stage0_ok": stage0.is_file() if stage0_ok is None else bool(stage0_ok),
        "answers_averaged": answers_averaged(
            hold,
            bool((frozen or {}).get("last_year_beats_bar")),
            prose,
        )
        if hold
        else (not fixture),
        "msw_missing": msw_missing(readme),
        "parent_restamped": parent_restamped(readme, frozen),
        "overwrite_frozen_sheet": bool(overwrite_frozen_sheet),
        "parent_lock": PARENT_LOCK,
        "readme_present": bool(readme.strip()),
    }
    flags.update(claim_flags(readme, cover))
    return flags
