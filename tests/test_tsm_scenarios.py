"""TSMC's cases: the site matches the model, the model follows the four hyperscalers' spending
and the report's tables match both (decisions 289, 291)."""

import re
from pathlib import Path

import pytest

from scripts import tsm_dec2026 as model
from terminal.company import load_company
from terminal.prices.provider import Bar
from terminal.prices.store import save_prices
from terminal.store import connect
from terminal.valuation.scenarios import load_scenarios, run

ROOT = Path(__file__).resolve().parents[1] / "companies"
REPORT = (
    ROOT / "phase_research/Group-6-Semis-and-EDA/TSM-Phases-1-4-Dec24-2026.md"
).read_text(encoding="utf-8")


def _cells(start):
    row = next(x for x in REPORT.splitlines() if x.startswith(start))
    cells = row.strip("|").split("|")[1:]
    return [float(re.sub(r"[^\d.\-]", "", c.replace("−", "-"))) for c in cells]


def test_site_cases_match_the_model(tmp_path):
    sf = load_scenarios(ROOT / "TSM")
    assert sf.source.endswith("TSM-Phases-1-4-Dec24-2026.md")
    assert (sf.base.owner_eps, sf.base.dividend_payout) == (model.OWNER_2026, model.PAYOUT)
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(conn, "TSM", [Bar(sf.as_of, model.PRICE, model.PRICE)], "test")
        v = run(conn, load_company(ROOT / "TSM"), sf, {})
    assert v["weighted_irr"] is None and v["missing_cases"] == []
    assert [c["id"] for c in v["scenarios"]] == ["bear", "base", "bull"]
    for case, multiple in zip(v["scenarios"], (18, 22, 25), strict=True):
        name = case["id"].title()
        rows = model.forecast(name)
        assert case["applied_multiple"] == model.CASES[name].exit == multiple
        assert case["fy_end_owner_eps"] == pytest.approx(rows[-1]["eps"], rel=1e-12)
        assert case["irr"] == pytest.approx(model.outcome(rows, multiple)[0], abs=1e-6)


def test_ai_sales_follow_the_four_and_every_lever_points_one_way():
    for name in model.NAMES:
        paid = model.big4_spending(name)
        rows, content = model.forecast(name), 1 + model.CASES[name].content
        for i in range(1, 5):
            assert rows[i]["ai"] / rows[i - 1]["ai"] == pytest.approx(
                paid[i] / paid[i - 1] * content
            )
    bear, base, bull = (model.CASES[n] for n in model.NAMES)
    assert bear.content < base.content < bull.content
    assert bear.exit < base.exit < bull.exit
    for field in ("before_depreciation", "spend"):
        years = zip(getattr(bear, field), getattr(base, field), getattr(bull, field), strict=True)
        assert all(low < mid < high for low, mid, high in years), field
    # Non-AI sales stay below Base even when they rebound faster off the Bear trough.
    rows = zip(*(model.forecast(name) for name in model.NAMES), strict=True)
    for trio in rows:
        low, mid, high = (r["sales"] - r["ai"] for r in trio)
        assert low < mid < high
    assert bear.other[-1] > base.other[-1]


def test_depreciation_fits_the_filed_years():
    filed = {2022: 14.71, 2023: 17.05, 2024: 20.64, 2025: 22.08, 2026: model.DEPRECIATION}
    for year, actual in filed.items():
        assert model.depreciation(model.SPENT, year) == pytest.approx(actual, rel=0.08), year
    # Every dollar is charged once: nothing is left after the longest life.
    assert sum(model.depreciation({2000: 10.0}, y) for y in range(2000, 2020)) == pytest.approx(10)


def test_report_tables_match_the_model():
    rows = {n: model.forecast(n) for n in model.NAMES}
    assert "−4.3% / 11.0% / 19.8%" in REPORT
    for name, start in (("Bear", "| Bear | 18×"), ("Base", "| **Base** | **22×"),
                        ("Bull", "| Bull | 25×")):
        exit_multiple = model.CASES[name].exit
        rate, price = model.outcome(rows[name], exit_multiple)
        assert _cells(start) == [
            exit_multiple,
            pytest.approx(rows[name][-1]["eps"], abs=0.005),
            pytest.approx(100 * rate, abs=0.051),
            pytest.approx(price, abs=0.5),
            pytest.approx(100 * model.outcome(rows[name], 20)[0], abs=0.051),
        ], name
        assert _cells(f"| The four's spending, {name} |") == pytest.approx(
            model.big4_spending(name), abs=0.5
        )
        assert _cells(f"| TSMC's own spending, {name} |") == list(model.CASES[name].spend)

    ends = [rows[n][-1] for n in model.NAMES]
    for start, first, key, scale, rounding in (
        ("| Sales |", model.SALES, "sales", 1, 0.5),
        ("| Depreciation |", model.DEPRECIATION, "da", 1, 0.5),
        ("| Operating margin | 59%", model.OPERATING / model.SALES, "margin", 100, 0.5),
        ("| EPS, US$ per ADR |", model.OWNER_2026, "eps", 1, 0.005),
    ):
        expected = [scale * first, *(scale * e[key] for e in ends)]
        assert _cells(start) == pytest.approx(expected, abs=rounding), start
    for label, checked in model.check_rows():
        start = "| **Base** | 1" if label == "Base" else f"| {label} |"
        assert _cells(start) == [
            pytest.approx(100 * model.outcome(checked, model.CASES["Base"].exit)[0], abs=0.051),
            pytest.approx(checked[-1]["eps"], abs=0.005),
        ], label
