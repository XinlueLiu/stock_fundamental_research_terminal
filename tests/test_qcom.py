"""Qualcomm's company files (companies/QCOM): they load, the one-offs rebuild every earnings
release's GAAP to non-GAAP reconciliation (FY2016-FY2026), owner net income rebuilds non-GAAP
net income less the printed after-tax SBC, and the Operations charts name only series that
exist (decision 142); the FY2018 tax-rate tie-out flags the two quarters whose stated rate
describes figures the Q1 FY2019 10-Q revised (decision 174)."""

from __future__ import annotations

from collections import defaultdict
from datetime import date
from pathlib import Path

import pytest

from terminal.checks.framework_checks import tax_rate_tieout
from terminal.company import load_company
from terminal.metrics.kpis import collect, derive, load_config
from terminal.normalize.concepts import DERIVED_LABELS, FILED_METRICS
from terminal.sec.facts import store_facts
from terminal.sec.xbrl import Fact
from terminal.store import connect
from terminal.valuation.scenarios import load_scenarios
from tests.conftest import payload

DIR = Path(__file__).resolve().parent.parent / "companies" / "QCOM"

# Each release's reconciliation (8-K Ex. 99.1, $M as printed; columns GAAP = QSI + SBC +
# other items + non-GAAP, so a charge is negative): GAAP net income; QSI EBT and net income;
# SBC net income; other items EBT and net income; non-GAAP net income.
RELEASES = {
    "2016Q1": (1498, 359, 234, -187, -181, -18, 1469),
    "2016Q2": (1164, 46, 30, -220, -226, -198, 1552),
    "2016Q3": (1444, -5, -4, -197, -203, -84, 1729),
    "2016Q4": (1599, -14, -9, -150, -158, -147, 1905),
    "2017Q1": (682, -17, -11, -190, -1065, -900, 1783),
    "2017Q2": (749, 0, 0, -210, -1239, -1030, 1989),
    "2017Q3": (866, 55, 32, -199, -271, -204, 1237),
    "2017Q4": (168, 28, 25, -153, -1065, -1079, 1375),
    "2018Q1": (-5953, 11, 8, -199, -1373, -7230, 1468),
    "2018Q2": (363, 40, 30, -193, -696, -661, 1187),
    "2018Q3": (1219, -7, -5, -155, -264, -129, 1508),
    "2018Q4": (-493, -20, -11, -195, -1800, -1567, 1280),
    "2019Q1": (1068, 8, 7, -182, -263, -221, 1464),
    "2019Q2": (663, 17, 21, -191, -81, -99, 932),
    "2019Q3": (2149, 312, 237, -198, 4334, 1128, 982),
    "2019Q4": (506, 7, 5, -282, -102, -164, 947),
    "2020Q1": (925, -3, -2, -222, -90, -2, 1151),
    "2020Q2": (468, -208, -208, -259, -70, -80, 1015),
    "2020Q3": (845, 153, 179, -241, -93, -75, 982),
    "2020Q4": (2960, 47, 28, -252, 1710, 1515, 1669),
    "2021Q1": (2455, 158, 150, -231, -73, 26, 2510),
    "2021Q2": (1762, 98, 79, -351, -74, -151, 2185),
    "2021Q3": (2027, 156, 124, -298, -19, 1, 2200),
    "2021Q4": (2798, 504, 398, -356, -68, -160, 2916),
    "2022Q1": (3399, 122, 109, -309, -64, -87, 3686),
    "2022Q2": (2934, -269, -212, -404, -66, -111, 3661),
    "2022Q3": (3730, -101, -80, -421, 990, 875, 3356),
    "2022Q4": (2873, -30, -24, -437, -120, -214, 3548),
    "2023Q1": (2235, -8, -7, -501, -153, 59, 2684),
    "2023Q2": (1704, -53, -42, -515, -280, -159, 2420),
    "2023Q3": (1803, -21, -17, -525, -39, 240, 2105),
    "2023Q4": (1489, 70, 55, -480, -659, -363, 2277),
    "2024Q1": (2767, 11, 8, -476, -32, 134, 3101),
    "2024Q2": (2326, 96, 76, -571, -67, 60, 2761),
    "2024Q3": (2129, 14, 11, -456, -125, -74, 2648),
    "2024Q4": (2920, -16, -13, -483, -183, 380, 3036),
    "2025Q1": (3180, 19, 15, -611, -53, -54, 3830),
    "2025Q2": (2812, 10, 8, -551, 104, 183, 3172),
    "2025Q3": (2666, 149, 118, -530, -82, 38, 3040),
    "2025Q4": (-3117, 2, 1, -476, -160, -5899, 3257),
    "2026Q1": (3004, 179, 152, -758, -112, -171, 3781),
    "2026Q2": (7370, -30, -23, -757, -124, 5310, 2840),
    "2026Q3": (2002, 768, 607, -728, -172, -233, 2356),
    "2026Q4": (1251, -123, -97, -768, -497, -216, 2332),
}


def _adjustments():
    return load_company(DIR).adjustments


def test_company_files_load():
    co = load_company(DIR)
    cfg = co.config
    assert (cfg.ticker, cfg.cik, cfg.fiscal_year_end) == ("QCOM", "0000804328", "09-27")
    assert cfg.splits == []
    assert len({a.id for a in co.adjustments}) == len(co.adjustments) == 182
    sf = load_scenarios(DIR)
    assert sf is not None and sf.base.owner_eps == pytest.approx(7.73)
    assert sorted(s.fy_end_owner_eps for s in sf.scenarios) == [6.54, 11.35, 16.13]
    assert all(s.probability is None for s in sf.scenarios)  # the write-up gives no weights


def test_every_release_ties():
    for q, (gaap, _qe, qsi, sbc, _oe, oth, ng) in RELEASES.items():
        assert gaap - qsi - sbc - oth == ng, q


def test_adjustments_match_each_release():
    by_q = defaultdict(list)
    for a in _adjustments():
        by_q[a.period].append(a)
    assert set(by_q) == set(RELEASES)
    for q, (_g, qe, qsi, _sbc, oe, oth, _ng) in RELEASES.items():
        items = {a.id.rsplit("-", 1)[-1]: a for a in by_q[q]}
        if qe or qsi:
            assert items["qsi"].amount_pretax_musd == qe, q
            assert items["qsi"].amount_after_tax_musd == qsi, q
        pre = sum(a.amount_pretax_musd for k, a in items.items() if k != "qsi")
        assert pre == pytest.approx(oe), q
        after = sum(a.amount_after_tax_musd for a in items.values())
        assert after == pytest.approx(qsi + oth, abs=0.11), q


def test_owner_net_income_is_non_gaap_less_printed_sbc():
    """Per fiscal year: GAAP - the items here (after tax) = non-GAAP net income + the release's
    after-tax SBC (negative), as decision 142 keeps SBC in owner earnings and leaves
    amortization blank. FY2026: 11,309 - 3,011 = 8,298, $7.73 on 1,073M diluted shares."""
    adj = _adjustments()
    manual = {k.period: k.value for k in load_company(DIR).manual_kpis}
    assert set(manual) == set(RELEASES)
    for y in sorted({q[:4] for q in RELEASES}):
        qs = [q for q in RELEASES if q.startswith(y)]
        after = sum(a.amount_after_tax_musd for a in adj if a.period.startswith(y))
        owner = sum(RELEASES[q][0] for q in qs) - after
        target = sum(RELEASES[q][6] for q in qs) + sum(RELEASES[q][3] for q in qs)
        assert owner == pytest.approx(target, abs=0.6), y
        assert sum(manual[q] for q in qs) == -sum(RELEASES[q][3] for q in qs), y
    fy26 = [q for q in RELEASES if q.startswith("2026")]
    assert sum(RELEASES[q][6] + RELEASES[q][3] for q in fy26) == 8298


def test_amortization_left_blank():
    assert load_company(DIR).config.concept_overrides["intangible_amortization"] == []


def test_every_chart_series_is_defined():
    co = load_company(DIR)
    cfg = load_config(DIR)
    assert cfg is not None and len(cfg.charts) == 5
    pools = {
        "kpi": set(cfg.metrics) | set(cfg.derived),
        "core": set(FILED_METRICS) | set(DERIVED_LABELS),
        "manual": {k.metric for k in co.manual_kpis},
    }
    for c in cfg.charts:
        for t in c["traces"]:
            for ref in [t.get("series")] + list(t.get("ratio") or []):
                if not ref:
                    continue
                kind, name = ref.split(":", 1)
                assert name in pools[kind], f"{c['id']}: {ref}"


def test_segments_match_their_members():
    """FY2026 segment and end-market facts as the 10-K tags them (0000804328-26-000128)."""
    cfg = load_config(DIR)
    rev = "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax"
    ebt = (
        "us-gaap:IncomeLossFromContinuingOperationsBeforeIncomeTaxes"
        "ExtraordinaryItemsNoncontrollingInterest"
    )
    seg, cons = "us-gaap:StatementBusinessSegmentsAxis", "srt:ConsolidationItemsAxis"
    prod = "srt:ProductOrServiceAxis"
    fy = (date(2025, 9, 29), date(2026, 9, 27))

    def fact(concept, member, value):
        dims = ((cons, "us-gaap:OperatingSegmentsMember"), (seg, member))
        return Fact(concept, value, "USD", *fy, dims)

    def market(member, value):
        dims = ((prod, member), (seg, "qcom:QctMember"))
        return Fact("us-gaap:Revenues", value, "USD", *fy, dims)

    facts = [
        fact(rev, "qcom:QctMember", 37208e6),
        fact(ebt, "qcom:QctMember", 10101e6),
        fact(rev, "qcom:QtlMember", 5556e6),
        fact(ebt, "qcom:QtlMember", 4022e6),
        fact(ebt, "qcom:QsiMember", 794e6),
        market("qcom:MobileHandsetsMember", 24072e6),
        market("qcom:AutomotiveMember", 6004e6),
        market("qcom:IoTMember", 7132e6),
        Fact(rev, 43120e6, "USD", *fy),
    ]
    got = collect([("acc", "2026-11-04", facts)], cfg)
    assert got["qct_revenue"][fy].value == 37208e6
    assert got["qct_ebt"][fy].value == 10101e6
    assert got["qtl_revenue"][fy].value == 5556e6
    assert got["qtl_ebt"][fy].value == 4022e6
    assert got["handsets_revenue"][fy].value == 24072e6
    assert got["automotive_revenue"][fy].value == 6004e6
    assert got["iot_revenue"][fy].value == 7132e6
    # the three end markets add up to QCT revenue
    assert 24072 + 6004 + 7132 == 37208


def test_handsets_read_under_both_member_names():
    """The 10-Qs from Q1 FY2024 tag handsets qcom:HandsetsMember, the 10-Ks
    qcom:MobileHandsetsMember: Q1 FY2023 is $5,754M under both (0000804328-23-000006,
    0000804328-24-000017), so both fill one series and Q4 FY2026 = year - nine months."""
    cfg = load_config(DIR)

    def handsets(member, value, start, end):
        dims = (
            ("srt:ProductOrServiceAxis", member),
            ("us-gaap:StatementBusinessSegmentsAxis", "qcom:QctMember"),
        )
        return Fact("us-gaap:Revenues", value, "USD", start, end, dims)

    start, nine, year = date(2025, 9, 29), date(2026, 6, 28), date(2026, 9, 27)
    docs = [
        ("q3", "2026-07-29", [handsets("qcom:HandsetsMember", 18934e6, start, nine)]),
        ("fy", "2026-11-04", [handsets("qcom:MobileHandsetsMember", 24072e6, start, year)]),
    ]
    qs = [("2026Q4", date(2026, 6, 29), year)]
    rows = {r["metric"]: r for r in derive(collect(docs, cfg), qs, cfg)}
    assert rows["handsets_revenue"]["value"] == 5138e6
    assert rows["handsets_revenue"]["basis"] == "ytd_diff"


def test_end_markets_start_after_the_rffe_recast():
    """The FY2023 filings folded RFFE into the three and recast FY2022 by quarter but FY2021
    only as a year, so Q4 FY2021 would mix bases ($20,475M - $12,144M): the series start at
    Q1 FY2022."""
    cfg = load_config(DIR)
    for m in ("handsets_revenue", "automotive_revenue", "iot_revenue"):
        assert cfg.metrics[m].first == "2022Q1", m


# SEC companyfacts for CIK 0000804328 ($M; the rate as tagged): Q2 FY2018 (to Mar 25, 2018)
# and Q3 FY2018 (to Jun 24, 2018) as first filed in their own 10-Qs, then revised by the
# Q1 FY2019 10-Q 0001728949-19-000012 (Note 11, QTL royalty revenue error).
Q2, Q3 = ("2017-12-25", "2018-03-25"), ("2018-03-26", "2018-06-24")
OWN = {Q2: ("0001728949-18-000039", "2018-04-25"), Q3: ("0001728949-18-000075", "2018-07-25")}
REVISED = ("0001728949-19-000012", "2019-01-30")
# period: (stated rate, tax as filed, pre-tax as filed, tax revised, pre-tax revised)
FY2018_TAX = {
    Q2: (-0.01, -5, 358, -13, 317),
    Q3: (-0.28, -263, 956, -268, 934),
}
PRETAX = (
    "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest"
)


def _row(period, val, filing):
    (s, e), (a, f) = period, filing
    return {"start": s, "end": e, "val": val, "accn": a, "filed": f, "form": "10-Q"}


def _tax_db(tmp_path, own_figures=True):
    conn = connect(tmp_path / "t.db")
    rate, tax, pre = [], [], []
    for per, (r, t0, p0, t1, p1) in FY2018_TAX.items():
        rate.append(_row(per, r, OWN[per]))
        if own_figures:
            tax.append(_row(per, t0 * 1e6, OWN[per]))
            pre.append(_row(per, p0 * 1e6, OWN[per]))
        tax.append(_row(per, t1 * 1e6, REVISED))
        pre.append(_row(per, p1 * 1e6, REVISED))
    facts = {
        "EffectiveIncomeTaxRateContinuingOperations": rate,
        "IncomeTaxExpenseBenefit": tax,
        PRETAX: pre,
    }
    store_facts(
        conn, "QCOM", payload(facts, {"EffectiveIncomeTaxRateContinuingOperations": "pure"})
    )
    for fp, per in (("2018Q2", Q2), ("2018Q3", Q3)):
        _, _, _, t1, p1 = FY2018_TAX[per]
        conn.execute(
            """INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start,
               "end", value, unit) VALUES ('QCOM','tax_rate','reported','Q',?,?,?,?,'pure')""",
            (fp, *per, t1 / p1),
        )
    return conn


def test_fy2018_tax_rates_tie_to_their_own_filings_and_are_flagged(tmp_path):
    rows = tax_rate_tieout(_tax_db(tmp_path), "QCOM")
    assert [(r.period, r.expected, r.status) for r in rows] == [
        ("2018Q2", -0.01, "flag"),  # -5 / 358 = -1.4%, stated -1%; revised -13 / 317 = -4.1%
        ("2018Q3", -0.28, "flag"),  # -263 / 956 = -27.5%, stated -28%; revised -28.7%
    ]
    assert "0001728949-18-000039" in rows[0].detail and "decision 174" in rows[0].detail


def test_fy2018_tax_rates_still_fail_without_their_own_figures(tmp_path):
    rows = tax_rate_tieout(_tax_db(tmp_path, own_figures=False), "QCOM")
    assert [r.status for r in rows] == ["fail", "fail"]
