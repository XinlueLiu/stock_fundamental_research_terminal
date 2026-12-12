"""A company that files nothing with the SEC (decision 121; Tencent, listed in Hong Kong):
`cik: null`, every figure typed in filed_quarters.yaml, the SEC steps skipped."""

from __future__ import annotations

from datetime import date, timedelta

import pytest
import yaml

from terminal.checks import rules
from terminal.company import Company, CompanyConfig, ThesisFile
from terminal.metrics.series import Store, ttm
from terminal.normalize.build import Builder, FactIndex, write
from terminal.normalize.fx import Rates, translate
from terminal.sec.typed import store_typed_facts
from terminal.store import connect

RATE = {2024: 7.0, 2025: 7.2}  # RMB per US$, flat within each year


def rates() -> Rates:
    rows, d = [], date(2023, 12, 1)
    while d <= date(2026, 10, 15):
        rows.append((d, RATE.get(d.year, 7.2)))
        d += timedelta(days=1)
    return Rates.of("DEXCHUS", rows)


END = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}


def quarter(y: int, q: int) -> dict:
    """A quarter as Tencent's release gives it: three-month figures only (no YTD column),
    balances at the quarter end. Q4 comes from the annual release's fourth-quarter column."""
    rev = 100.0 + 10 * q + 50 * (y - 2024)
    ni = rev / 4
    return {
        "period": f"{y}Q{q}",
        "end": f"{y}-{END[q]}",
        "filed": f"{y + (q == 4)}-{'03-19' if q == 4 else END[q][:2] + '-28'}",
        "instant": {
            "cash": 50.0 * q,
            "total_assets": 1000.0,
            "short_term_loans": 10.0,
            "notes_payable_current": 5.0,
            "lt_bank_loans": 30.0,
            "bonds_payable": 20.0,
            "equity_parent": 600.0,
        },
        "three_months": {
            "revenue": rev,
            "operating_income": rev / 3,
            "ni_parent": ni,
            "diluted_eps": round(ni / 10, 3),
            "diluted_shares": 10.0,
            "capex": 5.0,
            "sbc": 2.0,
        },
    }


def year(y: int) -> dict:
    qs = [quarter(y, q)["three_months"] for q in range(1, 5)]
    return {
        "period": f"{y}FY",
        "form": "AR",
        "end": f"{y}-12-31",
        "filed": f"{y + 1}-03-19",
        "year_to_date": {
            "revenue": sum(q["revenue"] for q in qs),
            "operating_income": sum(q["operating_income"] for q in qs),
            "ni_parent": sum(q["ni_parent"] for q in qs),
            "diluted_eps": round(sum(q["ni_parent"] for q in qs) / 10, 3),
            "diluted_shares": 10.0,
            "capex": 20.0,
            "sbc": 8.0,
        },
    }


def doc() -> dict:
    reports = []
    for y in (2024, 2025):
        reports += [quarter(y, q) for q in range(1, 5)] + [year(y)]
    reports += [quarter(2026, q) for q in range(1, 4)]  # the open year: no annual report yet
    return {"scale": 1_000_000, "form": "QR", "reports": reports}


def config(**kw) -> CompanyConfig:
    sums = {
        "short_term_debt": {
            "concepts": ["ShorttermBorrowings", "CurrentPortionOfNoncurrentBondsIssued"],
            "reason": "test: current borrowings + current notes payable",
        },
        "long_term_debt": {
            "concepts": ["LongtermBorrowings", "NoncurrentPortionOfNoncurrentBondsIssued"],
            "reason": "test: non-current borrowings + non-current notes payable",
        },
    }
    base = dict(
        ticker="TCX",
        name="Test platform",
        cik=None,
        fiscal_year_end="12-31",
        coverage_start="2024Q1",
        history_start=2024,
        currency="CNY",
        taxonomy="ifrs-full",
        fx_series="DEXCHUS",
        adr_ratio=1,
        concept_sums=sums,
    )
    return CompanyConfig(**(base | kw))


def built(tmp_path):
    (tmp_path / "pyproject.toml").write_text("")
    (tmp_path / "companies" / "TCX").mkdir(parents=True)
    path = tmp_path / "companies" / "TCX" / "filed_quarters.yaml"
    path.write_text(yaml.safe_dump(doc()))
    conn = connect(tmp_path / "t.db")
    store_typed_facts(conn, "TCX", path, "CNY", "12-31")
    company = Company(config=config(), adjustments=[], manual_kpis=[], thesis=ThesisFile())
    res = Builder(FactIndex(conn, "TCX"), company).build()
    out = translate(res, rates(), "CNY", 1)
    write(conn, "TCX", out)
    return conn, company, res, out


def val(res, fp, metric, view="reported"):
    return res.values[(view, fp, metric)]


M = 1_000_000


def test_every_typed_quarter_and_year_builds(tmp_path):
    _, _, res, _ = built(tmp_path)
    assert [q.label for q in res.quarters] == [
        f"{y}Q{q}" for y in (2024, 2025) for q in (1, 2, 3, 4)
    ] + ["2026Q1", "2026Q2", "2026Q3"]
    # three-month figures alone are enough for Q2 and Q3 (no year-to-date column)
    assert val(res, "2024Q2", "revenue").value == 120 * M
    assert val(res, "2024Q3", "revenue").value == 130 * M
    assert val(res, "2025Q4", "revenue").value == 190 * M
    assert val(res, "2026Q3", "revenue").value == 230 * M  # open year, three-month only
    assert val(res, "2025FY", "revenue").value == (160 + 170 + 180 + 190) * M
    assert val(res, "2025Q3", "eps_diluted").value == pytest.approx(4.5)
    assert val(res, "2025Q3", "sbc").value == 2 * M


def test_balances_add_the_debt_lines_from_concept_sums(tmp_path):
    _, _, res, _ = built(tmp_path)
    assert val(res, "2025Q2", "short_term_debt").value == 15 * M
    assert val(res, "2025Q2", "long_term_debt").value == 50 * M


def test_translated_per_adr_and_checks_tie(tmp_path):
    conn, _, _, out = built(tmp_path)
    assert val(out, "2025Q1", "revenue").value == pytest.approx(160 * M / 7.2)
    assert val(out, "2024Q1", "eps_diluted").value == pytest.approx(2.75 / 7.0)
    qs = {r.period: r.status for r in rules.quarter_sum(conn, "TCX") if r.metric == "revenue"}
    assert qs["2024FY"] == "pass" and qs["2025FY"] == "pass"
    eps = {r.period: r.status for r in rules.eps_rebuild(conn, "TCX")}
    assert eps["2025Q2"] == "pass"
    last = ttm(Store(conn, "TCX"), "revenue")[-1]
    assert last.fiscal_period == "2026Q3"
    assert last.value == pytest.approx((190 + 210 + 220 + 230) * M / 7.2)
