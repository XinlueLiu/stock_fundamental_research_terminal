"""KKR's release measures (companies/KKR/manual_kpis.yaml): 2025's quarters add to the Q4 2025
release's full year, the four quarters to Q3 2026 add to the Q3 2026 release's LTM, the
segments add to total operating earnings, every chart series has values, the charts draw
through 2026Q3, and the company files load (scenarios with the write-up's base case)."""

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

DIR = Path(__file__).resolve().parent.parent / "companies" / "KKR"
KPIS = yaml.safe_load((DIR / "manual_kpis.yaml").read_text())
BY: dict[str, dict[str, float]] = defaultdict(dict)
for k in KPIS:
    BY[k["period"]][k["metric"]] = k["value"]

QUARTERS = ["2024Q4"] + [f"2025Q{q}" for q in range(1, 5)] + ["2026Q1", "2026Q2", "2026Q3"]


@pytest.mark.parametrize(
    ("metric", "total", "tol"),
    [
        # full-year 2025 columns of the Q4 2025 release (Feb 5, 2026)
        ("mgmt_fees", 4100.841, 0.0005),
        ("fre", 3714.313, 0.0005),
        ("ioe", 1109.395, 0.0005),
        ("shoe", 162.096, 0.0005),
        ("toe", 4985.804, 0.0005),
        ("ani", 4377.472, 0.0005),
        ("capital_raised", 129399, 0.5),
        ("capital_invested", 94610, 0.5),
        ("fre_ps", 4.13, 0.015),
        ("toe_ps", 5.54, 0.015),
        ("ani_ps", 4.87, 0.015),
    ],
)
def test_2025_quarters_add_to_the_year(metric, total, tol):
    assert sum(BY[f"2025Q{q}"][metric] for q in range(1, 5)) == pytest.approx(total, abs=tol)


@pytest.mark.parametrize(
    ("metric", "ltm", "tol"),
    [  # LTM columns of the Q3 2026 release (Nov 9, 2026)
        ("fre", 4518.513, 0.0005),
        ("ioe", 1046.861, 0.0005),
        ("shoe", 320.732, 0.0005),
        ("ani_ps", 5.92, 0.005),
        ("fre_ps", 4.96, 0.015),
        ("toe_ps", 6.46, 0.015),
    ],
)
def test_ltm_to_2026q3_matches_the_release(metric, ltm, tol):
    assert sum(BY[p][metric] for p in QUARTERS[-4:]) == pytest.approx(ltm, abs=tol)


@pytest.mark.parametrize("period", QUARTERS)
def test_segments_add_to_total_operating_earnings(period):
    b = BY[period]
    assert b["fre"] + b["ioe"] + b["shoe"] == pytest.approx(b["toe"], abs=0.0015)


def test_every_chart_series_has_values():
    cfg = load_config(DIR)
    assert cfg is not None and len(cfg.charts) == 8
    manual = {k["metric"] for k in KPIS}
    for c in cfg.charts:
        for t in c["traces"]:
            for ref in [t.get("series")] + list(t.get("ratio") or []):
                if ref:
                    assert ref.startswith("manual:") and ref.split(":", 1)[1] in manual, ref
    for p in QUARTERS:  # one value per metric and quarter
        assert set(BY[p]) == manual, p


def test_charts_reach_the_last_released_quarter(tmp_path):
    conn = store.connect(tmp_path / "t.db")
    co = load_company(DIR)
    load_manual_inputs(conn, co)
    ends = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
    for p in QUARTERS:
        y, q = p[:4], int(p[-1])
        conn.execute(
            """INSERT INTO periods (ticker, fiscal_period, period_type, start, "end", basis)
               VALUES ('KKR', ?, 'Q', ?, ?, 'filed')""",
            (p, f"{y}-{3 * q - 2:02d}-01", f"{y}-{ends[q]}"),
        )
    charts = {c["id"]: c for c in operations.charts(conn, "KKR", load_config(DIR))}
    assert set(charts) == {
        "segments",
        "fre",
        "mgmt_fees",
        "per_share",
        "aum",
        "capital",
        "uncalled",
        "shares",
    }
    bars = charts["fre"]["traces"][0]
    assert [p["p"] for p in bars["points"]] == QUARTERS
    assert bars["points"][-1]["end"] == "2026-09-30"


def test_company_files_load():
    co = load_company(DIR)
    assert (co.config.ticker, co.config.cik, co.config.taxonomy) == ("KKR", "0001404912", "us-gaap")
    assert len(co.manual_kpis) == len(KPIS)
    assert co.adjustments == [] and co.thesis.position is None and co.thesis.tranches == []
    sf = load_scenarios(DIR)
    assert sf is not None and [s.id for s in sf.scenarios] == ["base"]
    assert (sf.scenarios[0].fy_end_owner_eps, sf.scenarios[0].exit_multiple) == (9.84, 18)
