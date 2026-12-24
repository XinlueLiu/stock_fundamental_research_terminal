"""TCEHY's cases: the site matches the model, the model follows the shared rules and the
report's tables match both (decisions 285, 286 and 300)."""

import re
from pathlib import Path

import pytest

from scripts import tcehy_dec2026 as model
from terminal.company import load_company
from terminal.prices.provider import Bar
from terminal.prices.store import save_prices
from terminal.store import connect
from terminal.valuation.scenarios import load_scenarios, run

ROOT = Path(__file__).resolve().parents[1] / "companies"
REPORT = (
    ROOT / "phase_research/Group-7-China-and-Attention/TCEHY-Phases-1-4-Dec24-2026.md"
).read_text(encoding="utf-8")


def _cells(start):
    row = next(x for x in REPORT.splitlines() if x.startswith(start))
    return [
        float(re.sub(r"[^\d.\-]", "", c.replace("−", "-"))) for c in row.strip("|").split("|")[1:]
    ]


def test_site_cases_match_the_model(tmp_path):
    sf = load_scenarios(ROOT / "TCEHY")
    assert sf.base.owner_eps == pytest.approx(model.FY26_EPS / model.FX, rel=1e-12)
    assert sf.base.dividend_per_share == pytest.approx(model.DPS / model.FX, rel=1e-12)
    assert sf.base.non_core_per_share == pytest.approx(model.STAKES / model.FX, rel=1e-12)
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(conn, "TCEHY", [Bar(sf.as_of, model.PRICE, model.PRICE)], "test")
        v = run(conn, load_company(ROOT / "TCEHY"), sf, {})
    assert v["weighted_irr"] is None and v["missing_cases"] == []
    assert [c["id"] for c in v["scenarios"]] == ["bear", "base", "bull"]
    for case in v["scenarios"]:
        source = model.CASES[case["id"].title()]
        eps, rate, _ = model.outcome(source)
        assert case["fy_end_owner_eps"] == pytest.approx(eps / model.FX, rel=1e-12)
        assert case["applied_multiple"] == source.exit
        assert case["irr"] == pytest.approx(rate, abs=1e-6)


def test_cases_follow_the_shared_rules():
    for name, margin in (
        ("Base", (model.AVERAGE + model.RECENT) / 2),
        ("Bull", model.RECENT),
    ):
        end = model.simulate(model.CASES[name])[2031]
        gain = (end["core"] - model.FY26_CORE) / (end["sales"] - model.SALES)
        assert gain == pytest.approx(margin), name
    bear, base = model.CASES["Bear"], model.CASES["Base"]
    end = model.simulate(bear)[2031]
    assert end["core"] / end["sales"] == pytest.approx(model.FY26_CORE / model.SALES)
    assert bear.spend[0] == base.spend[0] and bear.ai == base.ai
    # Its own 2022 cut and 2023 rise [filed], then back to 2028's level.
    changes = [b / a - 1 for a, b in zip(bear.spend[1:], bear.spend[2:], strict=False)]
    assert changes[:2] == pytest.approx([-0.461, 0.326], abs=0.001)
    assert bear.spend[-1] == bear.spend[1]
    assert len({c.life for c in model.CASES.values()}) == 1


def test_surplus_cash_buys_shares_only_after_debt_is_repaid():
    for name, case in model.CASES.items():
        for row in model.simulate(case).values():
            assert row["debt"] >= model.NET_DEBT - 1e-9, name
            assert row["bought"] == 0 or row["debt"] == pytest.approx(model.NET_DEBT), name


def test_only_base_and_bull_get_a_higher_multiple_and_buybacks_pay_it():
    exits = {name: case.exit for name, case in model.CASES.items()}
    assert exits == {"Bear": 10.5, "Base": 15, "Bull": 15}
    base = model.CASES["Base"]
    assert model.outcome(base, 15)[0] < model.outcome(base, 10.5)[0]


def test_report_tables_match_the_model():
    rows = {"Bear": "| Bear | 10.5×", "Base": "| **Base** | **15×", "Bull": "| Bull | 15×"}
    for name, start in rows.items():
        case = model.CASES[name]
        eps, rate, price = model.outcome(case)
        assert _cells(start) == [
            case.exit,
            pytest.approx(eps / model.FX, abs=0.005),
            pytest.approx(100 * rate, abs=0.051),
            pytest.approx(price, abs=0.5),
            pytest.approx(100 * model.outcome(case, model.TODAY)[1], abs=0.051),
        ], name

    ends = [model.simulate(model.CASES[n])[2031] for n in ("Bear", "Base", "Bull")]
    for start, first, key, rounding in (
        ("| Sales |", model.SALES, "sales", 0.5),
        ("| Core before depreciation |", model.FY26_CORE, "core", 0.5),
        ("| AI loss before depreciation | 4", model.FY26_AI, "ai", 0.5),
        ("| Depreciation |", model.FY26_DA, "da", 0.5),
        ("| Operating profit after stock pay |", model.FY26_OI, "oi", 0.5),
        ("| Shares, billions |", model.SHARES, "shares", 0.005),
        ("| EPS, RMB |", model.FY26_EPS, "owner", 0.051),
    ):
        expected = [first, *(e[key] for e in ends)]
        assert _cells(start) == pytest.approx(expected, abs=rounding), start

    labels = {
        "New sales earn today's average": "| New sales earn today's average, 42% |",
        "New sales earn the recent margin": "| New sales earn the recent margin, 67% |",
        "AI losses 20 higher from 2027": "| AI loss 20 a year higher |",
        "AI losses fall to zero by 2031": "| AI loss falls to zero by 2031 |",
        "Spending stays at 260": "| Spending stays at 260 |",
        "Spending cut 20% a year from 2029": "| Spending cut 20% a year from 2029 |",
        "Equipment life 5 years": "| Equipment lasts five years |",
    }
    cases = dict(model.sensitivities())
    for label, start in labels.items():
        expected = [100 * model.outcome(cases[label], m)[1] for m in (15, 10.5)]
        assert _cells(start) == pytest.approx(expected, abs=0.051), label
