"""Per-item adjustment views (`x:<id>`), which the site's Exclude switches are built on.

The site subtracts each item's effect (reported - x:<id>) for the items that are on, so the
effects must add up: clean (all items) = reported - sum of the per-item effects, and each
item's view removes only that item. Owner EPS removes one-offs in every view.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from terminal.company import load_company
from terminal.judgment.adjustments import COST_LINES, Adjustment
from terminal.normalize.build import V, _apply, in_view, item_view
from tests.test_phase2 import market_home  # noqa: F401  (shared fixture)


def _adj(id_: str, musd: float) -> Adjustment:
    return Adjustment(
        id=id_,
        period="2026Q1",
        item=id_,
        amount_pretax_musd=musd,
        tax_rate=0.2,
        in_line_items=["net_income", "operating_cash_flow"],
        exclude_from=["owner_eps", "fcf"],
        provenance="test",
    )


def test_item_views_add_up_to_clean():
    a, b = _adj("fee", 2800), _adj("charge", -500)
    fcf = V(10e9, "derived")
    rep = _apply(fcf, "fcf", [a, b], "reported").value
    clean = _apply(fcf, "fcf", [a, b], "clean").value
    xa = _apply(fcf, "fcf", [a, b], item_view("fee")).value
    xb = _apply(fcf, "fcf", [a, b], item_view("charge")).value
    assert rep == 10e9
    assert xa == 10e9 - 2.8e9 and xb == 10e9 + 0.5e9  # each view removes only its own item
    assert clean == rep - ((rep - xa) + (rep - xb))  # effects add


def test_in_view():
    a = _adj("fee", 1)
    assert in_view(a, "clean") and in_view(a, "x:fee")
    assert not in_view(a, "reported") and not in_view(a, "x:other")


def test_build_stores_one_view_per_item(market_home):  # noqa: F811
    _, ctx = market_home
    views = {
        r[0] for r in ctx.conn.execute("SELECT DISTINCT view FROM quarters WHERE ticker='NFLX'")
    }
    fee, loans = "x:nflx-2026q1-wbd-fee", "x:nflx-2026q1-wbd-loan-fees"
    assert {"reported", "clean", fee, loans, "x:nflx-2025q3-brazil-tax"} < views

    def val(view, metric, fp):
        return ctx.conn.execute(
            "SELECT value FROM quarters WHERE ticker='NFLX' AND view=? AND metric=? "
            "AND fiscal_period=?",
            (view, metric, fp),
        ).fetchone()[0]

    # the fee alone moves cash that quarter; owner EPS is the same in every view
    assert val(fee, "fcf", "2026Q1") == val("clean", "fcf", "2026Q1")
    assert val("reported", "fcf", "2026Q1") - val("clean", "fcf", "2026Q1") == 2.8e9
    owner = {val(v, "owner_eps", "2026Q1") for v in views}
    assert len(owner) == 1
    # net income and EPS lose the fee and regain the deal's loan fees, after tax; owner EPS is
    # not changed a second time
    fee_at, loans_at = 2.8e9 * (1 - 0.23), 85e6 * (1 - 0.23)
    ni_f, ni_l = val(fee, "net_income", "2026Q1"), val(loans, "net_income", "2026Q1")
    ni_r, ni_c = val("reported", "net_income", "2026Q1"), val("clean", "net_income", "2026Q1")
    assert abs((ni_r - ni_f) - fee_at) < 1 and abs((ni_l - ni_r) - loans_at) < 1
    assert abs((ni_r - ni_c) - (fee_at - loans_at)) < 1
    sh = val("reported", "diluted_shares", "2026Q1")
    eps_r, eps_c = val("reported", "eps_diluted", "2026Q1"), val("clean", "eps_diluted", "2026Q1")
    assert abs((eps_r - eps_c) - (fee_at - loans_at) / sh) < 1e-9
    assert abs(owner.pop() - eps_c) < 1e-9  # owner EPS = clean EPS, once


def _operating(musd: float, **kw) -> Adjustment:
    both = ["operating_income", "net_income"]
    return Adjustment(
        id="item",
        period="2025Q3",
        item="item",
        amount_pretax_musd=musd,
        tax_rate=0.2,
        in_line_items=both,
        exclude_from=both,
        provenance="test",
        **kw,
    )


def test_an_operating_item_moves_the_cost_lines_its_filing_names():
    split = _operating(
        -100, cost_lines={"cost_of_revenue": 10, "g_and_a": -80}, cost_lines_source="x"
    )
    cost = V(500e6, "filed")
    clean = {m: _apply(cost, m, [split], "clean").value for m in ("cost_of_revenue", "g_and_a")}
    assert clean == {"cost_of_revenue": 510e6, "g_and_a": 420e6}  # a credit back in, a charge out
    assert _apply(cost, "cost_of_revenue", [split], "reported").value == 500e6
    assert _apply(cost, "marketing", [split], "clean").value == 500e6  # $30M is placed nowhere
    assert _apply(cost, "cost_of_revenue", [_operating(-100)], "clean").value == 500e6


@pytest.mark.parametrize(
    ("lines", "source", "message"),
    [
        ({"cost_of_revenue": -100}, None, "cost_lines_source"),
        ({"interest": -100}, "x", "not a cost line"),
        ({"cost_of_revenue": -101}, "x", "add to -101 of -100"),
        ({"cost_of_revenue": 100}, "x", "add to 100 of -100"),
    ],
)
def test_cost_lines_need_a_source_and_fit_the_item(lines, source, message):
    with pytest.raises(ValueError, match=message):
        _operating(-100, cost_lines=lines, cost_lines_source=source)


def test_a_cost_line_of_its_own_is_named_once():
    assert _operating(-306, own_line_source="10-K").own_line_source
    with pytest.raises(ValueError, match="own_line_source"):
        lines = {"cost_lines": {"g_and_a": -306}, "cost_lines_source": "x"}
        _operating(-306, own_line_source="10-K", **lines)


def test_excluding_brazil_moves_cost_of_revenue_and_gross_profit(market_home):  # noqa: F811
    """NFLX 2025Q3: the total and its line fall by the same $619M, so the bars reach the total."""
    _, ctx = market_home
    rows = ctx.conn.execute(
        "SELECT view, metric, value FROM quarters WHERE ticker='NFLX' AND fiscal_period='2025Q3' "
        "AND view IN ('reported', 'clean', 'x:nflx-2025q3-brazil-tax')"
    )
    v = {(r[0], r[1]): r[2] for r in rows}
    for view in ("clean", "x:nflx-2025q3-brazil-tax"):
        moved = {
            m: v[view, m] - v["reported", m]
            for m in COST_LINES | {"total_costs", "gross_profit"}
            if v["reported", m] is not None
        }
        changed = {m: x for m, x in moved.items() if x}
        assert changed == {"total_costs": -619e6, "cost_of_revenue": -619e6, "gross_profit": 619e6}


def test_metas_restructuring_lines_add_to_the_filed_charge():
    """Split by the 10-K and 10-Q tables: 2023's lines are printed, and Q4 is the rest."""
    root = Path(__file__).resolve().parents[1] / "companies"
    items = [a for a in load_company(root / "META").adjustments if "restructuring" in a.id]
    year = [a.cost_lines for a in items if a.period.startswith("2023")]
    assert {m: -sum(x[m] for x in year) for m in year[0]} == {
        "cost_of_revenue": -47, "tech_dev": 1994, "marketing": 703, "g_and_a": 802,
    }  # fmt: skip
    for a in items:
        assert sum(a.cost_lines.values()) == a.amount_pretax_musd, a.id
