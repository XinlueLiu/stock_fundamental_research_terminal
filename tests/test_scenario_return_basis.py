"""One return basis per company at today's price: with stakes held flat or a fixed cash
dividend, the breakdown total and the hold/trim/sell status are the whole-share IRR the tiles
show; a payout model without stakes keeps the framework's growth x multiple + yield total.
The gate keeps the price less stakes. A case without an exit is marked, not left blank."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from scripts import road_dec2026 as road
from terminal.company import load_company
from terminal.metrics.framework import load_framework
from terminal.metrics.technicals import buy_zone
from terminal.prices.provider import Bar
from terminal.prices.store import save_prices, save_treasury
from terminal.site.export import summary_row
from terminal.store import connect
from terminal.valuation.scenarios import (
    ScenarioFile,
    Stress,
    irr,
    load_scenarios,
    price_for_return,
    run,
)

ROOT = Path(__file__).resolve().parent.parent
FRAMEWORK = load_framework(ROOT / "config" / "framework.yaml")
AS_OF, LATER = date(2026, 12, 11), date(2026, 12, 18)


def _run(tmp_path, ticker, sf, close, later):
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(conn, ticker, [Bar(AS_OF, close, close), Bar(LATER, later, later)], "test")
        save_treasury(conn, "DGS10", [(date(2026, 12, 17), 4.99)], "test")
        return run(conn, load_company(ROOT / "companies" / ticker), sf, FRAMEWORK)


def _file(base: dict, extra=()) -> ScenarioFile:
    cases = [
        {"id": "bear", "probability": 0.25, "exit_multiple": 20, "fy_end_owner_eps": 3.0},
        {"id": "base", "probability": 0.5, "exit_multiple": 20, "fy_end_owner_eps": 4.0},
        {"id": "bull", "probability": 0.25, "exit_multiple": 20, "fy_end_owner_eps": 5.0},
        *extra,
    ]
    return ScenarioFile.model_validate(
        {"as_of": AS_OF, "base_year": 2026, "base": base, "scenarios": cases}
    )


def test_brkb_status_reads_the_tile_return(tmp_path):
    """BRK-B at $576.17 (Dec 18): the base tile is (19 x $29.35 + $145) / $576.17 to the fifth
    root, 4.05%, below the 4.99% sell-most line. The price-less-stakes total read 5.28% and
    gave "trim"."""
    sf = load_scenarios(ROOT / "companies" / "BRK-B")
    v = _run(tmp_path, "BRK-B", sf, 560.72, 576.17)
    td = v["today"]
    rows = {r["id"]: r for r in td["scenarios"]}
    tile = ((19 * 29.35 + 145) / 576.17) ** (1 / 5) - 1
    assert rows["base"]["total"] == pytest.approx(tile)
    for r in rows.values():
        multiple, eps = {
            "bear": (17, 24.436009495168204), "base": (19, 29.35), "bull": (19, 33.84)
        }[r["id"]]
        exit_value = multiple * eps + 145
        assert r["total"] == pytest.approx(irr(576.17, exit_value, 5))
        # growth and the multiple-plus-stakes effect add to the price return (no dividend)
        assert r["eps_growth"] + r["multiple_effect"] + r["dividend_effect"] == pytest.approx(
            r["total"]
        )
    assert td["return_basis"] == "cash_flow_irr"
    assert td["status"] == "sell most" and td["lines"]["sell_most"] == pytest.approx(0.0499)
    # the gate keeps the price less the stakes
    assert td["gate"]["owner_pe"] == pytest.approx((576.17 - 145) / 21.88)


@pytest.mark.parametrize(
    "dividend", [{"dividend_payout": 0.3}, {"dividend_per_share": 0.6}], ids=["payout", "flat"]
)
def test_stakes_give_the_tile_return_under_either_dividend_model(tmp_path, dividend):
    v = _run(
        tmp_path, "GFL", _file({"owner_eps": 2.0, "non_core_per_share": 6.0, **dividend}), 50, 60
    )
    td = v["today"]
    assert td["return_basis"] == "cash_flow_irr"
    cases = {s["id"]: s for s in v["scenarios"]}
    for r in td["scenarios"]:
        s = cases[r["id"]]
        assert r["total"] == pytest.approx(
            irr(60, 20 * s["fy_end_owner_eps"] + 6, 5, s["dividends"])
        )
        assert r["current_multiple"] == pytest.approx((60 - 6) / 2.0)
    weighted = sum(w * r["total"] for w, r in zip((0.25, 0.5, 0.25), td["scenarios"], strict=True))
    assert td["weighted_irr"] == pytest.approx(weighted)
    assert td["gate"]["owner_pe"] == pytest.approx(27.0)


def test_payout_without_stakes_keeps_the_framework_total(tmp_path):
    """Unchanged: (1 + growth)(1 + multiple effect) - 1 + trailing yield, on the whole price."""
    v = _run(tmp_path, "GFL", _file({"owner_eps": 2.0, "dividend_payout": 0.3}), 50, 60)
    td = v["today"]
    assert "return_basis" not in td
    base = next(r for r in td["scenarios"] if r["id"] == "base")
    g, m = 2.0 ** (1 / 5) - 1, (20 / 30) ** (1 / 5) - 1
    assert base["total"] == pytest.approx((1 + g) * (1 + m) - 1 + td["dividend_yield"])
    assert base["current_multiple"] == pytest.approx(30.0)


def test_override_inheritance_and_zero_reach_all_views(tmp_path):
    sf = _file({"owner_eps": 2.0, "non_core_per_share": 6.0, "dividend_payout": 0.1})
    sf.scenarios[1].non_core_per_share = 9.0
    sf.scenarios[2].non_core_per_share = 0.0
    sf.treasury_10y = 4.99  # the fixture's stored yield is after the research date
    sf.rules.re_rating_test = 20
    sf.rules.line_multiples = [20]
    sf.stress_multiples = [20]
    sf.stress = [Stress(id="flat", label="Flat", eps_change=0)]
    v = _run(tmp_path, "GFL", sf, 50, 60)
    home = summary_row({
        "ticker": "GFL", "name": "GFL", "tier": 1, "prices": [], "scenarios": v, "technicals": None,
    }, None)
    assert v["non_core_per_share"] == 9
    for case, today, stakes in zip(v["scenarios"], v["today"]["scenarios"], (6, 9, 0), strict=True):
        assert case["non_core_per_share"] == stakes
        exit_price = 20 * case["fy_end_owner_eps"] + stakes
        cash = case["dividends"]
        assert case["irr"] == case["irr_grid"]["20"] == case["re_rating_irr"]
        assert case["irr"] == pytest.approx(irr(50, exit_price, 5, cash))
        assert case["entry_for_target"]["20"] == pytest.approx(
            price_for_return(exit_price, 0.15, 5, cash)
        )
        assert home["cases"][case["id"]]["today"] == today["total"]
        assert today["total"] == pytest.approx(irr(60, exit_price, 5, cash))
        assert today["current_multiple"] == pytest.approx((60 - stakes) / 2)
    base = v["scenarios"][1]
    assert buy_zone(v, [], [], LATER)["top"] == base["entry_for_target"]["20"]
    assert v["lines"]["20"]["sell_most"] == pytest.approx(
        price_for_return(89, 0.0499, 5, base["dividends"])
    )
    assert v["stress"][0]["irr"]["20"] == irr(50, 49, 5, [0.2] * 5)
    assert v["today"]["gate"]["owner_pe"] == pytest.approx(25.5)


def test_a_case_without_an_exit_is_marked(tmp_path):
    extra = [{"id": "haircut", "fy_end_owner_eps": 3.2}]
    v = _run(tmp_path, "GFL", _file({"owner_eps": 2.0, "dividend_payout": 0.0}, extra), 50, 60)
    rows = {r["id"]: r for r in v["today"]["scenarios"]}
    assert rows["haircut"] == {
        "id": "haircut",
        "label": "haircut",
        "case": None,
        "total": None,
        "no_exit": True,
    }
    assert "no_exit" not in rows["base"]


def test_road_without_stakes_keeps_the_framework_total(tmp_path):
    """A real no-stakes, no-dividend company: ROAD at $80 reads growth x multiple effect on
    the whole price, with no cash-flow basis, as before."""
    sf = load_scenarios(ROOT / "companies" / "ROAD")
    td = _run(tmp_path, "ROAD", sf, road.PRICE, 80.0)["today"]
    assert "return_basis" not in td
    base = next(r for r in td["scenarios"] if r["id"] == "base")
    end, now = road.result("Base")[0][-1]["eps"], road.OWNER_2026
    g, m = (end / now) ** (1 / 5) - 1, (20 / (80.0 / now)) ** (1 / 5) - 1
    assert base["total"] == pytest.approx((1 + g) * (1 + m) - 1)
    assert td["gate"]["owner_pe"] == pytest.approx(80.0 / now)
