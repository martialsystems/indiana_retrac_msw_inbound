# Copyright (c) 2026 Martial Systems LLC

from pathlib import Path

import pytest

from inbound.config import QUESTION
from inbound.errors import FigureCapError, StageOrderError
from inbound.figure import _cap
from inbound.pipeline import stage0_fixture

REPO = Path(__file__).resolve().parents[1]


def test_fixture_two_figures(tmp_path: Path) -> None:
    report = stage0_fixture(tmp_path)
    assert report["question"] == QUESTION
    assert report["figures"] == ["scatter.png", "rmse_bars.png"]
    assert (tmp_path / "scatter.png").is_file()
    assert (tmp_path / "rmse_bars.png").is_file()
    assert report["contestant"] == "last_year"
    assert report["lead_ton_col"] == "Municipal Solid Waste"
    assert report["confirm_in_train"] is False
    assert report["confirm_in_j"] is False
    assert report["origin_pop_cancels"] is False
    assert report["last_year_beats_bar"] is True
    hold = report["holdout"]
    assert hold["last_year"]["rmse_tons"] < hold["bar"]["rmse_tons"]
    assert hold["facility_total"]["bar_rmse"] == 0.0
    assert hold["n_last_year"] < hold["n_cells"]
    assert (tmp_path / "stage0_report.json").is_file()


def test_live_holdout_split() -> None:
    import json

    path = REPO / "logs" / "in_live" / "stage_c_report.json"
    live = json.loads(path.read_text(encoding="utf-8"))
    assert live["contestant"] == "last_year"
    assert live["lead_ton_col"] == "Municipal Solid Waste"
    assert live["origin_pop_cancels"] is False
    assert live["confirm_in_j"] is False
    assert live["holdout_years"] == [2024]
    assert live["n_origins_i"] >= 80
    assert live["n_facilities_j"] == 108
    hold = live["holdout"]
    assert hold["facility_total"]["bar_rmse"] == 0.0
    assert live["last_year_beats_bar"] == (hold["last_year"]["rmse_tons"] < hold["bar"]["rmse_tons"])
    assert live["figures"] == ["scatter.png", "rmse_bars.png"]
    assert live["parent_lock"] == "5800fc3"
    assert live["msw_outbound_lock"] == "19ac5fa"
    assert live["gibson_lock"] == "c89de5b"
    assert len(live["inbound_hosts"]) == 10
    assert 0.4 < live["msw_share_holdout"] < 0.6


def test_third_figure_refused() -> None:
    try:
        _cap(3)
        raise AssertionError("cap allowed 3")
    except FigureCapError:
        pass


def test_overwrite_frozen_live_blocked() -> None:
    from inbound.pipeline import run_live

    with pytest.raises(StageOrderError, match="overwrite"):
        run_live(REPO / "logs" / "in_live", cache_dir=REPO / "data" / "raw")
