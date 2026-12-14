"""Safran's Operations charts (companies/SAFRY/kpis.yaml): every trace of every chart has
values on a store built from the typed files alone, quarters and half years each on their
own charts (decision 215)."""

from __future__ import annotations

import shutil
from datetime import date, timedelta
from pathlib import Path

import pytest

from terminal import pipeline
from terminal.company import load_company
from terminal.config import Paths
from terminal.metrics import operations
from terminal.metrics.kpis import load_config
from terminal.prices.store import save_treasury
from terminal.store import connect

DIR = Path(__file__).resolve().parent.parent / "companies" / "SAFRY"
HALVES = {"2024H1", "2024H2", "2025H1", "2025H2", "2026H1"}


@pytest.fixture(scope="module")
def charts(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("safry_charts")
    (tmp / "pyproject.toml").write_text("")
    shutil.copytree(DIR, tmp / "companies" / "SAFRY")
    conn = connect(tmp / "t.db")
    rows, d = [], date(2024, 1, 1)
    while d <= date(2026, 12, 31):
        rows.append((d, 1.10))
        d += timedelta(days=1)
    save_treasury(conn, "DEXUSEU", rows, "FRED")
    company = load_company(tmp / "companies" / "SAFRY")
    pipeline.build(pipeline.Context(Paths(tmp), company, conn))
    return {c["id"]: c for c in operations.charts(conn, "SAFRY", load_config(DIR))}


def _pts(chart, name):
    t = next(t for t in chart["traces"] if t["name"] == name)
    return {p["p"]: p["v"] for p in t["points"]}


def test_every_chart_and_trace_has_values(charts):
    assert [c["id"] for c in load_config(DIR).charts] == list(charts)
    for c in charts.values():
        for t in c["traces"]:
            assert t["points"], f"{c['id']}: {t['name']}"


def test_quarter_charts_have_quarters_and_half_charts_halves(charts):
    quarters = {f"{y}Q{q}" for y in (2024, 2025) for q in range(1, 5)} | {"2026Q1", "2026Q2"}
    assert set(_pts(charts["revenue_by_segment"], "Propulsion")) == quarters
    assert set(_pts(charts["revenue_by_segment"], "Group total")) == quarters | {"2026Q3"}
    # Safran states no Q2 2026 organic growth: blank, not filled
    assert "2026Q2" not in _pts(charts["revenue_by_segment"], "Organic growth")
    for cid in ("segment_margins", "fcf_conversion", "capex_intensity", "net_income"):
        for t in charts[cid]["traces"]:
            assert {p["p"] for p in t["points"]} == HALVES, f"{cid}: {t['name']}"


def test_values_against_the_releases(charts):
    m = charts["segment_margins"]
    assert _pts(m, "Propulsion margin")["2026H1"] == pytest.approx(2253 / 9178 * 100)  # 24.5%
    assert _pts(m, "Group margin")["2025H1"] == pytest.approx(2510 / 14769 * 100)  # 17.0%
    # H2 2025 = the year less H1: 3,600 - 1,758 on 15,668 - 7,541
    assert _pts(m, "Propulsion margin")["2025H2"] == pytest.approx(1842 / 8127 * 100)
    conv = _pts(charts["fcf_conversion"], "Cash conversion")
    assert conv["2026H1"] == pytest.approx(2616 / 3237 * 100)
    assert _pts(charts["capex_intensity"], "Capex ÷ revenue")["2026H1"] == pytest.approx(
        980 / 17571 * 100
    )
    ni = charts["net_income"]
    assert _pts(ni, "IFRS")["2024H2"] == -667 - 57
    assert _pts(ni, "Adjusted")["2025H2"] == 3174 - 1587
    leap = _pts(charts["leap_deliveries"], "LEAP engines")
    assert sum(leap[f"2025Q{q}"] for q in range(1, 5)) == 1802  # the full-year release
    assert sum(leap[f"2026Q{q}"] for q in range(1, 4)) == 1565  # nine months 2026
    rev = charts["revenue_by_segment"]
    for q in ("2025Q3", "2026Q2"):  # segments add to the total less the holding company
        parts = sum(
            _pts(rev, n)[q] for n in ("Propulsion", "Equipment & Defense", "Aircraft Interiors")
        )
        assert 0 <= _pts(rev, "Group total")[q] - parts <= 5
