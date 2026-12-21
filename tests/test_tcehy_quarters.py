"""companies/TCEHY: the figures typed from Tencent's results releases (decisions 121, 124) tie
out, build through the no-SEC path, and the scenario inputs follow Lue's Phases doc."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import pytest
import yaml

from terminal.checks import rules
from terminal.company import load_company
from terminal.normalize.build import Builder, FactIndex, write
from terminal.normalize.fx import Rates, translate
from terminal.sec.typed import store_typed_facts
from terminal.store import connect

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "companies" / "TCEHY"
DOC = yaml.safe_load((DIR / "filed_quarters.yaml").read_text())
REPORTS = {r["period"]: r for r in DOC["reports"]}
SUMMED = [
    "revenue",
    "cost_of_revenue",
    "marketing",
    "ga",
    "operating_income",
    "pretax_income",
    "income_tax",
    "ni_parent",
    "sbc",
    "capex",
    "dividends_paid",
    "depreciation_amortization",
]


def test_file_is_three_month_quarters_and_annual_years():
    assert DOC["scale"] == 1_000_000 and DOC["form"] == "QR"
    for p, r in REPORTS.items():
        if p.endswith("FY"):
            assert r["form"] == "AR" and "year_to_date" in r
        else:
            assert "three_months" in r and "year_to_date" not in r
    assert [p for p in REPORTS if p.startswith("2026")] == ["2026Q1", "2026Q2", "2026Q3"]


@pytest.mark.parametrize("year", [2023, 2024, 2025])
def test_four_quarters_add_to_the_year(year):
    y = REPORTS[f"{year}FY"]["year_to_date"]
    for k in SUMMED:
        if k not in y:
            continue
        qs = [REPORTS[f"{year}Q{q}"]["three_months"].get(k) for q in range(1, 5)]
        if None in qs:
            continue
        assert sum(qs) == pytest.approx(y[k], abs=3), (year, k)


def test_each_quarter_ties_as_printed():
    for p, r in REPORTS.items():
        t = r.get("three_months") or r["year_to_date"]
        # pre-tax less tax is profit for the period, which is >= attributable (NCI small)
        assert t["pretax_income"] - t["income_tax"] >= t["ni_parent"] - 3000, p
        assert t["ni_parent"] / t["diluted_shares"] == pytest.approx(t["diluted_eps"], rel=1e-4)
        if "instant" in r:
            b = r["instant"]
            assert b["current_assets"] < b["total_assets"]


@pytest.mark.parametrize(
    "year,half,tolerance",
    [(2023, 102_983, 650), (2024, 126_458, 200), (2025, 151_265, 200), (2026, 154_061, 200)],
)
def test_rounded_operating_cash_flow_ties_to_cash_flow_statements(year, half, tolerance):
    quarters = [
        REPORTS[f"{year}Q{q}"]["three_months"]["cfo"]
        for q in range(1, 4 if year == 2026 else 5)
    ]
    assert sum(quarters[:2]) == pytest.approx(half, abs=100)
    if year != 2026:
        annual = REPORTS[f"{year}FY"]["year_to_date"]["cfo"]
        assert sum(quarters) == pytest.approx(annual, abs=tolerance)


def test_adjustments_rebuild_owner_profit():
    """IFRS profit less the entry = non-IFRS profit less attributable stock pay."""
    adj = {a["period"]: a for a in yaml.safe_load((DIR / "adjustments.yaml").read_text())}
    mk = yaml.safe_load((DIR / "manual_kpis.yaml").read_text())
    nonifrs = {m["period"]: m["value"] for m in mk if m["metric"] == "nonifrs_ni_attributable"}
    sbc = {m["period"]: m["value"] for m in mk if m["metric"] == "sbc_attributable"}
    assert set(adj) == {p for p in REPORTS if not p.endswith("FY")}
    for p in nonifrs:
        ni = REPORTS[p]["three_months"]["ni_parent"]
        owner = ni - adj[p]["amount_after_tax_musd"]
        assert owner == pytest.approx(nonifrs[p] - sbc[p], abs=2), p
    # 3Q2025, as in the file's header
    assert adj["2025Q3"]["amount_after_tax_musd"] == 487


def test_builds_through_the_no_sec_path(tmp_path):
    conn = connect(tmp_path / "t.db")
    store_typed_facts(conn, "TCEHY", DIR / "filed_quarters.yaml", "CNY", "12-31")
    company = load_company(DIR)
    assert company.config.cik is None and not company.config.sec_filer
    res = Builder(FactIndex(conn, "TCEHY"), company).build()
    labels = [q.label for q in res.quarters]
    assert labels[0] == "2023Q1" and labels[-1] == "2026Q3" and len(labels) == 15
    v = res.values
    assert v[("reported", "2025FY", "revenue")].value == 751_766 * 1e6
    assert v[("reported", "2026Q3", "long_term_debt")].value == (291_379 + 159_328) * 1e6
    assert v[("reported", "2026Q3", "short_term_debt")].value == 88_722 * 1e6
    # HKEX: Q3 2026 operating cash RMB2.6B; reported capex RMB81.433B (not cash payments).
    assert v[("reported", "2026Q3", "fcf")].value == -78_833 * 1e6
    assert v[("reported", "2023FY", "fcf_ex_sbc")].value == 175_287 * 1e6
    # HKEX: the FY2025 cash flow statement reports payments in RMB, not HKD consideration.
    assert v[("reported", "2025FY", "buybacks")].value == 73_312 * 1e6
    assert v[("reported", "2025Q4", "buybacks")].value is None
    assert v[("reported", "2026Q2", "dividends")].value == 41_595 * 1e6
    assert v[("reported", "2026Q3", "dividends")].value == 0
    rows, d = [], date(2022, 12, 1)
    while d <= date(2026, 12, 31):
        rows.append((d, 7.0))
        d += timedelta(days=1)
    write(conn, "TCEHY", translate(res, Rates.of("DEXCHUS", rows), "CNY", 1))
    qs = [
        r
        for r in rules.quarter_sum(conn, "TCEHY", company.config.rounding_tolerances)
        if r.status == "fail"
    ]
    assert not qs, [(r.metric, r.period, r.detail) for r in qs]
    eps = [r for r in rules.eps_rebuild(conn, "TCEHY") if r.status == "fail"]
    assert not eps, [(r.period, r.detail) for r in eps]


def test_scenarios_are_the_docs_cases_converted():
    sf = yaml.safe_load((DIR / "scenarios.yaml").read_text())
    rmb = {"base": 36.1, "bear": 28.3, "erosion": 30.4, "retreat": 36.5, "bull": 43.3}
    for s in sf["scenarios"]:
        assert s["fy_end_owner_eps"] == pytest.approx(rmb[s["id"]] / 6.7088, abs=0.005)
    assert sum(s["probability"] for s in sf["scenarios"]) == pytest.approx(1.0)
    stakes = (505.4 * 0.75 + 397.2 * 0.5) / 9.09 / 6.7088
    assert sf["base"]["non_core_per_share"] == pytest.approx(stakes, abs=0.005)


def test_tencent_fcf_is_not_the_same_definition_check():
    """Decision 162: Tencent's FCF subtracts different cash payments than core FCF."""
    rows = yaml.safe_load((DIR / "manual_kpis.yaml").read_text())
    rows = rows["inputs"] if isinstance(rows, dict) else rows
    metrics = [r["metric"] for r in rows]
    assert "company_reported_fcf" not in metrics
    fcf = {r["period"]: r["value"] for r in rows if r["metric"] == "tencent_fcf"}
    assert len(fcf) == 11
    assert (fcf["2024Q4"], fcf["2025Q4"], fcf["2026Q3"]) == (4.5, 34.0, -69.1)


def test_nested_trace_in_a_ratio(tmp_path):
    """Decision 163: a part of a ratio may be a trace itself (owner EPS in RMB)."""
    from terminal.metrics.operations import Pool, Pt

    class P(Pool):
        def __init__(self):
            pass

        def raw(self, ref):
            return {
                "manual:a": {"2026Q3": Pt("2026-09-30", 66519.0, "filed")},
                "manual:b": {"2026Q3": Pt("2026-09-30", 7834.0, "filed")},
                "core:s": {"2026Q3": Pt("2026-09-30", 9156.8e6, "derived")},
            }[ref]

    t = {"ratio": [{"diff": ["manual:a", "manual:b"]}, "core:s"], "scale": 1e6}
    assert P().trace_points(t)["2026Q3"].value == pytest.approx(6.409, abs=1e-3)
