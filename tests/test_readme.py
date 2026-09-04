# Copyright (c) 2026 Martial Systems LLC

import json
from pathlib import Path

from inbound.claims import scan_text
from inbound.config import QUESTION
from inbound.qty import fmt_qty, unformatted_quantities
from inbound.readme_lock import check_readme, sentences_from_live

REPO = Path(__file__).resolve().parents[1]


def test_readme_opens_with_the_question() -> None:
    text = (REPO / "README.md").read_text(encoding="utf-8")
    body = "\n".join(text.splitlines()[1:]).lstrip()
    assert body.startswith(QUESTION)
    live = json.loads((REPO / "logs" / "in_live" / "stage_c_report.json").read_text(encoding="utf-8"))
    ly = live["holdout"]["last_year"]["rmse_tons"]
    bar = live["holdout"]["bar"]["rmse_tons"]
    assert fmt_qty(ly, ndigits=1) in text
    assert fmt_qty(bar, ndigits=1) in text
    for sentence in sentences_from_live(live):
        assert sentence in text
    assert "Do not average" in text
    assert "5800fc3" in text
    assert "c89de5b" in text
    assert "19ac5fa" in text
    assert "3,151.5" in text
    assert "10,144.3" in text
    assert "2,572" in text
    assert "inboundforge/" in text
    assert "scatter.png" in text
    assert "rmse_bars.png" in text
    assert scan_text(text) == []
    assert "\u2014" not in text
    assert "What it is not" not in text
    assert unformatted_quantities(text) == []
    assert check_readme(text, live, repo=REPO) == []


def test_omitting_third_sentence_fails_check() -> None:
    text = (REPO / "README.md").read_text(encoding="utf-8")
    live = json.loads((REPO / "logs" / "in_live" / "stage_c_report.json").read_text(encoding="utf-8"))
    third = sentences_from_live(live)[2]
    cut = text.replace(third, "")
    errors = check_readme(cut, live, repo=REPO)
    assert any("missing required sentence" in e for e in errors)
