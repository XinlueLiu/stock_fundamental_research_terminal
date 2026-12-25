"""BN's distributable earnings (companies/BN/manual_kpis.yaml, decision 116): the segments add
to DE before realizations each quarter, the quarters add to every release's LTM, every
chart series has values and draws through 2026Q3, and every company file loads."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import pytest
import yaml

from terminal import store
from terminal.company import load_company
from terminal.metrics import operations
from terminal.metrics.kpis import load_config
from terminal.normalize.build import load_manual_inputs
from terminal.valuation.scenarios import load_scenarios

DIR = Path(__file__).resolve().parent.parent / "companies" / "BN"
DE = yaml.safe_load((DIR / "manual_kpis.yaml").read_text())
BY: dict[str, dict[str, dict]] = defaultdict(dict)
for k in DE:
    BY[k["period"]][k["metric"]] = k

QUARTERS = [f"{y}Q{q}" for y in range(2023, 2027) for q in (1, 2, 3, 4)][:15]
SEGMENTS = ["de_am", "de_ws", "de_ob", "de_corp"]


def _v(period: str, metric: str) -> float:
    return BY[period][metric]["value"]


@pytest.mark.parametrize("period", QUARTERS)
def test_segments_add_to_de_before_realizations(period):
    # each line is rounded to $1M in the release: a sum may be off by $1-2M
    assert sum(_v(period, m) for m in SEGMENTS) == pytest.approx(_v(period, "de_br"), abs=2)


@pytest.mark.parametrize("period", QUARTERS)
def test_parts_add_to_their_segment(period):
    parts = ["de_bip", "de_bep", "de_bbuc", "de_bpg", "de_ob_other"]
    assert sum(_v(period, m) for m in parts) == pytest.approx(_v(period, "de_ob"), abs=2)
    assert _v(period, "de_bam") + _v(period, "de_direct") == pytest.approx(
        _v(period, "de_am"), abs=2
    )


@pytest.mark.parametrize(
    ("ltm_period", "segment_ltms"),
    [
        # the Q1, Q2 and Q3 2026 releases' LTM columns: 2025 as printed then still adds up
        ("2026Q1", {"de_am": 2848, "de_ws": 1671, "de_ob": 1536, "de_corp": -577, "carry": 528}),
        ("2026Q2", {"de_am": 2938, "de_ws": 1760, "de_ob": 1547, "de_corp": -593, "carry": 520}),
        ("2026Q3", {"de_am": 3006, "de_ws": 1851, "de_ob": 1648, "de_corp": -690, "carry": 588}),
    ],
)
def test_quarters_add_to_each_2026_release(ltm_period, segment_ltms):
    window = QUARTERS[QUARTERS.index(ltm_period) - 3 : QUARTERS.index(ltm_period) + 1]
    for m, ltm in segment_ltms.items():
        assert sum(_v(p, m) for p in window) == pytest.approx(ltm, abs=0.5), (ltm_period, m)


@pytest.mark.parametrize("period", QUARTERS[3:])
def test_ltm_columns_match_the_quarters(period):
    window = QUARTERS[QUARTERS.index(period) - 3 : QUARTERS.index(period) + 1]
    assert sum(_v(p, "de_br") for p in window) == pytest.approx(_v(period, "de_br_ltm"), abs=2)
    assert sum(_v(p, "carry") for p in window) == pytest.approx(_v(period, "carry_ltm"), abs=2)


def test_every_chart_series_has_values():
    cfg = load_config(DIR)
    assert cfg is not None and cfg.charts
    manual = {k["metric"] for k in DE}
    for c in cfg.charts:
        for t in c["traces"]:
            for ref in [t.get("series"), *(t.get("ratio") or []), *(t.get("diff") or [])]:
                if ref and ref != "core:total_debt":  # the balance sheet's corporate borrowings
                    assert ref.startswith("manual:"), f"{c['id']}: {ref}"
                    assert ref.split(":", 1)[1] in manual, f"{c['id']}: {ref}"


def test_company_files_load():
    co = load_company(DIR)
    cfg = co.config
    assert (cfg.ticker, cfg.currency, cfg.taxonomy) == ("BN", "USD", "ifrs-full")
    # 2015 and 2020 are inside the 11-year price history (decision 256), before the fundamentals.
    assert [(s.ratio, s.effective.isoformat()) for s in cfg.splits] == [
        (1.5, "2015-05-12"),
        (1.5, "2020-04-01"),
        (1.5, "2025-10-09"),
    ]
    assert [(x.ex_date.isoformat(), x.factor) for x in cfg.price_distributions] == [
        ("2021-06-28", 1.007),
        ("2022-12-12", 1.237),
    ]
    assert len(co.manual_kpis) == len(DE)
    sf = load_scenarios(DIR)
    assert sf is not None and round(sf.base.owner_eps, 2) == 2.72  # with carry


def _store_to_2025(tmp_path):
    """A store as a build from companyfacts leaves it: periods to 2025 only (the last 40-F),
    so none for 2026 (as if BN's 6-K quarters were not typed)."""
    conn = store.connect(tmp_path / "t.db")
    load_manual_inputs(conn, load_company(DIR))
    for y in (2023, 2024, 2025):
        for q, end in enumerate(["03-31", "06-30", "09-30", "12-31"], 1):
            conn.execute(
                """INSERT INTO periods (ticker, fiscal_period, period_type, start, "end", basis)
                   VALUES ('BN', ?, 'Q', ?, ?, 'filed')""",
                (f"{y}Q{q}", f"{y}-{end[:3]}01", f"{y}-{end}"),
            )
    return conn


def test_charts_reach_the_last_released_quarter(tmp_path):
    conn = _store_to_2025(tmp_path)
    charts = {c["id"]: c for c in operations.charts(conn, "BN", load_config(DIR))}
    assert set(charts) == {
        "de_per_share",
        "de_by_engine",
        "asset_management",
        "operating_businesses",
        "listed_stakes",
        "wealth_solutions",
        "insurer_gains",
        "insurer_growth",
        "carry",
        "carry_unrealized",
        "corporate_liquidity",
    }
    bars, growth = charts["de_per_share"]["traces"]
    assert [p["p"] for p in bars["points"]] == QUARTERS
    assert bars["points"][-1]["end"] == "2026-09-30"
    assert [p["p"] for p in growth["points"]] == QUARTERS[4:]


def test_an_estimate_does_not_add_quarters(tmp_path):
    conn = _store_to_2025(tmp_path)
    conn.execute(
        """INSERT INTO manual_inputs (ticker, metric, fiscal_period, value, unit, status,
           source_class, source, source_date)
           VALUES ('BN', 'de_br_ps', '2027Q2', 0.8, 'USD', 'est', 'M', 'test', '2026-12-12')"""
    )
    pool = operations.Pool(conn, "BN")
    assert "2026Q3" in pool.ends and "2027Q2" not in pool.ends
