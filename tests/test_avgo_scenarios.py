"""Broadcom's cases: the site matches the model, every lever points one way, cash adds up and
the report's tables match the model (decisions 290, 291)."""

import re
from pathlib import Path

import pytest

from scripts import avgo_dec2026 as model
from terminal.company import load_company
from terminal.prices.provider import Bar
from terminal.prices.store import save_prices
from terminal.store import connect
from terminal.valuation.scenarios import load_scenarios, run

ROOT = Path(__file__).resolve().parents[1] / "companies"
REPORT = (
    ROOT / "phase_research/Group-6-Semis-and-EDA/AVGO-Phases-1-4-Dec23-2026.md"
).read_text(encoding="utf-8")


def _cells(start):
    row = next(x for x in REPORT.splitlines() if x.startswith(start))
    cells = row.strip("|").split("|")[1:]
    return [float(re.sub(r"[^\d.\-]", "", c.replace("−", "-"))) for c in cells]


def test_site_cases_match_the_model(tmp_path):
    sf = load_scenarios(ROOT / "AVGO")
    assert (sf.base.owner_eps, sf.base.dividend_per_share) == (model.OWNER_2026, model.DIVIDEND)
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(conn, "AVGO", [Bar(sf.as_of, model.PRICE, model.PRICE)], "test")
        v = run(conn, load_company(ROOT / "AVGO"), sf, {})
    assert v["weighted_irr"] is None and v["missing_cases"] == []
    assert [c["id"] for c in v["scenarios"]] == ["bear", "base", "bull"]
    for case, multiple in zip(v["scenarios"], (12, 18, 22), strict=True):
        name = case["id"].title()
        rows = model.forecast(name)
        assert case["applied_multiple"] == model.CASES[name].exit == multiple
        assert case["fy_end_owner_eps"] == pytest.approx(rows[-1]["eps"], rel=1e-12)
        assert case["irr"] == pytest.approx(model.outcome(rows, multiple)[0], abs=1e-6)


def test_every_lever_points_one_way():
    bear, base, bull = (model.CASES[n] for n in model.NAMES)
    assert bear.exit < base.exit < bull.exit and bear.chips < base.chips < bull.chips
    assert bear.loss > base.loss == bull.loss == 0
    for field in ("share", "chip_margin", "software"):
        years = zip(getattr(bear, field), getattr(base, field), getattr(bull, field), strict=True)
        assert all(low <= mid <= high for low, mid, high in years), field
    # The 2028 jump is on order in Base; after it the share only holds.
    assert len(set(base.share[1:])) == 1


def test_kept_cash_and_guarantee_losses_change_shares_not_sales():
    base = model.CASES["Base"]
    plain = model.forecast("Base")
    for change in (dict(buyback=0.5), dict(loss=0.5)):
        changed = model.forecast("Base", model.replace(base, **change))
        assert [r["sales"] for r in changed] == [r["sales"] for r in plain]
        assert changed[-1]["shares"] > plain[-1]["shares"]
        assert changed[-1]["eps"] < plain[-1]["eps"]


def test_report_tables_match_the_model():
    for name, start in (("Bear", "| Bear | 12×"), ("Base", "| **Base** | **18×"),
                        ("Bull", "| Bull | 22×")):
        rows, multiple = model.forecast(name), model.CASES[name].exit
        rate, price = model.outcome(rows, multiple)
        assert _cells(start) == [
            multiple,
            pytest.approx(rows[-1]["eps"], abs=0.005),
            pytest.approx(100 * rate, abs=0.051),
            pytest.approx(price, abs=0.5),
            pytest.approx(100 * model.outcome(rows, 20)[0], abs=0.051),
        ], name
        for start, values, rounding in (
            (f"| The four's spending, {name} |", model.big4_spending(name), 0.5),
            (f"| Broadcom's AI sales, {name} |", [r["ai"] for r in rows], 0.5),
            (f"| EPS, {name} |", [r["eps"] for r in rows], 0.005),
        ):
            assert _cells(start) == pytest.approx(values, abs=rounding), start
    for label, change in model.checks():
        checked = model.forecast("Base", **change)
        start = "| **Base** | 9" if label == "Base" else f"| {label} |"
        assert _cells(start) == [
            pytest.approx(100 * model.outcome(checked, model.CASES["Base"].exit)[0], abs=0.051),
            pytest.approx(checked[-1]["eps"], abs=0.005),
        ], label
