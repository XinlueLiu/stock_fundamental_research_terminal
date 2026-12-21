from datetime import date
from pathlib import Path

import pytest

from terminal.metrics.kpis import apply_times, collect, derive, load_config
from terminal.sec.xbrl import Fact

SNPS = Path(__file__).resolve().parents[1] / "companies" / "SNPS"
REVENUE = "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax"
PCT = "us-gaap:ConcentrationRiskPercentage1"
PRODUCT = "srt:ProductOrServiceAxis"


def test_snps_continuing_segment_uses_legacy_tags_only_after_basis_floor():
    cfg = load_config(SNPS)
    q1 = (date(2022, 11, 1), date(2023, 1, 31))
    q2 = (date(2023, 2, 1), date(2023, 4, 30))
    dims = (
        ("srt:ConsolidationItemsAxis", "us-gaap:OperatingSegmentsMember"),
        ("us-gaap:StatementBusinessSegmentsAxis", "snps:SemiconductorAndSystemDesignMember"),
    )
    docs = [
        ("0000883241-24-000013", "2024-02-23", [Fact(REVENUE, 889846000, "USD", *q1, dims)]),
        ("0000883241-24-000016", "2024-05-24", [Fact(REVENUE, 927568000, "USD", *q2, dims)]),
    ]
    rows = derive(collect(docs, cfg), [("2023Q1", *q1), ("2023Q2", *q2)], cfg)
    assert [(r["metric"], r["fiscal_period"], r["value"]) for r in rows] == [
        ("da_revenue", "2023Q2", 927568000),
    ]


def _revenue_facts(span, total, eda_share, ip_share, types):
    """One filing column, with reported amounts in dollars and shares as fractions."""
    type_members = (
        "us-gaap:LicenseAndMaintenanceMember",
        "us-gaap:LicenseMember",
        "us-gaap:TechnologyServiceMember",
    )
    return [
        Fact(REVENUE, total, "USD", *span),
        Fact(PCT, eda_share, "pure", *span, ((PRODUCT, "snps:ElectronicDesignAutomationMember"),)),
        Fact(PCT, ip_share, "pure", *span, ((PRODUCT, "snps:DesignIPMember"),)),
        *(
            Fact(REVENUE, value, "USD", *span, ((PRODUCT, member),))
            for member, value in zip(type_members, types, strict=True)
        ),
    ]


def test_snps_revenue_charts_start_with_continuing_direct_quarters():
    cfg = load_config(SNPS)
    q1 = (date(2022, 11, 1), date(2023, 1, 31))
    q2 = (date(2023, 2, 1), date(2023, 4, 30))
    docs = [
        (
            "0000883241-24-000013",
            "2024-02-23",
            _revenue_facts(q1, 1361340000, 0.643, 0.252, (782313000, 336658000, 242369000)),
        ),
        (
            "0000883241-24-000016",
            "2024-05-24",
            _revenue_facts(q2, 1262744000, 0.713, 0.265, (717845000, 335009000, 209890000))
            + _revenue_facts(
                (q1[0], q2[1]), 2496241000, 0.711, 0.272, (1408135000, 665978000, 422128000)
            ),
        ),
    ]
    rows = derive(apply_times(collect(docs, cfg), cfg), [("2023Q1", *q1), ("2023Q2", *q2)], cfg)
    values = {(r["fiscal_period"], r["metric"]): r["value"] for r in rows}
    assert values == pytest.approx(
        {
            ("2023Q1", "revenue_total"): 1361340000,
            ("2023Q2", "revenue_total"): 1262744000,
            ("2023Q2", "eda_revenue"): 900336472,
            ("2023Q2", "design_ip_revenue"): 334627160,
            ("2023Q2", "time_based_revenue"): 717845000,
            ("2023Q2", "upfront_revenue"): 335009000,
            ("2023Q2", "maintenance_service_revenue"): 209890000,
        }
    )


def test_snps_product_group_stack_no_longer_includes_legacy_ip():
    cfg = load_config(SNPS)
    groups = next(c for c in cfg.charts if c["id"] == "groups")
    assert [t["series"] for t in groups["traces"]] == [
        "kpi:eda_revenue",
        "kpi:ansys_revenue",
        "kpi:design_ip_revenue",
    ]
    assert "ip_si_revenue" not in cfg.metrics
    assert cfg.metrics["ansys_revenue"].first is None
