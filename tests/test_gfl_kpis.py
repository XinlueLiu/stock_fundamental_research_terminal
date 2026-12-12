"""GFL's release measures (companies/GFL/manual_kpis.yaml): segments add to the totals, the
quarters add to the years the Q4 2025 release prints, Adjusted FCF adds to the year and the
nine months, the revenue bridge adds to organic growth, owner FCF follows its definition,
every chart series has values, the charts draw through 2026Q3 past the 40-F years, and the
company files load (scenarios with the write-up's three cases and the stakes value)."""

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

DIR = Path(__file__).resolve().parent.parent / "companies" / "GFL"
KPIS = yaml.safe_load((DIR / "manual_kpis.yaml").read_text())
BY: dict[str, dict[str, float]] = defaultdict(dict)
for k in KPIS:
    BY[k["period"]][k["metric"]] = k["value"]

QUARTERS = [f"{y}Q{q}" for y in (2024, 2025) for q in range(1, 5)] + ["2026Q1", "2026Q2", "2026Q3"]
FCF_QUARTERS = QUARTERS[4:]


@pytest.mark.parametrize("period", QUARTERS)
def test_segments_add_to_the_totals(period):
    b = BY[period]
    assert b["rev_canada"] + b["rev_usa"] == pytest.approx(b["revenue"], abs=0.15)
    assert b["ebitda_canada"] + b["ebitda_usa"] + b["ebitda_corporate"] == pytest.approx(
        b["adj_ebitda"], abs=0.15
    )


@pytest.mark.parametrize(
    ("year", "metric", "total"),
    [  # full-year columns of the Q4 2025 release (Feb 11, 2026), continuing operations
        (2024, "revenue", 6138.8),
        (2024, "adj_ebitda", 1759.6),
        (2025, "revenue", 6615.9),
        (2025, "rev_canada", 2162.6),
        (2025, "rev_usa", 4453.3),
        (2025, "adj_ebitda", 1985.0),
        (2025, "ebitda_canada", 689.6),
        (2025, "ebitda_usa", 1557.4),
        (2025, "adj_fcf", 755.9),
        (2025, "sbc", 151.5),
        (2025, "lease_repayments", 115.0),
    ],
)
def test_quarters_add_to_the_year(year, metric, total):
    assert sum(BY[f"{year}Q{q}"][metric] for q in range(1, 5)) == pytest.approx(total, abs=0.15)


@pytest.mark.parametrize(
    ("metric", "total"),
    [  # nine-month columns of the Q3 2026 release (Oct 28, 2026)
        ("revenue", 5746.9),
        ("adj_ebitda", 1748.4),
        ("adj_fcf", 484.9),
        ("sbc", 87.0),
        ("ceo_addback", 74.2),
        ("transaction_costs", 104.5),
        ("integration_costs", 27.3),
    ],
)
def test_2026_quarters_add_to_the_nine_months(metric, total):
    assert sum(BY[f"2026Q{q}"][metric] for q in range(1, 4)) == pytest.approx(total, abs=0.15)


@pytest.mark.parametrize("period", FCF_QUARTERS)
def test_bridge_and_owner_fcf(period):
    b = BY[period]
    organic = (
        b["rev_price_pct"] + b["rev_surcharges_pct"] + b["rev_volume_pct"] + b["rev_commodity_pct"]
    )
    assert organic == pytest.approx(b["rev_organic_pct"], abs=0.15)
    deducted = sum(
        b[m]
        for m in (
            "sbc",
            "lease_repayments",
            "ceo_addback",
            "transaction_costs",
            "integration_costs",
        )
    )
    assert b["adj_fcf"] - deducted == pytest.approx(b["owner_fcf"], abs=0.001)


def test_every_chart_series_has_values():
    cfg = load_config(DIR)
    assert cfg is not None and len(cfg.charts) == 6
    manual = {k["metric"] for k in KPIS}
    for c in cfg.charts:
        for t in c["traces"]:
            for ref in [t.get("series")] + list(t.get("ratio") or []):
                if ref:
                    assert ref.startswith("manual:") and ref.split(":", 1)[1] in manual, ref
    for p in FCF_QUARTERS:  # from 2025 every metric has a value each quarter
        assert set(BY[p]) == manual, p


def test_charts_reach_the_last_released_quarter(tmp_path):
    """The 40-F years give calendar quarters through 2025Q4; 2026 comes from the releases."""
    conn = store.connect(tmp_path / "t.db")
    co = load_company(DIR)
    load_manual_inputs(conn, co)
    ends = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
    for p in QUARTERS[:8]:
        y, q = p[:4], int(p[-1])
        conn.execute(
            """INSERT INTO periods (ticker, fiscal_period, period_type, start, "end", basis)
               VALUES ('GFL', ?, 'Q', ?, ?, 'filed')""",
            (p, f"{y}-{3 * q - 2:02d}-01", f"{y}-{ends[q]}"),
        )
    charts = {c["id"]: c for c in operations.charts(conn, "GFL", load_config(DIR))}
    assert set(charts) == {"segments", "margins", "price_volume", "fcf", "leverage", "shares"}
    canada = charts["segments"]["traces"][0]
    assert [p["p"] for p in canada["points"]] == QUARTERS
    assert canada["points"][-1]["end"] == "2026-09-30"
    usa_margin = charts["margins"]["traces"][1]["points"][-1]
    assert usa_margin["v"] == pytest.approx(466.6 / 1382.3 * 100, abs=0.01)


def test_company_files_load():
    co = load_company(DIR)
    cfg = co.config
    assert (cfg.ticker, cfg.cik, cfg.taxonomy, cfg.currency) == (
        "GFL",
        "0001780232",
        "ifrs-full",
        "CAD",
    )
    assert cfg.correlation_group == "physical-moat-waste"
    assert [a.id for a in cfg.bases.acquisitions] == ["secure"]
    assert [r.id for r in cfg.bases.restatements] == ["continuing_ops"]
    assert len(co.manual_kpis) == len(KPIS)
    assert co.adjustments == [] and co.thesis.position is None and co.thesis.tranches == []
    sf = load_scenarios(DIR)
    assert sf is not None and [s.id for s in sf.scenarios] == ["base", "bear", "bull"]
    assert sum(s.probability for s in sf.scenarios) == pytest.approx(1.0)
    assert [s.fy_end_owner_eps for s in sf.scenarios] == [2.55, 1.53, 3.48]
    assert {s.exit_multiple for s in sf.scenarios} == {22}
    assert sf.base.non_core_per_share == pytest.approx(3500 / 1.40 / 468.5, abs=0.005)
