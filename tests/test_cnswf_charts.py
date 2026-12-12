"""Constellation's Operations charts (companies/CNSWF/kpis.yaml): every trace of every chart
has values on a store built from the typed files alone."""

from __future__ import annotations

from pathlib import Path

import pytest

from terminal.company import load_company
from terminal.metrics import operations
from terminal.metrics.kpis import load_config
from terminal.normalize.build import Builder, FactIndex, load_manual_inputs, write
from terminal.sec.typed import store_typed_facts
from terminal.store import connect

DIR = Path(__file__).resolve().parent.parent / "companies" / "CNSWF"


@pytest.fixture(scope="module")
def charts(tmp_path_factory):
    conn = connect(tmp_path_factory.mktemp("cnswf_charts") / "t.db")
    store_typed_facts(conn, "CNSWF", DIR / "filed_quarters.yaml", "USD", "12-31")
    company = load_company(DIR)
    write(conn, "CNSWF", Builder(FactIndex(conn, "CNSWF"), company).build())
    load_manual_inputs(conn, company)
    return {c["id"]: c for c in operations.charts(conn, "CNSWF", load_config(DIR))}


def _pts(chart, name):
    t = next(t for t in chart["traces"] if t["name"] == name)
    return {p["p"]: p["v"] for p in t["points"]}


def test_every_chart_and_trace_has_values(charts):
    cfg = load_config(DIR)
    assert [c["id"] for c in cfg.charts] == list(charts)
    for c in charts.values():
        for t in c["traces"]:
            assert t["points"], f"{c['id']}: {t['name']}"


def test_quarters_covered(charts):
    quarters = {f"{y}Q{q}" for y in (2024, 2025) for q in range(1, 5)} | {
        "2026Q1",
        "2026Q2",
        "2026Q3",
    }
    assert set(_pts(charts["revenue_by_type"], "Maintenance and other recurring")) == quarters
    assert set(_pts(charts["fcfa2s"], "Per share")) == quarters
    assert set(_pts(charts["net_debt"], "Net debt")) == quarters
    # stated for the current period only: none for 2024's first three quarters
    assert min(_pts(charts["organic_growth"], "Organic growth")) == "2024Q4"
    assert min(_pts(charts["organic_growth"], "Total revenue growth")) == "2025Q1"


def test_values_against_the_q3_2026_release(charts):
    share = _pts(charts["revenue_by_type"], "Recurring share")["2026Q3"]
    assert share == pytest.approx(2715 / 3512 * 100)
    assert _pts(charts["fcfa2s"], "Per share")["2026Q3"] == pytest.approx(443 / 21.19153)
    ratio = _pts(charts["acquisitions_vs_fcfa2s"], "Acquisitions ÷ FCFA2S")["2026Q3"]
    assert ratio == pytest.approx(484 / 443 * 100)
    assert _pts(charts["net_debt"], "Net debt")["2026Q3"] == pytest.approx((5294 - 2693) * 1e6)
