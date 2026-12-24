"""Axon Enterprise's company files (companies/AXON): they load, the one-offs rebuild every
earnings release's GAAP to non-GAAP reconciliation, and the Operations charts name only
series that exist."""

from __future__ import annotations

from collections import defaultdict
from datetime import date
from pathlib import Path

import pytest
import yaml

from terminal.checks.framework_checks import tax_rate_tieout
from terminal.company import load_company
from terminal.metrics.kpis import collect, load_config
from terminal.normalize.build import Builder, FactIndex
from terminal.normalize.concepts import DERIVED_LABELS, FILED_METRICS
from terminal.normalize.periods import FiscalYear
from terminal.sec.facts import store_facts
from terminal.sec.xbrl import Fact
from terminal.store import connect
from terminal.valuation.scenarios import load_scenarios
from tests.conftest import payload

DIR = Path(__file__).resolve().parent.parent / "companies" / "AXON"

# Each reconciliation (8-K Ex. 99.1, $ thousands as printed; the source of each quarter is in
# its adjustments' provenance): GAAP net income; stock-based compensation; acquired-intangible
# amortization (excluded from 2026); the other pre-tax items together; the income tax effects
# line; tax-only items (Tax Act charge, CEO option tax benefit); non-GAAP net income.
QUARTERS = {
    "2017Q4": (-2071, 4187, 0, 1118, -1997, 8012, 9249),
    "2018Q1": (12926, 4093, 0, 34, -1001, 0, 16052),
    "2018Q2": (8485, 4954, 0, 1555, -1580, -3362, 10052),
    "2018Q3": (5711, 6255, 0, 2186, -2048, 0, 12104),
    "2018Q4": (2083, 6577, 0, 27, -1737, -2321, 4629),
    "2019Q1": (6419, 7905, 0, 260, -2016, 0, 12568),
    "2019Q2": (738, 8627, 0, 1321, -2535, 0, 8151),
    "2019Q3": (6104, 13663, 0, 878, -3654, 0, 16991),
    "2019Q4": (-12379, 48300, 0, 390, -11863, 0, 24448),
    "2020Q1": (4074, 20195, 0, 7498, -7837, 0, 23930),
    "2020Q2": (-30759, 33835, 0, 4812, -8530, 0, -642),
    "2020Q3": (-873, 26094, 0, 8836, -8618, 0, 25439),
    "2020Q4": (25834, 53448, 0, -1063, -13172, 0, 65047),
    "2021Q1": (-47917, 89610, 0, 2126, -22780, 0, 21039),
    "2021Q2": (-47117, 137549, 0, -38264, -24826, 0, 27342),
    "2021Q3": (48524, 35062, 0, 13395, -12064, 0, 84917),
    "2021Q4": (-13508, 41110, 0, 21688, -15605, 0, 33685),
    "2022Q1": (54871, 25088, 0, -54830, 7405, 0, 32534),
    "2022Q2": (50962, 21162, 0, -46639, 6344, 0, 31829),
    "2022Q3": (12131, 28204, 0, 13602, -10409, 0, 43528),
    "2022Q4": (29175, 31722, 0, -2601, -7276, 0, 51020),
    "2023Q1": (45139, 34350, 0, -8179, -6660, 0, 64650),
    "2023Q2": (12420, 31891, 0, 63971, -24595, 0, 83687),
    "2023Q3": (59397, 29987, 0, -5747, -6168, 0, 77469),
    "2023Q4": (57271, 35130, 0, 2406, -9391, 0, 85416),
    "2024Q1": (133352, 75115, 0, -133130, 14291, 0, 89628),
    "2024Q2": (41473, 74821, 0, -3852, -17531, 0, 94911),
    "2024Q3": (67025, 101780, 0, -40080, -15273, 0, 113452),
    "2024Q4": (135184, 130888, 0, -85891, -11897, 0, 168284),
    "2025Q1": (87980, 140239, 0, -109872, -3412, 0, 114935),
    "2025Q2": (36117, 139244, 0, 44953, -46579, 0, 173735),
    "2025Q3": (-2186, 146152, 0, -12629, -33771, 0, 97566),
    "2025Q4": (2745, 184516, 0, 48805, -58310, 0, 177756),
    "2026Q1": (169312, 133685, 11500, -181103, -453, 0, 132941),
    "2026Q2": (29427, 144320, 13445, 9760, -41475, 0, 155477),
    "2026Q3": (57006, 151312, 13444, -49934, -28290, 0, 143538),
}
# Each fiscal year's column (the Q4 release; 2026: nine months, Q3 2026 release): GAAP net
# income; stock pay and amortization; the other pre-tax items; tax effects; tax-only items;
# non-GAAP net income. 2017's column also holds $290 thousand of deal costs no quarter shows.
YEARS = {
    2017: (5207, 15610, 1408, -6406, 8012, 23831),
    2018: (29205, 21879, 3802, -6366, -5683, 42837),
    2019: (882, 78495, 2849, -20068, 0, 62158),
    2020: (-1724, 133572, 20083, -38156, 0, 113775),
    2021: (-60018, 303331, -1055, -75276, 0, 166982),
    2022: (147139, 106176, -90468, -3936, 0, 158911),
    2023: (174227, 131358, 52451, -46015, 0, 312021),
    2024: (377034, 382604, -262953, -30410, 0, 466275),
    2025: (124656, 610151, -28743, -142072, 0, 563992),
    2026: (255745, 467706, -221277, -70218, 0, 431956),
}


def _adjustments():
    return load_company(DIR).adjustments


def test_company_files_load():
    co = load_company(DIR)
    cfg = co.config
    assert (cfg.ticker, cfg.cik, cfg.fiscal_year_end) == ("AXON", "0001069183", "12-31")
    assert cfg.splits == []
    assert len({a.id for a in co.adjustments}) == len(co.adjustments) == 130
    sf = load_scenarios(DIR)
    assert sf is not None and sf.base.owner_eps == pytest.approx(1.14)
    # Decision 293: no weights, no credit for investment stakes.
    assert [s.probability for s in sf.scenarios] == [None] * 3 and not sf.base.non_core_per_share
    assert {s.id: round(s.fy_end_owner_eps, 2) for s in sf.scenarios} == {
        "bear": 5.36,
        "base": 15.45,
        "bull": 28.70,
    }


def test_every_release_ties():
    for q, (gaap, sbc, amort, items, tax, taxonly, ng) in QUARTERS.items():
        assert gaap + sbc + amort + items + tax + taxonly == pytest.approx(ng, abs=2), q
    for y, (gaap, kept, items, tax, taxonly, ng) in YEARS.items():
        assert gaap + kept + items + tax + taxonly == pytest.approx(ng, abs=2), y
        qs = [v for q, v in QUARTERS.items() if q.startswith(str(y))]
        if y > 2017:  # 2017: only Q4 was reconciled
            assert sum(v[0] for v in qs) == gaap, y
            assert sum(v[1] + v[2] for v in qs) == kept, y
            assert sum(v[3] for v in qs) == items, y


def test_adjustments_match_each_release():
    by_q = defaultdict(list)
    for a in _adjustments():
        by_q[a.period].append(a)
    assert set(by_q) == set(QUARTERS)
    for q, (_g, _s, _a, items, _t, taxonly, _n) in QUARTERS.items():
        adj = [a for a in by_q[q] if "tariff" not in a.id]
        pre = sum(a.amount_pretax_musd for a in adj)
        assert -pre * 1000 == pytest.approx(items, abs=0.5), q
        tax_only = [a for a in adj if a.amount_pretax_musd == 0]
        assert -sum(a.amount_after_tax_musd for a in tax_only) * 1000 == pytest.approx(
            taxonly, abs=0.5
        ), q


def test_owner_net_income_rebuilds_non_gaap_each_year():
    """Per fiscal year: non-GAAP = GAAP - the items here (after tax) + stock pay and
    amortization at Axon's implied rate. Exact but for rounding."""
    adj = _adjustments()
    rates = load_company(DIR).config.non_gaap_tax_rates
    for y, (gaap, kept, items, tax, _taxonly, ng) in YEARS.items():
        rate = -tax / (kept + items)
        assert rates[y].rate == pytest.approx(rate, abs=5e-5), y
        if y == 2017:
            continue
        after = sum(a.amount_after_tax_musd for a in adj if a.period[:4] == str(y))
        if y == 2026:  # the tariff refund is not one of Axon's items
            after -= next(a.amount_after_tax_musd for a in adj if "tariff" in a.id)
        rebuilt = gaap / 1000 - after + kept / 1000 * (1 - rate)
        assert rebuilt == pytest.approx(ng / 1000, abs=0.1), y


def test_every_chart_series_is_defined():
    cfg = load_config(DIR)
    assert cfg is not None and len(cfg.charts) == 9
    kpis = set(cfg.metrics) | set(cfg.derived)
    core = set(FILED_METRICS) | set(DERIVED_LABELS) | {"owner_net_income"}
    manual = {k["metric"] for k in yaml.safe_load((DIR / "manual_kpis.yaml").read_text())}
    text = {m.id for m in cfg.text_metrics}
    for c in cfg.charts:
        for t in c["traces"]:
            series = t.get("series")
            refs = series if isinstance(series, list) else [series]
            for ref in refs + list(t.get("ratio") or []):
                if not ref:
                    continue
                kind, name = ref.split(":", 1)
                pool = {"kpi": kpis, "core": core, "manual": manual, "text": text}[kind]
                assert name in pool, f"{c['id']}: {ref}"


def test_revenue_lines_match_their_members():
    cfg = load_config(DIR)
    start, end = date(2026, 7, 1), date(2026, 9, 30)
    rev = "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax"
    lines, seg = "srt:ProductOrServiceAxis", "us-gaap:StatementBusinessSegmentsAxis"

    def fact(concept, member, value, axis=lines):
        return Fact(concept, value, "USD", start, end, ((axis, member),))

    agm = "axon:AdjustedGrossMargins"
    facts = [
        fact(rev, "axon:TASERDevicesProfessionalMember", 233_040e3),
        fact(rev, "axon:PersonalSensorsMember", 113_532e3),
        fact(rev, "axon:PlatformSolutionsMember", 124_952e3),
        fact(rev, "axon:SoftwareAndServicesMember", 437_030e3),
        fact(agm, "axon:ConnectedDevicesMember", 210_475e3, seg),
        # the Q3 2026 10-Q's name for the segment, aliased to the FY2025 one
        fact(agm, "axon:SoftwareAndServicesSegmentMember", 327_765e3, seg),
        Fact(rev, 908_554e3, "USD", start, end),
    ]
    got = collect([("acc", "2026-11-06", facts)], cfg)
    assert got["taser_revenue"][(start, end)].value == 233_040e3
    assert got["personal_sensors_revenue"][(start, end)].value == 113_532e3
    assert got["platform_solutions_revenue"][(start, end)].value == 124_952e3
    assert got["software_services_revenue"][(start, end)].value == 437_030e3
    assert got["cd_adj_gross_margin"][(start, end)].value == 210_475e3
    assert got["ss_adj_gross_margin"][(start, end)].value == 327_765e3


# Net income facts as filed (companyfacts, $ thousands): start, end, value, accession, filed,
# form. The FY2019 10-K's Q4 2017 context carries the year's figure; a Q3 2024 10-Q and the
# 2026 proxy carry the revised FY2021 (decision 176).
NET_INCOME = [
    ("2017-01-01", "2017-03-31", 4580, "0001069183-17-000081", "2017-05-10", "10-Q"),
    ("2017-01-01", "2017-06-30", 6856, "0001069183-17-000117", "2017-08-09", "10-Q"),
    ("2017-04-01", "2017-06-30", 2276, "0001069183-17-000117", "2017-08-09", "10-Q"),
    ("2017-01-01", "2017-09-30", 7278, "0001069183-17-000136", "2017-11-09", "10-Q"),
    ("2017-07-01", "2017-09-30", 422, "0001069183-17-000136", "2017-11-09", "10-Q"),
    ("2017-01-01", "2017-12-31", 5207, "0001069183-18-000020", "2018-03-01", "10-K"),
    ("2017-10-01", "2017-12-31", -2071, "0001069183-18-000020", "2018-03-01", "10-K"),
    ("2017-01-01", "2017-12-31", 5207, "0001069183-20-000016", "2020-02-28", "10-K"),
    ("2017-10-01", "2017-12-31", 5207, "0001069183-20-000016", "2020-02-28", "10-K"),
    ("2021-01-01", "2021-12-31", -60018, "0001558370-22-002006", "2022-02-25", "10-K"),
    ("2021-01-01", "2021-12-31", -60018, "0001069183-24-000006", "2024-02-27", "10-K"),
    ("2021-01-01", "2021-12-31", -56339, "0001069183-24-000061", "2024-11-08", "10-Q"),
]
# Q1 2023: the stated rate as first filed, and the tax and pre-tax income the FY2024 10-K
# revised.
TAX_RATE = [("2023-01-01", "2023-03-31", -0.078, "0001069183-23-000030", "2023-05-09", "10-Q")]


def _facts_db(tmp_path):

    def rows(rs, scale):
        return [
            {"start": s, "end": e, "val": v * scale, "accn": a, "filed": f, "form": fm}
            for s, e, v, a, f, fm in rs
        ]

    conn = connect(tmp_path / "t.db")
    facts = {
        "NetIncomeLoss": rows(NET_INCOME, 1000),
        "EffectiveIncomeTaxRateContinuingOperations": rows(TAX_RATE, 1),
    }
    store_facts(
        conn, "AXON", payload(facts, {"EffectiveIncomeTaxRateContinuingOperations": "pure"})
    )
    return conn


def test_net_income_mis_tag_and_revision_left_out(tmp_path):
    """Q4 2017 comes from the year-to-date figures (the FY2019 10-K's Q4 context holds the
    year), and FY2021 stays as first filed (decision 176)."""

    conn = _facts_db(tmp_path)
    company = load_company(DIR)
    idx = FactIndex(conn, "AXON", company.config.fact_exclusions)
    q4 = idx.get("NetIncomeLoss", "USD", date(2017, 10, 1), date(2017, 12, 31))
    assert q4 is None
    fy21 = idx.get("NetIncomeLoss", "USD", date(2021, 1, 1), date(2021, 12, 31))
    assert fy21.value == -60_018_000 and fy21.accession == "0001558370-22-002006"
    b = Builder(idx, company)
    fy = FiscalYear(
        2017,
        date(2017, 1, 1),
        date(2017, 12, 31),
        [date(2017, 3, 31), date(2017, 6, 30), date(2017, 9, 30)],
    )
    qs, mdef = fy.quarters(), FILED_METRICS["net_income"]
    vals = [
        b.quarter_value(mdef, fy, q, qs[i - 1].end if i else None, None).value
        for i, q in enumerate(qs)
    ]
    assert [round(v / 1000) for v in vals] == [4580, 2276, 422, -2071]
    # without the exclusions the mis-tagged context is the latest Q4 fact
    raw = FactIndex(conn, "AXON")
    assert raw.get("NetIncomeLoss", "USD", date(2017, 10, 1), date(2017, 12, 31)).value == 5_207_000


def test_tax_tieout_skips_the_rate_stated_before_the_revision(tmp_path):

    conn = _facts_db(tmp_path)
    conn.execute(
        """INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start,
           "end", value, unit) VALUES ('AXON','tax_rate','reported','Q','2023Q1','2023-01-01',
           '2023-03-31',?,'pure')""",
        (-3032 / 42867,),
    )
    company = load_company(DIR)
    assert tax_rate_tieout(conn, "AXON", None, company.config.fact_exclusions) == []
    assert [r.status for r in tax_rate_tieout(conn, "AXON")] == ["fail"]


def test_q4_revenue_on_the_first_filed_year(tmp_path):
    """FY2021 and FY2022 revenue were re-filed in the Q3 2024 10-Q with no quarter or nine
    months re-filed; the year stays as first filed, so Q4 = year - nine months on one basis
    (decision 206). Values as in SEC companyfacts, $ thousands."""
    rev = "RevenueFromContractWithCustomerExcludingAssessedTax"
    k21, k22 = "0001558370-22-002006", "0001558370-23-002413"
    q21, q22, r = "0001558370-21-016019", "0001069183-22-000055", "0001069183-24-000061"
    rs = [
        ("2021-01-01", "2021-09-30", 645_803, q21, "2021-11-05", "10-Q"),
        ("2021-01-01", "2021-12-31", 863_381, k21, "2022-02-25", "10-K"),
        ("2021-01-01", "2021-12-31", 865_638, r, "2024-11-08", "10-Q"),
        ("2022-01-01", "2022-09-30", 853_793, q22, "2022-11-08", "10-Q"),
        ("2022-01-01", "2022-12-31", 1_189_935, k22, "2023-02-28", "10-K"),
        ("2022-01-01", "2022-12-31", 1_187_143, r, "2024-11-08", "10-Q"),
    ]
    conn = connect(tmp_path / "t.db")
    store_facts(
        conn,
        "AXON",
        payload(
            {
                rev: [
                    {"start": s, "end": e, "val": v * 1000, "accn": a, "filed": f, "form": fm}
                    for s, e, v, a, f, fm in rs
                ]
            }
        ),
    )
    company = load_company(DIR)
    b = Builder(FactIndex(conn, "AXON", company.config.fact_exclusions), company)
    mdef = FILED_METRICS["revenue"]
    got = []
    for y in (2021, 2022):
        fy = FiscalYear(
            y,
            date(y, 1, 1),
            date(y, 12, 31),
            [date(y, 3, 31), date(y, 6, 30), date(y, 9, 30)],
        )
        qs = fy.quarters()
        got.append(b.quarter_value(mdef, fy, qs[3], qs[2].end, None).value / 1000)
    assert got == [217_578, 336_142]
