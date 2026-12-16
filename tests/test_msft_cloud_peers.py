"""MSFT's cloud growth comparison (companies/MSFT/kpis.yaml `cloud_peers`): Azure on its
FY2027 definition only, against AWS and Google Cloud read from those companies through a
`company:` trace and placed on Microsoft's quarter ending the same month. Dollar figures,
USD millions, three months ended Sep 30, from each September 2026 10-Q's XBRL (see
docs/project/research-audit/MSFT-cloud.md)."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from terminal.metrics import operations
from terminal.metrics.kpis import KpiConfig, load_config
from terminal.sec.xbrl import parse_instance
from terminal.store import connect

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "companies" / "MSFT"
REV = "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax"
# line -> (CIK, accession, instance, axis, member, Sep 2025, Sep 2026)
FILED = {
    "Azure": (
        "789019", "0001193125-26-436133", "msft-20260930_htm.xml",
        "srt:ProductOrServiceAxis", "msft:AzureMember", 22384, 33165,
    ),
    "AWS": (
        "1018724", "0001018724-26-000040", "amzn-20260930_htm.xml",
        "us-gaap:StatementBusinessSegmentsAxis", "amzn:AmazonWebServicesSegmentMember",
        33006, 45984,
    ),
    "Google Cloud": (
        "1652044", "0001652044-26-000084", "goog-20260930_htm.xml",
        "us-gaap:StatementBusinessSegmentsAxis", "goog:GoogleCloudMember", 15157, 30709,
    ),
}  # fmt: skip


def _manual(metric: str) -> dict[str, float]:
    rows = yaml.safe_load((DIR / "manual_kpis.yaml").read_text())
    return {r["period"]: r["value"] for r in rows if r["metric"] == metric}


def test_recast_azure_dollars_give_microsofts_stated_growth():
    # The recast 8-K's dollars (FY2025-26) against the rates Microsoft states for the same
    # definition (8-K Sept 2, 2026; FY27 Q1 investor metrics: 40, 39, 40, 42, then 48%).
    usd, stated = _manual("azure_revenue"), _manual("azure_growth")
    for q in range(1, 5):
        assert round((usd[f"2026Q{q}"] / usd[f"2025Q{q}"] - 1) * 100) == stated[f"2026Q{q}"]
    _, _, _, _, _, before, now = FILED["Azure"]
    assert usd["2026Q1"] == before  # the 10-Q's comparative column equals the recast 8-K
    assert round((now / before - 1) * 100) == 48


@pytest.mark.parametrize("line", FILED)
def test_sep_quarters_tie_to_the_cached_10q(line):
    cik, accn, name, axis, member, before, now = FILED[line]
    path = ROOT / "data" / "cache" / "sec" / "archives" / cik / accn / name
    if not path.exists():
        pytest.skip(f"{accn} not in the local SEC archive (terminal archive)")
    got = {
        (f.start.isoformat(), f.end.isoformat()): f.value / 1e6
        for f in parse_instance(path.read_bytes())
        if f.concept == REV and f.dims == ((axis, member),)
    }
    assert got[("2025-07-01", "2025-09-30")] == before
    assert got[("2026-07-01", "2026-09-30")] == now


def test_chart_uses_the_recast_azure_series_only():
    chart = next(c for c in load_config(DIR).charts if c["id"] == "cloud_peers")
    azure, aws, gcp = chart["traces"]
    assert azure["series"] == ["kpi:azure_revenue", "manual:azure_revenue"]
    assert "company" not in azure
    assert (aws["company"], aws["series"]) == ("AMZN", "kpi:aws_revenue")
    assert (gcp["company"], gcp["series"]) == ("GOOGL", "kpi:cloud_revenue")
    assert all(t["transform"] == "yoy" for t in chart["traces"])
    assert "not market share" in chart["sub"] and "Workspace and TPU" in chart["sub"]


def _store(tmp_path):
    """MSFT's June fiscal year and a calendar-year peer, the Sep quarters of the table."""
    conn = connect(tmp_path / "t.db")
    periods = [
        ("MSFT", "2025Q4", "2025-04-01", "2025-06-30"),
        ("MSFT", "2026Q1", "2025-07-01", "2025-09-30"),
        ("MSFT", "2027Q1", "2026-07-01", "2026-09-30"),
        ("PEER", "2023Q3", "2023-07-01", "2023-09-30"),
        ("PEER", "2024Q3", "2024-07-01", "2024-09-30"),  # no MSFT quarter ends Sep 2024 here
        ("PEER", "2025Q3", "2025-07-01", "2025-09-30"),
        ("PEER", "2026Q3", "2026-07-01", "2026-09-30"),
    ]
    conn.executemany(
        """INSERT INTO periods (ticker, fiscal_period, period_type, start, "end")
           VALUES (?, ?, 'Q', ?, ?)""",
        periods,
    )
    values = [
        ("MSFT", "2026Q1", 22384),
        ("MSFT", "2027Q1", 33165),
        ("PEER", "2023Q3", 25000),  # synthetic: gives 2024Q3 a growth rate to drop
        ("PEER", "2024Q3", 27452),
        ("PEER", "2025Q3", 33006),
        ("PEER", "2026Q3", 45984),
    ]
    conn.executemany(
        """INSERT INTO manual_inputs VALUES (?, 'rev', ?, ?, 'USD_millions', 'filed', 'M',
           'test', '2026-12-15')""",
        values,
    )
    return conn


def test_company_trace_is_placed_on_the_same_calendar_quarter(tmp_path):
    conn = _store(tmp_path)
    cfg = KpiConfig(
        charts=[
            {
                "id": "c",
                "traces": [
                    {"series": "manual:rev", "transform": "yoy", "name": "Azure"},
                    {"company": "PEER", "series": "manual:rev", "transform": "yoy", "name": "AWS"},
                ],
            }
        ]
    )
    (chart,) = operations.charts(conn, "MSFT", cfg)
    pts = {t["name"]: {p["p"]: p for p in t["points"]} for t in chart["traces"]}
    assert pts["Azure"]["2027Q1"]["v"] == pytest.approx((33165 / 22384 - 1) * 100)
    # Growth computed in the peer's own quarters, labelled with Microsoft's; PEER 2024Q3's
    # growth has no Microsoft quarter ending Sep 2024 in this store, so it is left out.
    assert set(pts["AWS"]) == {"2026Q1", "2027Q1"}
    assert pts["AWS"]["2027Q1"]["v"] == pytest.approx((45984 / 33006 - 1) * 100)
    assert pts["AWS"]["2027Q1"]["end"] == "2026-09-30"
    assert pts["AWS"]["2026Q1"]["v"] == pytest.approx((33006 / 27452 - 1) * 100)
