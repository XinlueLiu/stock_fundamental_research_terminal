"""BN, BAM, CEG and QCOM scenarios from the December reruns (Lue, Dec 21): the cases, research
weights and exits as entered, and the engine's returns at the Dec 11 close against an
independent computation. CEG matches its report (same untaxed, near-proportional dividends);
the others differ by the report's taxed, separately grown dividend schedule."""

from datetime import date
from pathlib import Path

import pytest

from terminal.company import load_company
from terminal.prices.provider import Bar
from terminal.prices.store import save_prices
from terminal.store import connect
from terminal.valuation.scenarios import load_scenarios, run

COMPANIES = Path(__file__).resolve().parent.parent / "companies"

# ticker: Dec 11 close, FY0 owner EPS, payout, {case: (FY31 EPS, exit, probability)}
CASES = {
    "BN": (
        41.62,
        2.72,
        0.103,
        {
            "bear": (3.00, 15.3, 0.25),
            "base": (4.00, 15.3, 0.50),
            "bull": (4.74, 15.3, 0.25),
            "history_anchored": (3.49, 15.3, None),
            "ex_carry": (3.57, 17.1, None),
        },
    ),
    "BAM": (
        51.21,
        1.77,
        1.136,
        {
            "bear": (2.40, 22, 0.25),
            "base": (3.39, 22, 0.50),
            "bull": (3.90, 22, 0.25),
            "history_anchored": (3.12, 22, None),
            "ex_carry": (3.14, 22, None),
        },
    ),
    "CEG": (
        225.93,
        11.77,
        0.145,
        {
            "bear": (16.71, 19.2, 0.30),
            "base": (21.19, 19.2, 0.40),
            "haircut": (17.32, 19.2, 0.30),
            "bear_enhanced": (15.55, 19.2, None),
            "mgmt_path": (18.58, 19.2, None),
            "nov4_base": (21.77, 19.2, None),
        },
    ),
    "QCOM": (
        155.65,
        7.73,
        0.476,
        {
            "bear": (6.03, 18, 0.25),
            "base": (10.99, 18, 0.50),
            "bull": (15.76, 18, 0.25),
            "standard_haircut": (12.14, 18, None),
        },
    ),
}


def _irr(price, eps0, eps5, multiple, payout):
    """Constant-growth EPS path, payout x EPS dividends, bisection on NPV (no engine code)."""
    g = (eps5 / eps0) ** 0.2
    cash = [payout * eps0 * g ** (y + 1) for y in range(4)] + [payout * eps5 + multiple * eps5]
    lo, hi = -0.9, 1.0
    for _ in range(200):
        r = (lo + hi) / 2
        npv = sum(c / (1 + r) ** (t + 1) for t, c in enumerate(cash)) - price
        lo, hi = (r, hi) if npv > 0 else (lo, r)
    return (lo + hi) / 2


def _run(ticker, tmp_path):
    sf = load_scenarios(COMPANIES / ticker)
    close = CASES[ticker][0]
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(conn, ticker, [Bar(sf.as_of, close, close)], "test")
        return sf, run(conn, load_company(COMPANIES / ticker), sf, {})


@pytest.mark.parametrize("ticker", list(CASES))
def test_cases_weights_and_returns(ticker, tmp_path, monkeypatch):
    # QCOM's revenue tripwire is met; no file here sets a dead-anchor cap, so exits hold.
    monkeypatch.setattr("terminal.metrics.framework.trend_tripwire", lambda *_: {"status": "met"})
    close, eps0, payout, cases = CASES[ticker]
    sf, v = _run(ticker, tmp_path)
    assert (sf.as_of, sf.entry_price) == (date(2026, 12, 11), None)
    assert (v["entry_price"], v["entry_source"]) == (close, "close 2026-12-11")
    assert (v["eps0"], v["dividend_payout"]) == (eps0, payout)
    got = {s["id"]: s for s in v["scenarios"]}
    assert list(got) == list(cases)
    weighted = 0.0
    for k, (eps5, multiple, p) in cases.items():
        s = got[k]
        assert (s["fy_end_owner_eps"], s["applied_multiple"], s["probability"]) == (
            eps5,
            multiple,
            p,
        ), k
        assert s["irr"] == pytest.approx(_irr(close, eps0, eps5, multiple, payout), abs=1e-6), k
        weighted += (p or 0) * s["irr"]
    assert v["weighted_irr"] == pytest.approx(weighted)


def test_ceg_matches_its_report_and_has_no_bull(tmp_path):
    # §3.3 at 19.2x: bear 8.1, base 13.3, haircut 8.9, enhanced bear 6.6, slide-22 10.4,
    # Nov 4 base 13.9; weighted 40/30/30 10.4%. The report grows the dividend 10% a year.
    _, v = _run("CEG", tmp_path)
    report = {
        "bear": 0.081,
        "base": 0.133,
        "haircut": 0.089,
        "bear_enhanced": 0.066,
        "mgmt_path": 0.104,
        "nov4_base": 0.139,
    }
    for s in v["scenarios"]:
        assert s["irr"] == pytest.approx(report[s["id"]], abs=0.001), s["id"]
    assert v["weighted_irr"] == pytest.approx(0.104, abs=0.001)
    assert [m["id"] for m in v["missing_cases"]] == ["bull"]
