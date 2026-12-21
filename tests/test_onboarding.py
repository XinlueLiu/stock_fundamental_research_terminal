"""v0.4: adding a company (terminal add, the onboarding report) and the per-company
Operations charts (companies/<T>/kpis.yaml resolved by metrics/operations.py)."""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from terminal import onboard
from terminal.company import load_company
from terminal.metrics import kpis, operations
from terminal.store import connect


class FakeSec:
    """Serves SEC's ticker list and a submissions index from memory."""

    def __init__(self, fye="0630"):
        self.fye = fye

    def get_json(self, url, cache_key, refresh=False):
        if url == onboard.TICKERS_URL:
            return {"0": {"cik_str": 789019, "ticker": "MSFT", "title": "MICROSOFT CORP"}}
        assert url.endswith("CIK0000789019.json")
        return {
            "fiscalYearEnd": self.fye,
            "exchanges": ["Nasdaq"],
            "sic": "7372",
            "sicDescription": "Services-Prepackaged Software",
        }


def test_add_drafts_from_sec_and_never_overwrites(tmp_path):
    d = onboard.lookup(FakeSec(), "msft", today=date(2026, 12, 6))
    assert (d.ticker, d.cik, d.fiscal_year_end) == ("MSFT", "0000789019", "06-30")
    # Dec 2026 is in fiscal year 2027 (it ends June 2027): eleven years back is FY2016
    assert d.history_start == 2016
    # a December year end: Dec 6 is still in fiscal 2026
    assert onboard.lookup(FakeSec("1231"), "MSFT", today=date(2026, 12, 6)).history_start == 2015
    cdir = tmp_path / "MSFT"
    written = onboard.write_files(cdir, d)
    assert "company.yaml" in written and "thesis.yaml" in written
    c = load_company(cdir)  # the draft and the blank files load as they are
    assert c.config.cik == "0000789019" and c.config.splits == [] and c.adjustments == []
    (cdir / "company.yaml").write_text((cdir / "company.yaml").read_text() + "# edited\n")
    assert onboard.write_files(cdir, d) == []  # nothing is overwritten
    assert (cdir / "company.yaml").read_text().endswith("# edited\n")


def test_onboarding_report_lists_concepts_gaps_and_checks(nflx):
    ctx = nflx["ctx"]
    text, summary = onboard.report_markdown(ctx, nflx["results"])
    assert "| Revenue (`revenue`) |" in text and "`Revenues`" in text
    assert "## Checks" in text and "quarter_sum" in text
    assert "fail" in summary and "metrics with values" in summary


def _ops_db(tmp_path):
    conn = connect(tmp_path / "t.db")
    quarters = [
        ("2025Q1", "2025-03-31"),
        ("2025Q2", "2025-06-30"),
        ("2026Q1", "2026-03-31"),
        ("2026Q2", "2026-06-30"),
    ]
    for fp, end in quarters:
        conn.execute(
            'INSERT INTO periods (ticker, fiscal_period, period_type, start, "end") '
            "VALUES ('T', ?, 'Q', ?, ?)",
            (fp, end, end),
        )
    for m, vals in {"a": [100, 110, 120, 143], "b": [50, 55, 60, 65]}.items():
        for (fp, end), v in zip(quarters, vals, strict=True):
            conn.execute(
                "INSERT INTO filing_kpis VALUES ('T', ?, ?, NULL, ?, ?, 'USD', 'x:A', 'quarter', "
                "'acc', '2026-07-01', NULL, 0)",
                (m, fp, end, v),
            )
    conn.execute(
        "INSERT INTO manual_inputs VALUES "
        "('T', 'seats', '2026Q2', 5, 'pct', 'stated', 'M', 'call', '2026-07-30'),"
        "('T', 'guide', '2026Q3', 7, 'pct', 'stated', 'M', 'call', '2026-07-30')"
    )
    conn.commit()
    return conn


def test_operations_resolves_references_and_transforms(tmp_path):
    conn = _ops_db(tmp_path)
    pool = operations.Pool(conn, "T")
    yoy = pool.trace_points({"series": "kpi:a", "transform": "yoy"})
    assert set(yoy) == {"2026Q1", "2026Q2"}  # growth needs the year-earlier quarter
    assert round(yoy["2026Q2"].value, 6) == 30.0 and yoy["2026Q2"].src == "derived"  # 143 / 110 - 1
    ratio = pool.trace_points({"ratio": ["kpi:a", "kpi:b"]})
    assert ratio["2025Q1"].value == 2.0
    assert pool.trace_points({"diff": ["kpi:a", "kpi:b"], "scale": 2})["2026Q2"].value == 156
    manual = pool.trace_points({"series": "manual:seats"})
    assert manual["2026Q2"].value == 5 and manual["2026Q2"].src == "mgmt"  # said on a call
    # guidance for the quarter after the last reported one gets that quarter's end
    assert pool.trace_points({"series": "manual:guide"})["2026Q3"].end == "2026-09-30"
    cfg = kpis.KpiConfig.model_validate(
        {
            "charts": [
                {
                    "id": "one",
                    "title": "A",
                    "traces": [{"series": "kpi:a", "name": "A", "kind": "bar"}],
                    "explain": {"text": "t", "how": "h"},
                },
                {
                    "id": "none",
                    "title": "Nothing yet",
                    "traces": [{"series": "kpi:missing", "name": "M"}],
                },
            ],
            "glossary": {"margins": {"term": "Margins", "text": "own wording"}},
        }
    )
    out = operations.charts(conn, "T", cfg)
    assert [c["id"] for c in out] == ["one"]  # a chart with no data at all is left out
    assert [p["p"] for p in out[0]["traces"][0]["points"]] == [
        "2025Q1",
        "2025Q2",
        "2026Q1",
        "2026Q2",
    ]
    g = operations.glossary(cfg)
    assert (
        g["op:one"] == {"term": "A", "text": "t", "how": "h"}
        and g["margins"]["text"] == "own wording"
    )


def test_measure_kinds_for_amounts_rates_multiples_and_ratios():
    """Each trace gets one band kind: levels are `amount`, % axes and growth transforms are
    `pct`, x axes are `multiple`, and a ratio on an amount axis is `ratio` in the axis unit."""
    c = {"y": {"suffix": "B"}, "y2": {"suffix": "%"}}
    assert operations._measure(c, {"series": "kpi:a"}) == "amount"
    assert operations._measure(c, {"ratio": ["kpi:a", "kpi:b"]}) == "ratio"
    assert operations._measure(c, {"series": "kpi:a", "transform": "yoy"}) == "pct"
    assert operations._measure(c, {"series": "kpi:a", "axis": "y2"}) == "pct"
    assert operations._measure(c, {"ratio": ["kpi:a", "kpi:b"], "axis": "y2"}) == "pct"
    assert operations._measure({"y": {"suffix": "x"}}, {"series": "kpi:a"}) == "multiple"
    assert operations._measure({"y": {"suffix": "%"}}, {"series": "kpi:a"}) == "pct"


def test_chart_focus_must_name_a_trace_and_is_exported(tmp_path):
    """kpis.yaml `focus:` is optional; a name that is not one of the chart's traces fails at
    load (the build path), and a valid override is carried into the exported chart."""
    bad = {"id": "x", "title": "X", "focus": "Nope", "traces": [{"series": "kpi:a", "name": "A"}]}
    with pytest.raises(ValidationError, match="focus"):
        kpis.KpiConfig.model_validate({"charts": [bad]})
    cfg = kpis.KpiConfig.model_validate(
        {
            "charts": [
                {
                    "id": "x",
                    "title": "X",
                    "focus": "B",
                    "traces": [
                        {"series": "kpi:a", "name": "A", "kind": "bar"},
                        {"series": "kpi:b", "name": "B", "kind": "line"},
                    ],
                }
            ]
        }
    )
    out = operations.charts(_ops_db(tmp_path), "T", cfg)[0]
    assert out["focus"] == "B"
    d = tmp_path / "bad"
    d.mkdir()
    (d / "kpis.yaml").write_text(
        "charts:\n  - id: x\n    title: X\n    focus: Nope\n"
        "    traces:\n      - {series: kpi:a, name: A}\n"
    )
    with pytest.raises(ValidationError, match="focus"):
        kpis.load_config(d)


def test_rounding_tolerance_from_company_yaml(tmp_path):
    """A figure filed rounded (MSFT amortization, tenths of a billion) passes quarter_sum
    within the company's stated tolerance, and fails without it."""
    from terminal.checks import rules

    conn = connect(tmp_path / "r.db")
    vals = {"2019Q1": 400e6, "2019Q2": 530e6, "2019Q3": 431e6, "2019Q4": 500e6, "2019FY": 1.9e9}
    for fp, v in vals.items():
        conn.execute(
            "INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start, "
            '"end", value, unit) VALUES (?,?,?,?,?,?,?,?,?)',
            (
                "T",
                "intangible_amortization",
                "reported",
                "FY" if "FY" in fp else "Q",
                fp,
                "2018-07-01",
                "2019-06-30",
                v,
                "USD",
            ),
        )
    conn.commit()
    status = lambda res: [r.status for r in res if r.metric == "intangible_amortization"]  # noqa: E731
    assert status(rules.quarter_sum(conn, "T")) == ["fail"]  # 1,861M vs 1,900M
    tol = {"intangible_amortization": {"usd": 250e6, "reason": "filed in tenths of a billion"}}
    res = rules.quarter_sum(conn, "T", tol)
    assert status(res) == ["pass"] and "tenths of a billion" in res[0].detail


def test_adjustment_after_tax_amount_is_used_as_filed():
    """Microsoft files the OpenAI line after tax only: no tax rate is assumed."""
    from terminal.judgment.adjustments import Adjustment

    a = Adjustment(
        id="x",
        period="2026Q3",
        item="OpenAI",
        amount_pretax_musd=-19,
        amount_after_tax_musd=-583,
        in_line_items=["net_income"],
        exclude_from=["owner_eps", "net_income", "eps_diluted"],
        provenance="[filed]",
    )
    assert a.effect_usd("net_income") == -583e6
    assert a.eps_effect_usd() == -583e6 and a.owner_effect_usd() == -583e6


def test_text_metrics_extract_values_signs_units_and_anchor():
    from terminal.metrics.textkpis import TextMetric, _period, extract

    oa = TextMetric(
        id="o",
        patterns=[
            r"impacted by net (?P<dir>gains|losses) from investments in OpenAI, "
            r"which resulted in an? "
            r"(?:increase|decrease) in net income and diluted earnings per share of "
            r"\$(?P<ni>[\d.,]+) (?P<ni_unit>million|billion) and \$(?P<eps>[\d.]+)"
        ],
    )
    vals, quote = extract(
        "were impacted by net losses from investments in OpenAI, which resulted in a decrease in "
        "net income and diluted earnings per share of $3.1 billion and $0.41, respectively.",
        oa,
    )
    assert vals == {"ni": -3.1e9, "eps": -0.41} and quote.startswith("impacted by net losses")
    gm = TextMetric(
        id="gm",
        anchor="Cloud gross margin percentage (?:increased|decreased)",
        patterns=[
            r"Cloud gross margin percentage (?:increased|decreased)"
            r"(?: slightly| \d+ points?)? to (?P<gm>\d+)%"
        ],
    )
    # The quarter's sentence gives no level: the year-to-date sentence must not be taken.
    ytd = (
        "Cloud gross margin percentage increased 1 point driven by Azure. Six months: "
        "Cloud gross margin percentage increased slightly to 73%."
    )
    assert extract(ytd, gm) is None
    assert extract("Cloud gross margin percentage decreased to 66% driven by mix.", gm)[0] == {
        "gm": 66.0
    }
    # A table cell: parentheses are a negative, a dash is zero (Alphabet's paid-clicks table).
    cell = r"(?P<v>\(\s*\d+\s*\)|\d+|—)"
    clicks = TextMetric(id="c", patterns=[rf"Impressions change {cell} ?%"])
    assert extract("Google Network Impressions change (14) % (11) %", clicks)[0] == {"v": -14.0}
    assert extract("Impressions change (25 )% (7 )%", clicks)[0] == {"v": -25.0}
    assert extract("Impressions change — % 4 %", clicks)[0] == {"v": 0.0}
    assert extract("Impressions change 8 % 11 %", clicks)[0] == {"v": 8.0}
    qs = [("2027Q1", "2026-09-30"), ("2027Q2", "2026-12-31")]
    assert _period("8-K", "2026-10-28", "2026-10-28", qs, []) == "2027Q1"  # the release after Q1
    assert _period("10-Q", "2026-09-30", "2026-10-28", qs, []) == "2027Q1"
    assert _period("10-K", "2026-06-30", "2026-07-29", qs, [("2026FY", "2026-06-30")]) == "2026FY"
    # A balance (`instant`): the 10-K's figure is the closing balance of its fourth quarter.
    q4 = qs + [("2026Q4", "2026-06-30")]
    assert _period("10-K", "2026-06-30", "2026-07-29", q4, [("2026FY", "2026-06-30")], True) == (
        "2026Q4"
    )
    assert (
        _period("8-K", "2027-03-30", "2027-03-30", qs, []) is None
    )  # too long after a quarter end


def test_crosscheck_series_can_fall_back_to_manual_inputs(tmp_path):
    """`filing_kpis.x|manual_inputs.x`: the XBRL value, else the transcribed one (MSFT's
    recast segment quarters live in manual_kpis.yaml)."""
    from terminal.checks.verify import _ours

    conn = _ops_db(tmp_path)  # filing_kpis a: 2025Q1..2026Q2; manual_inputs seats 2026Q2
    conn.execute(
        "INSERT INTO manual_inputs VALUES "
        "('T', 'a', '2024Q4', 90, 'USD', 'filed', 'M', '8-K', '2026-09-02'),"
        "('T', 'a', '2025Q1', 999, 'USD', 'filed', 'M', '8-K', '2026-09-02')"
    )
    got = _ours(conn, "T", "filing_kpis.a|manual_inputs.a")
    assert got["2024Q4"] == 90 and got["2025Q1"] == 100  # XBRL first, the 8-K for the rest


def test_da_falls_back_to_depreciation_plus_amortization():
    """No D&A tag (Microsoft): D&A = depreciation + intangible amortization, both filed; a
    company's own D&A tag still wins (Netflix)."""
    from terminal.normalize.build import V, derive
    from terminal.normalize.concepts import FILED_METRICS

    filed = {m: V.null("not in test") for m in FILED_METRICS}
    filed |= {
        "operating_income": V(45_915e6, "filed", "OperatingIncomeLoss"),
        "depreciation": V(11_100e6, "filed", "Depreciation"),
        "intangible_amortization": V(1_000e6, "filed", "AmortizationOfIntangibleAssets"),
    }
    out = derive(filed, [], "reported")
    assert out["depreciation_amortization"].value == 12_100e6
    assert out["depreciation_amortization"].formula == "depreciation + intangible_amortization"
    assert out["ebitda"].value == 58_015e6
    filed["depreciation_amortization"] = V(500e6, "filed", "DepreciationDepletionAndAmortization")
    assert derive(filed, [], "reported")["ebitda"].value == 46_415e6  # the company's own tag wins


def test_tiles_until_enough_history_then_the_chart(tmp_path):
    conn = _ops_db(tmp_path)  # kpi a: 100, 110, 120, 143; b: 50, 55, 60, 65 (2025Q1..2026Q2)
    conn.execute("UPDATE periods SET start = date(\"end\", '-2 months', 'start of month')")
    chart = {
        "id": "x",
        "title": "X",
        "traces": [{"series": "kpi:a", "name": "A"}],
        "tiles_until": {"series": "kpi:a", "quarters": 5},
        "tiles": [
            {"label": "A", "series": "kpi:a", "share_of": "kpi:b"},
            {"label": "A before", "series": "kpi:a"},
            {"label": "Owed", "days_of": ["kpi:b", "kpi:a"], "limit_quarters": 1},
        ],
    }
    out = operations.charts(conn, "T", kpis.KpiConfig.model_validate({"charts": [chart]}))[0]
    t = {x["label"]: x for x in out["tiles"]}
    assert "traces" not in out and t["A"]["value"] == "$0.0B" and t["A"]["sub"] == "220% of revenue"
    # the trend: the last four quarters, oldest first
    assert [x["when"] for x in t["A before"]["trend"]] == [
        "Mar '25",
        "Jun '25",
        "Mar '26",
        "Jun '26",
    ]
    # 65 / 143 of a 91-day quarter (Apr 1 - Jun 30) = 41 days, under one quarter
    assert t["Owed"]["value"] == "41 days of billing" and t["Owed"]["status"] == "up"
    assert t["Owed"]["trend"][-1] == {"when": "Jun '26", "value": "41 d"}
    chart["tiles_until"]["quarters"] = 4  # four quarters of history: the chart again
    out = operations.charts(conn, "T", kpis.KpiConfig.model_validate({"charts": [chart]}))[0]
    assert "traces" in out and "tiles" not in out


def test_survey_groups_dimensioned_and_custom_facts():
    from terminal.onboard import survey_facts
    from terminal.sec.xbrl import Fact

    seg = (("us-gaap:StatementBusinessSegmentsAxis", "msft:AgentsAndInfraMember"),)
    q1 = [
        Fact("us-gaap:Revenues", 61.0, "USD", date(2025, 7, 1), date(2025, 9, 30), seg),
        Fact(
            "us-gaap:Revenues", 900.0, "USD", date(2025, 7, 1), date(2025, 9, 30)
        ),  # plain: left out
        Fact("msft:Custom", 1.0, "USD", None, date(2025, 9, 30)),
    ]
    q2 = [Fact("us-gaap:Revenues", 64.0, "USD", date(2025, 10, 1), date(2025, 12, 31), seg)]
    rows = survey_facts([("2025-10-28", q1), ("2026-01-28", q2)], custom_prefix="msft:")
    by = {r.concept: r for r in rows}
    assert set(by) == {"us-gaap:Revenues", "msft:Custom"}
    r = by["us-gaap:Revenues"]
    assert (r.periods, r.quarters, r.first, r.last, r.latest) == (
        2,
        2,
        "2025-09-30",
        "2025-12-31",
        64.0,
    )
    assert [x.concept for x in survey_facts([("x", q1)], match="agents")] == ["us-gaap:Revenues"]


def test_text_scan_reports_each_document():
    from terminal.onboard import text_scan

    docs = [
        ("2026-07-29", "8-K", "Azure and other cloud services revenue increased 43%."),
        ("2026-10-28", "8-K", "Azure revenue increased 48% and more."),
    ]
    got = text_scan(docs, r"Azure revenue increased (?P<g>\d+)%")
    assert got == [
        ("2026-07-29", "8-K", "-- no match --"),
        ("2026-10-28", "8-K", "Azure revenue increased 48%"),
    ]


def test_times_turns_a_share_into_dollars_before_the_quarter_derivation():
    """SNPS EDA: share of revenue x revenue for each span, then Q4 = FY - 9M in dollars."""
    q3, fy = (date(2025, 5, 1), date(2025, 7, 31)), (date(2024, 11, 1), date(2025, 10, 31))
    cfg = kpis.KpiConfig.model_validate(
        {
            "metrics": {
                "rev": {"concepts": ["r"], "kind": "flow"},
                "eda": {"concepts": ["p"], "kind": "flow", "unit": "pure", "times": "rev"},
            }
        }
    )
    obs = {
        "rev": {q3: kpis.Obs(1739.7, "r", "a", "f"), fy: kpis.Obs(7054.2, "r", "a", "f")},
        "eda": {
            q3: kpis.Obs(0.68, "p", "a", "f"),
            fy: kpis.Obs(0.62, "p", "a", "f"),
            (date(2024, 11, 1), date(2025, 1, 31)): kpis.Obs(0.67, "p", "a", "f"),
        },
    }
    out = kpis.apply_times(obs, cfg)["eda"]
    assert set(out) == {q3, fy}  # no revenue for the Q1 span: no dollars
    assert abs(out[fy].value - 4373.604) < 1e-6 and out[q3].concept == "p x r"


def test_owner_eps_full_adds_amortization_to_owner_eps_once():
    """Decision 100: GAAP EPS already expenses SBC, so the Nov 14 line is owner EPS plus
    after-tax amortization, at the company's non-GAAP rate when given."""
    from terminal.normalize.build import V, _owner_full

    out = {
        "intangible_amortization": V(400.0),
        "tax_rate": V(-0.28),
        "diluted_shares": V(200.0),
        "owner_net_income": V(1000.0),
        "owner_eps": V(5.0),
        "owner_net_income_sbc": V(800.0),
        "owner_eps_sbc": V(4.0),
    }
    _owner_full(out, V(0.18))
    assert out["owner_eps_full"].value == 5.0 + 400 * 0.82 / 200  # not from owner_eps_sbc
    assert out["owner_net_income_full"].value == 1000 + 400 * 0.82
