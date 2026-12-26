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
from terminal.valuation.scenarios import load_scenarios, run

COMPANIES = Path(__file__).resolve().parent.parent / "companies"

# ticker: (as_of, Tiingo close on as_of, FY0, research returns by case, research weighted)
CASES = {
    "MSFT": (
        date(2026, 12, 21),
        458.76,
        17.989053,
        {"bear": -0.032, "base": 0.116, "bull": 0.187},
        None,
    ),
    "GOOGL": (
        date(2026, 12, 21),
        290.16,
        10.823111,
        {"bear": -0.039, "base": 0.055, "bull": 0.156},
        None,
    ),
    "AMZN": (
        date(2026, 12, 21),
        269.62,
        7.409247605596288,
        {"bear": -0.150, "base": 0.071, "bull": 0.169},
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
        assert case["irr"] == pytest.approx(research[k], abs=0.0007), k
    if research_weighted is None:
        assert v["weighted_irr"] is None and v["probability_note"] == "No probabilities in research"
    else:
        assert v["weighted_irr"] == pytest.approx(
            0.25 * cases["bear"]["irr"] + 0.5 * cases["base"]["irr"] + 0.25 * cases["bull"]["irr"]
        )
        assert v["weighted_irr"] == pytest.approx(research_weighted, abs=0.0006)


def test_msft_dividend_is_the_declared_rate():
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


def test_amzn_starts_from_the_pages_owner_eps():
    """Filed EPS of the four quarters less every item in adjustments.yaml (Lue, 2026-12-26)."""
    filed = {  # EPS, diluted shares in millions
        "2025Q4": (1.95, 10863),
        "2026Q1": (2.78, 10874),
        "2026Q2": (5.75, 10903),
        "2026Q3": (1.89, 10929),
    }
    start = sum(eps for eps, _ in filed.values())
    for item in load_company(COMPANIES / "AMZN").adjustments:
        if item.period in filed:
            start -= item.owner_effect_usd() / 1e6 / filed[item.period][1]
    assert load_scenarios(COMPANIES / "AMZN").base.owner_eps == pytest.approx(start, abs=1e-6)


def test_amzn_ftc_penalty_is_not_taxed():
    """$1.0B is a civil penalty, $1.5B refunds at 21%; the cost drawing still moves $2.5B."""
    (ftc,) = (
        a for a in load_company(COMPANIES / "AMZN").adjustments if a.id == "amzn-2025q3-ftc"
    )
    assert ftc.amount_pretax_musd == -2500 and ftc.own_line_source
    assert ftc.owner_effect_usd() / 1e6 == pytest.approx(-(1000 + 1500 * 0.79))
