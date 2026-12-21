"""Half years as periods of their own (company.yaml `half_years`, decision 215): Safran files
full statements for the half and the year only, so the build makes H1 (as filed) and H2 (the
year less H1), TTM is the last two halves, and the year's per-share figures sum the halves.
Lue, Dec 14 2026: "lets just do half year". Nothing is split evenly."""

from __future__ import annotations

import shutil
from datetime import date, timedelta
from pathlib import Path

import pytest

from terminal import pipeline
from terminal.company import load_company
from terminal.config import Paths
from terminal.metrics import growth, valuation
from terminal.metrics.framework import owner_eps_year
from terminal.metrics.series import Store, ttm
from terminal.normalize.periods import FiscalYear, Half
from terminal.prices.store import save_treasury
from terminal.store import connect

DIR = Path(__file__).resolve().parent.parent / "companies" / "SAFRY"
FX = 1.10  # US$ per euro, every day
ADR = 0.25


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("safry")
    (tmp / "pyproject.toml").write_text("")
    shutil.copytree(DIR, tmp / "companies" / "SAFRY")
    (tmp / "data").mkdir()
    conn = connect(tmp / "data" / "terminal.db")
    rows, d = [], date(2024, 1, 1)
    while d <= date(2026, 12, 31):
        rows.append((d, FX))
        d += timedelta(days=1)
    save_treasury(conn, "DEXUSEU", rows, "FRED")
    company = load_company(tmp / "companies" / "SAFRY")
    pipeline.build(pipeline.Context(Paths(tmp), company, conn))
    return conn, company


def got(conn, fp, metric, view="reported"):
    r = conn.execute(
        "SELECT value, period_type FROM quarters WHERE ticker='SAFRY' AND view=? "
        "AND fiscal_period=? AND metric=?",
        (view, fp, metric),
    ).fetchone()
    return r


def test_fiscal_year_halves():
    fy = FiscalYear(2025, date(2025, 1, 1), date(2025, 12, 31), [date(2025, 6, 30)])
    h1, h2 = fy.halves()
    assert (h1.label, h1.start, h1.end) == ("2025H1", date(2025, 1, 1), date(2025, 6, 30))
    assert (h2.label, h2.start, h2.end) == ("2025H2", date(2025, 7, 1), date(2025, 12, 31))
    assert isinstance(h2, Half) and h2.per_year == 2
    open_year = FiscalYear(2026, date(2026, 1, 1), None, [date(2026, 6, 30), date(2026, 9, 30)])
    assert [h.label for h in open_year.halves()] == ["2026H1"]  # no H2 before the year ends
    assert FiscalYear(2024, date(2024, 1, 1), date(2024, 12, 31), []).halves() == []


def test_h1_as_filed_and_h2_the_year_less_h1(built):
    conn, _ = built
    v, pt = got(conn, "2025H1", "revenue")
    assert pt == "H" and v == pytest.approx(14865e6 * FX)
    assert got(conn, "2025H2", "revenue")[0] == pytest.approx((31189 - 14865) * 1e6 * FX)
    assert got(conn, "2025H2", "net_income")[0] == pytest.approx((7177 - 5045) * 1e6 * FX)
    # shares 2 x FY - H1, per ADR
    want = (2 * 417.883086 - 417.934731) * 1e6 / ADR
    assert got(conn, "2025H2", "diluted_shares")[0] == pytest.approx(want)
    assert got(conn, "2026H1", "eps_diluted")[0] == pytest.approx(4.21 * ADR * FX)


def test_ttm_is_the_last_two_halves(built):
    conn, _ = built
    store = Store(conn, "SAFRY")
    assert store.cadence == "H" and store.per_year == 2
    pts = {p.fiscal_period: p for p in ttm(store, "revenue")}
    want = ((31189 - 14865) + 17245) * 1e6 * FX
    assert pts["2026H1"].value == pytest.approx(want)
    assert pts["2026H1"].formula == "sum of 2 halves"
    assert pts["2025H1"].value is None  # no H2 2024: FY2024's half year is not typed


def test_valuation_uses_the_halves(built):
    conn, _ = built
    bases = {b.fiscal_period: b for b in valuation.quarter_bases(conn, "SAFRY")}
    assert "2026H1" in bases and "2026Q3" not in bases
    b = bases["2026H1"].values
    assert b["ttm_revenue"] == pytest.approx(((31189 - 14865) + 17245) * 1e6 * FX)
    assert b["revenue_yoy_q"] == pytest.approx(17245 / 14865 - 1)  # H1 on H1


def test_year_per_share_sums_the_halves_and_owner_eps_uses_them(built):
    conn, company = built
    h1 = got(conn, "2025H1", "owner_eps")[0]
    h2 = got(conn, "2025H2", "owner_eps")[0]
    assert got(conn, "2025FY", "owner_eps")[0] == pytest.approx(h1 + h2)
    oy = owner_eps_year(conn, company, 2025)
    assert [q.fiscal_period for q in oy.quarters] == ["2025H1", "2025H2"]
    assert oy.owner_eps == pytest.approx(h1 + h2)


def test_show_footnote_names_the_half_year_derivation(built, monkeypatch):
    """`terminal show` on a half-year filer explains H2 diluted shares as 2 x FY - H1."""
    from typer.testing import CliRunner

    from terminal.cli import app

    conn, _ = built
    db = Path(conn.execute("PRAGMA database_list").fetchall()[0][2])
    monkeypatch.setenv("TERMINAL_HOME", str(db.parent.parent))
    res = CliRunner().invoke(app, ["show", "SAFRY"])
    assert res.exit_code == 0, res.output
    assert "H2 diluted shares = 2 x FY - H1" in res.output
    assert "4 x FY - 3 x 9M" not in res.output


def test_yoy_lag_is_two_halves():
    assert growth.yoy([100, 50, 110, 60], "quarterly", per_year=2)[2:] == pytest.approx(
        [0.10, 0.20]
    )
