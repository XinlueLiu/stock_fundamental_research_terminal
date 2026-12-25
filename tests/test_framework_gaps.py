"""Framework gaps (2026-12-04): owner EPS after SBC with the filed tax rate, expected
return at today's price, the Nov 14 gate, the sensitivity grid, liquidity and return on
capital, the passed-ideas log and the newsletter tripwire export.

Filed numbers come from the frozen SEC fixture; prices are synthetic (test_phase2)."""

from __future__ import annotations

import pytest

from terminal import pipeline
from terminal.metrics import framework as fw
from terminal.metrics.series import Store
from terminal.valuation import scenarios as sc
from tests.test_phase2 import market_home  # noqa: F401  (shared fixture)

GATE = {
    "owner_pe_max": 25,
    "owner_pe_abs_max": 30,
    "high_growth_min": 20,
    "peg_max": 2.0,
    "peg_growth_cap": 20,
}


# ---- owner EPS after SBC -------------------------------------------------------------------
def test_tax_rate_ties_to_the_filed_rate(nflx):
    rows = [r for r in nflx["results"] if r.check == "tax_rate_tieout"]
    assert len(rows) >= 8 and all(r.status == "pass" for r in rows), [
        (r.period, r.expected, r.actual) for r in rows if r.status != "pass"
    ]


def test_owner_eps_after_sbc_bridge(nflx):
    store = Store(nflx["ctx"].conn, "NFLX")
    get = lambda m, pt="Q": {p.fiscal_period: p.value for p in store.series(m, "reported", pt)}  # noqa: E731
    sbc, rate, sh = get("sbc"), get("tax_rate"), get("diluted_shares")
    own, own_sbc, ps = get("owner_eps"), get("owner_eps_sbc"), get("sbc_after_tax_per_share")
    fp = "2026Q3"
    assert ps[fp] == pytest.approx(sbc[fp] * (1 - rate[fp]) / sh[fp])
    assert own_sbc[fp] == pytest.approx(own[fp] - ps[fp])
    fy = get("owner_eps_sbc", "FY")["2025FY"]
    assert fy == pytest.approx(sum(own_sbc[f"2025Q{i}"] for i in range(1, 5)))
    oy = fw.owner_eps_year(nflx["ctx"].conn, nflx["ctx"].company, 2025)
    assert oy.owner_eps_sbc == pytest.approx(fy) and oy.quarters[0].tax_rate is not None


def test_fact_exclusion_falls_back_to_fy_minus_9m(nflx):
    """The 2017 10-K tagged its $79.1M Tax Act charge as total Q4 income tax; company.yaml
    excludes it, so Q4 = FY - 9M from the same filings."""
    ctx = nflx["ctx"]
    q4 = next(
        p for p in Store(ctx.conn, "NFLX").series("income_tax") if p.fiscal_period == "2017Q4"
    )
    assert q4.value == pytest.approx(-73_608_000 - -19_421_000) and q4.status == "derived"
    rows = [r for r in nflx["results"] if r.check == "verify_fact_exclusion"]
    assert rows and all(r.status == "pass" for r in rows)
    assert sum("79.1 million" in r.detail for r in rows) == 1
    nv = [n for n in pipeline.framework_view(ctx)["not_verified"] if n["kind"] == "exclusion"]
    assert nv and "IncomeTaxExpenseBenefit" in nv[0]["item"]


def test_stale_exclusion_is_flagged(nflx):
    from terminal.company import FactExclusion

    ctx = nflx["ctx"]
    bogus = FactExclusion(
        concept="IncomeTaxExpenseBenefit",
        start="2017-10-01",
        end="2017-12-31",
        value=1.0,
        reason="t",
    )
    old = ctx.company.config.fact_exclusions
    try:
        ctx.company.config.fact_exclusions = [bogus]
        (r,) = pipeline.exclusion_results(ctx)
        assert r.status == "flag" and "matches no filed fact" in r.detail
    finally:
        ctx.company.config.fact_exclusions = old


# ---- expected return, gate, sensitivity ---------------------------------------------------
def test_expected_return_decomposition():
    # EPS 2 -> 4 in 5 years; price 40 = 20x today; exit 20x: return = EPS growth only
    r = sc.expected_return(40, 2, 4, 20, 5)
    assert r["eps_growth"] == pytest.approx(2**0.2 - 1) and r["multiple_effect"] == pytest.approx(0)
    assert r["total"] == pytest.approx(sc.irr(40, 20 * 4, 5))  # same as the IRR at that price
    r2 = sc.expected_return(50, 2, 4, 20, 5, dividend_yield=0.01)  # 25x today -> 20x
    assert r2["multiple_effect"] == pytest.approx((20 / 25) ** 0.2 - 1)
    assert r2["total"] == pytest.approx(
        (1 + r2["eps_growth"]) * (1 + r2["multiple_effect"]) - 1 + 0.01
    )
    assert sc.expected_return(None, 2, 4, 20, 5) is None


@pytest.mark.parametrize(
    "price,growth,status",
    [
        (40, 15, "pass"),  # 20x, PEG 1.33
        (54, 22, "pass"),  # 27x allowed with growth >= 20; PEG 27 / 20 = 1.35
        (54, 15, "fail"),  # 27x without the growth
        (62, 40, "fail"),  # 31x above the absolute cap
        (48, 10, "fail"),  # 24x but PEG 2.4
        (40, -5, "fail"),  # growth not positive: PEG undefined
    ],
)
def test_nov14_gate(price, growth, status):
    assert sc.gate(price, 2.0, growth, GATE)["status"] == status


def test_gate_peg_uses_capped_growth():
    g = sc.gate(54, 2.0, 30, GATE)
    assert g["peg"] == pytest.approx(27 / 20)


def test_sensitivity_grid():
    s = sc.sensitivity(3.0, 60.0, 5, 0.15, {"growth": [0.0, 0.10], "multiples": [20]})
    assert s["irr"][0][0] == pytest.approx((60 / 60) ** 0.2 - 1)
    assert s["entry"][1][0] == pytest.approx(20 * 3 * 1.1**5 / 1.15**5)
    assert sc.sensitivity(None, 60, 5, 0.15, {"growth": [0.1], "multiples": [20]}) is None


def test_valuation_view_has_today_gate_and_grid(market_home):
    _, ctx = market_home
    v = pipeline.valuation_view(ctx)
    t = v["today"]
    assert t["price"] > 0 and t["gate"]["status"] in ("pass", "fail")
    assert {r["id"] for r in t["scenarios"] if r["total"] is not None} == {"bear", "base", "bull"}
    assert t["status"] in ("hold", "trim", "sell most")
    assert "no dividends" in t["dividend_note"]
    assert len(v["sensitivity"]["irr"]) == len(pipeline.framework(ctx)["sensitivity"]["growth"])
    bull = next(s for s in v["scenarios"] if s["id"] == "bull")
    assert bull["exit_multiple"] == bull["applied_multiple"] == 25  # approved exits are not capped


# ---- liquidity, return on capital ---------------------------------------------------------
def test_liquidity_and_return_on_capital(tmp_path):
    from datetime import date, timedelta

    from terminal.prices.provider import Bar
    from terminal.prices.store import save_prices
    from terminal.store import connect

    conn = connect(tmp_path / "l.db")
    d0 = date(2026, 1, 5)
    save_prices(
        conn,
        "ZZ",
        [
            Bar(d0 + timedelta(days=i), 10, 10.0, 1.0, 0.0, 10, 10, 1_000_000 * (i + 1))
            for i in range(5)
        ],
        "t",
    )
    liq = fw.liquidity(conn, "ZZ", 3)
    assert liq["value"] == pytest.approx(10 * (3e6 + 4e6 + 5e6) / 3)
    assert fw.liquidity(conn, "NONE")["value"] is None


# ---- passed-ideas log, newsletter export --------------------------------------------------
def test_pass_decision_is_logged_and_graded(market_home, monkeypatch):
    from typer.testing import CliRunner

    from terminal import cli

    paths, ctx = market_home
    monkeypatch.setenv("TERMINAL_HOME", str(paths.root))
    res = CliRunner().invoke(
        cli.app,
        [
            "decide", "NFLX", "--decision", "pass", "--price", "50", "--reason", "test",
            "--buy-zone", "<= $45", "--wrong-if", "FY27 owner EPS above $4", "--on", "2026-12-01",
        ],
    )  # fmt: skip
    assert res.exit_code == 0, res.output
    ctx2 = pipeline.open_context(paths, "NFLX")
    d = pipeline.framework_view(ctx2)["decisions"][-1]
    assert d["decision"] == "pass" and d["buy_zone"] == "<= $45" and d["wrong_if"]
    assert d["since"] == pytest.approx(pipeline.framework_view(ctx2)["price"] / 50 - 1)


def test_newsletter_block_wording():
    from terminal.company import Company, CompanyConfig, ThesisFile
    from terminal.judgment.thesis import ESCALATION, TripwireReading, newsletter_block

    c = Company(
        config=CompanyConfig(
            ticker="ZZ",
            name="Zed",
            cik="1",
            fiscal_year_end="12-31",
            coverage_start="2024Q1",
            tier=2,
        ),
        adjustments=[],
        manual_kpis=[],
        thesis=ThesisFile(),
    )
    r = TripwireReading(
        "t1", "Revenue growth below 10%", "revenue_yoy", "<", 10, 11.8, "2026Q3", "ok", "Q4 print"
    )
    text = newsletter_block(c, [r])
    assert "2026Q3" in text and "breach when revenue_yoy < 10" in text
    assert "Q4 print" not in text  # no calendar or event dates in a standing prompt
    assert 'Never say "sell"' in ESCALATION
    assert "no tripwires written yet" in newsletter_block(c, [])
