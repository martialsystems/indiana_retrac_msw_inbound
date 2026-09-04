# Copyright (c) 2026 Martial Systems LLC
"""README must ship MSW share and parent cell-win disappearance."""

from __future__ import annotations

from typing import Any

from inboundforge.graphs._common import binary_graph


def _evaluate(state: dict[str, Any]) -> dict[str, Any]:
    v: list[str] = []
    if state.get("msw_missing"):
        v.append("msw_missing")
    return {"violations": v, "events": [{"node": "evaluate", "ok": not v}]}


def build_graph():
    return binary_graph(name="inbound.msw_disclosure", evaluate=_evaluate, extra=["msw_missing"])
