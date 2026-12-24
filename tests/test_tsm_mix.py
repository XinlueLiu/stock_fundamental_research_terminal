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


def _tol(period: str) -> float:
    # Q1-Q3 come from NT$ amounts (2 decimals each); Q4 from whole percents TSMC rounded
    return 0.05 if not period.endswith("Q4") else 3.0


@pytest.mark.parametrize("period", QUARTERS)
def test_platform_and_node_shares_add_to_100(period):
    got = BY[period]
    for group in (PLATFORM, NODES):
        assert set(group) <= set(got), f"{period}: missing {set(group) - set(got)}"
        assert sum(got[m]["value"] for m in group) == pytest.approx(100, abs=_tol(period))
    adv = sum(got[m]["value"] for m in ("node_2nm", "node_3nm", "node_5nm", "node_7nm"))
    assert got["node_advanced"]["value"] == pytest.approx(adv, abs=0.05)


@pytest.mark.parametrize("period", [p for p in QUARTERS if not p.endswith("Q4")])
def test_geography_shares_add_to_100_and_are_derived(period):
    got = BY[period]
    assert sum(got[m]["value"] for m in GEO) == pytest.approx(100, abs=0.05)
    assert {got[m]["status"] for m in PLATFORM + NODES + GEO} == {"derived"}


def test_fourth_quarters_are_marked_as_rounded_with_how_to_settle():
    for p in [q for q in QUARTERS if q.endswith("Q4")]:
        assert not any(m in BY[p] for m in GEO), "Q4 geography uses other regions: left out"
        for m in PLATFORM + NODES:
            assert BY[p][m]["status"] == "stated" and BY[p][m].get("settle")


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
