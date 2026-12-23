"""Cases from the December research (Lue, Dec 21 to 23): the engine's returns at the close on
as_of are checked by discounting their own cash flows, then against the published returns."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from scripts import hyperscalers_dec2026 as shared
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
        {"bear": -0.049, "base": 0.116, "bull": 0.187},
        None,
    ),
    "GOOGL": (
        date(2026, 12, 21),
        290.16,
        10.823111,
        {"bear": -0.113, "base": 0.055, "bull": 0.156},
        None,
    ),
    "AMZN": (
        date(2026, 12, 21),
        269.62,
        7.232644,
        {"bear": -0.197, "base": 0.071, "bull": 0.169},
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


@pytest.mark.parametrize(
    ("ticker", "close", "eps0", "dividend", "base_exit"),
    [
        ("MSFT", 458.76, shared.msft.TTM_OWNER, 3.92, 25),
        ("GOOGL", 290.16, shared.googl.TTM_OWNER, 0.88, 22),
        ("AMZN", 269.62, shared.amzn.TTM_OWNER, 0, 25),
        ("META", 722.49, shared.meta_rows("Base")[0]["owner"], 2.1, 22),
    ],
)
def test_hyperscalers_match_the_shared_model(
    tmp_path, ticker, close, eps0, dividend, base_exit
):
    _, v = _valuation(tmp_path, ticker, close)
    assert v["eps0"] == eps0
    exits = {"bear": 20, "base": base_exit, "bull": 25}
    assert {name.lower(): m for name, m in shared.EXIT[ticker].items()} == exits
    for case in v["scenarios"]:
        eps = shared.summary(ticker, case["id"].title())["eps"]
        assert case["fy_end_owner_eps"] == pytest.approx(eps, rel=1e-12)
        exit_multiple = exits[case["id"]]
        assert case["exit_multiple"] == case["applied_multiple"] == exit_multiple
        assert sum(case["dividends"]) == pytest.approx(5 * dividend)
        assert case["irr"] == pytest.approx(shared.annual_return(ticker, eps, exit_multiple))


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
