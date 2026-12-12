"""Visa's company files (companies/V): they load, FY2026's one-offs tie to Visa's non-GAAP
net income, and the Operations charts name only series that exist."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from terminal.company import load_company
from terminal.metrics.kpis import collect, load_config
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
    assert all("CommonClassAMember" in c[0] for c in cfg.concept_overrides.values())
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
            for ref in [t.get("series")] + list(t.get("ratio") or []):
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
