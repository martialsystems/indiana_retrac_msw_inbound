# Copyright (c) 2026 Martial Systems LLC
"""Thousands separators for measured quantities. Identifiers stay unpunctuated."""

from __future__ import annotations

import re
from typing import Union

Number = Union[int, float]

_CODE_FENCE = re.compile(r"```[\s\S]*?```")
_INLINE_CODE = re.compile(r"`[^`]*`")
_URL = re.compile(r"https?://\S+")
_FACILITY_ID = re.compile(r"\b\d{2,3}-\d{2,5}\b")
_HEX_NAME = re.compile(r"\b(?=[0-9a-f]{7,}\b)[0-9a-f]*[a-f][0-9a-f]*\b", re.I)
_BARE_QTY = re.compile(r"(?<![\d,])(\d{4,}(?:\.\d+)?)")
_YEAR = re.compile(r"^(?:19|20)\d{2}$")


def fmt_qty(val: Number, *, ndigits: int | None = None) -> str:
    """Format a measured quantity. Identifiers do not go through here."""
    if ndigits is None:
        if isinstance(val, int) or float(val).is_integer():
            return f"{int(round(float(val))):,}"
        ndigits = 1
    return f"{float(val):,.{ndigits}f}"


def _is_year_name(raw: str) -> bool:
    if "." in raw:
        return False
    return bool(_YEAR.fullmatch(raw))


def unformatted_quantities(text: str) -> list[str]:
    """Bare measured quantities >= 1000. Skips years, SHAs, facility IDs, URLs, code."""
    stripped = _CODE_FENCE.sub(" ", text or "")
    stripped = _INLINE_CODE.sub(" ", stripped)
    stripped = _URL.sub(" ", stripped)
    stripped = _FACILITY_ID.sub(" ", stripped)
    stripped = _HEX_NAME.sub(" ", stripped)
    hits: list[str] = []
    for match in _BARE_QTY.finditer(stripped):
        raw = match.group(1)
        if _is_year_name(raw):
            continue
        hits.append(raw)
    return hits
