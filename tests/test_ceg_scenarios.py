"""Constellation's cases (decision 307): the site matches the model, the report's tables match the
scripts, no output is sold twice, and Bear is an ordinary downturn."""

import re
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from scripts import ceg_dec2026 as ceg
from scripts import ceg_survival_dec2026 as survival
from terminal.company import load_company
from terminal.prices.provider import Bar
from terminal.prices.store import save_prices
from terminal.store import connect
from terminal.valuation.scenarios import irr, load_scenarios, run

ROOT = Path(__file__).resolve().parents[1] / "companies"
NAME = "CEG-Phases-1-4-Dec24-2026-r2.md"
REPORT = (ROOT / "phase_research/Group-8-Standalones" / NAME).read_text("utf-8")
CLOSES = (ceg.PRICE, ceg.LATEST, ceg.NEWEST)
BASE = ceg.CASES["Base"]


def _shown(rate):
    return f"{100 * rate:.1f}%".replace("-", "−")


def _cells(start):
    (row,) = [x for x in REPORT.splitlines() if x.startswith(start)]
    cells = [re.sub(r"[^\d.\-]", "", c.replace("−", "-")) for c in row.strip("|").split("|")[1:]]
    return [float(c) if c else None for c in cells]


def _line(*cells, bold=False):
    mark = "**" if bold else ""
    return "| " + " | ".join(f"{mark}{c}{mark}" for c in cells) + " |"


def _returns(forecast, multiple=None):
    return [_shown(ceg.MODEL.rate(forecast, multiple, p)[0]) for p in CLOSES]


def test_scenario_file_holds_the_model():
    sf = load_scenarios(ROOT / "CEG")
    assert sf.source.endswith(NAME) and sf.as_of == date(2026, 12, 18)
    assert sf.base.owner_eps == pytest.approx(ceg.OWNER_2026, rel=1e-12)
    assert (sf.rules.own_history_cap, sf.rules.dead_anchor_cap) == (None, None)
    assert sf.rules.re_rating_test == ceg.EXITS["Bear"]
    assert [s.id.title() for s in sf.scenarios] == list(ceg.CASES)
    for case in sf.scenarios:
        forecast = ceg.forecast(ceg.CASES[case.id.title()])
        assert case.probability is None and case.exit_multiple == forecast.exit
        assert case.fy_end_owner_eps == pytest.approx(forecast.eps, rel=1e-12)
        dividends = sf.cash_dividends(case)
        assert dividends == pytest.approx(forecast.dividends, rel=1e-12)
        for price in CLOSES:
            site = irr(price, case.exit_multiple * case.fy_end_owner_eps, 5, dividends)
            assert site == pytest.approx(ceg.result(case.id.title(), price)[1], abs=1e-9)


def test_site_engine_gives_the_approved_returns(tmp_path):
    sf = load_scenarios(ROOT / "CEG")
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(conn, "CEG", [Bar(sf.as_of, ceg.PRICE, ceg.PRICE),
                                  Bar(date(2026, 12, 24), ceg.NEWEST, ceg.NEWEST)], "test")
        v = run(conn, load_company(ROOT / "CEG"), sf, {})
    assert v["weighted_irr"] is None and v["missing_cases"] == []
    today = {c["id"]: c["total"] for c in v["today"]["scenarios"]}
    for case in v["scenarios"]:
        name = case["id"].title()
        assert case["applied_multiple"] == ceg.EXITS[name]
        assert case["irr"] == pytest.approx(ceg.result(name)[1], abs=1e-9)
        assert today[case["id"]] == pytest.approx(ceg.result(name, ceg.NEWEST)[1], abs=1e-9)


def test_approved_returns():
    """Exit, 2031 EPS, the return at the December 18, 22 and 24 closes, and the price for 15%."""
    approved = {
        "Bear": (18, 14.24, -0.4, -0.9, -1.0, 135),
        "Base": (20, 20.44, 9.1, 8.6, 8.5, 211),
        "Bull": (22, 28.00, 18.2, 17.7, 17.6, 314),
    }
    for name, figures in approved.items():
        rows, _, price = ceg.result(name)
        rates = [round(100 * ceg.result(name, p)[1], 1) for p in CLOSES]
        assert (ceg.CASES[name].exit, round(rows[-1]["eps"], 2), *rates, round(price)) == figures


def test_no_output_is_sold_twice():
    """Contracts take output from the open row; only uprates add any."""
    for case in ceg.CASES.values():
        for i in range(6):
            lines = ceg.margins(case, i)
            contracted = ceg.SIGNED[i] + case.more[i]
            open_ = lines["floor"] / case.floor[i]
            assert open_ + contracted - ceg.UPRATES[i] == pytest.approx(ceg.OPEN[i])
            assert lines["new_contracts"] == pytest.approx(
                contracted * (case.floor[i] + case.premium))


def test_money_adds_up():
    for name, case in ceg.CASES.items():
        for i, row in enumerate(ceg.forecast(case).rows):
            assert row["net"] == pytest.approx(row["pretax"] * (1 - ceg.TAX))
            capital = ceg.BASELINE[i] + ceg.FUEL_BOUGHT[i]
            cash = row["net"] + ceg.DEPRECIATION[i] + row["fuel"] - capital
            assert row["free_cash"] == pytest.approx(cash)
            if i:
                eps = (row["net"] - ceg.STOCK_PAY[i]) / row["shares"]
                assert row["eps"] == pytest.approx(eps), name


def test_bear_is_an_ordinary_downturn_that_recovers():
    drop, low, back = survival.size()
    assert survival.ORDINARY < -drop < survival.WORST and low == 2030 and back > 0
    bear, base, bull = (ceg.result(n)[0] for n in ceg.CASES)
    assert [r["pretax"] for r in bear[:2]] == [r["pretax"] for r in base[:2]]
    assert round(bear[2]["pretax"] / bear[1]["pretax"] - 1, 3) == -0.121
    for worse, mid, better in zip(bear[2:], base[2:], bull[2:], strict=True):
        assert worse["eps"] < mid["eps"] < better["eps"]
    assert _cells("| **Bear: 2028 to 2029**") == [-12.1]
    assert _cells("| Bear: 2028 to its low in 2030") == [round(100 * drop, 1)]
    assert _cells("| Ordinary: Exelon") == [round(-100 * survival.ORDINARY, 1)]
    assert _cells("| Worst that fits") == [round(-100 * survival.WORST, 1)]
    assert "about $20 per MWh below" in REPORT and round(ceg.bear_price()) == -20
    assert "profit would drop 24%" in REPORT and round(100 * ceg.floor_fall()) == -24


def test_levers_move_the_right_way():
    base = ceg.forecast(BASE).eps
    better = [{"west": (76.0, 0.02)}, {"hub": (50.0, 0.02)}, {"premium": 45}, {"gas": 0.05},
              {"more": (0, 0, 0, 5, 20, 35)}, {"floor": ceg.FLOOR_BULL}, {"trading": 0.4}]
    worse = [{"price_cut": 0.25}, {"lost_twh": 16}, {"om_extra": 0.3}, {"bonus": 0.1},
             {"signed_kept": 0.5}, {"retail": 0.0}, {"flat_shares": True}]
    assert all(ceg.forecast(replace(BASE, **change)).eps > base for change in better)
    assert all(ceg.forecast(replace(BASE, **change)).eps < base for change in worse)


def test_report_case_tables_match_the_model():
    assert not set("—–") & set(REPORT)
    for name, case in ceg.CASES.items():
        forecast = ceg.forecast(case)
        price = f"${ceg.MODEL.rate(forecast)[1]:.0f}"
        cells = (name, f"{case.exit}×", f"${forecast.eps:.2f}", *_returns(forecast), price)
        assert _line(*cells, bold=name == "Base") in REPORT
        grid = [" / ".join(_returns(forecast, x)) for x in (18, 20, 22, 25)]
        assert _line(name, *grid) in REPORT
        assert _cells(f"| EPS, {name} |") == pytest.approx(
            [r["eps"] for r in forecast.rows], abs=0.0051)
    base = ceg.forecast(BASE)
    prices = [f"${ceg.MODEL.rate(base, x)[1]:.0f}" for x in (18, 20, 22, 25)]
    assert _line("Base, price for 15%", *prices) in REPORT
    for name, forecast in ceg.by_the_growth_rule().items():
        price = f"${ceg.MODEL.rate(forecast)[1]:.0f}"
        assert _line(f"{name} at the rule's exit", f"{forecast.exit}×", f"${forecast.eps:.2f}",
                     *_returns(forecast), price) in REPORT


def test_report_forecast_table_matches_base():
    rows = ceg.forecast(BASE).rows
    for label, value in {
        "Older contracts, with Illinois": lambda r: r["illinois"] + r["contracted"],
        "2026 and later contracts": lambda r: r["new_contracts"],
        "Open nuclear at the floor": lambda r: r["floor"],
        "Profit above the floor, and trading": lambda r: r["above_floor"],
        "Gas plants": lambda r: r["gas"],
        "Capacity, wind and solar": lambda r: r["capacity_wind"],
        "Retail margin": lambda r: r["retail"],
        "Nuclear fuel": lambda r: -r["fuel"],
        "EBITDA": lambda r: r["ebitda"],
        "Profit before tax": lambda r: r["pretax"],
        "Free cash before growth projects": lambda r: r["free_cash"],
    }.items():
        assert _cells(f"| {label} |") == pytest.approx([value(r) for r in rows], abs=0.0051), label
    assert f"(${sum(r['bought'] for r in rows):.1f}B in 2027-31)" in REPORT
    adjusted = [r["net"] / r["shares"] for r in rows[:2]]
    assert _line("2026 adjusted EPS", f"${adjusted[0]:.2f}", "$12.50 to $12.80") in REPORT
    assert f"Before stock pay it is ${adjusted[1]:.2f};" in REPORT


def test_report_checks_match_the_model():
    for year, (mine, low, high) in ceg.company_match().items():
        assert f"${mine:.2f}" in REPORT and f"${low:.2f} to ${high:.2f}" in REPORT, year
    assert f"${ceg.above_floor_2027():.2f}B" in REPORT
    eps, growth = ceg.needed()
    assert f"needs 2031 EPS of ${eps:.2f}, which is {growth:.1%} growth a year" in REPORT
    eps, rate = ceg.recent_pace()
    assert f"gives ${eps:.2f} in 2031 and {rate:.1%} a year" in REPORT
    multiples = [f"{price / eps:.1f}×" for price, eps in ceg.OWN_MULTIPLES.values()]
    assert _line("Before stock pay", *multiples) in REPORT


def test_report_stress_tables_match_the_model():
    text = REPORT.split("## Stress tests, not cases", 1)[1].split("\n## ", 1)[0]
    for rows in (ceg.stress_rows, ceg.check_rows):
        for (label, exit_, eps, first), (*_, second), (*_, third) in zip(
                *(rows(p) for p in CLOSES), strict=True):
            cells = (label, f"{exit_}×", f"${eps:.2f}", *map(_shown, (first, second, third)))
            assert _line(*cells) in text


def test_survival_sums_match_the_report():
    """Left before and with unused bank lines, US$ billions."""
    left = {n: (round(s.left, 2), round(s.with_line, 2)) for n, s in survival.SUMS.items()}
    assert left == {
        "2009-11 again": (-3.84, 4.14),
        "and the receivables line ends": (-3.84, 3.04),
        "and power prices jump (collateral as in 2022-23)": (-5.68, 2.30),
        "and banks withdraw uncommitted letters of credit": (-6.98, 1.00),
        "and a cut to junk": (-7.49, 0.49),
        "and a cut to junk, new projects stopped": (-4.45, 3.53),
        "and junk, jump and letters together, projects stopped": (-9.43, -1.45),
    }
    shown = [v for n, v in left.items() if n != "and the receivables line ends"]
    starts = ("| 2009-11 again", "| and power prices jump", "| and banks withdraw",
              "| and a cut to junk", "| and junk, with", "| Junk, jump and letters")
    assert [tuple(_cells(s)) for s in starts] == shown
    assert "about 2.7 times" in REPORT and round(survival.leverage()[2], 1) == 2.7
    assert "**Probably, but only with its bank lines.**" in REPORT
