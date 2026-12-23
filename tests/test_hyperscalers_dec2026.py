"""The four hyperscalers share one rule per case; the report's tables match the model."""

import re
from pathlib import Path

import pytest

from scripts import hyperscalers_dec2026 as shared

REPORT = (
    Path(__file__).resolve().parents[1]
    / "companies/phase_research/Group-1-Hyperscalers/Hyperscalers-Shared-Cases-Dec23-2026.md"
).read_text(encoding="utf-8")
NAMES = {"MSFT": "Microsoft", "GOOGL": "Alphabet", "AMZN": "Amazon", "META": "Meta"}


def test_base_and_bull_new_sales_earn_the_stated_margin():
    for name, rule in (("Base", shared.halfway), ("Bull", shared.recent)):
        r = shared.summary("MSFT", name)
        gain = (r["cash"][1] - r["cash"][0]) / (r["sales"][1] - r["sales"][0])
        assert gain == pytest.approx(rule("MSFT")), name

        end = shared.amzn.simulate(shared.AMZN_CASES[name])[2031]
        gain = (end["aws_cash"] - shared.amzn.AWS_CASH) / (end["aws"] - shared.amzn.AWS)
        assert gain == pytest.approx(rule("AWS")), name

        googl = shared.googl
        end = googl.simulate(shared.GOOGL_CASES[name])[2031]
        start = sum(googl.SERVICES.values()) + googl.CLOUD - googl.TPU
        fixed = googl.OTHER_BETS - googl.OTHER_BETS_LOSS - googl.FINES
        cash = end["ebitda"] - end["tpu"] * 0.30 - fixed
        gain = (cash - start * googl.cash_margin()) / (end["services"] + end["cloud"] - start)
        assert gain == pytest.approx(rule("GOOGL")), name

    rows = shared.meta_rows("Base")
    first, end = rows[0], rows[-1]
    apps = end["sales"] - end["ex_da"] + end["rl"]
    average = shared.EVIDENCE["Meta apps"][0]
    gain = (apps - first["sales"] * average) / (end["sales"] - first["sales"])
    assert gain == pytest.approx(shared.halfway("Meta apps"))


def test_cases_differ_only_in_demand_margin_and_spending():
    for cases in (shared.GOOGL_CASES, shared.AMZN_CASES):
        assert len({(c.life, c.server_share) for c in cases.values()}) == 1
    runs = [shared.msft_case(name).scenario for name in shared.NAMES]
    assert len({(s["short_life"], s["short_share"], s["tax"]) for s in runs}) == 1


def test_bear_spending_is_cut_a_fifth_a_year_and_never_limits_azure():
    for path in (
        shared.GOOGL_CASES["Bear"].spend,
        shared.AMZN_CASES["Bear"].spend,
        shared.META_SPEND["Bear"],
    ):
        assert path[0] == path[1]
        assert [b / a for a, b in zip(path[1:], path[2:], strict=False)] == pytest.approx(
            [0.8] * 3, abs=0.001
        )
    fleet = shared.msft_case("Bear").fleet
    assert all(year.realized < year.ceiling for y, year in fleet.items() if y > 27)


@pytest.mark.parametrize("ticker", list(NAMES))
def test_report_summary_matches_the_model(ticker):
    row = next(x for x in REPORT.splitlines() if x.startswith(f"| {NAMES[ticker]}, $"))
    cells = [c.strip(" *") for c in row.strip("|").split("|")]
    exits = shared.EXIT[ticker]
    assert cells[1] == " / ".join(f"{exits[name]}×" for name in shared.NAMES)
    for cell, name in zip(cells[2:5], shared.NAMES, strict=True):
        eps = shared.summary(ticker, name)["eps"]
        rate = shared.annual_return(ticker, eps, exits[name])
        assert float(re.sub("[%]", "", cell.replace("−", "-"))) == pytest.approx(
            100 * rate, abs=0.051
        ), name
    assert float(cells[5].strip("$")) == pytest.approx(
        shared.summary(ticker, "Base")["eps"], abs=0.005
    )
