"""BN's distributable earnings (companies/BN/manual_kpis.yaml, decision 116): the segments add
to DE before realizations each quarter, the derived Q4 2025 agrees with every 2026 release's
LTM, every chart series has values and draws through 2026Q3, and every company
file loads."""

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

QUARTERS = ["2025Q1", "2025Q2", "2025Q3", "2025Q4", "2026Q1", "2026Q2", "2026Q3"]
SEGMENTS = ["de_am", "de_ws", "de_ob", "de_corp"]


def _v(period: str, metric: str) -> float:
    return BY[period][metric]["value"]


@pytest.mark.parametrize("period", QUARTERS)
def test_segments_add_to_de_before_realizations(period):
    # each line is rounded to $1M in the release: a sum may be off by $1-2M
    assert sum(_v(period, m) for m in SEGMENTS) == pytest.approx(_v(period, "de_br"), abs=2)


@pytest.mark.parametrize(
    ("ltm_period", "segment_ltms"),
    [
        # the Q1, Q2 and Q3 2026 releases' LTM columns: each implies the same Q4 2025
        ("2026Q1", {"de_am": 2848, "de_ws": 1671, "de_ob": 1536, "de_corp": -577, "carry": 528}),
        ("2026Q2", {"de_am": 2938, "de_ws": 1760, "de_ob": 1547, "de_corp": -593, "carry": 520}),
        ("2026Q3", {"de_am": 3006, "de_ws": 1851, "de_ob": 1648, "de_corp": -690, "carry": 588}),
    ],
)
def test_derived_q4_2025_agrees_with_each_release(ltm_period, segment_ltms):
    window = QUARTERS[QUARTERS.index(ltm_period) - 3 : QUARTERS.index(ltm_period) + 1]
    for m, ltm in segment_ltms.items():
        assert sum(_v(p, m) for p in window) == pytest.approx(ltm, abs=0.5), (ltm_period, m)
    assert BY["2025Q4"]["de_br"]["status"] == "derived"


@pytest.mark.parametrize("period", ["2025Q4", "2026Q1", "2026Q2", "2026Q3"])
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
            for ref in [t.get("series")] + list(t.get("ratio") or []):
                if ref:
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
    assert sf is not None and sf.base.owner_eps == 2.67
    # nothing back-solved: only the cases the report gives as FY2031 EPS (decision 94)
    assert {s.id: s.fy_end_owner_eps for s in sf.scenarios} == {
        "base": 4.07,
        "ex_legacy_carry": 3.75,
    }


def _store_with_2025_only(tmp_path):
    """A store as a build from companyfacts leaves it: the 40-F years only (2025 last), so
    no periods for 2026 (BN's 6-K quarters are not typed)."""
    conn = store.connect(tmp_path / "t.db")
    load_manual_inputs(conn, load_company(DIR))
    for q, end in enumerate(["2025-03-31", "2025-06-30", "2025-09-30", "2025-12-31"], 1):
        conn.execute(
            """INSERT INTO periods (ticker, fiscal_period, period_type, start, "end", basis)
               VALUES ('BN', ?, 'Q', ?, ?, 'filed')""",
            (f"2025Q{q}", end[:8] + "01", end),
        )
    return conn


def test_charts_reach_the_last_released_quarter(tmp_path):
    conn = _store_with_2025_only(tmp_path)
    charts = {c["id"]: c for c in operations.charts(conn, "BN", load_config(DIR))}
    assert set(charts) == {
        "de_per_share",
        "de_by_engine",
        "wealth_solutions",
        "carry",
        "corporate_debt",
    }
    bars, growth = charts["de_per_share"]["traces"]
    assert [p["p"] for p in bars["points"]] == QUARTERS
    assert bars["points"][-1]["end"] == "2026-09-30"
    assert [p["p"] for p in growth["points"]] == ["2026Q1", "2026Q2", "2026Q3"]


def test_an_estimate_does_not_add_quarters(tmp_path):
    conn = _store_with_2025_only(tmp_path)
    conn.execute(
        """INSERT INTO manual_inputs (ticker, metric, fiscal_period, value, unit, status,
           source_class, source, source_date)
           VALUES ('BN', 'de_br_ps', '2027Q2', 0.8, 'USD', 'est', 'M', 'test', '2026-12-12')"""
    )
    pool = operations.Pool(conn, "BN")
    assert "2026Q3" in pool.ends and "2027Q2" not in pool.ends
