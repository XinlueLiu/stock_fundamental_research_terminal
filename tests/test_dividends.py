"""Dividends in the return math (decision 111): each year's dividend (payout x that year's
owner EPS) and the exit price, discounted at the IRR, equal the entry price."""

from __future__ import annotations

import pytest

from terminal import pipeline
from terminal.valuation.scenarios import (
    ScenarioFile,
    dividends,
    eps_path,
    implied_growth,
    irr,
    price_for_return,
    run,
)


def test_eps_path_grows_at_a_constant_rate_to_the_end_year():
    p = eps_path(10.0, 16.105100, 5)
    assert len(p) == 5 and p[-1] == 16.1051
    assert p[0] == pytest.approx(11.0) and p[2] == pytest.approx(13.31)


def test_eps_path_is_a_line_through_a_loss():
    assert eps_path(-2.0, 3.0, 5) == pytest.approx([-1.0, 0.0, 1.0, 2.0, 3.0])
    assert dividends(0.5, [-1.0, 0.0, 1.0]) == [0.0, 0.0, 0.5]
    assert dividends(0.0, [1.0, 2.0]) == []


def test_entry_price_adds_each_years_dividend_at_the_target_return():
    d = [1.0, 2.0, 3.0]
    expected = 100 / 1.15**3 + 1 / 1.15 + 2 / 1.15**2 + 3 / 1.15**3
    assert price_for_return(100, 0.15, 3, d) == pytest.approx(expected)
    assert price_for_return(100, 0.15, 3) == pytest.approx(100 / 1.15**3)


def test_irr_with_dividends_inverts_the_entry_price():
    d = dividends(0.3, eps_path(10, 20, 5))
    p = price_for_return(400, 0.12, 5, d)
    assert irr(p, 400, 5, d) == pytest.approx(0.12, abs=1e-9)
    assert irr(p, 400, 5, d) > irr(p, 400, 5)  # dividends only add
    assert irr(p, 400, 5, [0.0] * 5) == irr(p, 400, 5)


def test_implied_growth_with_dividends_inverts_the_entry_price():
    g = implied_growth(300.0, 0.15, 20, 10.0, 5, payout=0.3)
    path = [10.0 * (1 + g) ** (y + 1) for y in range(5)]
    assert price_for_return(20 * path[-1], 0.15, 5, dividends(0.3, path)) == pytest.approx(300.0)
    assert g < implied_growth(300.0, 0.15, 20, 10.0, 5)


def test_tsm_report_entry_is_reproduced():
    # Nov 24 TSM report: $17.17 -> $30.87, 21x, 32% payout: "15% entry ~$350"
    d = dividends(0.32, eps_path(17.17, 30.87, 5))
    assert price_for_return(21 * 30.87, 0.15, 5, d) == pytest.approx(348.0, abs=0.5)


def _sf(**base):
    return ScenarioFile.model_validate(
        {
            "as_of": "2026-11-10",
            "entry_price": 50.0,
            "treasury_10y": 4.0,
            "base_year": 2026,
            "base": {"owner_eps": 2.0, **base},
            "rules": {"line_multiples": [20]},
            "scenarios": [
                {"id": "base", "probability": 1.0, "exit_multiple": 20, "fy_end_owner_eps": 4.0}
            ],
            "stress": [{"id": "flat", "label": "EPS flat", "eps_change": 0.0}],
            "stress_multiples": [20],
        }
    )


def test_engine_counts_dividends_everywhere(nflx):
    ctx = nflx["ctx"]
    fw = pipeline.framework(ctx)
    none = run(ctx.conn, ctx.company, _sf(), fw)
    assert none["dividend_payout"] == 0.0 and "payout 0" in none["dividend_source"]
    v = run(ctx.conn, ctx.company, _sf(dividend_payout=0.25), fw)
    assert v["dividend_payout"] == 0.25 and "dividend_payout" in v["dividend_source"]
    b = v["scenarios"][0]
    d = dividends(0.25, eps_path(2.0, 4.0, 5))
    assert b["dividends"] == pytest.approx(d)
    assert b["irr"] == pytest.approx(irr(50, 80, 5, d))
    assert b["entry_for_target"]["20"] == pytest.approx(price_for_return(80, 0.15, 5, d))
    assert v["lines"]["20"]["sell_most"] == pytest.approx(price_for_return(80, 0.04, 5, d))
    flat = v["stress"][0]["irr"]["20"]
    assert flat == pytest.approx(irr(50, 40, 5, dividends(0.25, [2.0] * 5)))
    assert flat > none["stress"][0]["irr"]["20"]
