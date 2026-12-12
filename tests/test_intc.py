"""Intel's company files (companies/INTC): they load, the one-offs rebuild every earnings
release's GAAP to non-GAAP reconciliation, owner net income rebuilds the release's non-GAAP
net income less after-tax SBC each year, and the Operations charts name only series that
exist."""

from __future__ import annotations

from collections import defaultdict
from datetime import date
from pathlib import Path

import pytest

from terminal.company import load_company
from terminal.metrics.kpis import collect, load_config
from terminal.normalize.concepts import DERIVED_LABELS, FILED_METRICS
from terminal.sec.xbrl import Fact
from terminal.valuation.scenarios import load_scenarios

DIR = Path(__file__).resolve().parent.parent / "companies" / "INTC"

# Each release's reconciliation (8-K Ex. 99.1, $M as printed, added back = positive): GAAP net
# income (attributable to Intel from 2023; consolidated before, $3M more in 2022Q4); the kept
# acquired-intangible amortization; the kept share-based compensation (a reconciling item from
# 2022); the other pre-tax items; the income tax effect line; tax-only lines (tax reform,
# 2024Q3 valuation allowance); the non-controlling interest line; non-GAAP net income.
RELEASES = {
    "2016Q1": (2046, 325, 0, 390, -132, 0, 0, 2629),
    "2016Q2": (1330, 324, 0, 1575, -370, 0, 0, 2859),
    "2016Q3": (3378, 309, 0, 372, -173, 0, 0, 3886),
    "2016Q4": (3562, 273, 0, 100, -70, 0, 0, 3865),
    "2017Q1": (2964, 247, 0, 80, -73, 0, 0, 3218),
    "2017Q2": (2808, 235, 0, -282, 745, 0, 0, 3506),
    "2017Q3": (4516, 292, 0, 144, -104, 0, 0, 4848),
    "2017Q4": (-687, 315, 0, 223, -114, 5444, 0, 5181),
    "2018Q1": (4454, 325, 0, -606, 2, 0, 0, 4175),
    "2018Q2": (5006, 325, 0, -259, 48, -181, 0, 4940),
    "2018Q3": (6398, 326, 0, -80, -23, -113, 0, 6508),
    "2018Q4": (5195, 329, 0, 508, -130, 0, 0, 5902),
    "2019Q1": (3974, 331, 0, -253, -4, 0, 0, 4048),
    "2019Q2": (4179, 337, 0, 363, -94, 0, 0, 4785),
    "2019Q3": (5990, 338, 0, -10, -29, 0, 0, 6289),
    "2019Q4": (6905, 318, 0, -674, 114, 0, 0, 6663),
    "2020Q1": (5661, 339, 0, 265, -33, 0, 0, 6232),
    "2020Q2": (5105, 352, 0, -156, -23, 0, 0, 5278),
    "2020Q3": (4276, 362, 0, 115, -78, 0, 0, 4675),
    "2020Q4": (5857, 363, 0, 100, -75, 0, 0, 6245),
    "2021Q1": (3361, 364, 0, 2329, -359, 0, 0, 5695),
    "2021Q2": (5061, 366, 0, -194, -19, 0, 0, 5214),
    "2021Q3": (6823, 375, 0, -208, 7, 0, 0, 6997),
    "2021Q4": (4623, 387, 0, -541, -18, 0, 0, 4451),
    "2022Q1": (8113, 404, 707, -6655, 1391, -374, 0, 3586),
    "2022Q2": (-454, 377, 890, 959, -624, 33, 0, 1181),
    "2022Q3": (1019, 373, 793, 776, -303, -226, 0, 2432),
    "2022Q4": (-661, 372, 736, 414, -200, -267, 0, 394),
    "2023Q1": (-2758, 371, 739, -144, 1635, 0, -12, -169),
    "2023Q2": (1481, 350, 922, 185, -2373, 0, -18, 547),
    "2023Q3": (297, 344, 772, 971, -627, 0, -18, 1739),
    "2023Q4": (2669, 342, 795, -1267, -218, 0, -18, 2303),
    "2024Q1": (-381, 265, 1179, 104, -390, 0, -18, 759),
    "2024Q2": (-1610, 265, 780, 1024, -358, 0, -18, 83),
    "2024Q3": (-16639, 266, 800, 5742, -1726, 9925, -344, -1976),
    "2024Q4": (-126, 248, 651, -858, 669, 0, -16, 568),
    "2025Q1": (-821, 151, 684, 362, 228, 0, -24, 580),
    "2025Q2": (-2918, 119, 664, 1388, 327, 0, -21, -441),
    "2025Q3": (4063, 118, 548, -3811, 132, 0, -27, 1023),
    "2025Q4": (-591, 117, 538, 207, 527, 0, -31, 767),
    "2026Q1": (-3728, 113, 621, 5250, 111, 0, -882, 1485),
    "2026Q2": (-11033, 117, 687, 12739, -271, 0, -42, 2197),
    "2026Q3": (3320, 72, 586, -1277, 92, 0, -37, 2756),
}
# 2018Q2 as printed sums to 4,939 against the release's 4,940 (its six-month column is also $1M
# off).
OFF_BY_ONE = {"2018Q2"}


def _adjustments():
    return load_company(DIR).adjustments


def test_company_files_load():
    co = load_company(DIR)
    cfg = co.config
    assert (cfg.ticker, cfg.cik, cfg.fiscal_year_end) == ("INTC", "0000050863", "12-26")
    assert cfg.splits == []
    assert len({a.id for a in co.adjustments}) == len(co.adjustments) == 181
    sf = load_scenarios(DIR)
    assert sf is not None and sf.base.owner_eps == pytest.approx(1.06)
    assert sum(s.probability for s in sf.scenarios) == pytest.approx(1.0)
    assert sorted(s.fy_end_owner_eps for s in sf.scenarios) == [0.80, 3.44, 5.78]


def test_every_release_ties():
    for q, (gaap, amort, sbc, other, tax, taxonly, nci, ng) in RELEASES.items():
        tol = 1.0 if q in OFF_BY_ONE else 0.0
        assert gaap + amort + sbc + other + tax + taxonly + nci == pytest.approx(ng, abs=tol), q


def test_adjustments_match_each_release():
    by_q = defaultdict(list)
    for a in _adjustments():
        by_q[a.period].append(a)
    assert set(by_q) == set(RELEASES)
    rates = load_company(DIR).config.non_gaap_tax_rates
    for q, (_g, amort, sbc, other, tax, taxonly, nci, _ng) in RELEASES.items():
        items = by_q[q]
        pre = [a for a in items if a.amount_pretax_musd]
        assert -sum(a.amount_pretax_musd for a in pre) == pytest.approx(other), q
        r = rates[int(q[:4])].rate
        for a in pre:  # each pre-tax item at the year's rate
            assert a.amount_after_tax_musd == pytest.approx(
                a.amount_pretax_musd * (1 - r), abs=0.05
            ), a.id
        by_kind = defaultdict(float)
        for a in items:
            if not a.amount_pretax_musd:
                by_kind[a.id.rsplit("-", 1)[-1]] += a.amount_after_tax_musd
        assert -by_kind["nci"] == pytest.approx(nci), q
        assert -(by_kind["reform"] + by_kind["allowance"]) == pytest.approx(taxonly), q
        all_pre = amort + sbc + other
        assert -by_kind["tax"] == pytest.approx(tax + r * all_pre, abs=0.05), q


def test_owner_net_income_rebuilds_non_gaap_each_year():
    """Per fiscal year: GAAP - the items here (after tax) + amortization at the year's rate =
    the release's non-GAAP net income - SBC at the year's rate (decision 126)."""
    adj = _adjustments()
    rates = load_company(DIR).config.non_gaap_tax_rates
    for y in sorted({q[:4] for q in RELEASES}):
        rows = [v for q, v in RELEASES.items() if q.startswith(y)]
        r = rates[int(y)].rate
        after = sum(a.amount_after_tax_musd for a in adj if a.period.startswith(y))
        owner = sum(v[0] for v in rows) - after + sum(v[1] for v in rows) * (1 - r)
        target = sum(v[7] for v in rows) - sum(v[2] for v in rows) * (1 - r)
        assert owner == pytest.approx(target, abs=1.0), y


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
                pool = {"kpi": kpis, "core": core}[kind]
                assert name in pool, f"{c['id']}: {ref}"


def test_segments_match_their_members():
    """Q3 2026 segment facts as Intel tags them (with the consolidation-items member), and the
    Q1 2026 client group under its old name, CCG."""
    cfg = load_config(DIR)
    rev = "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax"
    oi = "us-gaap:OperatingIncomeLoss"
    seg, cons = "us-gaap:StatementBusinessSegmentsAxis", "srt:ConsolidationItemsAxis"
    q3 = (date(2026, 6, 28), date(2026, 9, 26))
    q1 = (date(2025, 12, 28), date(2026, 3, 28))

    def fact(concept, member, value, span=q3):
        dims = ((cons, "us-gaap:OperatingSegmentsMember"), (seg, member))
        return Fact(concept, value, "USD", *span, dims)

    facts = [
        fact(rev, "intc:ClientComputingAndPhysicalAIGroupMember", 8097e6),
        fact(oi, "intc:ClientComputingAndPhysicalAIGroupMember", 2285e6),
        fact(rev, "intc:DatacenterAndAIMember", 7318e6),
        fact(oi, "intc:DatacenterAndAIMember", 3039e6),
        fact(oi, "intc:ClientComputingGroupDatacenterAndAIAndNetworkAndEdgeMember", 5324e6),
        fact(rev, "intc:IntelFoundryMember", 6697e6),
        fact(oi, "intc:IntelFoundryMember", -1853e6),
        fact(oi, "us-gaap:AllOtherSegmentsMember", 179e6),
        Fact(oi, 2522e6, "USD", *q3),
        fact(rev, "intc:ClientComputingGroupMember", 7727e6, q1),
    ]
    got = collect([("acc", "2026-10-30", facts)], cfg)
    assert got["client_revenue"][q3].value == 8097e6
    assert got["client_revenue"][q1].value == 7727e6
    assert got["dcai_operating_income"][q3].value == 3039e6
    assert got["foundry_operating_income"][q3].value == -1853e6
    assert got["all_other_operating_income"][q3].value == 179e6
    assert got["operating_income_total"][q3].value == 2522e6
    # corporate_and_eliminations (derived): 2,522 - 5,324 + 1,853 - 179 = -1,128, the
    # release's corporate unallocated -1,058 and eliminations -70
    parts = {
        "operating_income_total": 2522e6,
        "products_operating_income": 5324e6,
        "foundry_operating_income": -1853e6,
        "all_other_operating_income": 179e6,
    }
    corp = sum(sign * parts[m] for sign, m in cfg.derived["corporate_and_eliminations"])
    assert corp == pytest.approx(-1058e6 - 70e6)


def test_da_is_depreciation_plus_intangible_amortization():
    """Decision 157: Intel's DepreciationAndAmortization tag is a narrow note item (FY2016
    $294M), so the override drops it and D&A = cash-flow depreciation + amortization of
    intangibles (FY2016 10-K 0000050863-17-000012: $6,266M + $1,524M)."""
    from terminal.normalize.build import V, derive

    assert load_company(DIR).config.concept_overrides["depreciation_amortization"] == []
    filed = {m: V.null("not in test") for m in FILED_METRICS}
    filed |= {
        "operating_income": V(12_874e6, "filed", "OperatingIncomeLoss"),
        "depreciation": V(6_266e6, "filed", "Depreciation"),
        "intangible_amortization": V(1_524e6, "filed", "AmortizationOfIntangibleAssets"),
    }
    out = derive(filed, [], "reported")
    assert out["depreciation_amortization"].value == 7_790e6
    assert out["ebitda"].value == 20_664e6


# Q3 2026 10-Q 0000050863-26-000191: net income attributable to Intel $3,320M, diluted EPS
# $0.60 on 5,307M shares, after taking the $120M gain on the 5M dilutive Escrowed Shares out
# of the numerator (footnote 1): $3,200M / 5,307M = $0.603.
Q3 = {"net_income": 3_320e6, "eps_diluted": 0.60, "diluted_shares": 5_307e6}


def test_owner_eps_takes_out_only_what_diluted_eps_still_holds():
    """Decision 156: owner EPS removes the escrow mark less the $120M already out of diluted
    EPS, so it matches owner net income per diluted share within a cent."""
    from terminal.normalize.build import V, derive

    adjs = [a for a in _adjustments() if a.period == "2026Q3"]
    esc = next(a for a in adjs if a.id == "intc-2026q3-escrowed-shares")
    assert esc.in_diluted_eps_musd == 120.0
    assert esc.eps_effect_usd() == pytest.approx(esc.owner_effect_usd() - 120e6)
    filed = {m: V.null("not in test") for m in FILED_METRICS}
    filed |= {m: V(v, "filed", m) for m, v in Q3.items()}
    out = derive(filed, adjs, "reported")
    per_share = out["owner_net_income"].value / Q3["diluted_shares"]
    assert abs(out["owner_eps"].value - per_share) <= 0.01
    assert "already out of diluted EPS" in out["owner_eps"].formula


def test_eps_rebuild_takes_the_escrow_mark_out_of_net_income(tmp_path):
    """No filed numerator: $3,320M / 5,307M = $0.626 fails against $0.60; with the $120M
    from adjustments.yaml it rebuilds to $0.603 and passes."""
    from terminal import pipeline
    from terminal.checks import rules
    from terminal.store import connect

    conn = connect(tmp_path / "t.db")
    conn.execute(
        'INSERT INTO periods (ticker, fiscal_period, period_type, start, "end") '
        "VALUES ('INTC', '2026Q3', 'Q', '2026-06-28', '2026-09-26')"
    )
    for m, v in Q3.items():
        conn.execute(
            "INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start, "
            '"end", value, unit, status, input_refs) VALUES '
            "('INTC', ?, 'reported', 'Q', '2026Q3', '2026-06-28', '2026-09-26', ?, 'USD', "
            "'filed', '[]')",
            (m, v),
        )
    conn.commit()
    assert rules.eps_rebuild(conn, "INTC")[0].status == "fail"
    parts = pipeline.in_diluted_eps(load_company(DIR))
    assert parts == {"2025Q3": -2e6, "2026Q3": 120e6}
    (r,) = rules.eps_rebuild(conn, "INTC", parts)
    assert r.status == "pass" and round(r.actual, 4) == 0.603
