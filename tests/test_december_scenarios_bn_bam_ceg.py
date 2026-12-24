"""BN, BAM and CEG scenarios: Base, Bull and the extra cases from the December reruns (Lue,
Dec 21), Bear from decision 302. The cases and exits as entered, no weights, and the engine's
returns at the Dec 11 close against an independent computation. CEG matches its report (same
untaxed, near-proportional dividends); BN differs by its report's taxed, separately grown
dividend schedule. BAM pays the report's schedule before tax, and its Bear pays what it earns."""

from datetime import date
from pathlib import Path

import pytest

from terminal.company import load_company
from terminal.prices.provider import Bar
from terminal.prices.store import save_prices
from terminal.store import connect
from terminal.valuation.scenarios import load_scenarios, run

COMPANIES = Path(__file__).resolve().parent.parent / "companies"

BAM_BEAR = (
    1.9780098592422646,
    2.2458860916475474,
    2.416280400269828,
    2.6938266489802527,
    3.044202263758335,
)
BAM_PATH = (2.19, 2.39, 2.60, 2.84, 3.09)
# ticker: Dec 11 close, FY0 owner EPS, payout (None: a stated path), {case: (FY31 EPS, exit)}
CASES = {
    "BN": (
        41.62,
        2.72,
        0.103,
        {
            "bear": (3.6066007416510777, 14),
            "base": (4.00, 15.3),
            "bull": (4.74, 15.3),
            "history_anchored": (3.49, 15.3),
            "ex_carry": (3.57, 17.1),
        },
    ),
    "BAM": (
        51.21,
        1.77,
        None,
        {
            "bear": (BAM_BEAR[-1], 20),
            "base": (3.39, 22),
            "bull": (3.90, 22),
            "history_anchored": (3.12, 22),
            "ex_carry": (3.14, 22),
        },
    ),
    "CEG": (
        225.93,
        11.77,
        0.145,
        {
            "bear": (15.592486522205537, 18),
            "base": (21.19, 19.2),
            "haircut": (17.32, 19.2),
            "bear_enhanced": (15.55, 19.2),
            "mgmt_path": (18.58, 19.2),
            "nov4_base": (21.77, 19.2),
        },
    ),
}


def _payout_path(eps0, eps5, payout):
    g = (eps5 / eps0) ** 0.2
    return [payout * eps0 * g ** (y + 1) for y in range(4)] + [payout * eps5]


def _irr(price, eps5, multiple, dividends):
    """Bisection on NPV (no engine code)."""
    cash = [*dividends[:4], dividends[4] + multiple * eps5]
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
def test_cases_without_weights_and_their_returns(ticker, tmp_path, monkeypatch):
    # A met revenue tripwire must not move exits: no file here sets a dead-anchor cap.
    monkeypatch.setattr("terminal.metrics.framework.trend_tripwire", lambda *_: {"status": "met"})
    close, eps0, payout, cases = CASES[ticker]
    sf, v = _run(ticker, tmp_path)
    assert (sf.as_of, sf.entry_price) == (date(2026, 12, 11), None)
    assert (v["entry_price"], v["entry_source"]) == (close, "close 2026-12-11")
    assert (v["eps0"], v["dividend_payout"]) == (eps0, payout)
    got = {s["id"]: s for s in v["scenarios"]}
    assert list(got) == list(cases)
    for k, (eps5, multiple) in cases.items():
        s = got[k]
        assert (s["fy_end_owner_eps"], s["applied_multiple"], s["probability"]) == (
            eps5,
            multiple,
            None,
        ), k
        if payout is None:
            dividends = BAM_BEAR if k == "bear" else BAM_PATH
        else:
            dividends = _payout_path(eps0, eps5, payout)
        assert s["dividends"] == pytest.approx(list(dividends)), k
        assert s["irr"] == pytest.approx(_irr(close, eps5, multiple, dividends), abs=1e-6), k
    assert v["weighted_irr"] is None
    assert v["probability_note"] == "No probabilities in research"


def test_ceg_matches_its_report_and_has_no_bull(tmp_path):
    # §3.3 at 19.2x: base 13.3, haircut 8.9, enhanced bear 6.6, slide-22 10.4, Nov 4 base
    # 13.9. The report grows the dividend 10% a year. Its political bear (8.1) is now a stress
    # test in scripts/ceg_dec2026.py; checked here at the report's exit.
    _, v = _run("CEG", tmp_path)
    report = {
        "base": 0.133,
        "haircut": 0.089,
        "bear_enhanced": 0.066,
        "mgmt_path": 0.104,
        "nov4_base": 0.139,
    }
    got = {s["id"]: s["irr"] for s in v["scenarios"] if s["id"] != "bear"}
    assert got == pytest.approx(report, abs=0.001)
    political = _irr(225.93, 16.71, 19.2, _payout_path(11.77, 16.71, 0.145))
    assert political == pytest.approx(0.081, abs=0.001)
    assert [m["id"] for m in v["missing_cases"]] == ["bull"]
