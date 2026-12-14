"""Safran's typed figures (decisions 120, 121): the file cross-foots, the one-offs give
Safran's adjusted net income, and the build translates euros with an inverted series (FRED
DEXUSEU is US$ per euro) to US$ per ADR (a quarter of a share)."""

from __future__ import annotations

import shutil
from datetime import date, timedelta
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from terminal import pipeline
from terminal.company import CompanyConfig, load_company
from terminal.config import Paths
from terminal.prices.store import save_treasury
from terminal.sec.typed import CONCEPTS
from terminal.store import connect

DIR = Path(__file__).resolve().parent.parent / "companies" / "SAFRY"
DOC = yaml.safe_load((DIR / "filed_quarters.yaml").read_text())
BY = {r["period"]: r for r in DOC["reports"]}
ADJ = yaml.safe_load((DIR / "adjustments.yaml").read_text())

# Safran's free cash flow and adjusted net income as its releases state them, EUR millions.
FCF = {"FY2024": 3189, "FY2025": 3921, "2026H1": 2616}
ADJUSTED_NI = {"2025H1": ("2025Q2", 1587), "2026H1": ("2026Q2", 1924)}


def test_every_figure_is_a_known_line():
    for r in DOC["reports"]:
        for block in ("instant", "three_months", "year_to_date"):
            assert set(r.get(block) or {}) <= set(CONCEPTS), r["period"]


@pytest.mark.parametrize("period", sorted(FCF))
def test_free_cash_flow_is_safrans(period):
    y = BY[period]["year_to_date"]
    assert y["cfo"] - y["capex"] - y["intangible_purchases"] == FCF[period]


@pytest.mark.parametrize("period", ["FY2024", "2025H1", "FY2025", "2026H1"])
def test_eps_is_net_income_over_shares(period):
    y = BY[period]["year_to_date"]
    assert y["ni_parent"] / y["diluted_shares"] == pytest.approx(y["diluted_eps"], abs=0.01)
    assert y["pretax_income"] - y["income_tax"] >= y["ni_parent"]  # minorities take the rest


@pytest.mark.parametrize("period", ["FY2024", "2025H1", "FY2025", "2026H1"])
def test_every_half_and_year_has_its_balance_sheet(period):
    """Decision 216: the June 30, 2025 balances were missing, so 2025H1 had no cash or
    debt. Each half and year now carries the statement of financial position."""
    b = BY[period]["instant"]
    assert set(b) == {
        "cash",
        "current_assets",
        "total_assets",
        "short_term_loans",
        "current_liabilities",
        "lt_bank_loans",
        "equity_parent",
    }
    assert b["cash"] < b["current_assets"] < b["total_assets"]
    assert b["current_liabilities"] + b["lt_bank_loans"] + b["equity_parent"] < b["total_assets"]


def test_third_quarter_adds_to_nine_months():
    q3 = BY["2026Q3"]
    assert (
        BY["2026H1"]["year_to_date"]["revenue"] + q3["three_months"]["revenue"]
        == (q3["year_to_date"]["revenue"])
    )


def _effects(quarters: set[str]) -> float:
    return sum(a["amount_after_tax_musd"] for a in ADJ if a["period"] in quarters)


def test_one_offs_give_safrans_adjusted_net_income_without_the_surtax():
    surtax = {a["period"]: -a["amount_after_tax_musd"] for a in ADJ if "surtax" in a["id"]}
    for half, (quarter, adjusted) in ADJUSTED_NI.items():
        ni = BY[half]["year_to_date"]["ni_parent"]
        assert ni - _effects({quarter}) == adjusted + surtax[quarter]
    fy = BY["FY2025"]["year_to_date"]["ni_parent"]
    assert fy - _effects({"2025Q2", "2025Q4"}) == 3174 + 377  # FY2025 adjusted, surtax EUR377M


def test_an_inverted_series_needs_a_series():
    with pytest.raises(ValidationError, match="fx_inverted"):
        CompanyConfig(
            ticker="X",
            name="X",
            cik=None,
            fiscal_year_end="12-31",
            coverage_start="2026Q1",
            fx_inverted=True,
        )


def test_build_translates_with_the_reciprocal_and_per_adr(tmp_path):
    (tmp_path / "pyproject.toml").write_text("")
    shutil.copytree(DIR, tmp_path / "companies" / "SAFRY")
    conn = connect(tmp_path / "t.db")
    rows, d = [], date(2024, 1, 1)
    while d <= date(2026, 12, 31):
        rows.append((d, 1.10))  # US$1.10 per euro every day
        d += timedelta(days=1)
    save_treasury(conn, "DEXUSEU", rows, "FRED")
    company = load_company(tmp_path / "companies" / "SAFRY")
    ctx = pipeline.Context(Paths(tmp_path), company, conn)
    pipeline.build(ctx)

    def got(fp, metric):
        r = conn.execute(
            "SELECT value FROM quarters WHERE ticker='SAFRY' AND view='reported' "
            "AND fiscal_period=? AND metric=?",
            (fp, metric),
        ).fetchone()
        return None if r is None else r[0]

    assert got("2025FY", "revenue") == pytest.approx(31189e6 * 1.10)
    assert got("2026Q3", "revenue") == pytest.approx(8890e6 * 1.10)
    assert got("2025FY", "eps_diluted") == pytest.approx(17.17 * 0.25 * 1.10)
    assert got("2025FY", "diluted_shares") == pytest.approx(417.883086e6 / 0.25)
    assert got("2025FY", "fcf") == pytest.approx(3921e6 * 1.10)
    assert got("2026Q2", "net_income") is None  # no Q1 to subtract (05: half-year support)
