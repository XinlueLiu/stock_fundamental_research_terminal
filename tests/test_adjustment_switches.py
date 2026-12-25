"""Per-item adjustment views (`x:<id>`), which the site's Exclude switches are built on.

The site subtracts each item's effect (reported - x:<id>) for the items that are on, so the
effects must add up: clean (all items) = reported - sum of the per-item effects, and each
item's view removes only that item. Owner EPS removes one-offs in every view.
"""

from __future__ import annotations

from terminal.judgment.adjustments import Adjustment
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
    fee_at, loans_at = 2.8e9 * (1 - 0.19), 85e6 * (1 - 0.19)
    ni_f, ni_l = val(fee, "net_income", "2026Q1"), val(loans, "net_income", "2026Q1")
    ni_r, ni_c = val("reported", "net_income", "2026Q1"), val("clean", "net_income", "2026Q1")
    assert abs((ni_r - ni_f) - fee_at) < 1 and abs((ni_l - ni_r) - loans_at) < 1
    assert abs((ni_r - ni_c) - (fee_at - loans_at)) < 1
    sh = val("reported", "diluted_shares", "2026Q1")
    eps_r, eps_c = val("reported", "eps_diluted", "2026Q1"), val("clean", "eps_diluted", "2026Q1")
    assert abs((eps_r - eps_c) - (fee_at - loans_at) / sh) < 1e-9
    assert abs(owner.pop() - eps_c) < 1e-9  # owner EPS = clean EPS, once
