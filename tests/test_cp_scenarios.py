"""CPKC's cases (decision 305): the site matches the model, the report's tables match the scripts,
Bear is an ordinary downturn, and the levers and money identities hold."""

import re
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from scripts import cp_dec2026 as cp
from scripts import cp_survival_dec2026 as survival
from terminal.company import load_company
from terminal.prices.provider import Bar
from terminal.prices.store import save_prices
from terminal.store import connect
from terminal.valuation.scenarios import irr, load_scenarios, run

ROOT = Path(__file__).resolve().parents[1] / "companies"
NAME = "CPKC-Phases-1-4-Dec24-2026.md"
REPORT = (ROOT / "phase_research/Group-4-Physical-Infrastructure" / NAME).read_text("utf-8")
CLOSES = (cp.DEC18, cp.DEC22, cp.DEC24)


def _shown(rate):
    return f"{100 * rate:.1f}%".replace("-", "−")


def _cells(start):
    (row,) = [x for x in REPORT.splitlines() if x.startswith(start)]
    cells = [re.sub(r"[^\d.\-]", "", c.replace("−", "-")) for c in row.strip("|").split("|")[1:]]
    return [float(c) if c else None for c in cells]


def _eps(case):
    return cp.forecast(case).eps


def test_scenario_file_holds_the_model():
    sf = load_scenarios(ROOT / "CP")
    assert sf.source.endswith(NAME) and sf.as_of == date(2026, 12, 18)
    assert sf.base.owner_eps == pytest.approx(cp.start()["eps"] / cp.FX, rel=1e-12)
    assert (sf.rules.own_history_cap, sf.rules.dead_anchor_cap) == (None, None)
    assert sf.rules.re_rating_test == 22
    assert [s.id.title() for s in sf.scenarios] == list(cp.CASES)
    for case in sf.scenarios:
        forecast = cp.forecast(cp.CASES[case.id.title()])
        assert case.probability is None and case.exit_multiple == forecast.exit
        assert case.fy_end_owner_eps == pytest.approx(forecast.eps, rel=1e-12)
        dividends = sf.cash_dividends(case)
        assert dividends == pytest.approx(forecast.dividends, rel=1e-12)
        for price in CLOSES:
            site = irr(price, case.exit_multiple * case.fy_end_owner_eps, 5, dividends)
            assert site == pytest.approx(cp.result(case.id.title(), price)[1], abs=1e-9)


def test_approved_returns():
    """Exit, 2031 EPS in C$ and US$, and the return at the December 18, 22 and 24 closes."""
    approved = {
        "Bear": (18, 6.77, 4.72, 0.2, -0.4, -0.9),
        "Base": (25, 8.22, 5.73, 11.1, 10.4, 9.9),
        "Bull": (25, 10.64, 7.42, 17.0, 16.3, 15.7),
    }
    for name, figures in approved.items():
        end = cp.result(name)[0][-1]
        rates = [round(100 * cp.result(name, p)[1], 1) for p in CLOSES]
        eps = round(end["eps_cad"], 2), round(end["eps"], 2)
        assert (cp.CASES[name].exit, *eps, *rates) == figures


def test_site_engine_gives_the_approved_returns(tmp_path):
    sf = load_scenarios(ROOT / "CP")
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(conn, "CP", [Bar(sf.as_of, cp.DEC18, cp.DEC18),
                                 Bar(date(2026, 12, 24), cp.DEC24, cp.DEC24)], "test")
        v = run(conn, load_company(ROOT / "CP"), sf, {})
    assert v["weighted_irr"] is None and v["missing_cases"] == []
    today = {c["id"]: c["total"] for c in v["today"]["scenarios"]}
    for case in v["scenarios"]:
        name = case["id"].title()
        assert case["applied_multiple"] == cp.CASES[name].exit
        assert case["irr"] == pytest.approx(cp.result(name)[1], abs=1e-9)
        assert today[case["id"]] == pytest.approx(cp.result(name, cp.DEC24)[1], abs=1e-9)


def test_bear_is_an_ordinary_downturn_that_recovers():
    drop, low, back = survival.size(cp.CASES["Bear"])
    assert survival.ORDINARY < -drop < survival.WORST and low == 2029 and back > 0
    assert round(survival.ORDINARY / survival.WORST, 2) == cp.ORDINARY
    bear, base, bull = (cp.result(n)[0] for n in cp.NAMES)
    for key in ("rtm", "operating"):
        assert [r[key] for r in bear[:2]] == [r[key] for r in base[:2]]
    for low, mid, high in zip(bear[2:], base[2:], bull[2:], strict=True):
        assert low["eps"] < mid["eps"] < high["eps"]


def test_money_adds_up():
    """Tax, cash, debt and leverage tie in every case and year."""
    for case in cp.CASES.values():
        rows = cp.forecast(case).rows
        for before, row in zip(rows, rows[1:], strict=False):
            taxed = (row["operating"] - row["interest"] + cp.PENSION) * (1 - cp.TAX)
            assert row["income"] == pytest.approx(taxed)
            revenue_less_costs = row["revenue"] * (1 - row["ratio"] / 100)
            assert row["operating"] == pytest.approx(revenue_less_costs)
            spent = row["bought"] + cp.PAYOUT * row["income"]
            assert row["debt"] - before["debt"] == pytest.approx(spent - row["free_cash"])
            if row["bought"]:
                assert row["leverage"] == pytest.approx(cp.LEVERAGE)
            else:  # only Bear's bad year: all spare cash pays down debt
                assert case.slump and row["year"] == 2029 and row["debt"] < before["debt"]


def test_levers_move_the_right_way():
    base = _eps(cp.BASE)
    better = [
        {"price": cp.flat(0.03)}, {"inflation": cp.flat(0.01)}, {"capex": cp.flat(2600)},
        {"volume": cp.CASES["Bull"].volume}, {"fx": cp.FX / 1.05},
    ]
    worse = [
        {"price": cp.flat(0.01)}, {"inflation": cp.flat(0.02)}, {"lost": cp.flat(0.01)},
        {"renewal": 0.076}, {"pension": 0}, {"amortized": True}, {"fx": cp.FX * 1.05},
    ]
    assert all(_eps(replace(cp.BASE, **change)) > base for change in better)
    assert all(_eps(replace(cp.BASE, **change)) < base for change in worse)
    # Non-cash items change profit, not free cash flow, beyond the interest on what is bought.
    for change in ({"pension": 0}, {"amortized": True}):
        first = cp.forecast(replace(cp.BASE, **change)).rows[1]
        assert first["free_cash"] == pytest.approx(cp.forecast(cp.BASE).rows[1]["free_cash"], abs=5)


def test_report_case_tables_match_the_model():
    assert "—" not in REPORT and "–" not in REPORT
    for name, case in cp.CASES.items():
        forecast = cp.forecast(case)
        rate = cp.MODEL.rate
        bold = "**" if name == "Base" else ""
        cells = [
            name, f"{case.exit}×", f"C${forecast.rows[-1]['eps_cad']:.2f} / ${forecast.eps:.2f}",
            *(_shown(rate(forecast, price=p)[0]) for p in CLOSES),
            f"${rate(forecast)[1]:.0f}", _shown(rate(forecast, 22, cp.DEC24)[0]),
        ]
        assert "| " + " | ".join(f"{bold}{c}{bold}" for c in cells) + " |" in REPORT
        grid = [" / ".join(_shown(rate(forecast, m, p)[0]) for p in CLOSES)
                for m in (18, 20, 22, 25)]
        assert f"| {name} | " + " | ".join(grid) + " |" in REPORT
        assert _cells(f"| EPS, {name}, C$ |") == [
            pytest.approx(r["eps_cad"], abs=0.0051) for r in forecast.rows]
    rows = cp.forecast(cp.BASE).rows
    for label, key, near in (
        ("Ton-miles, billions", "rtm", 0.051), ("Total revenue", "revenue", 0.51),
        ("Fuel", "fuel", 0.51), ("Other costs", "other_costs", 0.51),
        ("Core operating income", "operating", 0.51), ("Operating ratio, %", "ratio", 0.051),
        ("Interest", "interest", 0.51), ("Core income", "income", 0.51),
        ("Free cash flow", "free_cash", 0.51), ("Average shares, millions", "shares", 0.51),
    ):
        assert _cells(f"| {label} |") == [pytest.approx(r[key], abs=near) for r in rows], label
    assert _cells("| Buybacks |")[1:] == [pytest.approx(r["bought"], abs=0.51) for r in rows[1:]]


def test_report_stress_and_check_tables_match_the_model():
    for rows, exits in ((cp.stress_rows, True), (cp.check_rows, False)):
        for closes in zip(*map(rows, CLOSES), strict=True):
            label, multiple, eps, _ = closes[0]
            cells = [label, *([f"{multiple}×"] if exits else []), f"${eps:.2f}",
                     *(_shown(row[3]) for row in closes)]
            assert "| " + " | ".join(cells) + " |" in REPORT


def test_what_the_price_needs():
    """The report's 2031 EPS and exit for 15% a year from the December 24 close."""
    forecast = cp.forecast(cp.BASE)
    dividends = forecast.dividends
    assert "C$10.37, or 15.4% growth" in REPORT and "about 31.5×" in REPORT
    assert irr(cp.DEC24, 25 * 10.37 / cp.FX, 5, dividends) == pytest.approx(0.15, abs=1e-4)
    assert irr(cp.DEC24, 31.5 * forecast.eps, 5, dividends) == pytest.approx(0.15, abs=1e-3)
    assert (10.37 / forecast.rows[0]["eps_cad"]) ** 0.2 - 1 == pytest.approx(0.154, abs=5e-4)


def test_survival_table_matches_the_sums():
    sums = list(survival.SUMS.values())
    for start, values in {
        "| Cash: September 30": [s.cash for s in sums],
        "| Cash made over three years": [s.yearly * s.years for s in sums],
        "| Debt due |": [-s.due for s in sums],
        "| **Left, before the credit line**": [s.left for s in sums],
        "| Left, with the unused": [s.with_line for s in sums],
    }.items():
        assert _cells(start) == pytest.approx(values, abs=0.51), start
    assert sums[0].left < 0 < sums[0].with_line  # "probably": it needs the line or a pause
    assert f"{survival.leverage():.2f} times EBITDA against {survival.LIMIT:.2f}" in REPORT
    assert f"profit falls {survival.limit_reached():.1%}" in REPORT.replace("\n", " ").replace(
        "  ", " ")
