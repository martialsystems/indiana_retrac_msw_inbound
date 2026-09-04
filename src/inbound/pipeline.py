# Copyright (c) 2026 Martial Systems LLC
"""Stage 0 fixture. Live fetch-or-stop. Two figures. MSW inbound last year vs pop/miles."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from inbound.claims import require_clean, require_paths_clean
from inbound.config import (
    GIBSON_LOCK,
    MSW_OUTBOUND_CITATION,
    MSW_OUTBOUND_LOCK,
    PARENT_CITATION,
    PARENT_LOCK,
    QUESTION,
    REPO_ROOT,
)
from inbound.errors import StageOrderError
from inbound.fetch import fetch_live
from inbound.figure import write_two
from inbound.fixture import build_fixture
from inbound.hosts import host_rows, top10_share
from inbound.skill import score
from inbound.split import assert_split
from inboundforge.gate import require_observed, require_two_answers
from inboundforge.observe import answers_averaged, observe

_ARRAY_KEYS = ("obs_ly", "pred_ly", "obs_bar", "pred_bar")


def _public_block(block: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in block.items() if k not in _ARRAY_KEYS}


def _jsonable(report: dict[str, Any]) -> dict[str, Any]:
    out = dict(report)
    if isinstance(out.get("holdout"), dict):
        out["holdout"] = _public_block(out["holdout"])
    if isinstance(out.get("confirm"), dict):
        out["confirm"] = _public_block(out["confirm"])
    return out


def _run(
    log_dir: Path,
    *,
    rows: list[dict[str, Any]],
    counties: dict[str, dict[str, Any]],
    facilities: dict[str, dict[str, Any]],
    fixture: bool,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    require_clean(QUESTION, source="question")
    fit = score(rows, counties=counties, facilities=facilities)
    if not fixture and fit["origin_pop_cancels"]:
        raise StageOrderError("inbound origin population canceled; the bar is wrong")
    assert_split(
        confirm_in_train=bool(fit["confirm_in_train"]),
        confirm_in_j=bool(fit["confirm_in_j"]),
        random_split=bool(fit["random_split"]),
    )
    readme_text = ""
    readme_path = REPO_ROOT / "README.md"
    if readme_path.is_file():
        readme_text = readme_path.read_text(encoding="utf-8")
    require_two_answers(
        answers_averaged=answers_averaged(
            fit["holdout"],
            bool(fit["last_year_beats_bar"]),
            str(fit["holdout"].get("cover") or "") + "\n" + readme_text,
        ),
        thread_id="two_mem",
    )
    locked_live = (REPO_ROOT / "logs" / "in_live").resolve()
    already = (locked_live / "stage_c_report.json").is_file()
    overwrite = (not fixture) and log_dir.resolve() == locked_live and already
    mem_live = {
        "holdout": fit["holdout"],
        "last_year_beats_bar": fit["last_year_beats_bar"],
        "parent_lock": PARENT_LOCK,
        "msw_outbound_lock": MSW_OUTBOUND_LOCK,
        "gibson_lock": GIBSON_LOCK,
    }
    obs = observe(
        REPO_ROOT,
        live=mem_live,
        fixture=fixture,
        overwrite_frozen_sheet=overwrite,
    )
    if overwrite:
        raise StageOrderError("refusing to overwrite frozen logs/in_live")
    require_observed(obs, fixture=fixture, thread_id="run")
    paths = write_two(log_dir, fit=fit, live=not fixture)
    log_dir.mkdir(parents=True, exist_ok=True)
    report: dict[str, Any] = {
        "stage": "0" if fixture else "C",
        "fixture": fixture,
        "question": QUESTION,
        "contestant": "last_year",
        "bar": "mileage_plus_population",
        "lead_ton_col": "Municipal Solid Waste",
        "ridge": False,
        "hgb": False,
        "sklearn_contestant": False,
        "live_retrac_login": False,
        "winter_page_hero": False,
        "xlsx_ok": True,
        "coords_ok": True,
        "units": {"skill": "rmse_tons"},
        "figures": paths,
        "parent_lock": PARENT_LOCK,
        "parent_citation": PARENT_CITATION,
        "msw_outbound_lock": MSW_OUTBOUND_LOCK,
        "msw_outbound_citation": MSW_OUTBOUND_CITATION,
        "gibson_lock": GIBSON_LOCK,
        **{k: fit[k] for k in (
            "n_rows",
            "n_train",
            "n_holdout",
            "n_confirm",
            "n_origins_i",
            "n_facilities_j",
            "n_holdout_only_facilities",
            "n_holdout_only_origins",
            "n_gis",
            "n_centroid",
            "holdout",
            "confirm",
            "confirm_in_train",
            "confirm_in_j",
            "random_split",
            "train_years",
            "holdout_years",
            "confirm_years",
            "origin_pop_cancels",
            "last_year_beats_bar",
        )},
    }
    if extra:
        report.update(extra)
    payload = _jsonable(report)
    require_clean(json.dumps(payload, default=str), source="report")
    dest = log_dir / ("stage0_report.json" if fixture else "stage_c_report.json")
    dest.write_text(json.dumps(payload, indent=2, default=str) + "\n", encoding="utf-8")
    if not fixture:
        hosts = payload.get("inbound_hosts") or []
        (log_dir / "inbound_hosts.json").write_text(json.dumps(hosts, indent=2) + "\n", encoding="utf-8")
    readme = REPO_ROOT / "README.md"
    require_paths_clean([readme, dest] if readme.is_file() else [dest])
    return report


def stage0_fixture(log_dir: Path) -> dict[str, Any]:
    rows, counties, facilities = build_fixture()
    return _run(log_dir, rows=rows, counties=counties, facilities=facilities, fixture=True)


def run_live(log_dir: Path, *, cache_dir: Path) -> dict[str, Any]:
    rows, counties, facilities, meta = fetch_live(cache_dir=cache_dir)
    catalog = meta.pop("gis_catalog", {})
    fit_preview = score(rows, counties=counties, facilities=facilities)
    hosts = host_rows(fit_preview["holdout"]["by_facility"], gis_catalog=catalog, n=10)
    extra = {
        "fetch_meta": {
            k: v
            for k, v in meta.items()
            if k not in ("origin_2024_type_tons", "origin_2024_facilities")
        },
        "msw_share_holdout": meta["msw_share_holdout"],
        "holdout_msw_tons": meta["holdout_msw_tons"],
        "holdout_pooled_tons": meta["holdout_pooled_tons"],
        "inbound_hosts": hosts,
        "top10_share": top10_share(fit_preview["holdout"]["by_facility"]),
    }
    return _run(
        log_dir,
        rows=rows,
        counties=counties,
        facilities=facilities,
        fixture=False,
        extra=extra,
    )
