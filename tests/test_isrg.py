"""Intuitive Surgical's company files (companies/ISRG): they load, the one-offs rebuild every
earnings release's GAAP to non-GAAP reconciliation, the text patterns read the releases'
sentences, and the Operations charts name only series that exist."""

from __future__ import annotations

import re
from collections import defaultdict
from datetime import date
from pathlib import Path

import pytest
import yaml

from terminal.company import load_company
from terminal.metrics.kpis import collect, load_config
from terminal.metrics.textkpis import TextMetric, extract
from terminal.normalize.concepts import DERIVED_LABELS, FILED_METRICS
from terminal.sec.xbrl import Fact
from terminal.valuation.scenarios import load_scenarios

DIR = Path(__file__).resolve().parent.parent / "companies" / "ISRG"

# Each release's reconciliation (8-K Ex. 99.1, $M as printed): GAAP net income; the items
# ISRG excludes and owner EPS keeps (share-based compensation, LTIP, intangible asset
# charges); the other pre-tax items (litigation, strategic investments, acquisition,
# impairment, gains on sale, facilities); the tax line at ISRG's non-GAAP rate (2016: all tax
# adjustments); tax-only items (excess SBC tax benefits, intra-entity, Tax Act, Swiss and
# deferred tax re-measurements); noncontrolling interest; non-GAAP net income.
RELEASES = {
    "2016Q1": (136.4, 47.9, 2.2, -16.2, 0, 0.0, 170.3),
    "2016Q2": (184.5, 47.3, 4.4, -15.8, 0, 0.0, 220.4),
    "2016Q3": (211.0, 51.2, 0.0, -16.5, 0, 0.0, 245.7),
    "2016Q4": (204.0, 49.8, 5.5, -17.0, 0, 0.0, 242.3),
    "2017Q1": (179.8, 51.1, 21.3, -23.6, -32.6, 0.0, 196.0),
    "2017Q2": (221.5, 59.5, -4.5, -17.5, -30.6, 0.0, 228.4),
    "2017Q3": (297.5, 58.8, 9.7, -22.5, -19.7, 0.0, 323.8),
    "2017Q4": (-38.8, 58.3, -1.2, -18.5, 297.9, 0.0, 297.7),
    "2018Q1": (287.6, 65.1, 4.5, -25.2, -44.5, 0.0, 287.5),
    "2018Q2": (255.3, 68.8, 42.5, -27.8, -11.4, 0.0, 327.4),
    "2018Q3": (292.5, 79.1, -1.8, -18.9, -13.9, 0.0, 337.0),
    "2018Q4": (292.5, 79.8, 1.2, -12.8, -7.5, 0.0, 353.2),
    "2019Q1": (306.5, 106.3, 4.5, -39.0, -62.5, -3.8, 312.0),
    "2019Q2": (318.3, 92.2, 3.3, -21.0, -1.1, -4.2, 387.5),
    "2019Q3": (396.8, 99.6, -3.0, -13.3, -69.9, -1.4, 408.8),
    "2019Q4": (357.7, 104.9, 3.1, -21.4, -23.5, -3.8, 417.0),
    "2020Q1": (313.5, 103.9, -2.6, -35.9, -54.1, -2.0, 322.8),
    "2020Q2": (68.0, 108.3, 4.4, -23.8, -20.3, -4.3, 132.3),
    "2020Q3": (313.9, 127.4, -57.1, -9.4, -36.6, -4.4, 333.8),
    "2020Q4": (365.2, 115.2, -1.8, -30.8, -10.0, -4.0, 433.8),
    "2021Q1": (426.3, 110.5, -14.3, -32.8, -62.1, -0.4, 427.2),
    "2021Q2": (517.2, 119.6, -0.9, -51.0, -107.4, -0.4, 477.1),
    "2021Q3": (380.5, 127.4, -7.6, -30.2, -34.9, -0.5, 434.7),
    "2021Q4": (380.6, 137.5, 7.3, -25.6, -19.9, -3.4, 476.5),
    "2022Q1": (365.6, 128.9, 13.4, -47.9, -46.0, -0.9, 413.1),
    "2022Q2": (307.8, 133.6, 1.1, -25.2, -2.3, -0.5, 414.5),
    "2022Q3": (324.0, 148.8, 10.2, -42.2, -11.1, -1.2, 428.5),
    "2022Q4": (324.9, 136.5, 20.4, -31.0, -11.4, -0.7, 438.7),
    "2023Q1": (355.3, 147.1, 0.4, -49.3, -15.5, -1.1, 436.9),
    "2023Q2": (420.8, 154.4, 5.8, -39.1, -34.7, -0.2, 507.0),
    "2023Q3": (415.7, 161.9, -2.3, -36.0, -15.0, -0.3, 524.0),
    "2023Q4": (606.2, 157.4, 14.8, -30.0, -174.1, -0.7, 573.6),
    "2024Q1": (544.9, 160.6, 3.4, -66.1, -100.9, -0.8, 541.1),
    "2024Q2": (526.9, 179.6, -0.6, -39.0, -25.5, -0.4, 641.0),
    "2024Q3": (565.1, 177.6, 0.9, -41.9, -32.1, -0.5, 669.1),
    "2024Q4": (685.7, 181.3, 24.2, -61.9, -24.1, -0.5, 804.7),
    "2025Q1": (698.4, 189.4, 0.6, -91.9, -134.7, -0.3, 661.5),
    "2025Q2": (658.4, 199.7, 7.9, -45.6, -22.2, -0.3, 797.9),
    "2025Q3": (704.4, 208.1, 5.1, -36.3, -13.6, -0.5, 867.2),
    "2025Q4": (794.8, 205.1, -3.9, -50.3, -32.4, 0.3, 913.6),
    "2026Q1": (821.5, 217.1, 3.8, -78.5, -62.6, -0.2, 901.1),
    "2026Q2": (818.1, 233.5, 12.4, -55.5, -6.6, 0.2, 1002.1),
    "2026Q3": (522.8, 222.2, 454.0, -142.5, -1.9, -0.1, 1054.5),
}
# Quarters where the release's intangible asset charges exceed AmortizationOfIntangibleAssets
# as tagged (in-process R&D and other charges, listed in adjustments.yaml).
IPR_QUARTERS = {
    "2017Q2",
    "2018Q1",
    "2018Q2",
    "2018Q3",
    "2018Q4",
    "2019Q1",
    "2019Q4",
    "2020Q1",
    "2020Q3",
    "2021Q2",
    "2021Q4",
}


def _adjustments():
    return load_company(DIR).adjustments


def test_company_files_load():
    co = load_company(DIR)
    cfg = co.config
    assert (cfg.ticker, cfg.cik, cfg.fiscal_year_end) == ("ISRG", "0001035267", "12-31")
    assert [s.ratio for s in cfg.splits] == [3, 3]
    assert len({a.id for a in co.adjustments}) == len(co.adjustments) == 145
    sf = load_scenarios(DIR)
    assert sf is not None and sf.base.owner_eps == pytest.approx(9.31)  # decision 293


def test_every_release_ties():
    for q, (gaap, kept, excl, taxline, taxonly, nci, ng) in RELEASES.items():
        assert gaap + kept + excl + taxline + taxonly + nci == pytest.approx(ng, abs=0.15), q


def test_adjustments_match_each_release():
    by_q = defaultdict(list)
    for a in _adjustments():
        by_q[a.period].append(a)
    assert set(by_q) == set(RELEASES) - {"2016Q3"}  # 2016Q3 lists no excluded item
    for q, (_g, _k, excl, _t, taxonly, _n, _ng) in RELEASES.items():
        items = [a for a in by_q[q] if "tariff" not in a.id]
        pre = -sum(a.amount_pretax_musd for a in items)
        tax_only = [
            a for a in items if a.amount_pretax_musd == 0 and a.in_line_items == ["net_income"]
        ]
        ipr = round(pre - excl, 1)
        if q in IPR_QUARTERS:
            assert ipr >= 0.5, q
        else:
            assert ipr == pytest.approx(0, abs=0.05), q
        assert -sum(a.amount_after_tax_musd for a in tax_only) == pytest.approx(
            taxonly, abs=0.05
        ), q


def test_owner_net_income_rebuilds_non_gaap_each_year():
    """Per fiscal year: non-GAAP = GAAP - the items here (after tax) + the kept items at ISRG's
    implied rate + noncontrolling interest. Exact but for rounding, and the 2026Q3 settlement,
    whose after-tax figure is the release's ($347M) rather than the year's rate."""
    adj = _adjustments()
    rates = load_company(DIR).config.non_gaap_tax_rates
    years = sorted({q[:4] for q in RELEASES})
    for y in years:
        qs = [q for q in RELEASES if q.startswith(y)]
        rows = [RELEASES[q] for q in qs]
        pre_all = sum(r[1] + r[2] for r in rows)
        rate = -sum(r[3] for r in rows) / pre_all
        assert rates[int(y)].rate == pytest.approx(rate, abs=5e-5), y
        items = [a for a in adj if a.period[:4] == y and "tariff" not in a.id]
        after = sum(a.amount_after_tax_musd for a in items)
        ipr = sum(-a.amount_pretax_musd for a in items if a.amount_pretax_musd) - sum(
            r[2] for r in rows
        )
        kept = sum(r[1] for r in rows) - ipr
        if y == "2026":
            after += -450 * (1 - rate) - (-347)
        rebuilt = sum(r[0] for r in rows) - after + kept * (1 - rate) + sum(r[5] for r in rows)
        assert rebuilt == pytest.approx(sum(r[6] for r in rows), abs=1.0), y


def _text_metrics() -> dict[str, TextMetric]:
    cfg = yaml.safe_load((DIR / "kpis.yaml").read_text())
    return {m["id"]: TextMetric(**m) for m in cfg["text_metrics"]}


def _val(metric: str, text: str) -> dict[str, float]:
    got = extract(text, _text_metrics()[metric])
    assert got, f"{metric}: no match in {text[:60]!r}"
    return got[0]


def test_procedure_growth():
    v = "dv_proc_growth"
    assert _val(v, "Worldwide da Vinci procedures grew approximately 16 % compared with") == {v: 16}
    assert _val(v, "Worldwide da Vinci procedures grew nearly 18% compared with") == {v: 18}
    assert _val(v, "Worldwide da Vinci procedures increased approximately 15% compared") == {v: 15}
    assert _val(v, "Worldwide da Vinci procedures decreased approximately 19% compared") == {v: -19}
    q3_2025 = (
        "Worldwide procedures (da Vinci and Ion combined) grew approximately 20% compared with "
        "the third quarter of 2024. Da Vinci procedures grew approximately 19% and Ion "
        "procedures grew approximately 52% compared with the third quarter of 2024."
    )
    assert _val(v, q3_2025) == {v: 19}
    assert _val("ion_proc_growth", q3_2025) == {"ion_proc_growth": 52}
    assert _val("ion_proc_growth", "Ion procedures grew approximately 31%.") == {
        "ion_proc_growth": 31
    }
    assert _val(
        "ion_proc_growth", "driven by approximately 58% growth in Ion procedure volume"
    ) == {"ion_proc_growth": 58}
    assert (
        extract("we expect procedure growth of approximately 13% to 15%", _text_metrics()[v])
        is None
    )


def test_placements():
    p = "placements"
    assert _val(p, "Intuitive Surgical shipped 110 da Vinci Surgical Systems, compared") == {p: 110}
    assert _val(p, "The Company shipped 166 da Vinci Surgical Systems compared with 130") == {
        p: 166
    }
    assert _val(p, "The Company placed 331 da Vinci surgical systems, an increase of") == {p: 331}
    assert _val(
        p,
        "placements included 315 da Vinci 5 systems. "
        "The Company placed 546 da Vinci surgical systems",
    ) == {p: 546}
    lp = "lease_placements"
    assert _val(
        lp,
        "A total of 27 of the second quarter 2017 da Vinci Surgical Systems were shipped "
        "under operating lease arrangements",
    ) == {lp: 27}
    assert _val(
        lp,
        "system shipments included 88 systems shipped under operating lease and "
        "usage-based arrangements",
    ) == {lp: 88}
    s2022 = (
        "placements included 164 systems placed under operating lease arrangements, of which 91 "
        "systems were placed under usage-based operating lease arrangements"
    )
    assert _val(lp, s2022) == {lp: 164}
    assert _val("usage_placements", s2022) == {"usage_placements": 91}
    assert _val("dv5_placements", "placements included 315 da Vinci 5 systems") == {
        "dv5_placements": 315
    }
    assert _val("dv5_placements", "of which 147 were da Vinci 5 systems") == {"dv5_placements": 147}
    assert _val("ion_placements", "The Company placed 56 Ion endoluminal systems") == {
        "ion_placements": 56
    }


def test_installed_base():
    ib = "installed_base"
    assert _val(ib, "grew its installed base to 5,270 systems as of") == {ib: 5270}
    assert _val(ib, "grew its da Vinci Surgical System installed base to 6,525 systems") == {
        ib: 6525
    }
    both = (
        "grew its da Vinci surgical system installed base to 12,094 systems. The Company grew "
        "its Ion endoluminal system installed base to 1,152 systems"
    )
    assert _val(ib, both) == {ib: 12094}
    assert _val("ion_installed_base", both) == {"ion_installed_base": 1152}
    assert (
        extract(
            "grew its Ion endoluminal system installed base to 1,152 systems", _text_metrics()[ib]
        )
        is None
    )


def test_every_chart_series_is_defined():
    cfg = load_config(DIR)
    assert cfg is not None and len(cfg.charts) == 7
    kpis = set(cfg.metrics) | set(cfg.derived)
    core = set(FILED_METRICS) | set(DERIVED_LABELS) | {"owner_net_income"}
    raw = yaml.safe_load((DIR / "kpis.yaml").read_text())
    text = {
        g
        for m in raw["text_metrics"]
        for p in m["patterns"]
        for g in re.findall(r"\(\?P<(\w+)>", p)
    } - {"dir"}
    for c in cfg.charts:
        assert not c.get("refs"), c["id"]
        for t in c["traces"]:
            for ref in [t.get("series")] + list(t.get("ratio") or []):
                if not ref:
                    continue
                kind, name = ref.split(":", 1)
                pool = {"kpi": kpis, "core": core, "text": text}[kind]
                assert name in pool, f"{c['id']}: {ref}"


def test_revenue_lines_match_their_members():
    cfg = load_config(DIR)
    start, end = date(2026, 7, 1), date(2026, 9, 30)
    rev = "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax"
    lines, geo = "srt:ProductOrServiceAxis", "us-gaap:GeographicDistributionAxis"

    def fact(member, value, axis=lines):
        return Fact(rev, value, "USD", start, end, ((axis, member),))

    facts = [
        fact("isrg:InstrumentsandAccessoriesMember", 1797.4e6),
        fact("isrg:SystemsMember", 769.1e6),
        fact("isrg:ServicesMember", 482.2e6),
        fact("us-gaap:GeographicDistributionDomesticMember", 2063.0e6, geo),
        fact("us-gaap:GeographicDistributionForeignMember", 985.7e6, geo),
        Fact(rev, 3048.7e6, "USD", start, end),
    ]
    got = collect([("acc", "2026-10-23", facts)], cfg)
    assert got["ia_revenue"][(start, end)].value == 1797.4e6
    assert got["systems_revenue"][(start, end)].value == 769.1e6
    assert got["services_revenue"][(start, end)].value == 482.2e6
    assert got["us_revenue"][(start, end)].value == 2063.0e6
    assert got["ous_revenue"][(start, end)].value == 985.7e6
