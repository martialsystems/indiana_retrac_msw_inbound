# Copyright (c) 2026 Martial Systems LLC

import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from inboundforge._bootstrap import ensure_paths

ensure_paths()

from graphforge.product_law import LawBlockedError

from inbound.config import PARENT_LOCK
from inboundforge.gate import (
    require_claims,
    require_locks,
    require_msw_disclosure,
    require_observed,
    require_stage0,
    require_two_answers,
)
from inboundforge.observe import observe
from inboundforge.product_laws import laws


def test_laws_allow_and_block() -> None:
    require_stage0(stage0_ok=True, thread_id="t.s.ok")
    with pytest.raises(LawBlockedError):
        require_stage0(stage0_ok=False, thread_id="t.s.missing")
    require_two_answers(thread_id="t.a.ok")
    with pytest.raises(LawBlockedError):
        require_two_answers(answers_averaged=True, thread_id="t.a.avg")
    require_msw_disclosure(thread_id="t.r.ok")
    with pytest.raises(LawBlockedError):
        require_msw_disclosure(msw_missing=True, thread_id="t.r.miss")
    require_locks(thread_id="t.l.ok")
    with pytest.raises(LawBlockedError):
        require_locks(parent_restamped=True, thread_id="t.l.parent")
    with pytest.raises(LawBlockedError):
        require_locks(overwrite_frozen_sheet=True, thread_id="t.l.over")
    require_claims(thread_id="t.c.ok")
    with pytest.raises(LawBlockedError):
        require_claims(casualty=True, thread_id="t.c.cas")
    with pytest.raises(LawBlockedError):
        require_claims(climate_attr=True, thread_id="t.c.clim")
    with pytest.raises(LawBlockedError):
        require_claims(pop_at_risk=True, thread_id="t.c.pop")
    with pytest.raises(LawBlockedError):
        require_claims(logistics_opt=True, thread_id="t.c.log")
    with pytest.raises(LawBlockedError):
        require_claims(truck_routing=True, thread_id="t.c.truck")
    with pytest.raises(LawBlockedError):
        require_claims(next_year_forecast=True, thread_id="t.c.nxt")
    assert {row["id"] for row in laws()} == {
        "inbound.stage0_before_live",
        "inbound.two_answers",
        "inbound.msw_disclosure",
        "inbound.locks",
        "inbound.claim_bans",
    }


def test_frozen_live_observes_clean() -> None:
    obs = observe(REPO, fixture=False, overwrite_frozen_sheet=False)
    assert obs["stage0_ok"] is True
    assert obs["answers_averaged"] is False
    assert obs["msw_missing"] is False
    assert obs["parent_restamped"] is False
    assert obs["parent_lock"] == PARENT_LOCK
    require_observed(obs, fixture=False, thread_id="t.obs")
