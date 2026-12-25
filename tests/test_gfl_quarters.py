"""GFL's typed figures (decision 235): the file cross-foots, and the build reads the quarter-end
share count the releases print as the cover share count."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from terminal.checks import rules
from terminal.company import load_company
from terminal.normalize.build import Builder, FactIndex, write
from terminal.sec.typed import CONCEPTS, rows_of, store_typed_facts
from terminal.store import connect

DIR = Path(__file__).resolve().parent.parent / "companies" / "GFL"
DOC = yaml.safe_load((DIR / "filed_quarters.yaml").read_text())
BY = {r["period"]: r for r in DOC["reports"]}
SUMMED = [
    "revenue",
    "cost_of_revenue",
    "operating_income",
    "pretax_income",
    "income_tax",
    "ni_parent",
    "preferred_dividends",
    "cfo",
    "sbc",
    "depreciation",
    "amortization",
    "capex",
    "dividends_paid",
    "treasury_purchase",
]


def test_every_period_is_there_with_known_figures():
    want = [f"{y}Q{q}" for y in (2024, 2025) for q in (1, 2, 3, 4)] + ["2024FY", "2025FY"]
    want += [f"2026Q{q}" for q in (1, 2, 3)]
    assert sorted(BY) == sorted(want)
    for r in DOC["reports"]:
        for block in ("instant", "three_months", "year_to_date"):
            assert set(r.get(block) or {}) <= set(CONCEPTS), r["period"]


def test_prior_year_columns_never_carry_a_filing_accession():
    for p, r in BY.items():
        assert r["accession"].startswith("typed:GFL:") == p.startswith("2024"), p
        if p.startswith("2024"):
            assert "instant" not in r


def test_quarters_add_up_to_year_to_date_and_the_year():
    """Each column is rounded to C$0.1M on its own, so sums may differ by a few tenths."""
    for y in (2024, 2025, 2026):
        q = {n: BY[f"{y}Q{n}"].get("three_months") for n in (1, 2, 3, 4) if f"{y}Q{n}" in BY}
        for f in SUMMED:
            h1 = BY[f"{y}Q2"]["year_to_date"][f]
            m9 = BY[f"{y}Q3"]["year_to_date"][f]
            assert q[1][f] + q[2][f] == pytest.approx(h1, abs=0.25), (y, f)
            assert h1 + q[3][f] == pytest.approx(m9, abs=0.25), (y, f)
            if 4 in q:
                fy = BY[f"{y}FY"]["year_to_date"][f]
                assert m9 + q[4][f] == pytest.approx(fy, abs=0.25), (y, f)


def test_operating_income_is_revenue_less_costs_and_sga():
    for r in DOC["reports"]:  # all four lines as printed (SG&A since decision 310)
        for b in ("three_months", "year_to_date"):
            if x := r.get(b):
                left = x["revenue"] - x["cost_of_revenue"] - x["sga"]
                assert left == pytest.approx(x["operating_income"], abs=0.05), (r["period"], b)
    # 2026Q3: 2,155.3 - 1,728.7 - 277.2 SG&A
    assert BY["2026Q3"]["three_months"]["operating_income"] == pytest.approx(149.4)
    assert BY["2024FY"]["year_to_date"]["operating_income"] == pytest.approx(264.3)


@pytest.mark.parametrize("r", DOC["reports"], ids=lambda r: r["period"])
def test_eps_times_diluted_shares_is_profit_less_the_preferred_amounts(r):
    for block in ("three_months", "year_to_date"):
        b = r.get(block) or {}
        if "diluted_eps" in b:
            # EPS printed to the cent; shares in millions
            assert b["diluted_eps"] * b["diluted_shares"] == pytest.approx(
                b["ni_parent"] - b["preferred_dividends"] + b.get("dilutive_effect_on_profit", 0),
                abs=0.005 * b["diluted_shares"] + 0.2,
            )


def test_shares_outstanding_is_stored_as_the_cover_count_under_the_release():
    rows = rows_of({"scale": 1e6, "reports": [BY["2026Q3"]]}, "GFL", "CAD", "12-31")
    shares = [r for r in rows if r[2] == "EntityCommonStockSharesOutstanding"]
    assert len(shares) == 1
    _, _, _, unit, start, end, value, _, accession, *_ = shares[0]
    assert (unit, start, end, accession) == (
        "shares",
        None,
        "2026-09-30",
        "0001104659-26-119630",
    )
    assert value == pytest.approx(436_016_632)


@pytest.fixture(scope="module")
def store(tmp_path_factory):
    conn = connect(tmp_path_factory.mktemp("gfl") / "t.db")
    store_typed_facts(conn, "GFL", DIR / "filed_quarters.yaml", "CAD", "12-31")
    company = load_company(DIR)
    res = Builder(FactIndex(conn, "GFL"), company).build()
    write(conn, "GFL", res)
    return conn, res


@pytest.fixture(scope="module")
def built(store):
    _, res = store
    return {(k[1], k[2]): v for k, v in res.values.items() if k[0] == "reported"}


def test_eps_rebuilds_from_the_typed_preferred_amounts(store):
    conn, _ = store
    results = rules.eps_rebuild(conn, "GFL")
    assert results and {r.status for r in results} == {"pass"}


def test_the_build_reads_the_quarters_and_the_share_count(built):
    assert built[("2026Q3", "revenue")].value == pytest.approx(2155.3e6)
    assert built[("2025Q4", "operating_cash_flow")].value == pytest.approx(445.3e6)
    assert built[("2026Q3", "shares_outstanding")].value == pytest.approx(436_016_632)
    assert built[("2025Q2", "shares_outstanding")].value == pytest.approx(363_344_829)
