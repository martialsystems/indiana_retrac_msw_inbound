# Copyright (c) 2026 Martial Systems LLC
"""Largest inbound hosts. One table, not a fifth contestant."""

from __future__ import annotations

from typing import Any


def top10_share(rows: list[dict[str, Any]]) -> float:
    if not rows:
        return 0.0
    total = float(sum(float(r.get("holdout_tons") or 0.0) for r in rows))
    if total <= 0.0:
        return 0.0
    top = rows[:10]
    return float(sum(float(r.get("holdout_tons") or 0.0) for r in top)) / total


def host_rows(
    by_facility: list[dict[str, Any]],
    *,
    gis_catalog: dict[str, dict[str, str]],
    n: int = 10,
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for rec in by_facility[:n]:
        fid = str(rec["facility_id"])
        gis = gis_catalog.get(fid) or {}
        out.append(
            {
                "facility_id": fid,
                "facility": rec.get("facility") or fid,
                "gis_type": str(gis.get("facility_type") or ""),
                "gis_name": str(gis.get("name") or ""),
                "how": rec.get("how") or "",
                "holdout_tons": float(rec.get("holdout_tons") or 0.0),
                "last_year_rmse": rec.get("last_year_rmse"),
                "bar_rmse": rec.get("bar_rmse"),
                "n_ly": int(rec.get("n_ly") or 0),
            }
        )
    return out
