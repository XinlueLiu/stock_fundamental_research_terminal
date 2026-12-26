"""META's unweighted Dec 23 shared cases at model precision."""

from datetime import date
from importlib import import_module
from pathlib import Path

import pytest

from terminal.company import load_company
from terminal.metrics.framework import load_framework
from terminal.prices.provider import Bar
from terminal.prices.store import save_prices
from terminal.store import connect
from terminal.valuation.scenarios import load_scenarios, run

ROOT = Path(__file__).resolve().parents[1]
META = ROOT / "companies" / "META"


@pytest.fixture
def valuation(tmp_path, monkeypatch):
    sf = load_scenarios(META)
    assert sf.as_of == date(2026, 12, 21)
    assert sf.entry_price is None
    assert sf.base.dividend_payout is None

    # The Dec 18 framework sensitivity caps exits; the Dec 21 comparison does not.
    monkeypatch.setattr("terminal.metrics.framework.trend_tripwire", lambda *_: {"status": "met"})
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(conn, "META", [Bar(sf.as_of, 722.49, 722.49)], "test")
        rules = load_framework(ROOT / "config/framework.yaml")
        return run(conn, load_company(META), sf, rules)


def test_meta_unweighted_five_year_basis(valuation):
    assert (valuation["base_year"], valuation["end_year"]) == (2026, 2031)
    assert round(valuation["eps0"], 2) == 30.70
    assert (valuation["entry_price"], valuation["entry_source"]) == (722.49, "close 2026-12-21")
    assert valuation["non_core_per_share"] == 0
    assert valuation["missing_cases"] == []
    assert valuation["weighted_irr"] is None
    assert valuation["today"]["weighted_irr"] is None
    assert valuation["probability_note"] == "No probabilities in research"
    cases = valuation["scenarios"]
    assert [case["id"] for case in cases] == ["bear", "base", "bull"]
    assert [round(case["fy_end_owner_eps"], 2) for case in cases] == [11.84, 30.66, 63.91]
    # Unlike the report's FY27 gate, the terminal uses FY26E and five years of Base growth.
    gate = valuation["today"]["gate"]
    assert gate["owner_pe"] == pytest.approx(722.49 / valuation["eps0"])
    assert gate["growth_pct"] == pytest.approx(cases[1]["eps_cagr"] * 100)


def test_start_leaves_out_what_the_page_leaves_out(monkeypatch):
    """The Dec 22 bridge plus the page's own amounts, and nothing it had taken out already."""
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    model = import_module("hyperscalers_dec2026")
    added = 0
    for item in load_company(META).adjustments:
        if item.id == "meta-2026q2-legal-severance" or (
            item.period.startswith("2026") and item.id.endswith("equity-stakes")
        ):
            after_tax = item.amount_after_tax_musd
            if after_tax is None:
                after_tax = item.amount_pretax_musd * (1 - item.tax_rate)
            added -= after_tax / 1000
    assert pytest.approx(added) == model.META_LEFT_OUT
    bridge = model.meta.finish(model.meta.anchor())
    start = model.meta_rows("Base")[0]
    assert bridge["adjustment"] == pytest.approx(-8.03 + 3.57 * 2.573)
    assert start["owner"] == pytest.approx(bridge["owner"] + added / bridge["shares"])


def test_meta_shared_comparison(valuation, monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    model = import_module("hyperscalers_dec2026")
    cases = valuation["scenarios"]
    today = {case["id"]: case["total"] for case in valuation["today"]["scenarios"]}
    for case, published, multiple in zip(cases, [-19.5, -1.1, 17.4], [20, 22, 25], strict=True):
        rows = model.meta_rows(case["id"].title())
        assert valuation["eps0"] == rows[0]["owner"]
        assert case["fy_end_owner_eps"] == rows[-1]["owner"]
        assert case["probability"] is None
        assert not case.get("excluded_from_weighting")
        assert case["exit_multiple"] == case["applied_multiple"] == multiple
        assert case["dividends"] == [2.10] * 5
        assert round(case["irr"] * 100, 1) == published
        assert today[case["id"]] == pytest.approx(case["irr"])
        exit_value = multiple * rows[-1]["owner"]
        assert case["irr"] == pytest.approx(model.meta.irr(exit_value, 722.49))
        assert case["entry_for_target"]["22"] == pytest.approx(
            model.meta.pv(22 * rows[-1]["owner"])
        )
