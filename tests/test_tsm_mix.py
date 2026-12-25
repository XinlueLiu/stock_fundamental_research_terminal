"""TSMC's revenue mix (companies/TSM/manual_kpis.yaml) and its company files: the typed shares
add up, every chart series has values, and every company file loads."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import pytest
import yaml

from terminal.company import load_company
from terminal.metrics.kpis import load_config
from terminal.valuation.scenarios import load_scenarios

DIR = Path(__file__).resolve().parent.parent / "companies" / "TSM"
MIX = yaml.safe_load((DIR / "manual_kpis.yaml").read_text())
BY: dict[str, dict[str, dict]] = defaultdict(dict)
for k in MIX:
    BY[k["period"]][k["metric"]] = k

PLATFORM = [
    "mix_hpc",
    "mix_smartphone",
    "mix_iot",
    "mix_automotive",
    "mix_dce",
    "mix_other_platforms",
]
NODES = ["node_2nm", "node_3nm", "node_5nm", "node_7nm", "node_16_20nm", "node_28nm_up"]
GEO = ["geo_us", "geo_china", "geo_taiwan", "geo_japan", "geo_emea", "geo_other"]
QUARTERS = [f"{y}Q{q}" for y in range(2021, 2027) for q in (1, 2, 3, 4)][:-1]  # to 2026Q3


@pytest.mark.parametrize("period", QUARTERS)
def test_platform_and_node_shares_add_to_100(period):
    got = BY[period]
    for group in (PLATFORM, NODES):
        assert set(group) <= set(got), f"{period}: missing {set(group) - set(got)}"
        assert sum(got[m]["value"] for m in group) == pytest.approx(100, abs=0.05)
    adv = sum(got[m]["value"] for m in ("node_2nm", "node_3nm", "node_5nm", "node_7nm"))
    assert got["node_advanced"]["value"] == pytest.approx(adv, abs=0.05)


@pytest.mark.parametrize("period", QUARTERS)
def test_geography_shares_add_to_100_and_are_derived(period):
    got = BY[period]
    assert sum(got[m]["value"] for m in GEO) == pytest.approx(100, abs=0.05)
    assert {got[m]["status"] for m in PLATFORM + NODES + GEO} == {"derived"}


def test_a_fourth_quarter_is_the_year_less_nine_months():
    """2025, high performance computing, NT$ thousands (revenue notes of the 2025 annual and
    Q3 statements); TSMC's management report rounds the same quarter to 55%."""
    hpc, revenue = 2_192_931_014 - 1_612_970_845, 3_809_054_272 - 2_762_963_851
    assert BY["2025Q4"]["mix_hpc"]["value"] == pytest.approx(100 * hpc / revenue, abs=0.005)


def test_guidance_ranges_and_the_capex_budget():
    """Each quarter from 2021 has its guided ranges; spending adds up within the year only."""
    for p in [*QUARTERS, "2026Q4"]:
        for m in ("revenue_guide", "gm_guide"):
            assert BY[p][f"{m}_low"]["value"] < BY[p][f"{m}_high"]["value"], (p, m)
    for p in QUARTERS:
        assert BY[p]["revenue_usd"]["value"] >= BY[p]["revenue_guide_low"]["value"], p
        assert ("capex_guide_low" in BY[p]) == (p != "2021Q2" and not p.endswith("Q4")), p
    spent = [BY[f"2025Q{q}"]["capex_usd_ytd"]["value"] for q in (1, 2, 3, 4)]
    assert spent == sorted(spent)
    assert spent[-1] == pytest.approx(10.06 + 9.63 + 9.70 + 11.51)  # management reports
    assert BY["2026Q1"]["capex_usd_ytd"]["value"] == 11.10
    # charted as growth (decision 260): the 2026 budget of US$60B-64B on 2025's US$40.90B
    assert BY["2026Q3"]["capex_growth_guide_low"]["value"] == pytest.approx(46.7, abs=0.05)
    assert BY["2026Q4"]["revenue_growth_guide_high"]["value"] == pytest.approx(61.0, abs=0.05)


REGIONS = [
    "region_north_america",
    "region_asia_pacific",
    "region_china",
    "region_japan",
    "region_emea",
]


@pytest.mark.parametrize("period", QUARTERS)
def test_report_regions_every_quarter_add_to_100(period):
    got = BY[period]
    assert set(REGIONS) <= set(got), f"{period}: missing {set(REGIONS) - set(got)}"
    # whole percents TSMC rounded: a quarter may add to 99-101
    assert sum(got[m]["value"] for m in REGIONS) == pytest.approx(100, abs=1)
    assert {got[m]["status"] for m in REGIONS} == {"stated"}


def test_every_chart_series_has_values():
    cfg = load_config(DIR)
    assert cfg is not None and cfg.charts
    manual = {k["metric"] for k in MIX}
    for c in cfg.charts:
        for t in c["traces"]:
            for ref in [t.get("series")] + list(t.get("ratio") or []):
                if ref and ref.startswith("manual:"):
                    assert ref.split(":", 1)[1] in manual, f"{c['id']}: {ref}"
                if ref:
                    assert ref.split(":", 1)[0] in {"manual", "core"}, f"{c['id']}: {ref}"


def test_company_files_load():
    co = load_company(DIR)
    cfg = co.config
    assert (cfg.ticker, cfg.currency, cfg.taxonomy, cfg.fx_series) == (
        "TSM",
        "TWD",
        "ifrs-full",
        "DEXTAUS",
    )
    assert cfg.adr_ratio == 5
    assert len(co.manual_kpis) == len(MIX)
    sf = load_scenarios(DIR)
    assert sf is not None
    assert all(s.probability is None for s in sf.scenarios)  # dropped by decision 289
