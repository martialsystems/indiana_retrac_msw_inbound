# Copyright (c) 2026 Martial Systems LLC
"""One plant, two train origins, planted inbound persistence. 2024-only origin gets bar 0."""

from __future__ import annotations

from typing import Any


def build_fixture() -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    counties = {
        "alpha": {"name": "Alpha", "lat": 41.0, "lon": -86.0, "pop_2020": 10000, "fips": "18001", "key": "alpha"},
        "beta": {"name": "Beta", "lat": 39.5, "lon": -87.2, "pop_2020": 50000, "fips": "18003", "key": "beta"},
        "gamma": {"name": "Gamma", "lat": 40.2, "lon": -86.5, "pop_2020": 8000, "fips": "18005", "key": "gamma"},
    }
    facilities = {
        "01-01": {"lat": 41.02, "lon": -86.02, "how": "gis", "name": "North Gate"},
    }
    rows: list[dict[str, Any]] = []
    plant = "01-01"
    # Train + holdout + confirm for alpha (near, small pop) and beta (far, large pop).
    # 2024 copies 2023 so last year wins the intersection.
    for year in (2021, 2022, 2023, 2024, 2025):
        for q in (1, 2, 3, 4):
            rows.append(
                {
                    "origin_key": "alpha",
                    "origin_name": "Alpha",
                    "facility_id": plant,
                    "facility_name": "North Gate",
                    "year": year,
                    "quarter": q,
                    "tons": 80.0,
                }
            )
            rows.append(
                {
                    "origin_key": "beta",
                    "origin_name": "Beta",
                    "facility_id": plant,
                    "facility_name": "North Gate",
                    "year": year,
                    "quarter": q,
                    "tons": 20.0,
                }
            )
    # 2024-only origin. Not in I. Bar mass 0. Last year sits out.
    for q in (1, 2, 3, 4):
        rows.append(
            {
                "origin_key": "gamma",
                "origin_name": "Gamma",
                "facility_id": plant,
                "facility_name": "North Gate",
                "year": 2024,
                "quarter": q,
                "tons": 15.0,
            }
        )
    return rows, counties, facilities
