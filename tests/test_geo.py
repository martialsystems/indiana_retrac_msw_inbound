# Copyright (c) 2026 Martial Systems LLC

from pathlib import Path

import pytest

from inbound.errors import FetchError
from inbound.geo import load_crs_sidecar, miles, require_lonlat_crs


def test_miles_zero_and_known() -> None:
    assert miles(40.0, -86.0, 40.0, -86.0) == 0.0
    d = miles(39.7683, -86.1581, 41.6764, -86.2500)
    assert 120 < d < 140


def test_missing_crs_refused(tmp_path: Path) -> None:
    with pytest.raises(FetchError, match="missing CRS sidecar"):
        load_crs_sidecar(tmp_path / "crs.json")
    with pytest.raises(FetchError, match="refused CRS"):
        require_lonlat_crs("EPSG:3857")
