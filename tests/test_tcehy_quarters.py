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
from terminal.prices.provider import Bar
from terminal.prices.store import save_prices, save_treasury
from terminal.sec.typed import store_typed_facts
from terminal.store import connect
from terminal.valuation.scenarios import load_scenarios, run

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "companies" / "TCEHY"
DOC = yaml.safe_load((DIR / "filed_quarters.yaml").read_text())
REPORTS = {r["period"]: r for r in DOC["reports"]}
SUMMED = [
    "revenue",
    "cost_of_revenue",
    "marketing",
    "ga",
    "rd",
    "operating_income",
    "pretax_income",
    "income_tax",
    "ni_parent",
    "sbc",
    "capex",
    "dividends_paid",
    "depreciation_amortization",
]


def test_only_statements_printed_year_to_date_are_typed_that_way():
    assert DOC["scale"] == 1_000_000 and DOC["form"] == "QR"
    for p, r in REPORTS.items():
        if p.endswith("FY"):
            assert r["form"] == "AR" and "year_to_date" in r
        else:
            assert "three_months" in r and "instant" in r
            to_date = set() if p.endswith("Q4") else {"cfo", "treasury_purchase"}
            assert set(r.get("year_to_date", {})) == to_date, p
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


def test_each_period_ties_as_printed():
    for p, r in REPORTS.items():
        t = r.get("three_months") or r["year_to_date"]
        # pre-tax less tax is profit for the period, which is >= attributable (NCI small)
        assert t["pretax_income"] - t["income_tax"] >= t["ni_parent"] - 3000, p
        # EPS note: profit after the dilution effect / the printed diluted count = diluted EPS
        profit = t["ni_parent"] + t["dilutive_effect_on_profit"]
        assert profit / t["diluted_shares"] == pytest.approx(t["diluted_eps"], abs=2e-3), p
        if "instant" in r:
            b = r["instant"]
            assert b["current_assets"] < b["total_assets"]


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
    # HKEX cash flow statement: nine months 156,713 less six 154,061; RMB65.1B paid for capex.
    assert v[("reported", "2026Q3", "operating_cash_flow")].value == 2_652 * 1e6
    assert v[("reported", "2026Q3", "fcf")].value == (2_652 - 65_100) * 1e6
    assert v[("reported", "2026Q3", "depreciation_amortization")].value == 19_822 * 1e6
    # HKEX statement of changes in equity: 27,528 in nine months, 21,449 in six.
    assert v[("reported", "2026Q3", "buybacks")].value == 6_079 * 1e6
    assert v[("reported", "2025Q4", "buybacks")].value == (73_213 - 52_905) * 1e6
    assert v[("reported", "2023Q1", "total_debt")].value == (25_921 + 166_408 + 146_704) * 1e6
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


def test_scenario_uses_exact_report_date_and_separate_latest_market_rows(tmp_path):
    as_of = date(2026, 12, 21)
    latest_close = date(2026, 12, 23)
    latest_yield = date(2026, 12, 22)
    sf = load_scenarios(DIR)
    assert sf.as_of == as_of and sf.entry_price is None and sf.treasury_10y is None
    rules = yaml.safe_load((ROOT / "config/framework.yaml").read_text())
    prior = as_of - timedelta(days=1)
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(
            conn,
            "TCEHY",
            [Bar(prior, None, 45), Bar(as_of, None, 44.58), Bar(latest_close, None, 43.40)],
            "fixture",
        )
        save_treasury(conn, "DGS10", [(prior, 4.8), (as_of, 4.88), (latest_yield, 4.99)], "fixture")
        value = run(conn, load_company(DIR), sf, rules)
    assert (value["entry_price"], value["entry_source"]) == (44.58, "close 2026-12-21")
    assert value["treasury"] == pytest.approx(0.0488)
    assert value["treasury_source"] == "FRED DGS10 2026-12-21"
    assert (value["today"]["date"], value["today"]["price"]) == (latest_close, 43.40)
    assert value["today"]["lines"]["treasury_date"] == latest_yield
    assert value["weighted_irr"] is None and value["today"]["weighted_irr"] is None

    stress = {s["id"]: s for s in value["stress"]}
    for case, change in (("eps_flat", 1), ("eps_minus_15", 0.85)):
        row = stress[case]
        assert row["fy_end_owner_eps"] == pytest.approx(sf.base.owner_eps * change)
        assert list(row["irr"]) == ["10.5", "15"]
        for multiple, irr in row["irr"].items():
            exit_price = row["fy_end_owner_eps"] * float(multiple) + 64.1052 / 6.7088
            cash_dividend = 5.30 / 7.84  # HK$ dividend at the report's rate
            present_value = sum(cash_dividend / (1 + irr) ** year for year in range(1, 6))
            present_value += exit_price / (1 + irr) ** 5
            assert present_value == pytest.approx(44.58, abs=1e-3)


def test_tencent_fcf_is_not_the_same_definition_check():
    """Decision 162: Tencent's FCF also subtracts payments for media content and leases."""
    rows = yaml.safe_load((DIR / "manual_kpis.yaml").read_text())
    rows = rows["inputs"] if isinstance(rows, dict) else rows
    metrics = [r["metric"] for r in rows]
    assert "company_reported_fcf" not in metrics
    fcf = {r["period"]: r["value"] for r in rows if r["metric"] == "tencent_fcf"}
    assert len(fcf) == 15
    assert (fcf["2024Q4"], fcf["2025Q4"], fcf["2026Q3"]) == (4.5, 34.0, -69.1)
    rest = {
        m: {r["period"]: r["value"] for r in rows if r["metric"] == m}
        for m in ("media_content_paid", "lease_paid")
    }
    to_date = 0
    for p, own in sorted(fcf.items()):
        q = REPORTS[p]
        before = 0 if p.endswith("Q1") else to_date
        whole = q.get("year_to_date") or REPORTS[f"{p[:4]}FY"]["year_to_date"]
        to_date = whole["cfo"]
        core = (to_date - before - q["three_months"]["capex"]) / 1000
        paid = rest["media_content_paid"][p] + rest["lease_paid"][p]
        assert core - paid == pytest.approx(own, abs=0.25), p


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
