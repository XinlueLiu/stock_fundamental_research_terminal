"""Axon Enterprise's company files (companies/AXON): they load, the one-offs rebuild every
earnings release's GAAP to non-GAAP reconciliation, and the Operations charts name only
series that exist."""

from __future__ import annotations

from collections import defaultdict
from datetime import date
from pathlib import Path

import pytest
import yaml

from terminal.company import load_company
from terminal.metrics.kpis import collect, load_config
from terminal.normalize.concepts import DERIVED_LABELS, FILED_METRICS
from terminal.sec.xbrl import Fact
from terminal.valuation.scenarios import load_scenarios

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
    assert sf is not None and sf.base.owner_eps == pytest.approx(1.60)
    assert sum(s.probability for s in sf.scenarios) == pytest.approx(1.0)
    assert {s.id: s.fy_end_owner_eps for s in sf.scenarios} == {
        "base": 14.50,
        "bear": 7.41,
        "bull": 19.27,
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
    assert cfg is not None and len(cfg.charts) == 10
    kpis = set(cfg.metrics) | set(cfg.derived)
    core = set(FILED_METRICS) | set(DERIVED_LABELS) | {"owner_net_income"}
    manual = {k["metric"] for k in yaml.safe_load((DIR / "manual_kpis.yaml").read_text())}
    for c in cfg.charts:
        for t in c["traces"]:
            for ref in [t.get("series")] + list(t.get("ratio") or []):
                if not ref:
                    continue
                kind, name = ref.split(":", 1)
                pool = {"kpi": kpis, "core": core, "manual": manual}[kind]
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
        fact(agm, "axon:SoftwareAndSensorsMember", 327_765e3, seg),
        Fact(rev, 908_554e3, "USD", start, end),
    ]
    got = collect([("acc", "2026-11-06", facts)], cfg)
    assert got["taser_revenue"][(start, end)].value == 233_040e3
    assert got["personal_sensors_revenue"][(start, end)].value == 113_532e3
    assert got["platform_solutions_revenue"][(start, end)].value == 124_952e3
    assert got["software_services_revenue"][(start, end)].value == 437_030e3
    assert got["cd_adj_gross_margin"][(start, end)].value == 210_475e3
    assert got["ss_adj_gross_margin"][(start, end)].value == 327_765e3
