# Copyright (c) 2026 Martial Systems LLC
"""README lock: question first, three sentences, JSON numbers, host table."""

from __future__ import annotations

from typing import Any

from inbound.claims import scan_text
from inbound.config import (
    GIBSON_LOCK,
    MSW_OUTBOUND_CITATION,
    MSW_OUTBOUND_LOCK,
    PARENT_CITATION,
    PARENT_LOCK,
    QUESTION,
    three_sentences,
)
from inbound.qty import fmt_qty, unformatted_quantities


def sentences_from_live(live: dict[str, Any]) -> tuple[str, str, str]:
    hold = live["holdout"]
    ly = float(hold["last_year"]["rmse_tons"])
    bar = float(hold["bar"]["rmse_tons"])
    fac_ly = float(hold["facility_total"]["last_year_rmse"] or 0.0)
    return three_sentences(
        beats=bool(live["last_year_beats_bar"]),
        ly=ly,
        bar=bar,
        n=int(hold["n_last_year"]),
        fac_ly=fac_ly,
        top10_share_pct=100.0 * float(live.get("top10_share") or 0.0),
    )


def check_readme(text: str, live: dict[str, Any], *, repo) -> list[str]:
    del repo
    errors: list[str] = []
    body = "\n".join(text.splitlines()[1:]).lstrip()
    if not body.startswith(QUESTION):
        errors.append("README body does not open with QUESTION")
    for sentence in sentences_from_live(live):
        if sentence not in text:
            errors.append(f"missing required sentence: {sentence}")
    if PARENT_LOCK not in text:
        errors.append("missing parent lock SHA")
    if GIBSON_LOCK not in text:
        errors.append("missing Gibson lock SHA")
    if MSW_OUTBOUND_LOCK not in text:
        errors.append("missing MSW outbound lock SHA")
    if "Do not average" not in text:
        errors.append("missing do-not-average")
    if "scatter.png" not in text:
        errors.append("missing scatter figure")
    if "rmse_bars.png" not in text:
        errors.append("missing RMSE bars figure")
    if "Two answers" not in text or "Do not average" not in text:
        errors.append("missing two-answer caption")
    if "facility-quarter total" not in text.lower():
        errors.append("missing facility-quarter total caption")
    if "Restricted Waste Site Type I" not in text:
        errors.append("missing Type I line")
    if "indiana_retrac_vermillion" in text.lower():
        errors.append("Vermillion clone advertised")
    if "Open_the_research_console" in text or "labelColor" in text:
        errors.append("console button leaked")
    if "indiana_wx_pages" in text and "Stay off" not in text and "stay off" not in text:
        errors.append("winter pages leaked")
    if "What it is not" in text:
        errors.append("What it is not heading")
    if "\u2014" in text:
        errors.append("decorative em dash")
    if scan_text(text):
        errors.append(f"banned claims {scan_text(text)}")
    hold = live["holdout"]
    ly = hold["last_year"]["rmse_tons"]
    bar = hold["bar"]["rmse_tons"]
    if fmt_qty(ly, ndigits=1) not in text or fmt_qty(bar, ndigits=1) not in text:
        errors.append("README missing JSON intersection RMSE")
    tot = hold["facility_total"]["last_year_rmse"]
    if tot is not None and fmt_qty(tot, ndigits=1) not in text:
        errors.append("README missing JSON facility-total RMSE")
    cite = PARENT_CITATION
    if fmt_qty(cite["intersection_last_year_rmse"], ndigits=1) not in text:
        errors.append("missing parent cell citation")
    msw = MSW_OUTBOUND_CITATION
    if fmt_qty(msw["intersection_last_year_rmse"], ndigits=1) not in text:
        errors.append("missing MSW outbound citation")
    if fmt_qty(msw["n_intersection"]) not in text:
        errors.append("missing MSW outbound n")
    if "great-circle" not in text:
        errors.append("missing residual: great-circle miles")
    if "centroid" not in text.lower():
        errors.append("missing residual: centroids")
    if "Out-of-state" not in text and "out-of-state" not in text:
        errors.append("missing residual: out-of-state dropped")
    if ".venv/bin/python -m pytest" not in text:
        errors.append("missing venv pytest")
    if "inboundforge/" not in text:
        errors.append("missing inboundforge pin")
    if live.get("lead_ton_col") != "Municipal Solid Waste":
        errors.append("live lead is not MSW")
    if live.get("origin_pop_cancels"):
        errors.append("origin pop canceled on inbound")
    hosts = live.get("inbound_hosts") or []
    if len(hosts) != 10:
        errors.append("inbound host table is not 10 rows")
    bare = unformatted_quantities(text)
    if bare:
        errors.append(f"unformatted quantities {bare[:12]}")
    return errors
