# Copyright (c) 2026 Martial Systems LLC

from datetime import date
from pathlib import Path

import pytest

from inbound.config import ALL_TON_COLS, LEAD_TON_COL, XLSX_SHA256
from inbound.errors import FetchError
from inbound.fetch import fetch_live
from inbound.xlsx import parse_received


def test_empty_xlsx_stops(tmp_path: Path) -> None:
    (tmp_path / "reporting_sw_quarterly_report_2025.xlsx").write_bytes(b"")
    (tmp_path / "facilities.geojson").write_text('{"type":"FeatureCollection","features":[]}\n', encoding="utf-8")
    (tmp_path / "indiana_counties.json").write_text("[]\n", encoding="utf-8")
    with pytest.raises(FetchError, match="empty IDEM quarterly XLSX"):
        fetch_live(cache_dir=tmp_path)


def test_unmatched_origin_stops(tmp_path: Path) -> None:
    import openpyxl

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Start Date", "ID Number", "Facility Name", "Origin State", "Origin County", *ALL_TON_COLS])
    ws.append([date(2021, 1, 1), "01-01", "North Fill", "Indiana", "NotACounty", *([1] * len(ALL_TON_COLS))])
    path = tmp_path / "tiny.xlsx"
    wb.save(path)
    counties = {"alpha": {"name": "Alpha", "lat": 41.0, "lon": -86.0, "pop_2020": 1, "fips": "18001", "key": "alpha"}}
    with pytest.raises(FetchError, match="unmatched origin counties"):
        parse_received(path, counties=counties)


def test_lead_is_msw_only(tmp_path: Path) -> None:
    import openpyxl

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Start Date", "ID Number", "Facility Name", "Origin State", "Origin County", *ALL_TON_COLS])
    inbound = [0.0] * len(ALL_TON_COLS)
    inbound[ALL_TON_COLS.index(LEAD_TON_COL)] = 10.0
    ash = [0.0] * len(ALL_TON_COLS)
    ash[ALL_TON_COLS.index("Coal Ash")] = 99.0
    ws.append([date(2021, 1, 1), "01-01", "North Fill", "Indiana", "Alpha", *inbound])
    ws.append([date(2021, 1, 1), "02-01", "Ash Fill", "Indiana", "Alpha", *ash])
    path = tmp_path / "tiny.xlsx"
    wb.save(path)
    counties = {"alpha": {"name": "Alpha", "lat": 41.0, "lon": -86.0, "pop_2020": 1, "fips": "18001", "key": "alpha"}}
    rows, stats = parse_received(path, counties=counties)
    assert len(rows) == 1
    assert rows[0]["facility_id"] == "01-01"
    assert rows[0]["tons"] == 10.0
    assert stats["type_totals_tons"]["Coal Ash"] == 99.0
    assert stats["type_totals_tons"][LEAD_TON_COL] == 10.0
    assert stats["n_zero_msw_source_rows"] == 1


def test_locked_xlsx_sha() -> None:
    from hashlib import sha256

    raw = Path(__file__).resolve().parents[1] / "data" / "raw" / "reporting_sw_quarterly_report_2025.xlsx"
    assert sha256(raw.read_bytes()).hexdigest() == XLSX_SHA256
