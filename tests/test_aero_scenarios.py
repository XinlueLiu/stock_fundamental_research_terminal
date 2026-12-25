"""GE Aerospace and Safran's shared cases (decision 304): the site matches each model, the reports'
tables match the models, and the fleet, exits and downturn are the same in both."""

import re
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from scripts import aero_survival_dec2026 as survival
from scripts import cfm_dec2026 as cfm
from scripts import ge_dec2026 as ge
from scripts import safry_dec2026 as safry
from terminal.company import load_company
from terminal.prices.provider import Bar
from terminal.prices.store import save_prices
from terminal.store import connect
from terminal.valuation.scenarios import irr, load_scenarios, run

ROOT = Path(__file__).resolve().parents[1] / "companies"
REPORTS = ROOT / "phase_research/Group-5-Aerospace-Aftermarket"
MODELS = {
    "GE": (ge, "GE-Phases-1-4-Dec24-2026.md"),
    "SAFRY": (safry, "SAFRY-Phases-1-4-Dec24-2026-r2.md"),
}
BOTH = pytest.mark.parametrize("ticker", list(MODELS))


def _report(ticker):
    return (REPORTS / MODELS[ticker][1]).read_text(encoding="utf-8")


def _cells(report, start):
    (row,) = [x for x in report.splitlines() if x.startswith(start)]
    cells = [re.sub(r"[^\d.\-]", "", c.replace("−", "-")) for c in row.strip("|").split("|")[1:]]
    return [float(c) if c else None for c in cells]


def _shown(rate):
    return f"{100 * rate:.1f}%".replace("-", "−")


@BOTH
def test_scenario_file_holds_the_model(ticker):
    model, report = MODELS[ticker]
    sf = load_scenarios(ROOT / ticker)
    assert sf.source.endswith(report) and sf.as_of == date(2026, 12, 18)
    assert sf.base.owner_eps == pytest.approx(model.OWNER_2026, rel=1e-12)
    assert (sf.rules.own_history_cap, sf.rules.dead_anchor_cap) == (None, None)
    assert [s.id.title() for s in sf.scenarios] == list(model.CASES)
    for case in sf.scenarios:
        forecast = model.forecast(model.CASES[case.id.title()])
        assert case.probability is None and case.exit_multiple == forecast.exit
        assert case.fy_end_owner_eps == pytest.approx(forecast.eps, rel=1e-12)
        dividends = sf.cash_dividends(case)
        assert dividends == pytest.approx(forecast.dividends, rel=1e-12)
        for price in (model.PRICE, model.LATEST):
            site = irr(price, case.exit_multiple * case.fy_end_owner_eps, 5, dividends)
            assert site == pytest.approx(model.result(case.id.title(), price)[1], abs=1e-9)


@BOTH
def test_site_engine_gives_the_approved_returns(tmp_path, ticker):
    model = MODELS[ticker][0]
    sf = load_scenarios(ROOT / ticker)
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(conn, ticker, [Bar(sf.as_of, model.PRICE, model.PRICE),
                                   Bar(date(2026, 12, 22), model.LATEST, model.LATEST)], "test")
        v = run(conn, load_company(ROOT / ticker), sf, {})
    assert v["weighted_irr"] is None and v["missing_cases"] == []
    today = {c["id"]: c["total"] for c in v["today"]["scenarios"]}
    for case in v["scenarios"]:
        name = case["id"].title()
        assert case["applied_multiple"] == cfm.EXITS[name]
        assert case["irr"] == pytest.approx(model.result(name)[1], abs=1e-9)
        assert today[case["id"]] == pytest.approx(model.result(name, model.LATEST)[1], abs=1e-9)


@pytest.mark.parametrize(
    ("ticker", "bear", "base", "bull"),
    [
        ("GE", (20, 11.40, -6.8, -7.2), (25, 15.82, 4.0, 3.4), (25, 19.25, 8.1, 7.6)),
        ("SAFRY", (20, 4.36, 2.6, 1.7), (25, 5.77, 13.1, 12.1), (25, 6.73, 16.5, 15.6)),
    ],
)
def test_approved_returns(ticker, bear, base, bull):
    model = MODELS[ticker][0]
    for name, approved in zip(model.CASES, (bear, base, bull), strict=True):
        end = model.result(name)[0][-1]["eps"]
        rates = [round(100 * model.result(name, p)[1], 1) for p in (model.PRICE, model.LATEST)]
        assert (model.CASES[name].exit, round(end, 2), *rates) == approved


def test_triumph_deal_barely_moves_safran():
    """The decision's figures are before the deal; it adds less than 0.1 points to each."""
    approved = {"Bear": (4.35, 2.5, 1.6), "Base": (5.75, 13.0, 12.1), "Bull": (6.71, 16.5, 15.5)}
    for name, case in safry.CASES.items():
        without = safry.forecast(replace(case, triumph=False))
        rates = [safry.MODEL.rate(without, price=p)[0] for p in (safry.PRICE, safry.LATEST)]
        assert (round(without.eps, 2), *(round(100 * r, 1) for r in rates)) == approved[name]
        assert 0 < safry.result(name)[1] - rates[0] < 0.001


def test_both_companies_share_the_fleet_the_exits_and_the_downturn():
    for name in cfm.NAMES:
        mine, theirs = ge.CASES[name], safry.CASES[name]
        assert mine.fleet is theirs.fleet and mine.exit == theirs.exit == cfm.EXITS[name]
    for model in (ge, safry):
        bear, base = (model.forecast(model.CASES[n]).rows for n in ("Bear", "Base"))
        assert [r["segments"] for r in bear[:3]] == [r["segments"] for r in base[:3]]
        assert bear[3]["segments"] / bear[2]["segments"] - 1 == pytest.approx(-cfm.FALL)
        assert bear[4]["segments"] / bear[3]["segments"] - 1 == pytest.approx(cfm.BACK)
        drop, low, back = survival.size(model)
        assert 0.041 < -drop < 0.158 and low == 2029 and back > 0


@BOTH
def test_cases_stay_in_order_every_year(ticker):
    model = MODELS[ticker][0]
    base, bull = model.CASES["Base"], model.CASES["Bull"]
    for field in ("visits", "price", "leap", "big"):
        pairs = zip(getattr(base.fleet, field), getattr(bull.fleet, field), strict=True)
        assert all(low <= high for low, high in pairs), field
    bear, base, bull = (model.result(n)[0] for n in cfm.NAMES)
    for low, mid, high in zip(bear[2:], base[2:], bull[2:], strict=True):
        assert low["eps"] < mid["eps"] < high["eps"]


def test_safran_buys_shares_with_its_own_record_after_2028():
    assert round(safry.RECORD, 3) == 0.298
    rows = safry.result("Base")[0]
    assert [r["bought"] for r in rows[:2]] == [safry.PLANNED] * 2
    for row in rows[2:]:
        assert row["bought"] == pytest.approx(safry.RECORD * row["free"])
    bear = safry.result("Bear")[0]
    assert bear[2]["bought"] == pytest.approx(safry.RECORD * bear[2]["free"] / 2)
    assert all(safry.forecast(c).cash == 0 for c in safry.CASES.values())


@BOTH
def test_report_tables_match_the_model(ticker):
    model, report = MODELS[ticker][0], _report(ticker)
    assert "—" not in report
    for name, case in model.CASES.items():
        forecast = model.forecast(case)
        rate, price = model.MODEL.rate(forecast)
        shown = "**Base** | **" if name == "Base" else f"{name} | "
        assert _cells(report, f"| {shown}{case.exit}×") == [
            case.exit,
            pytest.approx(forecast.eps, abs=0.0051),
            pytest.approx(100 * rate, abs=0.051),
            pytest.approx(100 * model.result(name, model.LATEST)[1], abs=0.051),
            pytest.approx(price, abs=0.51),
            pytest.approx(100 * model.MODEL.rate(forecast, 22)[0], abs=0.051),
        ], name
        pairs = [" / ".join(_shown(model.MODEL.rate(forecast, x, p)[0])
                            for p in (model.PRICE, model.LATEST)) for x in (18, 20, 22, 25)]
        assert f"| {name} | " + " | ".join(pairs) + " |" in report
        assert _cells(report, f"| EPS, {name} |") == pytest.approx(
            [r["eps"] for r in forecast.rows], abs=0.0051)
    operating = [r["operating"] for r in model.forecast(model.CASES["Base"]).rows]
    assert _cells(report, "| Operating profit |") == pytest.approx(operating, abs=0.0051)


@BOTH
def test_report_stress_tables_match_the_model(ticker):
    model, report = MODELS[ticker][0], _report(ticker)
    text = report.split("## Stress tests, not cases", 1)[1].split("\n## ", 1)[0]
    for rows in (model.stress_rows, model.check_rows):
        for (label, multiple, eps, rate), (*_, latest) in zip(
                rows(), rows(model.LATEST), strict=True):
            cells = (label, f"{multiple}×", f"${eps:.2f}", _shown(rate), _shown(latest))
            assert "| " + " | ".join(cells) + " |" in text


def test_safran_report_walks_from_the_old_base_and_shows_the_other_uses_of_cash():
    report = _report("SAFRY")
    changes = list(safry.walk().values())
    assert changes[-1][1] == safry.result("Base")[0][-1]["eps"]
    assert sum(change for change, _ in changes) == pytest.approx(changes[-1][1])
    for change, value in changes[1:]:
        assert f"| +{change:.2f} | ${value:.2f} |" in report
    for case in safry.uses_of_cash().values():
        forecast = safry.forecast(case)
        rates = [_shown(safry.MODEL.rate(forecast, price=p)[0])
                 for p in (safry.PRICE, safry.LATEST)]
        assert re.search(rf"\${forecast.eps:.2f}\W.*{rates[0]}\W+{rates[1]}", report)
    for year, bought in safry.BOUGHT.items():
        cells = [int(c.strip().replace(",", "").replace("−", "-")) for c in next(
            x for x in report.splitlines() if x.startswith(f"| {year} |")).split("|")[2:5]]
        assert (cells[0], cells[2]) == (safry.FREE_CASH_FLOW[year], bought)


def test_survival_sums():
    left = {name: (round(s.left, 2), round(s.with_line, 2)) for name, s in survival.SUMS.items()}
    assert left == {
        "GE, 2020-21 again": (-2.17, 0.83),
        "GE, and the dividend is paused": (1.73, 4.73),
        "GE, dividend paused, insurance needs $2B a year": (-2.27, 0.73),
        "GE, without CPP": (5.26, 8.26),
        "SAFRY, 2020 for two years": (-2.33, -0.33),
        "SAFRY, and the dividend is paused": (0.73, 2.73),
        "SAFRY, dividend paused, hedge deposits as in 2022": (-3.10, -1.10),
    }


@BOTH
def test_survival_tables_match_the_sums(ticker):
    report = _report(ticker)
    sums = [s for name, s in survival.SUMS.items() if name.startswith(ticker)]
    # The report lists GE's and Safran's sums in the script's order.
    for start, values in {
        "| Cash today": [s.cash for s in sums],
        "| Cash made or used over the slump": [s.yearly * s.years for s in sums],
        "| Payments due": [-s.due for s in sums],
        "| **Left, before the credit line**": [s.left for s in sums],
        "| Left, with the unused credit line": [s.with_line for s in sums],
    }.items():
        assert _cells(report, start) == pytest.approx(values, abs=0.0051), start
    assert "**Probably, by pausing the dividend" in report
