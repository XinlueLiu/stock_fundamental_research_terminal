"""MA, V, SPGI, MSFT, GOOGL and SNPS cases from the December research (Lue, Dec 21): the engine's
returns at the close on as_of are checked by discounting their own cash flows, then against
the research's published returns."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from scripts import googl_dec2026, msft_dec2026
from terminal.company import load_company
from terminal.prices.provider import Bar
from terminal.prices.store import save_prices
from terminal.store import connect
from terminal.valuation.scenarios import irr, load_scenarios, run

COMPANIES = Path(__file__).resolve().parent.parent / "companies"

# ticker: (as_of, Tiingo close on as_of, FY0, research returns by case, research weighted)
CASES = {
    "MA": (date(2026, 12, 11), 661.33, 19.74, {"bear": 0.034, "base": 0.080, "bull": 0.101}, 0.074),
    "V": (date(2026, 12, 11), 429.40, 12.87, {"bear": 0.031, "base": 0.072, "bull": 0.082}, 0.064),
    "SPGI": (
        date(2026, 12, 11),
        459.89,
        17.37,
        {"bear": 0.074, "base": 0.112, "bull": 0.150},  # the report's 25x column (decision 281)
        0.112,  # those three at 25/50/25; the report weights only 20x and 22x
    ),
    "MSFT": (
        date(2026, 12, 21),
        458.76,
        18.513445,
        {"bear": -0.0320, "base": 0.0714, "bull": 0.1527},
        None,
    ),
    "GOOGL": (
        date(2026, 12, 21),
        290.16,
        10.823111,
        {"bear": -0.1138, "base": 0.0258, "bull": 0.1263},
        None,
    ),
}


def _valuation(tmp_path, ticker, close):
    sf = load_scenarios(COMPANIES / ticker)
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(conn, ticker, [Bar(sf.as_of, close, close)], "test")
        return sf, run(conn, load_company(COMPANIES / ticker), sf, {})


def _present_value(case, rate):
    return case["applied_multiple"] * case["fy_end_owner_eps"] / (1 + rate) ** 5 + sum(
        d / (1 + rate) ** (y + 1) for y, d in enumerate(case["dividends"])
    )


@pytest.mark.parametrize("ticker", list(CASES))
def test_returns_at_the_close_on_as_of(tmp_path, ticker):
    as_of, close, eps0, research, research_weighted = CASES[ticker]
    sf, v = _valuation(tmp_path, ticker, close)
    assert (sf.as_of, sf.entry_price, v["eps0"]) == (as_of, None, eps0)
    assert v["entry_source"] == f"close {as_of}" and v["missing_cases"] == []
    cases = {c["id"]: c for c in v["scenarios"]}
    assert list(cases) == ["bear", "base", "bull"]
    for k, case in cases.items():
        assert _present_value(case, case["irr"]) == pytest.approx(close), k
        # Rounding (0.0005) plus the payout convention: SPGI's report starts Bear's dividend
        # at $4.15, the engine at its payout on Bear's own EPS ($4.00), 0.0003 a year.
        assert case["irr"] == pytest.approx(research[k], abs=0.0007), k
    if research_weighted is None:
        assert v["weighted_irr"] is None and v["probability_note"] == "No probabilities in research"
    else:
        assert v["weighted_irr"] == pytest.approx(
            0.25 * cases["bear"]["irr"] + 0.5 * cases["base"]["irr"] + 0.25 * cases["bull"]["irr"]
        )
        assert v["weighted_irr"] == pytest.approx(research_weighted, abs=0.0006)


def test_payouts_are_the_research_dividend_over_fy27_owner_eps():
    payout = {t: load_scenarios(COMPANIES / t).base.dividend_payout for t in ("MA", "V", "SPGI")}
    assert payout == {
        "MA": pytest.approx(4.00 / 22.75, abs=0.0005),
        "V": pytest.approx(3.12 / 14.60, abs=0.0005),
        "SPGI": pytest.approx(4.15 / 19.38, abs=0.0005),
    }
    msft = load_scenarios(COMPANIES / "MSFT").base
    assert (msft.dividend_payout, msft.dividend_per_share) == (None, 3.92)  # $0.98 x 4


def test_msft_matches_the_dec22_model_at_the_common_exit(tmp_path):
    _, v = _valuation(tmp_path, "MSFT", msft_dec2026.PRIMARY_PRICE)
    assert v["eps0"] == msft_dec2026.TTM_OWNER
    for case in v["scenarios"]:
        eps = msft_dec2026.cy31(msft_dec2026.run_case(case["id"]).rows)
        assert case["fy_end_owner_eps"] == pytest.approx(eps, rel=1e-12)
        assert case["exit_multiple"] == case["applied_multiple"] == 22
        assert case["dividends"] == [msft_dec2026.DPS] * 5
        assert case["entry_for_target"]["22"] == pytest.approx(msft_dec2026.pv(eps, 22))


def test_googl_matches_the_dec22_model_at_the_common_exit(tmp_path):
    _, v = _valuation(tmp_path, "GOOGL", googl_dec2026.PRICE)
    assert v["eps0"] == googl_dec2026.TTM_OWNER
    for case in v["scenarios"]:
        eps = googl_dec2026.simulate(googl_dec2026.CASES[case["id"].title()])[2031]["owner"]
        assert case["fy_end_owner_eps"] == pytest.approx(eps, rel=1e-12)
        assert case["exit_multiple"] == case["applied_multiple"] == 22
        assert case["dividends"] == [googl_dec2026.DPS] * 5
        assert case["entry_for_target"]["22"] == pytest.approx(googl_dec2026.pv(eps))


def test_snps_keeps_the_filed_anchor_and_reproduces_the_refresh(tmp_path):
    sf, v = _valuation(tmp_path, "SNPS", 474.32)
    assert (sf.as_of, v["eps0"], v["entry_price"]) == (date(2026, 12, 17), 10.464, 474.32)
    cases = {c["id"]: c for c in v["scenarios"]}
    assert all(not c["dividends"] for c in cases.values())  # SNPS pays none
    # The Dec 13 refresh's returns are exit-only at its $435 (Dec 11 close).
    research = {"bear": 0.064, "base": 0.126, "bull": 0.152}
    at_435 = {k: irr(435.0, 25 * c["fy_end_owner_eps"], 5) for k, c in cases.items()}
    assert at_435 == pytest.approx(research, abs=0.0005)
    weighted = 0.25 * at_435["bear"] + 0.5 * at_435["base"] + 0.25 * at_435["bull"]
    assert weighted == pytest.approx(0.117, abs=0.0005)
    for k, c in cases.items():
        assert c["irr"] == pytest.approx((25 * c["fy_end_owner_eps"] / 474.32) ** 0.2 - 1), k
