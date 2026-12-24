"""BRK-B, SAFRY and GFL scenarios from the December reruns (Lue, Dec 21), with BRK-B's and
SAFRY's Bear from decision 302: the inputs are the reports' own, no cap cuts the chosen exits,
the engine's case IRRs solve the cash flows at the Tiingo close on as_of, and the reports'
published returns follow from their stated method."""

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
SAFRY_FX = 1.0884 / 4  # report header: € per share ÷ 4 × EUR/USD = US$ per ADR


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


def _check_irrs(v, cases, multiple, bear_multiple, stakes):
    """Every valued case at `multiple`, Bear at its own, uncapped and unweighted; extras
    without an exit only feed a stress."""
    for c in cases.values():
        assert c["probability"] is None, c["id"]
        if c["exit_multiple"] is None:
            assert c["irr"] is None, c["id"]
            continue
        expected = bear_multiple if c["id"] == "bear" else multiple
        assert c["applied_multiple"] == expected and c["cap"] == "", c["id"]
        exit_value = expected * c["fy_end_owner_eps"] + stakes
        assert _pv(c["irr"], exit_value, c["dividends"]) == pytest.approx(v["entry_price"])
    assert v["weighted_irr"] is None and v["probability_note"] == "No probabilities in research"


def test_brkb_ex_stakes_cases_at_19x_and_bear_at_17x(monkeypatch, tmp_path):
    sf, v, cases = _value("BRK-B", 560.72, monkeypatch, tmp_path)
    assert sf.as_of == date(2026, 12, 11) and sf.entry_price is None
    assert (v["eps0"], v["non_core_per_share"], v["dividend_payout"]) == (21.88, 145, 0.0)
    assert (sf.rules.own_history_cap, sf.rules.dead_anchor_cap) == (None, None)
    assert {k: c["fy_end_owner_eps"] for k, c in cases.items()} == {
        "bear": 24.436009495168204,
        "base": 29.35,
        "bull": 33.84,
    }
    assert v["missing_cases"] == []
    _check_irrs(v, cases, 19, 17, 145)
    # no dividend: IRR = (19 x FY31 + 145) / 560.72, to the fifth root; report §3.3 rounds
    # Base and Bull to 4.6% / 7.0%. Bear is 17 x $24.44 + 145.
    got = {k: round(c["irr"], 4) for k, c in cases.items()}
    assert got == {"bear": -0.0001, "base": 0.0462, "bull": 0.0704}
    # the engine's gate reads the price less the stakes (≈19.0x); the report's uses 23.6x
    gate = v["today"]["gate"]
    assert gate["owner_pe"] == pytest.approx(415.72 / 21.88)
    assert gate["peg"] == pytest.approx(415.72 / 21.88 / (cases["base"]["eps_cagr"] * 100))
    assert gate["status"] == "fail"  # PEG ≈ 3.1 vetoes, as the report's 3.9 does


def test_safry_cases_at_lues_25x_and_bear_at_20x(monkeypatch, tmp_path):
    sf, v, cases = _value("SAFRY", 84.42, monkeypatch, tmp_path)
    assert sf.as_of == date(2026, 12, 10)
    assert v["eps0"] == pytest.approx(10.80 * SAFRY_FX)
    assert v["dividend_payout"] == 0.40 and v["non_core_per_share"] == 0
    assert (sf.rules.own_history_cap, sf.rules.dead_anchor_cap) == (None, None)
    # Bear: 2028's EUR 8.24B less the average of GE's 2002 and 2010 falls, 2003's recovery, then 8%;
    # 69.4% of it plus Theon's 0.23, over 407.3M shares.
    kept = (2060 / 2147 + 3304 / 3923) / 2
    bear = (8.24 * kept * 2148 / 2060 * 1.08 * 0.694 + 0.23) / 0.4073
    euros = {k: c["fy_end_owner_eps"] / SAFRY_FX for k, c in cases.items()}
    assert euros == pytest.approx(
        {
            "bear": bear,
            "base": 18.40,
            "bull": 20.05,
            "mgmt_floor": 14.99,
            "fy31_eps_minus_20": 18.40 * 0.8,
        }
    )
    _check_irrs(v, cases, 25, 20, 0)
    assert round(cases["base"]["irr"], 4) == 0.0983
    assert round(cases["bull"]["irr"], 4) == 0.1174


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
