# Copyright (c) 2026 Martial Systems LLC

from inbound.qty import fmt_qty, unformatted_quantities


def test_fmt_qty_commas_measured_values() -> None:
    assert fmt_qty(3404326) == "3,404,326"
    assert fmt_qty(2572) == "2,572"
    assert fmt_qty(3151.54677, ndigits=1) == "3,151.5"
    assert fmt_qty(16633.0, ndigits=1) == "16,633.0"
    assert fmt_qty(108) == "108"
    assert fmt_qty(50.8, ndigits=1) == "50.8"


def test_unformatted_skips_names_flags_quantities() -> None:
    text = (
        "RMSE 3151.5 vs 10144.3 on 2572 cells. Locked `19ac5fa`. "
        "Parent `5800fc3`. Facility 49-01 in 2024. "
        "https://github.com/martialsystems/indiana_retrac_last_year "
        "Pooled tons 3404326."
    )
    hits = unformatted_quantities(text)
    assert "3151.5" in hits
    assert "10144.3" in hits
    assert "2572" in hits
    assert "3404326" in hits
    assert "19ac5fa" not in hits
    assert "5800fc3" not in hits
    assert "49-01" not in hits
    assert "2024" not in hits
    clean = (
        "RMSE 3,151.5 vs 10,144.3 on 2,572 cells. Locked `19ac5fa`. "
        "Facility 49-01 in 2024. Pooled tons 3,404,326."
    )
    assert unformatted_quantities(clean) == []
