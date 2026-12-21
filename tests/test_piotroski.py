"""Piotroski F-score from synthetic fiscal years: the score when all nine tests have
inputs, and the reason naming each missing input when they do not (no gross profit line,
no classified balance sheet, too few year-end balance sheets)."""

from __future__ import annotations

from pathlib import Path

from terminal.company import load_company
from terminal.metrics.profile import piotroski
from terminal.store import connect

ROOT = Path(__file__).resolve().parents[1]

FLOWS = ("net_income", "operating_cash_flow", "revenue", "gross_profit", "diluted_shares")
BALANCES = ("total_assets", "current_assets", "current_liabilities", "long_term_debt")
# Three fiscal years of a company improving on every test (FY2025 vs FY2024).
FULL = {
    "net_income": {2024: 80, 2025: 120},
    "operating_cash_flow": {2024: 100, 2025: 150},
    "revenue": {2024: 900, 2025: 1100},
    "gross_profit": {2024: 450, 2025: 600},
    "diluted_shares": {2024: 100, 2025: 98},
    "total_assets": {2023: 1000, 2024: 1050, 2025: 1100},
    "current_assets": {2024: 300, 2025: 360},
    "current_liabilities": {2024: 200, 2025: 210},
    "long_term_debt": {2024: 300, 2025: 280},
}


def db(tmp_path: Path, data: dict[str, dict[int, float]]):
    conn = connect(tmp_path / "t.db")
    for metric, by_year in data.items():
        for y, v in by_year.items():
            fp, ptype = (f"{y}FY", "FY") if metric in FLOWS else (f"{y}Q4", "Q")
            conn.execute(
                """INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period,
                   "end", value, unit) VALUES ('X', ?, 'reported', ?, ?, ?, ?, 'USD')""",
                (metric, ptype, fp, f"{y}-12-31", v),
            )
    return conn


def without(*metrics: str) -> dict:
    return {k: v for k, v in FULL.items() if k not in metrics}


def test_all_nine_tests_score(tmp_path):
    p = piotroski(db(tmp_path, FULL), "X")
    assert (p["year"], p["score"], p["tested"], p["reason"]) == (2025, 9, 9, None)


def test_all_nine_summary(tmp_path):
    p = piotroski(db(tmp_path, FULL), "X")
    assert p["summary"] == "9 / 9 (FY2025)" and p["partial_score"] is None
    assert p["not_applicable"] == []


def test_no_gross_profit_line_scores_n_of_m(tmp_path):
    """MA, V, CEG: no cost of revenue on the income statement in any year, so gross margin
    is not applicable and the other eight tests are scored, never as a /9 score."""
    p = piotroski(db(tmp_path, without("gross_profit")), "X")
    assert p["score"] is None and p["reason"] is None
    assert (p["partial_score"], p["tested"]) == (8, 8)
    assert p["not_applicable"] == [{"test": "Gross margin up", "why": "no gross profit line"}]
    assert p["summary"] == "8 of 8 tests (FY2025; gross margin n/a: no gross profit line)"
    gm = next(t for t in p["tests"] if t["test"] == "Gross margin up")
    assert gm["pass"] is None
    assert gm["detail"] == "n/a: no gross profit line (none in any year on file)"


def test_unclassified_balance_sheet_scores_n_of_m(tmp_path):
    """BRK-B, BN: no current assets or current liabilities on the balance sheet, ever."""
    p = piotroski(db(tmp_path, without("current_assets", "current_liabilities")), "X")
    assert (p["partial_score"], p["tested"]) == (8, 8)
    assert p["summary"] == (
        "8 of 8 tests (FY2025; current ratio n/a: no current/non-current split)"
    )


def test_one_year_gap_stays_blank(tmp_path):
    """Gross profit filed for FY2025 but not FY2024: a gap, not a missing line."""
    p = piotroski(db(tmp_path, FULL | {"gross_profit": {2025: 600}}), "X")
    assert p["score"] is None and p["partial_score"] is None and p["summary"] is None
    assert p["reason"] == "1 of 9 tests lack data: Gross margin up"
    gm = next(t for t in p["tests"] if t["test"] == "Gross margin up")
    assert gm["na"] is None and gm["detail"] == "n/a: no gross profit for FY2024"


def test_a_gap_beside_a_missing_line_stays_blank(tmp_path):
    """No gross profit line, and FY2024 diluted shares missing: not every n/a is structural,
    so nothing is scored."""
    data = without("gross_profit") | {"diluted_shares": {2025: 98}}
    p = piotroski(db(tmp_path, data), "X")
    assert p["partial_score"] is None and p["summary"] is None
    assert p["reason"] == "2 of 9 tests lack data: No dilution, Gross margin up"


def test_two_balance_sheets_say_which_year_end_is_missing(tmp_path):
    """BAM, CNSWF, SAFRY, TCEHY: year-end balance sheets for FY2024 and FY2025 only."""
    data = FULL | {"total_assets": {2024: 1050, 2025: 1100}}
    p = piotroski(db(tmp_path, data), "X")
    assert p["score"] is None and p["tests"] == []
    assert p["reason"] == (
        "needs three year-end balance sheets (FY2023 to FY2025); "
        "total assets on file: FY2024, FY2025"
    )


def test_basis_break_names_the_acquisition(tmp_path):
    """ROAD, SNPS, WM: an acquisition closed in the earlier year (partial footprint) and is
    in the whole later year (full), so the two years are not compared, even when the
    other n/a is structural (no gross profit line)."""
    conn = db(tmp_path, without("gross_profit"))
    for y, fp in ((2024, "partial"), (2025, "full")):
        conn.execute(
            """INSERT INTO periods (ticker, fiscal_period, period_type, start, "end", basis,
               acquisitions) VALUES ('X', ?, 'FY', ?, ?, 'as_first_filed', ?)""",
            (f"{y}FY", f"{y}-01-01", f"{y}-12-31", f'{{"target": "{fp}"}}'),
        )
    p = piotroski(conn, "X")
    assert p["score"] is None and p["tests"] == [] and p.get("partial_score") is None
    assert p["reason"] == (
        "basis break between FY2024 and FY2025 (target partial in FY2024, full in FY2025)"
    )


def test_no_years_at_all(tmp_path):
    p = piotroski(db(tmp_path, {}), "X")
    assert (p["year"], p["reason"]) == (None, "needs three year-end balance sheets")


def test_cdns_cost_of_revenue_sums_the_two_cost_lines():
    """CDNS prints cost of product and maintenance and cost of services with no total; the
    override adds the ProductOrServiceAxis members (Item 7's "Total cost of revenue")."""
    cfg = load_company(ROOT / "companies" / "CDNS").config
    assert cfg.concept_overrides["cost_of_revenue"] == [
        "us-gaap:CostOfGoodsAndServicesSold[srt:ProductOrServiceAxis=*]"
    ]


def test_export_and_gap_report_read_the_partial_score(tmp_path):
    """The site payload carries the partial score apart from `score`, and the gap report
    lists it as partial, not blank; a basis break stays blank."""
    from terminal.site.gaps import company

    pio = piotroski(db(tmp_path, without("gross_profit")), "X")
    gaps = company({"company": {"profile": {"piotroski": pio, "beta": {"value": 1.0}}}})
    g = next(x for x in gaps if x.item == "piotroski")
    assert (g.kind, g.detail) == ("partial", pio["summary"])
    blank = {"score": None, "reason": "basis break between FY2024 and FY2025", "tests": []}
    gaps = company({"company": {"profile": {"piotroski": blank, "beta": {"value": 1.0}}}})
    g = next(x for x in gaps if x.item == "piotroski")
    assert (g.kind, g.detail) == ("blank", blank["reason"])
