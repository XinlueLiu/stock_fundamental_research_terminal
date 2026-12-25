"""BAM's release measures (companies/BAM/manual_kpis.yaml): each year's quarters add to the
releases' twelve-month figures, every chart series has values, the charts draw through
2026Q3 on a store with filed quarters to 2026Q3, and the company files load. Also the scoped
operating-cash-flow tolerance (BAM's own 2025 figures differ by $7M)."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import pytest
import yaml

from terminal import store
from terminal.checks.rules import rounding_tolerance
from terminal.company import load_company
from terminal.metrics import operations
from terminal.metrics.kpis import load_config
from terminal.normalize.build import load_manual_inputs

DIR = Path(__file__).resolve().parent.parent / "companies" / "BAM"
KPIS = yaml.safe_load((DIR / "manual_kpis.yaml").read_text())
BY: dict[str, dict[str, float]] = defaultdict(dict)
for k in KPIS:
    BY[k["period"]][k["metric"]] = k["value"]

QUARTERS = [f"{y}Q{q}" for y in (2024, 2025) for q in range(1, 5)] + ["2026Q1", "2026Q2", "2026Q3"]


@pytest.mark.parametrize(
    ("year", "metric", "total", "tol"),
    [
        # twelve-month columns of the Q4 2025 release (Feb 4, 2026)
        (2024, "fre", 2456, 0.5),
        (2025, "fre", 2995, 0.5),
        (2024, "de", 2363, 0.5),
        (2025, "de", 2695, 0.5),
        (2024, "fre_ps", 1.51, 0.015),
        (2025, "fre_ps", 1.84, 0.015),
        (2024, "de_ps", 1.45, 0.015),
        (2025, "de_ps", 1.65, 0.015),
    ],
)
def test_quarters_add_to_the_year(year, metric, total, tol):
    assert sum(BY[f"{year}Q{q}"][metric] for q in range(1, 5)) == pytest.approx(total, abs=tol)


@pytest.mark.parametrize(
    ("period", "fre_ltm", "de_ltm"),
    [("2026Q1", 3069, 2743), ("2026Q2", 3201, 2837), ("2026Q3", 3311, 2939)],
)
def test_ltm_columns_match_the_quarters(period, fre_ltm, de_ltm):
    window = QUARTERS[QUARTERS.index(period) - 3 : QUARTERS.index(period) + 1]
    assert sum(BY[p]["fre"] for p in window) == pytest.approx(fre_ltm, abs=0.5)
    assert sum(BY[p]["de"] for p in window) == pytest.approx(de_ltm, abs=0.5)


STRATEGIES = ("infrastructure", "energy", "private_equity", "real_estate", "credit")


@pytest.mark.parametrize("period", QUARTERS[2:])
def test_parts_add_to_the_printed_totals(period):
    v = BY[period]
    fees = [f"fee_{s}" for s in (*STRATEGIES, "incentive", "transaction")]
    assert sum(v[f] for f in fees) == v["fee_revenues"]
    # printed in whole billions until 2026Q3
    assert sum(v[f"fbc_{s}"] for s in STRATEGIES) == pytest.approx(v["fbc"], abs=1001)


def test_deployed_capital_matches_the_twelve_month_columns():
    """The supplements' own last-twelve-months figures: one definition across the releases."""
    printed = {"2024Q4": 47.7, "2025Q2": 58.2, "2025Q4": 65.5, "2026Q3": 72.2}
    for period, ltm in printed.items():
        i = QUARTERS.index(period)
        got = sum(BY[p]["deployed"] for p in QUARTERS[i - 3 : i + 1]) / 1000
        assert got == pytest.approx(ltm, abs=0.21), period


def _trace(charts, chart, name):
    (t,) = [t for t in charts[chart]["traces"] if t["name"] == name]
    return {p["p"]: p["v"] for p in t["points"]}


def test_fee_bearing_capital_growth_stays_on_one_definition(tmp_path):
    charts = _charts(tmp_path)
    new = _trace(charts, "fbc", "Growth vs a year earlier")
    old = _trace(charts, "fbc", "Growth, old definition")
    assert min(new) == "2025Q3" and sorted(old) == ["2025Q1", "2025Q2"]
    assert new["2026Q3"] == pytest.approx((681.8 / 604 - 1) * 100)
    # outside the insurer: 681.8 - 150 against 604 - 101
    others = _trace(charts, "fbc_insurer", "Growth, everyone else")
    assert others["2026Q3"] == pytest.approx(5.73, abs=0.01)


def test_every_chart_series_has_values():
    cfg = load_config(DIR)
    assert cfg is not None and len(cfg.charts) == 11
    manual = {k["metric"] for k in KPIS}
    for c in cfg.charts:
        for t in c["traces"]:
            for ref in [t.get("series")] + list(t.get("ratio") or t.get("diff") or []):
                if ref:
                    assert ref.startswith("manual:") and ref.split(":", 1)[1] in manual, ref


def _charts(tmp_path):
    conn = store.connect(tmp_path / "t.db")
    co = load_company(DIR)
    load_manual_inputs(conn, co)
    ends = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
    for p in QUARTERS:
        y, q = p[:4], int(p[-1])
        conn.execute(
            """INSERT INTO periods (ticker, fiscal_period, period_type, start, "end", basis)
               VALUES ('BAM', ?, 'Q', ?, ?, 'filed')""",
            (p, f"{y}-{3 * q - 2:02d}-01", f"{y}-{ends[q]}"),
        )
    return {c["id"]: c for c in operations.charts(conn, "BAM", load_config(DIR))}


def test_charts_reach_the_last_released_quarter(tmp_path):
    charts = _charts(tmp_path)
    assert set(charts) == {
        "fre",
        "per_share",
        "fbc",
        "fundraising",
        "uncalled",
        "dividend",
        "corporate_debt",
        "fbc_strategy",
        "fbc_insurer",
        "deployed",
        "fee_revenues",
    }
    bars = charts["fre"]["traces"][0]
    assert [p["p"] for p in bars["points"]] == QUARTERS
    assert bars["points"][-1]["end"] == "2026-09-30"


def test_growth_line_continues_across_a_break_tagged(tmp_path):
    # Decision 243: a basis change at 2026Q3 no longer blanks the growth line; the point is
    # drawn as reported and tagged `across` for the hover. Q3 2026 $864M vs Q3 2025 $754M.
    conn = store.connect(tmp_path / "t.db")
    load_manual_inputs(conn, load_company(DIR))
    ends = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
    for p in QUARTERS:
        y, q = p[:4], int(p[-1])
        conn.execute(
            """INSERT INTO periods (ticker, fiscal_period, period_type, start, "end", basis)
               VALUES ('BAM', ?, 'Q', ?, ?, ?)""",
            (p, f"{y}-{3 * q - 2:02d}-01", f"{y}-{ends[q]}", "new" if p == "2026Q3" else "filed"),
        )
    charts = {c["id"]: c for c in operations.charts(conn, "BAM", load_config(DIR))}
    growth_pts = {p["p"]: p for p in charts["fre"]["traces"][1]["points"]}
    assert growth_pts["2026Q3"]["src"] == "across"
    assert growth_pts["2026Q3"]["v"] == pytest.approx((864 / 754 - 1) * 100)
    assert growth_pts["2026Q2"]["src"] != "across"


def test_company_files_load_and_ocf_tolerance_is_scoped():
    co = load_company(DIR)
    assert (co.config.ticker, co.config.taxonomy) == ("BAM", "us-gaap")
    assert len(co.manual_kpis) == len(KPIS)
    rt = co.config.rounding_tolerances
    assert rounding_tolerance(rt, "operating_cash_flow", "2025Q3")["usd"] == 7.5e6
    assert rounding_tolerance(rt, "operating_cash_flow", "2025FY") is not None
    assert rounding_tolerance(rt, "operating_cash_flow", "2026Q3") is None
    assert rounding_tolerance(rt, "operating_cash_flow", "2025Q2") is None
