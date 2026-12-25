"""GOOGL's 2026Q3 evidence (`companies/GOOGL/kpis.yaml` `research`) and cloud peer chart.

The filing tie-outs read the local SEC archive when it is present and skip otherwise, as
`tests/test_msft_cloud_peers.py` does. Configuration and export-gating tests need no cache.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from terminal.company import load_company
from terminal.metrics import kpis, operations, textkpis
from terminal.sec.filings import html_text
from terminal.sec.xbrl import parse_instance
from terminal.site.export import _phase6, _research
from terminal.store import connect

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "companies" / "GOOGL"
CACHE = ROOT / "data" / "cache" / "sec" / "archives"
REV = "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax"
OI = "us-gaap:OperatingIncomeLoss"
CLOUD = (("us-gaap:StatementBusinessSegmentsAxis", "goog:GoogleCloudMember"),)
CLOUD_OI = (
    ("srt:ConsolidationItemsAxis", "us-gaap:OperatingSegmentsMember"),
    ("us-gaap:StatementBusinessSegmentsAxis", "goog:GoogleCloudMember"),
)


def _facts(cik: str, accession: str, filename: str):
    path = CACHE / cik / accession / filename
    if not path.is_file():
        pytest.skip(f"{accession} not in the local SEC archive")
    return parse_instance(path.read_bytes())


def _value(facts, concept, start, end, dims=()):
    rows = [
        f
        for f in facts
        if f.concept == concept
        and f.start == (date.fromisoformat(start) if start else None)
        and f.end == date.fromisoformat(end)
        and f.dims == dims
    ]
    assert rows, (concept, start, end, dims)
    values = {row.value for row in rows}
    assert len(values) == 1, (concept, start, end, dims, values)
    return rows[0].value


def test_research_is_pinned_to_2026q3_with_sec_sources():
    evidence = kpis.load_config(DIR).research
    assert evidence is not None
    assert evidence.presentation == "compact"
    assert evidence.quarter == "2026Q3"
    assert evidence.reviewed.isoformat() == "2026-12-16"
    assert "21%" in evidence.clean_label
    assert "21%" in evidence.definitions
    assert "rounded after-tax effects" in evidence.definitions
    assert "Q4 2025" in evidence.scenario_warning
    assert "paid clicks grew 8%" in evidence.business.drivers
    assert "cost per click rose 4%" in evidence.business.drivers
    assert "cash capex" in evidence.definitions.lower()
    assert "September 30, 2026" in evidence.scenario_warning
    assert "FY2031" in evidence.scenario_warning and "21%" in evidence.scenario_warning
    assert len(evidence.business.questions) >= 3
    expected = {
        "Q3 2026 release": (
            "https://www.sec.gov/Archives/edgar/data/1652044/000165204426000080/"
            "googexhibit991q32026.htm"
        ),
        "Q3 2026 10-Q": (
            "https://www.sec.gov/Archives/edgar/data/1652044/000165204426000084/goog-20260930.htm"
        ),
        "Q2 2026 10-Q": (
            "https://www.sec.gov/Archives/edgar/data/1652044/000165204426000071/goog-20260630.htm"
        ),
        "Amazon Q3 2026 10-Q": (
            "https://www.sec.gov/Archives/edgar/data/1018724/000101872426000040/amzn-20260930.htm"
        ),
        "Microsoft FY27 Q1 10-Q": (
            "https://www.sec.gov/Archives/edgar/data/789019/000119312526436133/msft-20260930.htm"
        ),
        "Microsoft recast 8-K": (
            "https://www.sec.gov/Archives/edgar/data/789019/000119312526380280/d291965dex991.htm"
        ),
    }
    assert expected.items() <= evidence.sources.items()


def test_cached_10q_ties_out_cloud_cash_and_owner_eps_inputs():
    q3 = _facts("1652044", "0001652044-26-000084", "goog-20260930_htm.xml")
    q2 = _facts("1652044", "0001652044-26-000071", "goog-20260630_htm.xml")
    assert _value(q3, REV, "2025-07-01", "2025-09-30", CLOUD) / 1e6 == 15_157
    assert _value(q3, REV, "2026-07-01", "2026-09-30", CLOUD) / 1e6 == 30_709
    assert _value(q3, OI, "2025-07-01", "2025-09-30", CLOUD_OI) / 1e6 == 3_594
    assert _value(q3, OI, "2026-07-01", "2026-09-30", CLOUD_OI) / 1e6 == 11_121
    growth = (_value(q3, REV, "2026-07-01", "2026-09-30", CLOUD) / 15_157e6 - 1) * 100
    margin = 11_121 / 30_709 * 100
    assert growth == pytest.approx(102.606, abs=0.001)
    assert margin == pytest.approx(36.214, abs=0.001)
    assert _value(q3, "us-gaap:Revenues", "2026-07-01", "2026-09-30") / 1e6 == 127_577
    assert _value(q3, "us-gaap:Revenues", "2025-07-01", "2025-09-30") / 1e6 == 102_346
    assert _value(q3, "us-gaap:NetIncomeLoss", "2026-07-01", "2026-09-30") / 1e6 == 26_468
    assert _value(q3, "us-gaap:EarningsPerShareDiluted", "2026-07-01", "2026-09-30") == 2.12
    assert _value(q3, "us-gaap:EquitySecuritiesFvNiGainLoss", "2026-07-01", "2026-09-30") / 1e6 == (
        -8_664
    )
    assert _value(
        q3, "us-gaap:WeightedAverageNumberOfDilutedSharesOutstanding", "2026-07-01", "2026-09-30"
    ) / 1e6 == 12_368
    rpo = _value(q3, "us-gaap:RevenueRemainingPerformanceObligation", None, "2026-09-30") / 1e9
    assert rpo == 567.7
    rpo_cloud = (
        _value(q3, "us-gaap:RevenueRemainingPerformanceObligation", None, "2026-09-30", CLOUD)
        / 1e9
    )
    assert rpo_cloud == 560.8
    # Q3 cash figures: nine months in the Q3 10-Q less six months in the Q2 10-Q.
    ocf = (
        _value(
            q3,
            "us-gaap:NetCashProvidedByUsedInOperatingActivities",
            "2026-01-01",
            "2026-09-30",
        )
        - _value(
            q2,
            "us-gaap:NetCashProvidedByUsedInOperatingActivities",
            "2026-01-01",
            "2026-06-30",
        )
    ) / 1e6
    capex = (
        _value(
            q3,
            "us-gaap:PaymentsToAcquirePropertyPlantAndEquipment",
            "2026-01-01",
            "2026-09-30",
        )
        - _value(
            q2,
            "us-gaap:PaymentsToAcquirePropertyPlantAndEquipment",
            "2026-01-01",
            "2026-06-30",
        )
    ) / 1e6
    sbc = (
        _value(q3, "us-gaap:ShareBasedCompensation", "2026-01-01", "2026-09-30")
        - _value(q2, "us-gaap:ShareBasedCompensation", "2026-01-01", "2026-06-30")
    ) / 1e6
    assert (ocf, capex, sbc) == (42_290, 51_355, 8_630)
    assert ocf - capex == -9_065
    # Owner EPS removes the quarter's equity-security loss at the assumed 21% tax rate.
    company = load_company(DIR)
    adjustment = next(a for a in company.adjustments if a.id == "googl-2026q3-equity-securities")
    assert adjustment.period == "2026Q3"
    assert adjustment.amount_pretax_musd == -8_664
    assert adjustment.tax_rate == 0.21
    assert pytest.approx(2.673409, abs=1e-6) == 2.12 - (-8_664 * (1 - 0.21)) / 12_368


def test_cached_10q_text_ties_out_paid_clicks_and_cpc():
    path = CACHE / "1652044" / "0001652044-26-000084" / "goog-20260930.htm"
    if not path.is_file():
        pytest.skip("GOOGL Q3 2026 10-Q not in the local SEC archive")
    cfg = kpis.load_config(DIR)
    text = html_text(path.read_bytes())
    got = {}
    for metric in cfg.text_metrics:
        result = textkpis.extract(text, metric)
        assert result is not None
        got.update(result[0])
    assert got == {
        "paid_clicks_yoy": 8.0,
        "cpc_yoy": 4.0,
        "impressions_yoy": -14.0,
        "cpi_yoy": 14.0,
    }


def test_cloud_peers_chart_compares_growth_without_duplicate_chart():
    cfg = kpis.load_config(DIR)
    ids = [c["id"] for c in cfg.charts]
    assert len(ids) == len(set(ids))
    chart = next(c for c in cfg.charts if c["id"] == "cloud_peers")
    gcp, aws, azure = chart["traces"]
    assert gcp["series"] == ["kpi:cloud_revenue", "kpi:cloud_revenue_2019"]
    assert "company" not in gcp
    assert (aws["company"], aws["series"]) == ("AMZN", "kpi:aws_revenue")
    assert (azure["company"], azure["series"]) == (
        "MSFT",
        ["kpi:azure_revenue", "manual:azure_revenue"],
    )
    assert all(t["transform"] == "yoy" for t in chart["traces"])
    assert "not market share" in chart["sub"]
    assert "Workspace" in chart["sub"] and "TPU" in chart["sub"]


def test_owner_earnings_chart_focus_override():
    """GOOGL's Net income chart opens on Owner net income (`focus:` in kpis.yaml); no other
    GOOGL chart sets a focus override."""
    cfg = kpis.load_config(DIR)
    chart = next(c for c in cfg.charts if c["id"] == "owner_earnings")
    assert chart["focus"] == "Owner net income"
    assert [c["id"] for c in cfg.charts if "focus" in c] == ["owner_earnings"]


def test_cloud_peers_places_peer_quarters_on_googl_calendar_quarters(tmp_path):
    conn = connect(tmp_path / "t.db")
    periods = [
        ("GOOGL", "2025Q3", "2025-07-01", "2025-09-30"),
        ("GOOGL", "2026Q3", "2026-07-01", "2026-09-30"),
        ("AMZN", "2025Q3", "2025-07-01", "2025-09-30"),
        ("AMZN", "2026Q3", "2026-07-01", "2026-09-30"),
        ("MSFT", "2026Q1", "2025-07-01", "2025-09-30"),
        ("MSFT", "2027Q1", "2026-07-01", "2026-09-30"),
    ]
    conn.executemany(
        """INSERT INTO periods (ticker, fiscal_period, period_type, start, "end")
           VALUES (?, ?, 'Q', ?, ?)""",
        periods,
    )
    facts = [
        ("GOOGL", "cloud_revenue", "2025Q3", "2025-07-01", "2025-09-30", 15_157e6),
        ("GOOGL", "cloud_revenue", "2026Q3", "2026-07-01", "2026-09-30", 30_709e6),
        ("AMZN", "aws_revenue", "2025Q3", "2025-07-01", "2025-09-30", 33_006e6),
        ("AMZN", "aws_revenue", "2026Q3", "2026-07-01", "2026-09-30", 45_984e6),
        ("MSFT", "azure_revenue", "2027Q1", "2026-07-01", "2026-09-30", 33_165e6),
    ]
    conn.executemany(
        """INSERT INTO filing_kpis
           (ticker, metric, fiscal_period, start, "end", value, unit, concept, basis,
            accession, filed, first_value, rounding)
           VALUES (?, ?, ?, ?, ?, ?, 'USD', 'test', 'quarter', 'test', '2026-10-28', NULL, 0)""",
        facts,
    )
    conn.execute(
        """INSERT INTO manual_inputs
           (ticker, metric, fiscal_period, value, unit, status, source_class, source,
            source_date)
           VALUES ('MSFT', 'azure_revenue', '2026Q1', ?, 'USD', 'filed', 'M', 'test',
                   '2026-09-02')""",
        (22_384e6,),
    )
    cfg = kpis.load_config(DIR)
    chart = next(c for c in operations.charts(conn, "GOOGL", cfg) if c["id"] == "cloud_peers")
    pts = {t["name"]: {p["p"]: p for p in t["points"]} for t in chart["traces"]}
    assert pts["Google Cloud"]["2026Q3"]["v"] == pytest.approx((30_709 / 15_157 - 1) * 100)
    assert pts["AWS"]["2026Q3"]["v"] == pytest.approx((45_984 / 33_006 - 1) * 100)
    assert pts["Azure (recast)"]["2026Q3"]["v"] == pytest.approx((33_165 / 22_384 - 1) * 100)
    assert all(p["end"] == "2026-09-30" for p in (pts[n]["2026Q3"] for n in pts))


def test_operations_export_carries_measure_and_keys_for_googl_chart(tmp_path):
    """Operations traces export `measure` (one band kind per trace) and each point its
    comparability key `k` as a string, so the browser builds the focused band and skips breaks."""
    from types import SimpleNamespace

    conn = connect(tmp_path / "t.db")
    conn.executemany(
        """INSERT INTO periods
           (ticker, fiscal_period, period_type, start, "end", basis, acquisitions)
           VALUES ('GOOGL', ?, 'Q', ?, ?, ?, ?)""",
        [
            ("2025Q3", "2025-07-01", "2025-09-30", "as_first_filed", "{}"),
            ("2026Q3", "2026-07-01", "2026-09-30", "restated_v2", '{"deal":"partial"}'),
        ],
    )
    facts = [
        ("GOOGL", "cloud_revenue", "2025Q3", "2025-07-01", "2025-09-30", 15_157e6),
        ("GOOGL", "cloud_revenue", "2026Q3", "2026-07-01", "2026-09-30", 30_709e6),
        ("GOOGL", "cloud_operating_income", "2026Q3", "2026-07-01", "2026-09-30", 1_000e6),
    ]
    conn.executemany(
        """INSERT INTO filing_kpis
           (ticker, metric, fiscal_period, start, "end", value, unit, concept, basis,
            accession, filed, first_value, rounding)
           VALUES (?, ?, ?, ?, ?, ?, 'USD', 'test', 'quarter', 'test', '2026-10-28', NULL, 0)""",
        facts,
    )
    conn.commit()
    paths = SimpleNamespace(company_dir=lambda ticker: DIR)
    company = SimpleNamespace(config=SimpleNamespace(currency="USD"))
    ctx = SimpleNamespace(conn=conn, ticker="GOOGL", paths=paths, company=company)
    exported = _phase6(ctx, {})["operations"]
    cloud = next(c for c in exported if c["id"] == "cloud")
    traces = {t["name"]: t for t in cloud["traces"]}
    assert traces["Cloud revenue"]["measure"] == "amount"
    assert traces["Cloud operating margin"]["measure"] == "pct"  # ratio on the % axis
    assert traces["Cloud growth"]["measure"] == "pct"  # growth transform
    pts = {p["p"]: p for p in traces["Cloud revenue"]["points"]}
    assert pts["2025Q3"]["k"] == "as_first_filed"
    assert pts["2026Q3"]["k"] == "restated_v2|deal:partial"


META_CAPEX_GUIDE = (
    "Last four quarters",
    "January guide low",
    "January guide high",
    "October guide",
)


def test_operations_measure_per_trace_on_googl_segments_and_x_axis_charts():
    """GOOGL Segments: the three segment bars are amounts, the two margin lines are pct.
    A chart with an `x` axis (GFL leverage, NFLX content ratio) exports `multiple` for its
    x-axis traces and keeps its amount-axis trace `amount`."""
    cfg = kpis.load_config(DIR)
    seg = next(c for c in cfg.charts if c["id"] == "segments")
    measures = {t["name"]: operations._measure(seg, t) for t in seg["traces"]}
    assert measures == {
        "Google Services": "amount",
        "Google Cloud": "amount",
        "Other Bets": "amount",
        "Services margin": "pct",
        "Cloud margin": "pct",
    }
    for ticker, chart_id, expected in [
        ("GFL", "leverage", {"Net leverage (management basis)": "multiple", "Net debt": "amount"}),
        ("NFLX", "content_ratio", {"ratio": "multiple"}),
        # a running sum of four quarters is still dollars
        ("META", "spending_guide", dict.fromkeys(META_CAPEX_GUIDE, "amount")),
    ]:
        company = kpis.load_config(ROOT / "companies" / ticker)
        chart = next(c for c in company.charts if c["id"] == chart_id)
        assert {t["name"]: operations._measure(chart, t) for t in chart["traces"]} == expected


def test_research_export_pins_2026q3_and_leaves_missing_ttm_blank():
    evidence = kpis.load_config(DIR).research
    series = {
        "fcf": {
            "reported.quarterly": [
                {"p": "2026Q3", "end": "2026-09-30", "v": -9_065e6},
                {"p": "2026Q4", "end": "2026-12-31", "v": 1.0},
            ]
        },
        "owner_eps": {
            "reported.quarterly": [{"p": "2026Q3", "end": "2026-09-30", "v": 2.673409}],
            "reported.ttm": [{"p": "2026Q3", "end": "2026-09-30", "v": 10.823111}],
        },
        "owner_eps_full": {
            "reported.quarterly": [],
            "reported.ttm": [
                {"p": "2026Q3", "v": None},
                {"p": "2026Q4", "v": 12.0},
            ],
        },
    }
    got = _research(evidence, series)["research"]
    assert got["presentation"] == "compact"
    assert got["end"] == "2026-09-30" and got["stale"] is True
    assert got["quarterly"]["fcf"] == -9_065e6
    assert got["quarterly"]["owner_eps"] == 2.673409
    assert got["ttm"]["owner_eps"] == 10.823111
    assert got["quarterly"]["owner_eps_full"] is None
    assert got["ttm"]["owner_eps_full"] is None
    assert got["ttm"]["amortization_after_tax_per_share"] is None


def test_q4_bridge_is_opted_into_on_the_four_monetization_lines_only(tmp_path, monkeypatch):
    """`bridge: q4` (a dashed Q3 -> Q1 connector drawn by the site, no value) is set on paid
    clicks, cost per click, impressions and cost per impression, not on Network revenue or
    any other trace, and the export passes it through unchanged with no extra points."""
    cfg = kpis.load_config(DIR)
    opted = [(c["id"], t) for c in cfg.charts for t in c.get("traces", []) if "bridge" in t]
    assert {(cid, t["name"]) for cid, t in opted} == {
        ("clicks_vs_cpc", "Paid clicks"),
        ("clicks_vs_cpc", "Cost per click"),
        ("network", "Impressions"),
        ("network", "Cost per impression"),
    }
    assert all(t["bridge"] == "q4" for _, t in opted)
    pts = {
        "2025Q3": operations.Pt(end="2025-09-30", value=6.0, src="filed"),
        "2026Q1": operations.Pt(end="2026-03-31", value=7.0, src="filed"),
    }
    monkeypatch.setattr(operations.Pool, "trace_points", lambda self, t: pts)
    exported = operations.charts(connect(tmp_path / "t.db"), "GOOGL", cfg)
    network = next(c for c in exported if c["id"] == "network")
    traces = {t["name"]: t for t in network["traces"]}
    assert traces["Impressions"]["bridge"] == "q4"
    assert "bridge" not in traces["Network revenue"]
    assert [p["p"] for p in traces["Impressions"]["points"]] == ["2025Q3", "2026Q1"]
