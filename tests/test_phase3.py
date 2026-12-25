"""Phase 3: owner EPS, gates, buybacks, tripwires, decision log, not-verified list.

Values here come from the filings fixture or are synthetic inputs chosen to test the
arithmetic (marked as such); the spec's own numbers live in tests/golden/nflx.yaml.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from terminal import pipeline
from terminal.cli import app
from terminal.judgment import thesis as th
from terminal.judgment.adjustments import Adjustment
from terminal.metrics import framework as fw
from terminal.metrics.series import Store
from tests.conftest import make_home


def _value(ctx, metric, fp, view="reported"):
    return next(p for p in Store(ctx.conn, "NFLX").series(metric, view) if p.fiscal_period == fp)


def test_owner_eps_removes_fee_after_tax(nflx):
    ctx = nflx["ctx"]
    q1 = _value(ctx, "owner_eps", "2026Q1")
    shares = _value(ctx, "diluted_shares", "2026Q1").value
    # the fee out, and the $85M of loan fees of the same deal back in, both at 23% tax
    out = (2800e6 - 85e6) * (1 - 0.23)
    assert q1.value == pytest.approx(1.23 - out / shares)
    assert "adj:nflx-2026q1-wbd-fee" in q1.refs
    assert _value(ctx, "owner_eps", "2026Q2").value == 0.80  # no one-off: owner = GAAP
    oni = _value(ctx, "owner_net_income", "2026Q1").value
    assert oni == pytest.approx(_value(ctx, "net_income", "2026Q1").value - out)


def test_owner_eps_same_in_both_views(nflx):
    ctx = nflx["ctx"]
    assert (
        _value(ctx, "owner_eps", "2026Q1").value
        == _value(ctx, "owner_eps", "2026Q1", "clean").value
    )


def test_missing_tax_rate_is_null_not_zero():
    a = Adjustment(
        id="x",
        period="2026Q1",
        item="x",
        amount_pretax_musd=100,
        in_line_items=["net_income"],
        exclude_from=["owner_eps"],
        provenance="[est]",
    )
    with pytest.raises(ValueError, match="needs a tax_rate"):
        a.owner_effect_usd()


def test_buyback_shares_split_adjusted_across_ytd(nflx):
    # FY2025 (10-K, post-split) minus 9M 2025 (10-Q, pre-split, x10).
    q4 = _value(nflx["ctx"], "buyback_shares", "2025Q4")
    assert q4.value == 86_536_215 - 10 * 6_765_397
    assert "x10" in q4.formula


def test_buyback_analytics(nflx):
    b = {x["period"]: x for x in fw.buybacks(nflx["ctx"].conn, "NFLX")}["2026Q3"]
    assert b["avg_price"] == pytest.approx(b["dollars"] / 63_917_979)
    assert b["pct_fcf"] == pytest.approx(b["dollars"] / 2_883_513_000, rel=1e-6)


def test_open_year_needs_consensus(nflx):
    oy = fw.owner_eps_year(nflx["ctx"].conn, nflx["ctx"].company, 2026)
    assert oy.owner_eps is None and oy.missing == ["2026Q4"]
    full = fw.owner_eps_year(nflx["ctx"].conn, nflx["ctx"].company, 2025)
    # 2025: Brazilian back taxes ($619M, 18% tax) and WBD loan fees ($60M, 23%) are added back
    shares = {q: _value(nflx["ctx"], "diluted_shares", f"2025{q}").value for q in ("Q3", "Q4")}
    added = 619e6 * 0.82 / shares["Q3"] + 60e6 * 0.77 / shares["Q4"]
    assert full.owner_eps == pytest.approx(full.reported_eps + added)


@pytest.fixture
def judged(tmp_path):
    """NFLX with synthetic judgment inputs (not real values): a Q4 consensus snapshot, a
    Q4 one-off charge, a tripwire and a premise."""
    paths = make_home(tmp_path)
    cdir = paths.company_dir("NFLX")
    kpis = yaml.safe_load((cdir / "manual_kpis.yaml").read_text())
    kpis.append(
        {
            "metric": "consensus_eps_diluted",
            "period": "2026Q4",
            "value": 0.50,
            "unit": "USD",
            "status": "est",
            "source_class": "C",
            "source": "synthetic test snapshot",
            "source_date": "2026-12-01",
        }
    )
    (cdir / "manual_kpis.yaml").write_text(yaml.safe_dump(kpis))
    adjs = yaml.safe_load((cdir / "adjustments.yaml").read_text())
    adjs.append(
        {
            "id": "synthetic-charge",
            "period": "2026Q4",
            "item": "synthetic charge",
            "amount_pretax_musd": -100,
            "tax_rate": 0.2,
            "in_line_items": ["net_income"],
            "exclude_from": ["owner_eps"],
            "provenance": "[derived] test",
            "tags": ["derived"],
        }
    )
    (cdir / "adjustments.yaml").write_text(yaml.safe_dump(adjs))
    (cdir / "thesis.yaml").write_text(
        yaml.safe_dump(
            {
                "tripwires": [
                    {
                        "id": "rev-slow",
                        "text": "Revenue growth below 12%",
                        "metric": "revenue_yoy",
                        "comparison": "<",
                        "threshold": 12,
                    },
                    {
                        "id": "sbc-high",
                        "text": "TTM SBC above $1B",
                        "metric": "sbc_ttm",
                        "comparison": ">",
                        "threshold": 1e9,
                    },
                ],
                "premises": [
                    {"id": "growth", "text": "Double-digit growth", "contradicted_by": ["rev-slow"]}
                ],
            }
        )
    )
    ctx = pipeline.open_context(paths, "NFLX")
    pipeline.fetch(ctx)
    pipeline.build(ctx)
    return ctx


def test_open_year_with_consensus_and_future_one_off(judged):
    oy = fw.owner_eps_year(judged.conn, judged.company, 2026)
    filed = sum(q.owner_eps for q in oy.quarters if q.status == "filed")
    shares = _value(judged, "diluted_shares", "2026Q3").value  # last filed [cf]
    q4 = 0.50 - (-100e6 * 0.8) / shares  # a charge is added back
    assert oy.estimated and oy.owner_eps == pytest.approx(filed + q4)
    assert oy.quarters[-1].source.startswith("[est, C] synthetic test snapshot")


def test_tripwires_and_contradiction(judged):
    r = {x.id: x for x in th.tripwires(judged.conn, judged.company)}
    assert r["rev-slow"].status == "fired" and r["rev-slow"].reading == pytest.approx(
        (12874.2 / 11510.3 - 1) * 100, abs=0.01
    )
    assert r["sbc-high"].status == "ok"
    p = th.premises(judged.company, list(r.values()))
    assert p[0]["contradiction"] == ["rev-slow"]


def test_a_second_condition_makes_a_first_sign_that_never_counts_as_fired(judged):
    """Decision 318: `needs` turns "fired" into "first sign" and leaves "ok" alone; a premise
    is contradicted by a fired tripwire only."""
    slow, high = judged.company.thesis.tripwires
    slow.needs = high.needs = "a second quarter in a row"
    r = {x.id: x for x in th.tripwires(judged.conn, judged.company)}
    assert (r["rev-slow"].status, r["sbc-high"].status) == ("first sign", "ok")
    assert r["rev-slow"].needs == "a second quarter in a row"
    assert th.premises(judged.company, list(r.values()))[0]["contradiction"] == []
    assert "it also needs a second quarter in a row" in th.newsletter_block(
        judged.company, list(r.values())
    )
    slow.metric = "no_such_metric"
    assert th.tripwires(judged.conn, judged.company)[0].status == "no data"


def test_tcehy_ai_loss_is_the_gap_between_tencents_two_profits():
    """T2 reads a derived row: one for every quarter with a profit before new AI products."""
    path = Path(__file__).parents[1] / "companies/TCEHY/manual_kpis.yaml"
    rows = yaml.safe_load(path.read_text())
    by = {(r["metric"], r["period"]): r["value"] for r in rows}
    quarters = [q for m, q in by if m == "nonifrs_operating_income_ex_ai"]
    assert quarters
    for q in quarters:
        gap = by["nonifrs_operating_income_ex_ai", q] - by["nonifrs_operating_income", q] / 1000
        assert by["ai_products_loss", q] == pytest.approx(gap, abs=1e-6)


def test_manual_prefix_reads_the_typed_figure_over_a_built_series(judged):
    """TCEHY T4: the built net_cash (cash less debt) is negative every quarter; Tencent's own
    net cash (typed from its release) is the figure the tripwire is about."""
    conn, t = judged.conn, judged.company.config.ticker
    built, _ = th._reading(conn, t, "net_cash", "reported")
    assert built is not None  # a built series exists under the same name
    conn.execute(
        "INSERT INTO manual_inputs (ticker, metric, fiscal_period, value, unit, status, source,"
        " source_class, source_date) VALUES (?, 'net_cash', '2026Q3', -13702, 'CNY_millions',"
        " 'filed', 't', 'M', '2026-11-18')",
        (t,),
    )
    assert th._reading(conn, t, "manual:net_cash", "reported") == (-13702, "2026Q3")
    assert th._reading(conn, t, "manual:nothing_yoy", "reported") == (None, None)


def test_not_verified_lists_estimates(judged):
    items = th.not_verified(judged.conn, judged.company)
    kinds = {(i["kind"], i["item"].split(" (")[0]) for i in items}
    assert ("est", "Warner Bros. termination fee received") in kinds
    assert ("est", "consensus_eps_diluted 2026Q4") in kinds
    restated = [i for i in items if i["kind"] == "restated"]
    assert restated and all("latest filing used" in i["value"] for i in restated)


def test_gates_report_values(nflx):
    rules = pipeline.framework(nflx["ctx"])
    g = {x.id: x for x in fw.quality_gates(nflx["ctx"].conn, nflx["ctx"].company, rules)}
    assert g["sbc_pct_fcf"].status == "pass"
    assert g["fcf_to_net_income"].status == "fail"  # clean FCF well below owner NI
    # limits set by Lue on 2026-12-04 (decision 73)
    assert g["net_debt_to_operating_income"].status == "pass"  # 0.45x vs at most 2.5x
    assert g["return_on_capital"].status == "pass" and g["return_on_capital"].value > 0.15
    assert g["buybacks_pct_fcf"].status == "fail"  # buybacks above clean FCF
    # the brief's P/E-to-growth gate was replaced by the Nov 14 valuation gate (Scenarios)
    assert "pe_to_forward_growth" not in g
    assert g["liquidity"].status == "n/a"  # the scenario fixture has a close, no volume
    # a null limit still reports the value with no verdict
    open_rules = {
        **rules,
        "quality_gates": {**rules["quality_gates"], "return_on_capital_min": None},
    }
    g2 = {x.id: x for x in fw.quality_gates(nflx["ctx"].conn, nflx["ctx"].company, open_rules)}
    assert g2["return_on_capital"].status == "report"


def test_spread_rule_lines_and_status():
    from terminal.company import load_company
    from tests.conftest import ROOT

    c = load_company(ROOT / "companies" / "NFLX")
    hist = [{"date": i, "sbc_adj_fcf_yield_minus_10y": v} for i, v in enumerate([-0.02, -0.01])]
    s = fw.spread_rule(hist, c, {"spread_rule": {"tiers": {2: {"entry": 0.5, "add": 1.0}}}})
    assert s["current"] == pytest.approx(-1.0) and s["average"] == pytest.approx(-1.5)
    assert s["status"] == "below the entry line"


def test_decide_appends_to_yaml(tmp_path, monkeypatch):
    make_home(tmp_path)
    monkeypatch.setenv("TERMINAL_HOME", str(tmp_path))
    r = CliRunner()
    for cmd in (["fetch", "NFLX"], ["build", "NFLX"]):
        assert r.invoke(app, cmd).exit_code == 0
    for args in (
        ["--decision", "hold", "--price", "10", "--on", "2026-11-10"],
        ["--decision", "doubt mode", "--on", "2026-11-22"],
    ):
        res = r.invoke(app, ["decide", "NFLX", "--reason", "synthetic test", *args])
        assert res.exit_code == 0, res.output
    log = yaml.safe_load((tmp_path / "companies" / "NFLX" / "decisions.yaml").read_text())
    assert [d["decision"] for d in log] == ["hold", "doubt mode"]
    res = r.invoke(app, ["framework", "NFLX"])
    assert res.exit_code == 0, res.output
    assert "Trend tripwire A (revenue YoY): met" in res.output
    assert "2026-11-22 doubt mode" in res.output


def test_eps_rebuilds_divide_what_is_left_for_common_stockholders(tmp_path):
    """GOOGL Q3 2026 (decision 113): preferred dividends of $298M come before common, so
    diluted EPS $2.12 is $26,170M / 12,368M shares, not net income $26,468M / shares ($2.14).
    A quarter with no filed figure for common stockholders keeps net income."""
    from terminal.checks import framework_checks, rules
    from terminal.store import connect

    conn = connect(tmp_path / "t.db")
    q = [("2026Q3", "2026-07-01", "2026-09-30"), ("2026Q4", "2026-10-01", "2026-12-31")]
    for fp, s, e in q:
        conn.execute(
            'INSERT INTO periods (ticker, fiscal_period, period_type, start, "end") '
            "VALUES ('G', ?, 'Q', ?, ?)",
            (fp, s, e),
        )
    vals = {  # metric -> (Q3, Q4, status, refs)
        "eps_diluted": (2.12, 2.00, "filed", "[]"),
        "net_income": (26468e6, 24736e6, "filed", "[]"),
        "diluted_shares": (12368e6, 12368e6, "filed", "[]"),
        "owner_net_income": (26468e6 + 6844.56e6, 24736e6, "derived", '["adj:x"]'),
        "owner_eps": (2.12 + 6844.56e6 / 12368e6, 2.00, "derived", '["adj:x"]'),
    }
    for m, (v3, v4, st, refs) in vals.items():
        for (fp, s, e), v in zip(q, (v3, v4), strict=True):
            conn.execute(
                "INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start, "
                '"end", value, unit, status, input_refs) VALUES '
                "('G', ?, 'reported', 'Q', ?, ?, ?, ?, 'USD', ?, ?)",
                (m, fp, s, e, v, st, refs),
            )
    conn.execute(
        'INSERT INTO facts (ticker, taxonomy, concept, unit, start, "end", value, form, '
        "accession, filed, is_original, is_latest) VALUES ('G', 'us-gaap', ?, 'USD', "
        "'2026-07-01', '2026-09-30', 26170e6, '10-Q', 'a', '2026-10-30', 1, 1)",
        (rules.EPS_NUMERATOR,),
    )
    conn.commit()
    eps = {r.period: r for r in rules.eps_rebuild(conn, "G")}
    assert eps["2026Q3"].status == "pass" and round(eps["2026Q3"].actual, 4) == 2.1159
    assert "to common" in eps["2026Q3"].detail
    assert eps["2026Q4"].status == "pass" and "to common" not in eps["2026Q4"].detail
    owner = {r.period: r.status for r in framework_checks.owner_eps_rebuild(conn, "G")}
    assert owner == {"2026Q3": "pass", "2026Q4": "pass"}
    # without the filed figure, Q3 rebuilds from net income and is off by $0.02
    conn.execute("DELETE FROM facts")
    assert {r.period: r.status for r in rules.eps_rebuild(conn, "G")}["2026Q3"] == "fail"


def test_tolerance_limited_to_periods_holds_only_there():
    """GOOGL capex: a $25M tolerance for 2015FY only (Q1-Q2 2015 never restated)."""
    from terminal.checks.rules import rounding_tolerance

    r = {"capex": {"usd": 25e6, "periods": ["2015FY"], "reason": "x"}, "revenue": {"usd": 1.5e6}}
    assert rounding_tolerance(r, "capex", "2015FY")["usd"] == 25e6
    assert rounding_tolerance(r, "capex", "2016FY") is None
    assert rounding_tolerance(r, "revenue", "2025Q3")["usd"] == 1.5e6
    assert rounding_tolerance(r, "fcf", "2015FY") is None
