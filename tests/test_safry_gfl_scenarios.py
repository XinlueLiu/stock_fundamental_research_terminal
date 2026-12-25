"""GFL's cases from the site file, and the returns of SAFRY's December 13 report: the inputs are the
reports' own, no cap cuts the chosen exits and the engine's case IRRs solve the cash flows at the
Tiingo close on as_of. SAFRY's cases are in test_aero_scenarios.py, BRK-B's in
test_brkb_scenarios.py."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from scripts import gfl_dec2026 as gfl
from terminal.company import load_company
from terminal.metrics.framework import load_framework
from terminal.prices.provider import Bar
from terminal.prices.store import save_prices
from terminal.store import connect
from terminal.valuation.scenarios import load_scenarios, run

ROOT = Path(__file__).resolve().parent.parent
COMPANIES = ROOT / "companies"
FRAMEWORK = load_framework(ROOT / "config" / "framework.yaml")


def _pv(rate: float, exit_value: float, divs: list[float]) -> float:
    return exit_value / (1 + rate) ** 5 + sum(d / (1 + rate) ** (y + 1) for y, d in enumerate(divs))


def _value(ticker, close, monkeypatch, tmp_path):
    """Run the engine at the as_of close, with the trend tripwire met so any dead-anchor cap
    left in the file would bind."""
    sf = load_scenarios(COMPANIES / ticker)
    monkeypatch.setattr("terminal.metrics.framework.trend_tripwire", lambda *_: {"status": "met"})
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(conn, ticker, [Bar(sf.as_of, close, close)], "test")
        v = run(conn, load_company(COMPANIES / ticker), sf, FRAMEWORK)
    assert v["entry_price"] == close and v["entry_source"] == f"close {sf.as_of}"
    return sf, v, {s["id"]: s for s in v["scenarios"]}


def test_safry_report_returns_pay_the_prior_years_dividend():
    """§3.3 at €317.10: base 4.6% at 20x and 9.2% at 25x, with §2.4's dividends (40% of
    reported EPS) paid the following May, FY26 to FY30. The engine pays each year's own
    dividend, about 0.2 points more."""
    from terminal.valuation.scenarios import irr

    paid = [3.70, 4.58, 5.71, 6.26, 6.79]
    assert round(irr(317.10, 20 * 18.40, 5, paid), 3) == 0.046
    assert round(irr(317.10, 25 * 18.40, 5, paid), 3) == 0.092


def test_gfl_cases_with_their_own_stakes(monkeypatch, tmp_path):
    sf, v, cases = _value("GFL", gfl.PRICE, monkeypatch, tmp_path)
    assert sf.as_of == date(2026, 12, 18) and sf.entry_price is None
    assert v["dividend_payout"] == gfl.DIVIDEND
    assert v["non_core_per_share"] == cases["base"]["non_core_per_share"]
    assert (sf.rules.own_history_cap, sf.rules.dead_anchor_cap) == (None, None)
    assert v["weighted_irr"] is None
    for name, total_stakes in zip(gfl.NAMES, (1300, 2600, 3200), strict=True):
        rows, _, price_15 = gfl.result(name)
        stakes = total_stakes / rows[-1]["shares"] / gfl.FX
        case = cases[name.lower()]
        multiple = case["applied_multiple"]
        assert case["cap"] == "" and case["probability"] is None
        assert case["non_core_per_share"] == pytest.approx(stakes)
        exit_value = multiple * rows[-1]["eps"] + stakes
        assert _pv(case["irr"], exit_value, case["dividends"]) == pytest.approx(gfl.PRICE)
        assert case["entry_for_target"][str(int(multiple))] == pytest.approx(price_15, abs=0.02)
