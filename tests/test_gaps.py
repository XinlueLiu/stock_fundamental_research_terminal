"""The gap report (decision 200): every blank on a company's dashboard with the reason the
data gives, read from the site file the browser shows."""

from __future__ import annotations

import json
import os

from terminal.site import gaps as gp
from terminal.site.export import export_site
from tests.test_phase2 import market_home  # noqa: F401  (shared fixture)


def _row(p, v, k="b0", null=None, held=None):
    r = {"p": p, "end": f"{p}-end", "v": v, "k": k}
    if null:
        r["null"] = null
    if held:
        r["held"] = held
    return r


def _payload():
    """A small export: one basis quarter, shares missing, a loss-making TTM EPS."""
    q = [_row(f"2025Q{i}", 10.0) for i in range(1, 5)] + [_row("2026Q1", 12.0, k="b1")]
    return {
        "prices": [{"d": "2026-06-01", "c": 100}],
        "snapshot": {
            "reported": {
                "basis_quarter": "2026Q1",
                "net_margin_ttm": 0.2,
                "cash": 5.0,
                "revenue_yoy_q": 0.2,  # 2026Q1 on b1 vs 2025Q1 on b0
                "revenue_yoy_q_x": True,
            }
        },
        "series": {
            "revenue": {"reported.quarterly": q, "reported.ttm": [_row("2026Q1", 44.0)]},
            "net_income": {
                "reported.quarterly": [_row("2025Q1", -1.0)] + q[1:],
                "reported.ttm": [_row("2026Q1", 8.0)],
            },
            "eps_diluted": {
                "reported.quarterly": q,
                "reported.ttm": [_row("2026Q1", -0.5)],
            },
            "shares_outstanding": {
                "reported.quarterly": [
                    _row("2026Q1", None, null="2 cover-page values in 0001 (share classes?)")
                ]
            },
            "sbc": {
                "reported.quarterly": [
                    _row(f"2025Q{i}", None, null="no candidate concept") for i in (1, 2, 3)
                ]
                + [_row("2025Q4", 1.0)],
                "reported.ttm": [],
                "reported.annual": [_row("2025FY", 1.0)],
            },
        },
        "valuation_bases": {
            "2026Q1": {"ttm_revenue": 44.0, "ttm_net_income": 8.0, "ttm_eps_diluted": -0.5}
        },
        "valuation": {"reported": {"date": [], "basis": []}},
        "operations": [],
    }


def test_blank_metrics_name_the_missing_input_and_its_reason():
    gaps = {g.item: g for g in gp.overview(_payload())}
    assert "net_margin_ttm" not in gaps and "cash" not in gaps  # filled fields are not gaps
    mcap = gaps["market_cap"]
    assert mcap.kind == "blank" and mcap.detail == "at 2026Q1"
    assert mcap.reasons == [
        "shares_outstanding (quarterly, 2026Q1): 2 cover-page values in 0001 (share classes?)"
    ]
    # a multiple of a loss is blank by design, and says so
    assert gaps["pe_ttm"].reasons == ["ttm_eps_diluted is -0.5: a multiple of a loss is left blank"]
    # growth across a basis break is shown, marked (decision 243): not a gap; a year-earlier
    # loss still blanks it, and says so
    assert "revenue_yoy_q" not in gaps
    assert gaps["earnings_yoy_q"].reasons == [
        "net_income: the year-earlier value is not positive"
    ]
    # a metric with no concept at all points to `terminal onboard`
    assert (
        gaps["operating_margin"]
        .reasons[0]
        .startswith("operating_income: not built (no concept found")
    )


def test_financials_blank_partial_and_optional():
    gaps = {(g.item, g.kind): g for g in gp.financials(_payload())}
    assert ("operating_income", "blank") in gaps  # core and never built
    assert ("dividends", "info") in gaps  # optional: many companies pay none
    sbc = gaps[("sbc", "partial")]
    assert sbc.detail == "quarterly: 1 of 4" and sbc.reasons == ["no candidate concept (3)"]
    assert gaps[("sbc", "blank")].detail == "empty: ttm"


def test_financials_lists_single_missing_quarters():
    """A core series mostly filled but missing one quarter inside its history and the latest
    one (SPGI 2026Q3, MLM 2024Q3 cash flow): the holes are listed by period (decision 202);
    the empty start of the history is not a hole."""

    def row(p, v, null=None):
        return {"p": p, "end": p, "v": v, "k": None, "null": null, "held": None}

    q = [row("2023Q4", None, "before history")] + [row(f"2024Q{i}", 1.0) for i in (1, 2)]
    q += [row("2024Q3", None, "YTD pair incomplete"), row("2024Q4", 1.0)]
    q += [row(f"2025Q{i}", 1.0) for i in (1, 2, 3, 4)] + [row("2026Q1", None, "not filed")]
    d = {"series": {"fcf": {f"reported.{v}": q for v in gp.VIEWS}}}
    (g,) = [g for g in gp.financials(d) if g.item == "fcf"]
    assert (g.kind, g.detail) == ("partial", "quarters missing: 2024Q3, 2026Q1")
    assert sorted(g.reasons) == ["YTD pair incomplete (1)", "not filed (1)"]
    many = [row("2020Q1", 1.0)] + [row(f"2021Q{i}", None, "x") for i in (1, 2, 3, 4)]
    many += [row(f"2022Q{i}", None, "x") for i in (1, 2, 3)] + [row("2022Q4", 1.0)] * 9
    many_d = {"series": {"fcf": {f"reported.{v}": many for v in gp.VIEWS}}}
    (g,) = [g for g in gp.financials(many_d) if g.item == "fcf"]
    assert g.detail.endswith("2022Q2 and 1 more")
    assert gp._holes([row("2026Q1", None)]) == []


def test_operations_names_charts_left_off_the_site():
    d = {
        "operations": [
            {"id": "fre", "traces": [{"name": "FRE", "points": [{"p": "2026Q1", "v": 1.0}]}]},
            {"id": "mix", "traces": [{"name": "Gone", "points": [{"p": "2026Q1", "v": None}]}]},
            {"id": "tiles", "tiles": []},
        ]
    }
    got = {(g.item, g.kind, g.detail) for g in gp.operations(d, ["fre", "mix", "fbc"])}
    assert got == {
        ("fbc", "blank", "in kpis.yaml, left off the site: no trace has a point"),
        ("mix", "partial", "trace 'Gone' empty"),
    }
    (none,) = gp.operations({"operations": []}, [])
    assert none.item == "tab" and "kpis.yaml" in none.detail
    chart = {
        "traces": [
            {"series": "manual:fre"},
            {"ratio": ["manual:de", {"diff": ["kpi:a", "core:revenue"]}]},
        ]
    }
    assert gp.chart_refs(chart) == ["manual:fre", "manual:de", "kpi:a", "core:revenue"]


def test_valuation_and_scenarios_say_why_empty():
    d = _payload()
    (v,) = gp.valuation_tab(d)
    assert (v.item, v.kind, v.detail) == ("tab", "blank", "no filed quarter before the last close")
    (s,) = gp.scenarios(d)
    assert s.item == "tab" and "scenarios.yaml" in s.detail


def test_summary_and_markdown(tmp_path):
    found = gp.company_gaps(_payload(), [])
    row = gp.summary_row("XYZ", found)
    assert row["build"] == "ok" and row["overview"].endswith("b") and row["valuation"] == "1b"
    md = gp.markdown("XYZ", found)
    assert "### overview" in md and "- [blank] market_cap: at 2026Q1 <- shares_outstanding" in md
    assert "[info]" not in md and "[info]" in gp.markdown("XYZ", found, info=True)
    text = gp.report([row], [md], ["ABC"])
    assert text.startswith("# Dashboard gaps") and "| XYZ |" in text
    assert text.rstrip().endswith("Not on the site (run `terminal site`): ABC")
    # the site file round-trips
    f = tmp_path / "XYZ.js"
    f.write_text('window.TERMINAL_DATA["XYZ"] = ' + json.dumps(_payload()) + ";\n")
    assert gp.load_payload(f)["snapshot"]["reported"]["cash"] == 5.0


def test_stale_site_names_files_changed_after_it(tmp_path):
    site = tmp_path / "XYZ.js"
    site.write_text("x")
    comp = tmp_path / "XYZ"
    comp.mkdir()
    (comp / "company.yaml").write_text("x")
    os.utime(comp / "company.yaml", (1, 1))  # older than the site
    assert gp.stale_site(site, comp) is None
    (comp / "kpis.yaml").write_text("x")
    t = site.stat().st_mtime + 10
    os.utime(comp / "kpis.yaml", (t, t))
    g = gp.stale_site(site, comp)
    assert g.kind == "stale" and "kpis.yaml" in g.detail and "terminal run XYZ" in g.detail
    assert gp.summary_row("XYZ", [g])["build"] == "stale"


def test_gap_report_on_a_built_company(market_home, monkeypatch, capsys):
    """NFLX built from its fixture: the Metrics panel and the core Financials are full; the
    stale check sees the manual rows the build loaded, and flags one it did not."""
    from terminal import cli

    paths, ctx = market_home
    export_site(paths, ["NFLX"], paths.data / "site")
    d = gp.load_payload(paths.data / "site" / "data" / "NFLX.js")
    found = gp.company_gaps(d, [])
    assert not [g for g in found if g.tab == "overview"]
    assert not [g for g in found if g.tab == "financials" and g.kind == "blank"]
    keys = {(k.metric, k.period) for k in ctx.company.manual_kpis}
    assert gp.stale_manual(ctx.conn, "NFLX", keys) is None
    g = gp.stale_manual(ctx.conn, "NFLX", keys | {("new_kpi", "2026Q3")})
    assert g.kind == "blank" and g.detail.startswith("1 of") and "terminal run NFLX" in g.detail

    monkeypatch.setenv("TERMINAL_HOME", str(paths.root))
    cli.gaps("NFLX", False)
    out = capsys.readouterr().out
    assert out.startswith("# Dashboard gaps") and "## NFLX" in out
    assert (paths.reports / "gaps-NFLX.md").read_text(encoding="utf-8").strip() == out.strip()
