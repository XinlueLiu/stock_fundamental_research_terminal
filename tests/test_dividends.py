"""Dividends in the return math (decision 111): each year's dividend (payout x that year's
owner EPS) and the exit price, discounted at the IRR, equal the entry price."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from terminal import pipeline
from terminal.cli import _cash_path
from terminal.metrics.technicals import buy_zone
from terminal.valuation.scenarios import (
    ScenarioFile,
    cash_return,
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


@pytest.mark.parametrize("flat", [0, 2])
def test_flat_cash_takes_precedence_in_implied_growth(flat):
    expected = 0.10
    exit_price = 20 * 10 * (1 + expected) ** 5 + 8
    price = price_for_return(exit_price, 0.15, 5, [flat] * 5)
    assert implied_growth(price, 0.15, 20, 10, 5, payout=0.3, non_core=8, cash=[flat] * 5) == (
        pytest.approx(expected)
    )


@pytest.mark.parametrize(("eps", "multiple", "growth"), [(-2, 20, None), (0, 20, None), (2, 0, 0)])
def test_cash_return_keeps_total_without_price_only_growth(eps, multiple, growth):
    # The current IRR solver rejects non-positive exits. Supply a total independently,
    # from cash flows that support a 10% return even without positive exit proceeds.
    exit_price = eps * multiple
    price = price_for_return(exit_price, 0.10, 5, [25] * 5)
    scenario = {"fy_end_owner_eps": eps, "applied_multiple": multiple}
    assert price > 0 and irr(price, exit_price, 5) is None
    breakdown = cash_return(price, 2, scenario, 5, 0, 0.10)
    assert breakdown == {
        "total": 0.10,
        "eps_growth": growth,
        "dividend_effect": None,
        "multiple_effect": None,
        "current_multiple": price / 2,
        "exit_multiple": multiple,
    }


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


def test_flat_cash_and_payout_are_mutually_exclusive():
    with pytest.raises(ValidationError, match="give dividend_payout or dividend_per_share"):
        _sf(dividend_payout=0, dividend_per_share=0)
    assert dividends(None, [1.0, -1.0, None], cash=[0.5] * 3) == [0.5] * 3


def test_flat_cash_uses_the_whole_share_on_each_surface(nflx):
    ctx = nflx["ctx"]
    fw = pipeline.framework(ctx)
    v = run(ctx.conn, ctx.company, _sf(dividend_per_share=0.5, non_core_per_share=10), fw)
    b = v["scenarios"][0]
    cash = [0.5] * 5
    assert v["dividend_payout"] is None
    assert b["dividends"] == cash
    assert b["irr"] == b["irr_grid"]["20"] == pytest.approx(irr(50, 90, 5, cash))
    target_entry = 90 / 1.15**5 + sum(0.5 / 1.15**year for year in range(1, 6))
    assert b["entry_for_target"]["20"] == pytest.approx(target_entry)
    assert buy_zone(v, [], [], v["as_of"])["top"] == pytest.approx(target_entry)
    assert v["lines"]["20"]["trim"] == pytest.approx(price_for_return(90, 0.07, 5, cash))
    assert v["stress"][0]["irr"]["20"] == pytest.approx(irr(50, 50, 5, cash))

    reverse = v["reverse_dcf"][0]
    r, g = reverse["required_return"], reverse["implied_eps_cagr"]
    assert price_for_return(40 * (1 + g) ** 5 + 10, r, 5, cash) == pytest.approx(50)

    grid = v["sensitivity"]
    exit_price = grid["multiples"][0] * 2 * (1 + grid["growth"][0]) ** 5 + 10
    assert price_for_return(exit_price, grid["irr"][0][0], 5, cash) == pytest.approx(50)

    today = v["today"]
    row = today["scenarios"][0]
    assert today["return_basis"] == "cash_flow_irr"
    assert row["current_multiple"] == pytest.approx((today["price"] - 10) / 2)
    assert row["total"] == today["weighted_irr"] == pytest.approx(irr(today["price"], 90, 5, cash))
    assert row["eps_growth"] + row["multiple_effect"] + row["dividend_effect"] == pytest.approx(
        row["total"]
    )
    assert today["status"] == "hold"
    # Explicit zero must still take the fixed-cash path rather than falling back to a payout.
    zero = run(ctx.conn, ctx.company, _sf(dividend_per_share=0), fw)
    assert zero["scenarios"][0]["dividends"] == [0.0] * 5
    assert zero["today"]["return_basis"] == "cash_flow_irr"


PATH = [1.0, 1.5, 0.0, 2.0, 2.5]


def test_yearly_path_reaches_every_surface(nflx):
    ctx = nflx["ctx"]
    fw = pipeline.framework(ctx)
    v = run(ctx.conn, ctx.company, _sf(dividend_path=PATH, non_core_per_share=10), fw)
    b = v["scenarios"][0]
    assert v["dividend_path"] == b["dividends"] == PATH
    assert v["dividend_payout"] is None and "dividend_per_share" not in v
    assert v["dividend_source"].endswith("base.dividend_path") and "own_dividends" not in b
    assert b["irr"] == b["irr_grid"]["20"] == pytest.approx(irr(50, 90, 5, PATH))
    entry = 90 / 1.15**5 + sum(d / 1.15**year for year, d in enumerate(PATH, 1))
    assert b["entry_for_target"]["20"] == pytest.approx(entry)
    assert v["lines"]["20"]["trim"] == pytest.approx(price_for_return(90, 0.07, 5, PATH))
    assert v["stress"][0]["irr"]["20"] == pytest.approx(irr(50, 50, 5, PATH))

    reverse = v["reverse_dcf"][0]
    r, g = reverse["required_return"], reverse["implied_eps_cagr"]
    assert price_for_return(40 * (1 + g) ** 5 + 10, r, 5, PATH) == pytest.approx(50)
    grid = v["sensitivity"]
    exit_price = grid["multiples"][0] * 2 * (1 + grid["growth"][0]) ** 5 + 10
    assert price_for_return(exit_price, grid["irr"][0][0], 5, PATH) == pytest.approx(50)

    today = v["today"]
    row = today["scenarios"][0]
    assert today["return_basis"] == "cash_flow_irr"
    assert today["dividend_yield"] == pytest.approx(PATH[0] / today["price"])
    assert "first year's" in today["dividend_note"]
    assert row["total"] == pytest.approx(irr(today["price"], 90, 5, PATH))


def test_a_case_can_state_its_own_path_and_nothing_else_moves(nflx):
    ctx = nflx["ctx"]
    fw = pipeline.framework(ctx)
    cut = [0.5] * 5
    sf = _sf(dividend_path=PATH)
    bear = {"id": "bear", "exit_multiple": 15, "fy_end_owner_eps": 3.0, "dividend_path": cut}
    both = ScenarioFile.model_validate(
        {**sf.model_dump(), "scenarios": [bear, *(s.model_dump() for s in sf.scenarios)]}
    )
    alone, v = (run(ctx.conn, ctx.company, f, fw) for f in (sf, both))
    b, base = v["scenarios"]
    assert b["dividends"] == cut and b["own_dividends"]
    assert b["irr"] == pytest.approx(irr(50, 45, 5, cut))
    assert b["irr_grid"]["20"] == pytest.approx(irr(50, 60, 5, cut))
    assert b["entry_for_target"]["20"] == pytest.approx(price_for_return(60, 0.15, 5, cut))
    today = v["today"]["scenarios"][0]
    assert today["total"] == pytest.approx(irr(v["today"]["price"], 45, 5, cut))
    assert base == alone["scenarios"][0]
    for key in ("lines", "reverse_dcf", "stress", "sensitivity", "dividend_path"):
        assert v[key] == alone[key], key


def test_equal_years_match_fixed_cash(nflx):
    ctx = nflx["ctx"]
    fw = pipeline.framework(ctx)
    flat = run(ctx.conn, ctx.company, _sf(dividend_per_share=0.5), fw)
    path = run(ctx.conn, ctx.company, _sf(dividend_path=[0.5] * 5), fw)
    for key in ("scenarios", "lines", "reverse_dcf", "stress", "sensitivity"):
        assert path[key] == flat[key], key


def test_a_file_without_a_path_carries_no_trace_of_one(nflx):
    ctx = nflx["ctx"]
    for base in ({}, {"dividend_payout": 0.25}, {"dividend_per_share": 0.5}):
        v = run(ctx.conn, ctx.company, _sf(**base), pipeline.framework(ctx))
        assert "dividend_path" not in v
        assert all("own_dividends" not in s for s in v["scenarios"])


@pytest.mark.parametrize("other", [{"dividend_payout": 0.0}, {"dividend_per_share": 0.0}])
def test_a_path_is_the_only_dividend_model(other):
    with pytest.raises(ValidationError, match="dividend_path, not two"):
        _sf(dividend_path=PATH, **other)


@pytest.mark.parametrize("path", [[], PATH[:4], [*PATH, 1.0]])
def test_path_has_one_value_for_each_year(path):
    with pytest.raises(ValidationError, match=f"base: dividend_path has {len(path)} values for 5"):
        _sf(dividend_path=path)


@pytest.mark.parametrize("bad", [-0.1, float("nan"), float("inf")])
def test_path_rejects_values_that_are_not_dividends(bad):
    with pytest.raises(ValidationError):
        _sf(dividend_path=[*PATH[:4], bad])


@pytest.mark.parametrize(
    ("base", "own", "message"),
    [
        ({"dividend_path": PATH}, PATH[:3], "scenario bear: dividend_path has 3 values for 5"),
        ({"dividend_payout": 0.3}, PATH, "scenario bear: dividend_path needs a base"),
        ({"dividend_per_share": 0.3}, PATH, "scenario bear: dividend_path needs a base"),
        ({}, PATH, "scenario bear: dividend_path needs a base"),
    ],
)
def test_a_case_path_is_validated(base, own, message):
    data = _sf(**base).model_dump()
    data["scenarios"].append({"id": "bear", "fy_end_owner_eps": 1.0, "dividend_path": own})
    with pytest.raises(ValidationError, match=message):
        ScenarioFile.model_validate(data)


def test_the_command_line_lists_each_year():
    assert _cash_path([2.19, 3.0]) == "$2.19 / $3.00"
