"""Visa's company files (companies/V): they load, FY2026's one-offs tie to Visa's non-GAAP
net income, and the Operations charts name only series that exist."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from terminal.company import load_company
from terminal.metrics.kpis import collect, derive, load_config
from terminal.normalize.concepts import DERIVED_LABELS, FILED_METRICS
from terminal.sec.xbrl import Fact
from terminal.valuation.scenarios import load_scenarios

DIR = Path(__file__).resolve().parent.parent / "companies" / "V"
REV = "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax"
LINES = "srt:ProductOrServiceAxis"


def test_company_files_load():
    co = load_company(DIR)
    cfg = co.config
    assert (cfg.ticker, cfg.fiscal_year_end) == ("V", "09-30")
    assert cfg.market_cap_shares is not None and cfg.market_cap_shares.basis == "diluted"
    ov = cfg.concept_overrides
    assert all("CommonClassAMember" in ov[m][0] for m in ("eps_diluted", "diluted_shares"))
    assert ov["stockholders_equity"][-1].startswith("StockholdersEquityIncludingPortion")
    assert len({a.id for a in co.adjustments}) == len(co.adjustments) == 108
    sf = load_scenarios(DIR)
    assert sf is not None and sf.base.owner_eps == pytest.approx(13.19)


def test_fy2026_items_tie_to_non_gaap_net_income():
    """GAAP $23,504M less the items, plus $163M acquired-intangible amortization after tax,
    is Visa's non-GAAP $25,314M (8-K Ex. 99.1 0001403161-26-000126)."""
    items = [a for a in load_company(DIR).adjustments if a.period.startswith("2026")]
    effect = sum(a.amount_after_tax_musd for a in items)
    assert effect == pytest.approx(-1647)
    assert 23504 - effect + 163 == pytest.approx(25314)


def test_every_chart_series_is_defined():
    cfg = load_config(DIR)
    assert cfg is not None and len(cfg.charts) == 6
    kpis = set(cfg.metrics) | set(cfg.derived)
    core = set(FILED_METRICS) | set(DERIVED_LABELS)
    for c in cfg.charts:
        for t in c["traces"]:
            series = t.get("series")
            refs = (series if isinstance(series, list) else [series]) + list(t.get("ratio") or [])
            for ref in refs:
                if not ref:
                    continue
                kind, name = ref.split(":", 1)
                assert kind in {"kpi", "core"}, f"{c['id']}: {ref}"
                assert name in (kpis if kind == "kpi" else core), f"{c['id']}: {ref}"


def test_revenue_lines_match_their_members():
    cfg = load_config(DIR)
    start, end = date(2026, 7, 1), date(2026, 9, 30)

    def fact(member, value, axis=LINES):
        return Fact(REV, value, "USD", start, end, ((axis, member),))

    facts = [
        fact("us-gaap:ServiceMember", 5.0e9),
        fact("v:DataProcessingRevenuesMember", 6.0e9),
        fact("v:ClientIncentivesMember", 4.0e9),
        fact("country:US", 5.0e9, "srt:StatementGeographicalAxis"),
        Fact(REV, 12.0e9, "USD", start, end),  # total revenue: no member, no KPI
    ]
    got = collect([("acc", "2026-11-06", facts)], cfg)
    assert got["service_revenue"][(start, end)].value == 5.0e9
    assert got["data_processing_revenue"][(start, end)].value == 6.0e9
    assert got["client_incentives"][(start, end)].value == 4.0e9
    assert got["us_revenue"][(start, end)].value == 5.0e9
    assert got["international_revenue"] == {}


def test_old_untagged_lines_join_the_dimensioned_series():
    """Before the FY2017 10-K each line has its own tag and no dimension; client incentives
    are filed positive there and negative later, so the old series is turned negative."""
    cfg = load_config(DIR)
    s, e = date(2016, 10, 1), date(2016, 12, 31)
    facts = [
        Fact("v:ServiceFees", 1918e6, "USD", s, e),
        Fact("v:DataProcessingFees", 1892e6, "USD", s, e),
        Fact("v:InternationalTransactionRevenues", 1489e6, "USD", s, e),
        Fact("us-gaap:OtherSalesRevenueNet", 203e6, "USD", s, e),
        Fact("v:ClientIncentives", 1041e6, "USD", s, e),
    ]
    obs = collect([("0001403161-17-000011", "2017-02-01", facts)], cfg)
    rows = {r["metric"]: r["value"] for r in derive(obs, [("2017Q1", s, e)], cfg)}
    assert rows["gross_revenue_old"] == pytest.approx(5502e6)
    assert rows["client_incentives_old"] == pytest.approx(-1041e6)
    # net operating revenues in that 10-Q: $4,461M
    assert rows["gross_revenue_old"] + rows["client_incentives_old"] == pytest.approx(4461e6)
    assert "service_revenue" not in rows  # the dimensioned series stays empty
