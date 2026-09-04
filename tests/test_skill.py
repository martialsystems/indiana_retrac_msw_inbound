# Copyright (c) 2026 Martial Systems LLC

from inbound.fixture import build_fixture
from inbound.skill import score


def test_inbound_pop_does_not_cancel_and_fixture_beats() -> None:
    rows, counties, facilities = build_fixture()
    fit = score(rows, counties=counties, facilities=facilities)
    assert fit["origin_pop_cancels"] is False
    assert fit["last_year_beats_bar"] is True
    assert fit["n_origins_i"] == 2
    assert fit["n_holdout_only_origins"] == 1
    hold = fit["holdout"]
    assert hold["facility_total"]["bar_rmse"] == 0.0
    assert hold["n_new_origin_bar0"] == 4
    assert hold["last_year"]["rmse_tons"] < hold["bar"]["rmse_tons"]
    doubled = {k: {**v, "pop_2020": v["pop_2020"] * 10} for k, v in counties.items()}
    fit2 = score(rows, counties=doubled, facilities=facilities)
    # Uniform scale of every origin pop still cancels; mixed pops were the test.
    assert abs(fit["holdout"]["bar"]["rmse_tons"] - fit2["holdout"]["bar"]["rmse_tons"]) < 1e-9
    alpha_only = {k: dict(v) for k, v in counties.items()}
    alpha_only["alpha"]["pop_2020"] = 1
    alpha_only["beta"]["pop_2020"] = 1_000_000
    fit3 = score(rows, counties=alpha_only, facilities=facilities)
    assert abs(fit["holdout"]["bar"]["rmse_tons"] - fit3["holdout"]["bar"]["rmse_tons"]) > 1e-6
