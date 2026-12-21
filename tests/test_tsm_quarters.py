"""TSMC's typed quarters (decision 110): the file cross-foots, and the loader turns it into
6-K facts that the build uses like filed XBRL."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
import yaml

from terminal.company import Company, CompanyConfig, ThesisFile
from terminal.normalize.build import Builder, FactIndex
from terminal.sec.typed import CONCEPTS, rows_of, store_typed_facts
from terminal.store import connect

FILE = Path(__file__).resolve().parent.parent / "companies" / "TSM" / "filed_quarters.yaml"
DOC = yaml.safe_load(FILE.read_text())
BY = {
    r["period"]: r
    for r in DOC["reports"]
    if "comparative_of" not in r and r.get("form", "6-K") == "6-K"
}
# fiscal years typed from the annual statements, where companyfacts lacks them
YEARS = {r["period"]: r for r in DOC["reports"] if r.get("form") == "20-F"}
# later restatements, as shown in a later report's prior-year column
LATER = {r["period"]: r for r in DOC["reports"] if "comparative_of" in r}
FLOWS = [
    "revenue",
    "cost_of_revenue",
    "rd",
    "ga",
    "marketing",
    "operating_income",
    "pretax_income",
    "income_tax",
    "ni_parent",
]
# Where TSMC's own year-to-date differs from the earlier report plus the quarter, in NT$
# thousands, with why. Q3 2021: TSMC's 2022 reports show first-half 2021 cost of revenue
# NT$26,894K lower than first reported (typed as later restatements, LATER).
KNOWN = {("2021Q3", "cost_of_revenue"): -26_894}


def test_every_quarter_from_2021_is_there():
    want = [f"{y}Q{q}" for y in range(2021, 2027) for q in (1, 2, 3)]
    assert sorted(BY) == want
    for r in DOC["reports"]:
        for block in ("instant", "three_months", "year_to_date"):
            assert set(r.get(block) or {}) <= set(CONCEPTS), r["period"]


def test_the_2021_restatements_make_the_latest_figures_add_up():
    """With the restated first half, the latest 2021 cost of revenue adds up exactly."""
    q1, h1 = LATER["2021Q1"]["three_months"], LATER["2021Q2"]
    nine = BY["2021Q3"]["year_to_date"]["cost_of_revenue"]
    six = h1["year_to_date"]["cost_of_revenue"]
    assert q1["cost_of_revenue"] + h1["three_months"]["cost_of_revenue"] == six
    assert six + BY["2021Q3"]["three_months"]["cost_of_revenue"] == nine
    assert (
        six - BY["2021Q2"]["year_to_date"]["cost_of_revenue"]
        == KNOWN[("2021Q3", "cost_of_revenue")]
    )
    assert len({r.get("accession") for r in LATER.values()}) == len(LATER)  # distinct filings


@pytest.mark.parametrize("period", [p for p in BY if not p.endswith("Q1")])
def test_quarters_add_up_to_the_year_to_date(period):
    r = BY[period]
    q = int(period[-1])
    prev = BY[f"{period[:4]}Q{q - 1}"]
    before = prev["three_months"] if q == 2 else prev["year_to_date"]
    for k in FLOWS:
        gap = r["year_to_date"][k] - before[k] - r["three_months"][k]
        assert gap == KNOWN.get((period, k), 0), (period, k, gap)
    for k in ("cfo", "depreciation", "capex", "dividends_paid", "sbc"):  # cumulative, never falls
        assert r["year_to_date"][k] >= before[k], (period, k)


@pytest.mark.parametrize("period", list(BY))
def test_eps_is_net_income_over_diluted_shares(period):
    r = BY[period]
    for block in ("three_months", "year_to_date"):
        b = r.get(block) or {}
        if "diluted_shares" in b:
            assert b["ni_parent"] / b["diluted_shares"] == pytest.approx(
                b["diluted_eps"], abs=0.006
            ), (period, block)


def test_statement_lines_hang_together():
    for p, r in BY.items():
        t = r["three_months"]
        # operating income = gross profit - operating expenses +/- other operating items,
        # which are small for TSMC
        rest = t["revenue"] - t["cost_of_revenue"] - t["rd"] - t["ga"] - t["marketing"]
        assert abs(rest - t["operating_income"]) < 0.02 * t["revenue"], p
        assert t["income_tax"] < t["pretax_income"], p
        assert r["instant"]["current_assets"] < r["instant"]["total_assets"], p


def config() -> CompanyConfig:
    return CompanyConfig(
        ticker="TSM",
        name="TSMC",
        cik="1046179",
        fiscal_year_end="12-31",
        coverage_start="2021Q1",
        currency="TWD",
        taxonomy="ifrs-full",
        fx_series="DEXTAUS",
        adr_ratio=5,
    )


def test_rows_have_the_right_spans_units_and_scale():
    doc = {
        "scale": 1000,
        "reports": [
            {
                "period": "2026Q3",
                "end": "2026-09-30",
                "filed": "2026-11-15",
                "instant": {"cash": 5},
                "three_months": {"revenue": 10, "diluted_eps": 29.43, "diluted_shares": 3},
                "year_to_date": {"revenue": 30, "capex": 7},
            }
        ],
    }
    rows = {(r[2], r[4], r[5]): r for r in rows_of(doc, "TSM", "TWD", "12-31")}
    assert rows[("CashAndCashEquivalents", None, "2026-09-30")][6] == 5000
    rev = rows[("Revenue", "2026-07-01", "2026-09-30")]
    assert (rev[3], rev[6], rev[7], rev[8], rev[12]) == (
        "TWD",
        10000,
        "6-K",
        "typed:TSM:2026Q3",
        "typed",
    )
    assert rows[("Revenue", "2026-01-01", "2026-09-30")][6] == 30000
    eps = rows[("DilutedEarningsLossPerShare", "2026-07-01", "2026-09-30")]
    assert (eps[3], eps[6]) == ("TWD/shares", 29.43)
    assert rows[("AdjustedWeightedAverageShares", "2026-07-01", "2026-09-30")][6] == 3000
    with pytest.raises(ValueError, match="unknown figure"):
        rows_of(
            {"reports": [{"period": "X", "end": "2026-09-30", "filed": "x", "instant": {"y": 1}}]},
            "TSM",
            "TWD",
            "12-31",
        )


def test_a_corrected_figure_replaces_the_old_one(tmp_path):
    conn = connect(tmp_path / "t.db")
    f = tmp_path / "filed_quarters.yaml"
    doc = {"reports": [{"period": "2026Q1", "end": "2026-03-31", "filed": "2026-05-15",
                        "three_months": {"revenue": 1}}]}  # fmt: skip
    f.write_text(yaml.safe_dump(doc))
    assert store_typed_facts(conn, "TSM", f, "TWD", "12-31") == 1
    doc["reports"][0]["three_months"]["revenue"] = 2
    f.write_text(yaml.safe_dump(doc))
    store_typed_facts(conn, "TSM", f, "TWD", "12-31")
    vals = [r[0] for r in conn.execute("SELECT value FROM facts WHERE concept='Revenue'")]
    assert vals == [2]


def test_the_typed_2025_year_gives_the_q4_tsmc_released():
    """Q4 2025 = the audited year less the nine months: NT$1,046,090,421K revenue and
    NT$19.50 EPS in TSMC's Q4 2025 release."""
    fy, nine = YEARS["2025FY"]["year_to_date"], BY["2025Q3"]["year_to_date"]
    assert YEARS["2025FY"]["end"] == date(2025, 12, 31)
    assert fy["revenue"] - nine["revenue"] == 1_046_090_421
    q4_shares = 4 * fy["diluted_shares"] - 3 * nine["diluted_shares"]  # as the build does
    assert (fy["ni_parent"] - nine["ni_parent"]) / q4_shares == pytest.approx(19.50, abs=0.006)
    assert fy["ni_parent"] / fy["diluted_shares"] == pytest.approx(fy["diluted_eps"], abs=0.006)
    rest = fy["revenue"] - fy["cost_of_revenue"] - fy["rd"] - fy["ga"] - fy["marketing"]
    assert abs(rest - fy["operating_income"]) < 0.02 * fy["revenue"]
    for k in ("cfo", "depreciation", "capex", "dividends_paid"):
        assert fy[k] >= nine[k], k


@pytest.mark.parametrize("year", [2021, 2022, 2023, 2024])
def test_typed_year_lines_are_at_least_the_nine_months(year):
    """2021-2024: the lines companyfacts lacks (marketing, G&A, depreciation, amortization,
    treasury purchases) as the year; each is at least the nine months, Q4 within reason."""
    fy, nine = YEARS[f"{year}FY"]["year_to_date"], BY[f"{year}Q3"]["year_to_date"]
    for k, v in fy.items():
        assert v >= nine.get(k, 0), (year, k)
        if nine.get(k):
            assert (v - nine[k]) / (nine[k] / 3) < 2, (year, k)  # Q4 under twice a quarter


def test_the_typed_year_is_a_20f_year():
    rows = rows_of({"reports": [YEARS["2025FY"]]}, "TSM", "TWD", "12-31")
    rev = next(r for r in rows if r[2] == "Revenue")
    assert (rev[4], rev[5], rev[7]) == ("2025-01-01", "2025-12-31", "20-F")


def test_the_build_uses_the_typed_quarters_and_the_20f_year(tmp_path):
    """The real file, with the typed 2025 year: Q4 2025 is the year less the nine months,
    and matches the NT$1,046,090M in TSMC's Q1 2026 release."""
    conn = connect(tmp_path / "t.db")
    store_typed_facts(conn, "TSM", FILE, "TWD", "12-31")
    company = Company(config=config(), adjustments=[], manual_kpis=[], thesis=ThesisFile())
    res = Builder(FactIndex(conn, "TSM"), company).build()
    rev = {fp: res.values[("reported", fp, "revenue")].value for fp in ("2025Q3", "2025Q4")}
    assert rev["2025Q3"] == 989_918_318_000
    assert rev["2025Q4"] == pytest.approx(1_046_090e6, abs=1e6)
    assert res.periods["2026Q3"].end == date(2026, 9, 30)
    assert res.values[("reported", "2026Q2", "net_income")].value == 706_561_938_000


def test_sbc_uses_the_cash_flow_adjustment_and_decumulates_in_twd(tmp_path):
    conn = connect(tmp_path / "t.db")
    store_typed_facts(conn, "TSM", FILE, "TWD", "12-31")
    company = Company(config=config(), adjustments=[], manual_kpis=[], thesis=ThesisFile())
    values = Builder(FactIndex(conn, "TSM"), company).build().values
    # Cash flow table: NT$1,246,070K for FY2025 and NT$1,073,063K through September.
    # It is not the expense-by-nature note (2025 local statements: NT$3,888,675K).
    assert values[("reported", "2025FY", "sbc")].value == 1_246_070_000
    assert values[("reported", "2025Q4", "sbc")].value == 173_007_000
    # Reviewed 2026 cash flow tables: 113,979K (Q1), 237,026K (H1), 340,324K (9M).
    expected = {"2026Q1": 113_979_000, "2026Q2": 123_047_000, "2026Q3": 103_298_000}
    for period, sbc in expected.items():
        assert values[("reported", period, "sbc")].value == sbc
