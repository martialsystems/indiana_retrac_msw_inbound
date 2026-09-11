# Copyright (c) 2026 Martial Systems LLC
"""Locked MSW inbound last year vs origin-pop / miles."""

from __future__ import annotations

from pathlib import Path

from inbound.qty import fmt_qty

QUESTION = (
    "For municipal solid waste received at Indiana facilities, does last year’s "
    "same-origin, same-quarter inbound mix beat a mileage-plus-population split "
    "of this facility’s observed quarterly MSW total on held-out 2024?"
)
USER_AGENT = "MartialSystemsResearch/indiana_retrac_msw_inbound"
MAX_FIGURES = 2
MILE_EPS = 1.0
EARTH_MI = 3958.7613
REQUIRED_CRS = "EPSG:4326"

TRAIN_YEARS = (2021, 2022, 2023)
HOLDOUT_YEARS = (2024,)
CONFIRM_YEARS = (2025,)

LEAD_TON_COL = "Municipal Solid Waste"
ALL_TON_COLS = (
    "Municipal Solid Waste",
    "Construction/Demolition",
    "Foundry",
    "Coal Ash",
    "Flue Gas Desulfurization Waste",
    "Other Non-Municipal",
    "Alternate Daily Cover/Reuse",
)
TON_COLS = ALL_TON_COLS

IDEM_XLSX_URL = "https://www.in.gov/idem/waste/files/reporting_sw_quarterly_report_2025.xlsx"
GIS_URL = (
    "https://gisdata.in.gov/server/rest/services/Hosted/"
    "Authorized_Operating_Solid_Waste_Facilities/FeatureServer/2120/query"
    "?where=1%3D1&outFields=sw_program_id,facility_name,county,facility_type"
    "&returnGeometry=true&outSR=4326&f=geojson"
)
RETRAC_LOGIN = "https://app.re-trac.com/"
XLSX_SHA256 = "e4a8ece1b09c478498b9d55454b1700fbc2856ae2c30280d2e532777a94f2023"

REPO_ROOT = Path(__file__).resolve().parents[2]
INDEX_GIST = "https://gist.github.com/martialsystems/66b896b0a4a0b8cba2b478aef64312f3"
LANE_GIST = "https://gist.github.com/martialsystems/1b6d686320adea674727af588e77bf80"
PARENT_REPO = "https://github.com/martialsystems/indiana_retrac_last_year"
PARENT_LOCK = "5800fc3"
GIBSON_REPO = "https://github.com/martialsystems/indiana_retrac_gibson_origin"
GIBSON_LOCK = "c89de5b"
MSW_OUTBOUND_REPO = "https://github.com/martialsystems/indiana_retrac_msw_only"
MSW_OUTBOUND_LOCK = "19ac5fa"
SHEET_LOCK = "e02bbec"

PARENT_CITATION = {
    "sha": PARENT_LOCK,
    "repo": PARENT_REPO,
    "intersection_last_year_rmse": 6504.7,
    "intersection_bar_rmse": 16633.0,
    "n_intersection": 4370,
    "origin_total_last_year_rmse": 23313.3,
    "origin_total_bar_rmse": 0.0,
}
MSW_OUTBOUND_CITATION = {
    "sha": MSW_OUTBOUND_LOCK,
    "repo": MSW_OUTBOUND_REPO,
    "intersection_last_year_rmse": 3151.5,
    "intersection_bar_rmse": 10144.3,
    "n_intersection": 2572,
    "n_facilities_j": 108,
}

LIVE_SCATTER_SUBTITLE = (
    "Holdout inbound MSW tons. Last year vs mileage-plus-population. Tons of error, not a landfill siting."
)
LIVE_BARS_SUBTITLE = (
    "Two answers. Do not average. Cell assignment RMSE is last year vs mileage-plus-population. "
    "Facility-quarter total RMSE is last year vs the bar, which is 0 by construction."
)
FIXTURE_SCATTER_SUBTITLE = "Fixture planted last-year inbound persistence. Does not rescue live."
FIXTURE_BARS_SUBTITLE = "Fixture RMSE. Does not rescue live."


def three_sentences(
    *,
    beats: bool,
    ly: float,
    bar: float,
    n: int,
    fac_ly: float,
    top10_share_pct: float,
) -> tuple[str, str, str]:
    s1 = (
        f"Last year wins the cell-by-cell assignment: last-year RMSE "
        f"{fmt_qty(ly, ndigits=1)} vs bar {fmt_qty(bar, ndigits=1)} on {fmt_qty(n)} cells."
        if beats
        else (
            f"Last year loses the cell-by-cell assignment: last-year RMSE "
            f"{fmt_qty(ly, ndigits=1)} vs bar {fmt_qty(bar, ndigits=1)} on {fmt_qty(n)} cells."
        )
    )
    s2 = (
        f"Last year loses the facility-quarter totals (RMSE {fmt_qty(fac_ly, ndigits=1)} "
        "vs 0.0). The bar is handed this year’s gate total."
    )
    s3 = (
        f"The top 10 facilities took {top10_share_pct:.1f}% of 2024 MSW inbound. "
        "This object is MSW, not Restricted Waste Site Type I."
    )
    return (s1, s2, s3)
