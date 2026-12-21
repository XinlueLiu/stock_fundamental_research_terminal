"""META's December cases preserve the valuation basis and the research distribution."""

from datetime import date
from pathlib import Path

import pytest

from terminal.company import load_company
from terminal.prices.provider import Bar
from terminal.prices.store import save_prices
from terminal.store import connect
from terminal.valuation.scenarios import load_scenarios, run

META = Path(__file__).resolve().parents[1] / "companies" / "META"


def test_meta_december_paths_use_research_cash_and_applied_exits(tmp_path, monkeypatch):
    sf = load_scenarios(META)
    assert sf.as_of == date(2026, 12, 9)
    assert sf.entry_price is None
    assert sf.base.dividend_payout is None

    # The research's dead-anchor rule would bind at 20x, but Lue chose 22x.
    monkeypatch.setattr("terminal.metrics.framework.trend_tripwire", lambda *_: {"status": "met"})
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(
            conn,
            "META",
            [Bar(sf.as_of, 651.17, 651.17), Bar(date(2026, 12, 18), 712.46, 712.46)],
            "test",
        )
        valuation = run(conn, load_company(META), sf, {})

    assert (valuation["base_year"], valuation["end_year"], valuation["eps0"]) == (
        2026,
        2031,
        30.34,
    )
    assert (valuation["entry_price"], valuation["entry_source"]) == (651.17, "close 2026-12-09")
    assert valuation["today"]["price"] == 712.46
    assert valuation["missing_cases"] == []
    cases = {case["id"]: case for case in valuation["scenarios"]}
    assert list(cases) == ["bear", "base", "bull", "plateau"]
    assert {key: case["fy_end_owner_eps"] for key, case in cases.items()} == {
        "bear": 5.14,
        "base": 31.46,
        "bull": 46.44,
        "plateau": 36.55,
    }
    assert {key: case["probability"] for key, case in cases.items()} == {
        "bear": None,
        "base": 0.50,
        "bull": 0.25,
        "plateau": 0.25,
    }
    assert [key for key, case in cases.items() if case.get("excluded_from_weighting")] == ["bear"]
    for case in cases.values():
        assert case["applied_multiple"] == 22
        assert case["dividends"] == [2.10] * 5
        exit_value = case["fy_end_owner_eps"] * 22
        rate = case["irr"]
        present_value = exit_value / (1 + rate) ** 5 + sum(
            2.10 / (1 + rate) ** year for year in range(1, 6)
        )
        assert present_value == pytest.approx(651.17)

    # The blend is the mean of the stated case IRRs, with Bear still shown separately.
    assert valuation["weighted_irr"] == pytest.approx(
        0.50 * cases["base"]["irr"] + 0.25 * (cases["bull"]["irr"] + cases["plateau"]["irr"])
    )
    assert f"{valuation['weighted_irr']:+.2%}" == "+4.35%"
    today = {case["id"]: case["total"] for case in valuation["today"]["scenarios"]}
    assert valuation["today"]["weighted_irr"] == pytest.approx(
        0.50 * today["base"] + 0.25 * (today["bull"] + today["plateau"])
    )
    assert valuation["probability_note"] is None
