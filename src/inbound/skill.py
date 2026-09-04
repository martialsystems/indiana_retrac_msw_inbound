# Copyright (c) 2026 Martial Systems LLC
"""RMSE tons. Last year vs inbound mileage-plus-population. Origin pop does not cancel."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

import numpy as np

from inbound.config import MILE_EPS
from inbound.geo import miles
from inbound.split import CONFIRM, HOLDOUT, TRAIN, role


def _rmse(err: np.ndarray) -> float:
    if err.size == 0:
        return float("nan")
    return float(np.sqrt(np.mean(np.square(err))))


def _mae(err: np.ndarray) -> float:
    if err.size == 0:
        return float("nan")
    return float(np.mean(np.abs(err)))


def _finite(x: float) -> bool:
    return bool(np.isfinite(x))


def score(
    rows: list[dict[str, Any]],
    *,
    counties: dict[str, dict[str, Any]],
    facilities: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    train = [r for r in rows if role(r["year"]) == TRAIN]
    hold = [r for r in rows if role(r["year"]) == HOLDOUT]
    confirm = [r for r in rows if role(r["year"]) == CONFIRM]
    origin_i = {r["origin_key"] for r in train}
    fac_f = {r["facility_id"] for r in train}
    confirm_in_train = any(role(r["year"]) == CONFIRM for r in train)
    confirm_in_j = confirm_in_train

    weights: dict[tuple[str, str], float] = {}
    miles_w: dict[tuple[str, str], float] = {}
    for ok in origin_i:
        oc = counties[ok]
        for fid in fac_f:
            fac = facilities.get(fid)
            if fac is None:
                continue
            d = miles(oc["lat"], oc["lon"], fac["lat"], fac["lon"])
            weights[(ok, fid)] = float(oc["pop_2020"]) / (d + MILE_EPS)
            miles_w[(ok, fid)] = 1.0 / (d + MILE_EPS)
    denom: dict[str, float] = defaultdict(float)
    miles_den: dict[str, float] = defaultdict(float)
    for (ok, fid), w in weights.items():
        denom[fid] += w
        miles_den[fid] += miles_w[(ok, fid)]

    origin_pop_cancels = True
    for key, w in weights.items():
        ok, fid = key
        den_p = denom.get(fid) or 0.0
        den_m = miles_den.get(fid) or 0.0
        share_p = (w / den_p) if den_p else 0.0
        share_m = (miles_w[key] / den_m) if den_m else 0.0
        if abs(share_p - share_m) > 1e-12:
            origin_pop_cancels = False
            break

    by_cell: dict[tuple[str, str, int, int], float] = {}
    fac_tot: dict[tuple[str, int, int], float] = defaultdict(float)
    for r in rows:
        by_cell[(r["origin_key"], r["facility_id"], r["year"], r["quarter"])] = r["tons"]
        fac_tot[(r["facility_id"], r["year"], r["quarter"])] += r["tons"]

    def _block(subset: list[dict[str, Any]]) -> dict[str, Any]:
        obs_ly: list[float] = []
        pred_ly: list[float] = []
        obs_bar_ix: list[float] = []
        pred_bar_ix: list[float] = []
        obs_bar: list[float] = []
        pred_bar: list[float] = []
        fac_obs: list[float] = []
        fac_ly: list[float] = []
        by_fac: dict[str, dict[str, list[float]]] = defaultdict(
            lambda: {"ly": [], "bar": [], "bar_all": []}
        )
        n_skip_ly = 0
        n_new_origin_bar0 = 0
        for r in subset:
            obs = float(r["tons"])
            prev = by_cell.get((r["origin_key"], r["facility_id"], r["year"] - 1, r["quarter"]))
            t_jq = fac_tot[(r["facility_id"], r["year"], r["quarter"])]
            w = weights.get((r["origin_key"], r["facility_id"]), 0.0)
            den = denom.get(r["facility_id"]) or 0.0
            bar = (t_jq * w / den) if den else 0.0
            if r["origin_key"] not in origin_i:
                n_new_origin_bar0 += 1
            obs_bar.append(obs)
            pred_bar.append(bar)
            by_fac[r["facility_id"]]["bar_all"].append(obs - bar)
            if prev is None:
                n_skip_ly += 1
                continue
            obs_ly.append(obs)
            pred_ly.append(float(prev))
            obs_bar_ix.append(obs)
            pred_bar_ix.append(bar)
            by_fac[r["facility_id"]]["ly"].append(obs - float(prev))
            by_fac[r["facility_id"]]["bar"].append(obs - bar)

        seen_fq: set[tuple[str, int, int]] = set()
        for r in subset:
            key = (r["facility_id"], r["year"], r["quarter"])
            if key in seen_fq:
                continue
            seen_fq.add(key)
            tot = fac_tot[key]
            prev_tot = fac_tot.get((r["facility_id"], r["year"] - 1, r["quarter"]))
            fac_obs.append(tot)
            fac_ly.append(float(prev_tot) if prev_tot is not None else float("nan"))

        ly_err = np.array(obs_ly, dtype=float) - np.array(pred_ly, dtype=float) if obs_ly else np.array([])
        bar_ix_err = (
            np.array(obs_bar_ix, dtype=float) - np.array(pred_bar_ix, dtype=float) if obs_bar_ix else np.array([])
        )
        bar_err = np.array(obs_bar, dtype=float) - np.array(pred_bar, dtype=float) if obs_bar else np.array([])
        f_obs = np.array(fac_obs, dtype=float)
        f_ly = np.array(fac_ly, dtype=float)
        mask = np.isfinite(f_ly) if f_ly.size else np.array([], dtype=bool)
        facility_rows = []
        for fid, rec in facilities.items():
            ly = np.array(by_fac[fid]["ly"], dtype=float) if by_fac[fid]["ly"] else np.array([])
            br = np.array(by_fac[fid]["bar"], dtype=float) if by_fac[fid]["bar"] else np.array([])
            br_all = np.array(by_fac[fid]["bar_all"], dtype=float) if by_fac[fid]["bar_all"] else np.array([])
            if ly.size == 0 and br_all.size == 0:
                continue
            facility_rows.append(
                {
                    "facility_id": fid,
                    "facility": rec.get("name") or fid,
                    "how": rec.get("how") or "",
                    "last_year_rmse": _rmse(ly) if ly.size else None,
                    "bar_rmse": _rmse(br) if br.size else None,
                    "bar_all_rmse": _rmse(br_all) if br_all.size else None,
                    "n_ly": int(ly.size),
                    "n_bar": int(br.size),
                    "n_bar_all": int(br_all.size),
                    "holdout_tons": float(sum(r["tons"] for r in subset if r["facility_id"] == fid)),
                }
            )
        facility_rows.sort(key=lambda r: -r["holdout_tons"])
        ly_rmse = _rmse(ly_err)
        bar_ix_rmse = _rmse(bar_ix_err)
        bar_all_rmse = _rmse(bar_err)
        return {
            "n_cells": len(subset),
            "n_last_year": int(ly_err.size),
            "n_skip_last_year": n_skip_ly,
            "n_new_origin_bar0": n_new_origin_bar0,
            "last_year": {"rmse_tons": ly_rmse, "mae_tons": _mae(ly_err)},
            "bar": {"rmse_tons": bar_ix_rmse, "mae_tons": _mae(bar_ix_err)},
            "bar_all": {"rmse_tons": bar_all_rmse, "mae_tons": _mae(bar_err), "n": int(bar_err.size)},
            "facility_total": {
                "last_year_rmse": _rmse(f_obs[mask] - f_ly[mask]) if mask.size and mask.any() else None,
                "bar_rmse": 0.0,
                "n": int(mask.sum()) if mask.size else 0,
            },
            "last_year_beats_bar": bool(_finite(ly_rmse) and _finite(bar_ix_rmse) and ly_rmse < bar_ix_rmse),
            "by_facility": facility_rows,
            "obs_ly": obs_ly,
            "pred_ly": pred_ly,
            "obs_bar": obs_bar_ix,
            "pred_bar": pred_bar_ix,
        }

    hold_s = _block(hold)
    conf_s = _block(confirm)
    hold_ids = {r["facility_id"] for r in hold}
    hold_origins = {r["origin_key"] for r in hold}
    return {
        "n_rows": len(rows),
        "n_train": len(train),
        "n_holdout": len(hold),
        "n_confirm": len(confirm),
        "n_origins_i": len(origin_i),
        "n_facilities_j": len(fac_f),
        "n_holdout_only_facilities": len(hold_ids - fac_f),
        "n_holdout_only_origins": len(hold_origins - origin_i),
        "n_gis": sum(1 for f in facilities.values() if f.get("how") == "gis"),
        "n_centroid": sum(1 for f in facilities.values() if f.get("how") == "county_centroid"),
        "holdout": hold_s,
        "confirm": conf_s,
        "confirm_in_train": confirm_in_train,
        "confirm_in_j": confirm_in_j,
        "random_split": False,
        "train_years": [2021, 2022, 2023],
        "holdout_years": [2024],
        "confirm_years": [2025],
        "origin_pop_cancels": origin_pop_cancels,
        "last_year_beats_bar": hold_s["last_year_beats_bar"],
    }
