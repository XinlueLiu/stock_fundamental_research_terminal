"""`terminal consistency` (decision 315): each rule catches the mistake it comes from, on small
made-up figures, and stays quiet once the figure is right."""

from __future__ import annotations

import json
from contextlib import closing
from datetime import date

import pytest

from terminal.checks import consistency as cs
from terminal.checks import consistency_rules as rules
from terminal.company import (
    AcceptedFinding,
    Company,
    CompanyConfig,
    FactExclusion,
    ThesisFile,
    load_company,
)
from terminal.config import Paths
from terminal.judgment.adjustments import Adjustment
from terminal.normalize.build import FactIndex
from terminal.sec.statements import BALANCE, CASH_FLOW, Column, Line, Statement, parse_page
from terminal.store import connect, connect_read_only
from tests.conftest import ROOT

M = 1e6
SPAN = {
    "2025Q1": ("2025-01-01", "2025-03-31"),
    "2025Q2": ("2025-04-01", "2025-06-30"),
    "2025Q3": ("2025-07-01", "2025-09-30"),
    "2025Q4": ("2025-10-01", "2025-12-31"),
    "2025FY": ("2025-01-01", "2025-12-31"),
}
PER_SHARE = {"eps_diluted", "diluted_shares"}


@pytest.fixture
def make(tmp_path):
    """make(figures, statements=…, facts=…, **config) -> the data a rule reads. Figures are
    {period: {metric: $ millions}}; EPS and share counts are as they are."""

    def build(figures, statements=(), facts=(), adjustments=(), **config):
        conn = connect(tmp_path / "t.db")
        for p, metrics in figures.items():
            start, end = SPAN[p]
            for m, v in metrics.items():
                v, ref = v if isinstance(v, tuple) else (v, "Tag#a-1")
                value = v if m in PER_SHARE or v is None else v * M
                conn.execute(
                    """INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period,
                       start, "end", value, unit, status, concept, input_refs)
                       VALUES ('TST', ?, 'reported', ?, ?, ?, ?, ?, 'USD', 'filed', ?, ?)""",
                    (m, p[4:].rstrip("1234"), p, start, end, value, f"Tag{m}", json.dumps([ref])),
                )
        for i, (concept, start, end, v, form, frame) in enumerate(facts):
            accession = "a-6k" if form == "6-K" else f"a-{i}"
            conn.execute(
                """INSERT INTO facts (ticker, taxonomy, concept, unit, start, "end", value, form,
                   accession, filed, frame, is_original, is_latest)
                   VALUES ('TST', 'us-gaap', ?, 'USD', ?, ?, ?, ?, ?, '2026-01-30', ?, 1, 1)""",
                (concept, start, end, v * M, form, accession, frame),
            )
        base = {"cik": "1", "fiscal_year_end": "12-31", "coverage_start": "2025Q1"}
        base["software"] = {"where": "no_line", "reason": "made up"}
        cfg = CompanyConfig(ticker="TST", name="Test", history_start=2025, **(base | config))
        company = Company(
            config=cfg, adjustments=list(adjustments), manual_kpis=[], thesis=ThesisFile()
        )
        d = cs.Data(conn, company, Paths(tmp_path))
        d.statements = list(statements)  # in place of the archive's pages
        return d

    return build


def page(kind, end, months, *lines):
    printed = tuple(Line(concept, label, (v * M,)) for concept, label, v in lines)
    return Statement(kind, "a-1", "10-Q", "2026-01-30", (Column(months, end),), printed)


# ---- R1 -----------------------------------------------------------------------------------------
def test_net_income_before_outside_owners_share_is_found(make):
    """BAM: $2,999M over the diluted shares is not the EPS of $1.64."""
    share = {"diluted_shares": 1_613 * M, "eps_diluted": 1.64}
    got = rules.net_income_gives_eps(make({"2025Q3": {"net_income": 2_999, **share}})).findings
    assert [(f.item, f.periods, f.ours) for f in got] == [("net_income", ("2025Q3",), 2_999 * M)]
    assert got[0].other == pytest.approx(1.64 * 1_613 * M)


def test_net_income_to_common_is_quiet(make):
    row = {"net_income": 2_645, "diluted_shares": 1_613 * M, "eps_diluted": 1.64}
    assert not rules.net_income_gives_eps(make({"2025Q3": row})).findings


@pytest.mark.parametrize(("off", "found"), [(1.0, True), (0.9966, False)])
def test_a_share_count_worked_back_from_eps_is_found(make, off, found):
    """TCEHY: every count was profit over EPS; Tencent prints 9,125M where that gave 9,156.8M."""
    figures = {
        f"2025Q{q}": {"net_income": 60_000, "eps_diluted": eps, "diluted_shares": 6e10 / eps * off}
        for q, eps in enumerate((5.13, 6.0, 6.78, 6.28), 1)
    }
    got = rules.net_income_gives_eps(make(figures)).findings
    assert [len(f.periods) for f in got if f.item == "diluted_shares"] == ([4] if found else [])


# ---- R2 -----------------------------------------------------------------------------------------
def _release(d, figure, words="Diluted earnings per share"):
    row = f"<tr><td>{words}</td><td>{figure}</td></tr>"
    folder = d.paths.sec_cache / "archives" / "1" / "r-1"
    folder.mkdir(parents=True)
    (folder / "ex.htm").write_text(f"<table>{row}</table>")
    d.conn.execute(
        """INSERT INTO earnings_releases VALUES
           ('TST', 'r-1', '6-K', '2026-01-20', '2026-01-20', '2025Q4', 'results', 'ex.htm')"""
    )


@pytest.mark.parametrize(("ours", "found"), [(1.10, True), (1.25, False)])
def test_a_fourth_quarter_unlike_its_release_is_found(make, ours, found):
    """TSM: the year on one accounting basis less nine months on another."""
    d = make({"2025Q4": {"eps_diluted": ours}})
    _release(d, 1.25)
    got = rules.release_and_basis(d).findings
    assert [(f.item, f.other) for f in got] == ([("eps_diluted", 1.25)] if found else [])


@pytest.mark.parametrize(("ours", "found"), [(2_577.2, True), (2_384.1, False)])
def test_a_fourth_quarter_share_count_unlike_its_release_is_found(make, ours, found):
    """BN: four times the year less three times nine months, over different dilution."""
    d = make({"2025Q4": {"diluted_shares": ours * M}})
    d.conn.execute("UPDATE quarters SET status='derived'")
    _release(d, "2,384.0", "Shares and share equivalents")
    got = rules.release_and_basis(d).findings
    assert [f.item for f in got] == (["diluted_shares"] if found else [])


def test_no_release_reads_as_not_checked(make):
    got = rules.release_and_basis(make({"2025Q4": {"eps_diluted": 1.0}}))
    assert got.checked.startswith("not checked") and not got.findings


def test_typed_quarters_under_a_tagged_year_need_a_release(make):
    d = make(
        {"2025Q1": {"net_income": 10}, "2025FY": {"net_income": 50}},
        facts=[("Tagnet_income", *SPAN["2025Q1"], 10, "6-K", "typed")],
    )
    assert [f.item for f in rules.release_and_basis(d).findings] == ["net_income basis"]


# ---- R3, R4 -------------------------------------------------------------------------------------
SHEET = page(
    BALANCE,
    date(2025, 9, 30),
    None,
    ("DebtSecuritiesHeld", "Debt securities", 700),
    ("Assets", "Total assets", 9_000),
    ("LineOfCredit", "Corporate borrowings", 251),
    ("x:Subsidiary", "Borrowings of subsidiaries", 845),
    ("x:FundBorrowings", "Borrowings of consolidated funds", 600),
    ("x:Interest", "Accrued interest on debt", 9),
)


@pytest.mark.parametrize(("ours", "found"), [(0, True), (251, True), (1_696, False)])
def test_debt_must_be_every_borrowing_line(make, ours, found):
    """BAM: debt read as zero, then as the first tag found."""
    d = make({"2025Q3": {"total_debt": ours}}, [SHEET])
    got = rules.debt_is_every_borrowing_line(d).findings
    assert [f.other for f in got] == ([1_696 * M] if found else [])


def test_long_term_line_with_a_current_part_from_a_note_is_quiet(make):
    sheet = page(BALANCE, date(2025, 9, 30), None, ("LongTermDebt", "Long-term debt", 900))
    figures = {"total_debt": 1_000, "long_term_debt": 900, "short_term_debt": 100}
    assert not rules.debt_is_every_borrowing_line(make({"2025Q3": figures}, [sheet])).findings


@pytest.mark.parametrize(("short", "found"), [(380, True), (7_207, False)])
def test_a_loan_due_within_a_year_that_only_the_note_gives_is_found(make, short, found):
    """AMZN: the first tag found, $380M, stood for all; commercial paper is part of the loans."""
    figures = {"total_debt": 173_125 + short, "long_term_debt": 173_125, "short_term_debt": short}
    note = {"LongTermDebtCurrent": 6_827, "ShortTermBorrowings": 380, "CommercialPaper": 100}
    facts = [(c, None, "2025-09-30", v, "10-Q", None) for c, v in note.items()]
    got = list(rules._due_within_a_year(make({"2025Q3": figures}, facts=facts)))
    assert [f.other for f in got] == ([7_207 * M] if found else [])


def test_debt_of_consolidated_funds_is_put_to_a_person(make):
    d = make({"2025Q3": {"cash": 657, "total_debt": 1_696}}, [SHEET])
    assert [f.item for f in rules.cash_and_debt_scope(d).findings] == ["x:FundBorrowings"]


# ---- R5 -----------------------------------------------------------------------------------------
@pytest.mark.parametrize(("ours", "found"), [(82.4, True), (79.1, False)])
def test_depreciation_must_be_the_printed_line(make, ours, found):
    """ROAD: the standard tag stayed in a note after the statement moved to ROAD's own."""
    line = ("x:DepreciationNet", "Depreciation, depletion and amortization", 79.1)
    d = make(
        {"2025FY": {"depreciation_amortization": ours}},
        [page(CASH_FLOW, date(2025, 12, 31), 12, line)],
    )
    got = rules.cash_flow_is_the_printed_line(d).findings
    assert [f.item for f in got] == (["depreciation_amortization"] if found else [])
    assert not found or "x:DepreciationNet" in got[0].source


def test_a_depreciation_line_left_out_is_named(make):
    lines = [("D", "Depreciation", 60), ("A", "Amortization of intangible assets", 40)]
    d = make(
        {"2025Q1": {"depreciation_amortization": 60}},
        [page(CASH_FLOW, date(2025, 3, 31), 3, *lines)],
    )
    (got,) = rules.cash_flow_is_the_printed_line(d).findings
    assert (got.other, got.detail) == (100 * M, "leaves out a printed line")


SOFTWARE_LINE = ("PaymentsToAcquireSoftware", "Capitalized software", -7)
INSIDE = {"where": "in_capex", "reason": "the property note"}
OWN = {"where": "own_line", "reason": "10-K"}


@pytest.mark.parametrize(
    ("config", "found"),
    [
        ({"software": None}, ["software"]),  # nobody has read the filings yet
        ({"software": INSIDE}, [f"software: {SOFTWARE_LINE[0]}"]),
        ({"software": INSIDE | {"not_subtracted": [SOFTWARE_LINE[0]]}}, []),
        ({"software": OWN, "concept_overrides": {"software_spending": [SOFTWARE_LINE[0]]}}, []),
    ],
)
def test_software_on_its_own_line_is_subtracted_or_explained(make, config, found):
    """Mastercard: $726M a year on a line of its own that free cash flow left out."""
    figures, printed = (
        {"2025FY": {"fcf": 88}},
        page(CASH_FLOW, date(2025, 12, 31), 12, SOFTWARE_LINE),
    )
    d = make(figures, [printed], **config)
    assert [f.item for f in rules.software_is_subtracted(d)] == found


def test_a_line_that_names_property_is_the_capex_line(make):
    line = ("Capex", "Additions to property, plant and equipment and internal-use software", -7)
    d = make({"2025FY": {"fcf": 88}}, [page(CASH_FLOW, date(2025, 12, 31), 12, line)])
    assert rules._software_lines(d) == {}


# ---- R6 -----------------------------------------------------------------------------------------
def test_a_sold_business_is_put_to_a_person(make):
    """SNPS: EBITDA added back the depreciation of a business its profit no longer held."""
    figures = {"2025FY": {"net_income": 100, "ebitda": 200, "depreciation_amortization": 50}}
    sold = (rules.DISCONTINUED, *SPAN["2025FY"], 30, "10-K", None)
    assert [f.item for f in rules.sold_business_is_out(make(figures, facts=[sold])).findings] == [
        "ebitda"
    ]


def test_no_sale_no_question(make):
    assert not rules.sold_business_is_out(make({"2025FY": {"net_income": 100}})).findings


# ---- R7, R8 -------------------------------------------------------------------------------------
def test_an_undrawn_cost_is_found_until_a_card_note_names_it(make):
    """GE: SG&A was read by nothing."""
    figures = {"2025Q1": {"total_costs": 100, "cost_of_revenue": 80}}
    (got,) = rules.costs_reach_the_total(make(figures)).findings
    assert (got.ours, got.other) == (100 * M, 80 * M)


def test_a_card_note_explains_the_other_costs(make):
    figures = {"2025Q1": {"total_costs": 100, "cost_of_revenue": 80}}
    d = make(figures, card_notes={"total_costs": "The rest is fuel tax."})
    assert not rules.costs_reach_the_total(d).findings


def test_a_fourth_quarter_off_after_three_that_add_up_is_found(make):
    """NFLX: a note's research expense stood for the year of the printed line."""
    figures = {f"2025Q{q}": {"total_costs": 1000, "cost_of_revenue": 1000} for q in (1, 2, 3)}
    figures["2025Q4"] = {"total_costs": 1000, "cost_of_revenue": 980}
    (got,) = rules.costs_reach_the_total(make(figures)).findings
    assert got.periods == ("2025Q4",)


def test_a_cost_line_entered_as_a_one_off_is_not_a_gap(make):
    """MSFT: the $306M between the lines and the total is its restructuring line."""
    figures = {f"2025Q{q}": {"total_costs": 1000, "cost_of_revenue": 1000} for q in (1, 2, 3)}
    figures["2025Q4"] = {"total_costs": 1000, "cost_of_revenue": 980}
    item = Adjustment(
        id="r", period="2025Q4", item="r", amount_pretax_musd=-20, amount_after_tax_musd=-15,
        in_line_items=["operating_income"], exclude_from=["operating_income"], provenance="t",
        own_line_source="10-K, income statement",
    )  # fmt: skip
    assert not rules.costs_reach_the_total(make(figures, adjustments=[item])).findings


def test_small_other_costs_in_every_quarter_are_not_worth_a_note(make):
    figures = {f"2025Q{q}": {"total_costs": 1000, "cost_of_revenue": 980} for q in (1, 2, 3, 4)}
    assert not rules.costs_reach_the_total(make(figures)).findings


def test_a_hole_inside_a_line_is_found(make):
    figures = {p: {"revenue": 10, "cash": 5} for p in ("2025Q1", "2025Q2", "2025Q3")}
    figures["2025Q2"]["cash"] = None
    got = [f for f in rules.blanks_have_a_reason(make(figures)).findings if f.item == "cash"]
    assert [f.periods for f in got] == [("2025Q2",)]


# ---- R9 -----------------------------------------------------------------------------------------
@pytest.mark.parametrize(("size", "found"), [(140, True), (1, False)])
def test_a_large_write_down_not_entered_is_found(make, size, found):
    fact = ("GoodwillImpairmentLoss", *SPAN["2025Q3"], size, "10-Q", None)
    d = make({"2025Q3": {"pretax_income": 1_000}}, facts=[fact])
    assert [f.item for f in rules.one_offs_are_entered(d).findings] == (
        ["impairment"] if found else []
    )


# ---- R10 ----------------------------------------------------------------------------------------
def test_a_negative_part_and_a_sum_off_the_whole_are_found():
    quarters = [f"202{y}Q{q}" for y in range(3) for q in range(1, 5)]
    parts = {"Private": dict.fromkeys(quarters, 40.0), "Public": dict.fromkeys(quarters, 60.0)}
    assert not rules.stack_findings({"id": "mix"}, parts, {})
    parts["Private"]["2022Q4"] = -4.0
    got = rules.stack_findings({"id": "mix"}, parts, {})
    assert [(f.item, f.periods) for f in got] == [
        ("mix: Private", ("2022Q4",)),
        ("mix", ("2022Q4",)),
    ]


def test_a_stack_drawn_without_one_of_its_parts_is_found():
    """META: US & Canada carried another tag before 2021, so the bars showed Europe alone."""
    revenue = {f"2021Q{q}": 200.0 for q in range(1, 5)} | {"2020Q4": 200.0, "2020Q3": 200.0}
    parts = {
        "US": {f"2021Q{q}": 120.0 for q in range(1, 5)},
        "Europe": {f"2021Q{q}": 80.0 for q in range(1, 5)} | {"2020Q4": 80.0},
    }
    (got,) = rules.stack_findings({"id": "regions"}, parts, revenue)
    assert (got.periods, got.ours, got.other) == (("2020Q4",), 80.0, 200.0)
    assert "without US" in got.detail
    parts["Europe"]["2020Q4"] = 200.0  # a part that did not exist yet: nothing is missing
    assert not rules.stack_findings({"id": "regions"}, parts, revenue)


@pytest.mark.parametrize(("nine_months_restated", "found"), [(False, True), (True, False)])
def test_a_quarter_from_two_versions_of_a_line_is_found(make, nine_months_restated, found):
    """META: capex of 2022 was re-filed net for the year, its nine months stayed gross."""
    facts = [
        ("Capex", "2025-01-01", "2025-12-31", 100, "10-K", None),
        ("Capex", "2025-01-01", "2025-09-30", 70, "10-Q", None),
    ]
    d = make({"2025Q4": {"capex": 29 if nine_months_restated else 28}}, facts=facts)
    spans = [("2025-12-31", 98)] + ([("2025-09-30", 69)] if nine_months_restated else [])
    for end, value in spans:
        d.conn.execute(
            """INSERT INTO facts (ticker, taxonomy, concept, unit, start, "end", value, form,
               accession, filed, is_original, is_latest)
               VALUES ('TST', 'us-gaap', 'Capex', 'USD', '2025-01-01', ?, ?, '10-K', 'b-1',
               '2027-01-30', 0, 1)""",
            (end, value * M),
        )
        d.conn.execute(
            """UPDATE facts SET is_latest=0 WHERE "end"=? AND accession<>'b-1'""", (end,)
        )
    d.conn.execute(
        """UPDATE quarters SET concept='Capex', unit='USD',
           formula='YTD(2025-01-01..2025-12-31) - YTD(2025-01-01..2025-09-30)'"""
    )
    got = rules._quarters_mixing_bases(d)
    assert [(f.item, f.periods, f.ours, f.other) for f in got] == (
        [("capex", ("2025Q4",), 28 * M, 30 * M)] if found else []
    )


def test_an_old_year_less_new_nine_months_is_found(make):
    """SPGI 2016: the operating cash flow tag was renamed in 2017, so its nine months were first
    filed after the year, already restated: $1,464M - $1,257M, where the year is now $1,560M."""
    facts = [("Cfo", "2025-01-01", "2025-12-31", 1464, "10-K", None)]
    d = make({"2025Q4": {"operating_cash_flow": 207}}, facts=facts)
    for end, value, filed, original in (
        ("2025-12-31", 1560, "2027-02-09", 0),
        ("2025-09-30", 1257, "2026-10-26", 1),
    ):
        d.conn.execute(
            """INSERT INTO facts (ticker, taxonomy, concept, unit, start, "end", value, form,
               accession, filed, is_original, is_latest)
               VALUES ('TST', 'us-gaap', 'Cfo', 'USD', '2025-01-01', ?, ?, '10-Q', ?, ?, ?, 1)""",
            (end, value * M, filed, filed, original),
        )
    d.conn.execute("UPDATE facts SET is_latest=0 WHERE value=?", (1464 * M,))
    d.conn.execute(
        """UPDATE quarters SET concept='Cfo', unit='USD',
           formula='YTD(2025-01-01..2025-12-31) - YTD(2025-01-01..2025-09-30)'"""
    )
    (got,) = rules._quarters_mixing_bases(d)
    assert (got.periods, got.ours, got.other) == (("2025Q4",), 207 * M, 303 * M)


@pytest.mark.parametrize(("used", "found"), [(1094, True), (992, False)])
def test_a_year_restated_again_after_its_nine_months_is_found(make, used, found):
    """Mastercard 2016: year and nine months of operating cash flow were restated in 2017
    ($4,535M and $3,543M), the year alone once more in 2019 ($4,637M)."""
    d = make({"2025Q4": {"operating_cash_flow": used}})
    year, nine = "2025-12-31", "2025-09-30"
    for end, value, filed, original, latest in (
        (year, 4484, "2026-02-15", 1, 0),
        (nine, 3492, "2025-10-28", 1, 0),
        (nine, 3543, "2026-10-31", 0, 1),
        (year, 4535, "2027-02-14", 0, 0),
        (year, 4637, "2028-02-13", 0, 1),
    ):
        d.conn.execute(
            """INSERT INTO facts (ticker, taxonomy, concept, unit, start, "end", value, form,
               accession, filed, is_original, is_latest)
               VALUES ('TST', 'us-gaap', 'Cfo', 'USD', '2025-01-01', ?, ?, '10-K', ?, ?, ?, ?)""",
            (end, value * M, filed, filed, original, latest),
        )
    d.conn.execute(
        """UPDATE quarters SET concept='Cfo', unit='USD',
           formula='YTD(2025-01-01..2025-12-31) - YTD(2025-01-01..2025-09-30)'"""
    )
    got = [(f.periods, f.ours, f.other) for f in rules._quarters_mixing_bases(d)]
    assert got == ([(("2025Q4",), 1094 * M, 992 * M)] if found else [])
    keep = {"concept": "Cfo", "start": "2025-01-01", "end": year, "value": 4637 * M, "reason": "x"}
    index = FactIndex(d.conn, "TST", [FactExclusion(**keep, as_filed_in="2027-02-14")])
    assert index.get("Cfo", "USD", date(2025, 1, 1), date(2025, 12, 31)).value == 4535 * M


def test_a_results_filing_without_its_release_is_counted(make):
    """SPGI: 21 releases were never saved, because their file names carry no exhibit number."""
    d = make({"2025Q4": {"revenue": 100}})
    for accession, items in (("r-1", "2.02,9.01"), ("r-2", "2.02,9.01"), ("r-3", "5.02")):
        d.conn.execute(
            """INSERT INTO filings (ticker, accession, form, filed, report_date, items,
               primary_doc, description) VALUES ('TST', ?, '8-K', '2026-02-01', '', ?, '', '')""",
            (accession, items),
        )
    d.conn.execute(
        """INSERT INTO archive (ticker, accession, form, filed, report_date, doc, kind, sha256,
           bytes, archived_at, complete)
           VALUES ('TST', 'r-1', '8-K', '2026-02-01', '', 'a.htm', 'exhibit99', '', 1, '', 1)"""
    )
    assert rules._results_without_release(d) == 1


@pytest.mark.parametrize(("sold_in_nine_months", "found"), [(0, False), (5, True), (None, True)])
def test_a_line_moved_out_of_the_fourth_quarter_alone_is_quiet(make, sold_in_nine_months, found):
    """SNPS: building sales, first netted in fiscal 2024's capex, are printed apart a year later.
    All were in the fourth quarter, so the nine months are the same on both bases."""
    year, nine = ("2025-01-01", "2025-12-31"), ("2025-01-01", "2025-09-30")
    facts = [("Capex", *year, 100, "10-K", None), ("Capex", *nine, 95, "10-Q", None)]
    if sold_in_nine_months is not None:
        facts.append(("BuildingSales", *nine, sold_in_nine_months, "10-Q", None))
    d = make({"2025Q4": {"capex": 21}}, facts=facts)
    for concept, value, latest in (("Capex", 116, 1), ("BuildingSales", 16, 1)):
        d.conn.execute(
            """INSERT INTO facts (ticker, taxonomy, concept, unit, start, "end", value, form,
               accession, filed, is_original, is_latest)
               VALUES ('TST', 'us-gaap', ?, 'USD', ?, ?, ?, '10-K', 'b-1', '2027-01-30', ?, ?)""",
            (concept, *year, value * M, int(concept != "Capex"), latest),
        )
    d.conn.execute(
        """UPDATE facts SET is_latest=0 WHERE concept='Capex' AND "end"=? AND accession<>'b-1'""",
        (year[1],),
    )
    d.conn.execute(
        """UPDATE quarters SET concept='Capex', unit='USD',
           formula='YTD(2025-01-01..2025-12-31) - YTD(2025-01-01..2025-09-30)'"""
    )
    assert bool(rules._quarters_mixing_bases(d)) is found


def test_a_steady_line_that_steps_is_found_and_a_lumpy_one_is_not():
    """BAM: fee-bearing capital under a new definition, joined to the old."""
    quarters = [f"202{y}Q{q}" for y in range(3) for q in range(1, 5)]
    steady = {p: 100.0 + i for i, p in enumerate(quarters)}
    step = {p: v * (1.5 if p >= "2022Q1" else 1) for p, v in steady.items()}
    lumpy = {p: 100.0 * (1.4 if i % 2 else 1) for i, p in enumerate(quarters)}
    assert not rules.jumps("k", steady, set()) and not rules.jumps("k", lumpy, set())
    assert [f.periods for f in rules.jumps("k", step, set())] == [("2022Q1",)]
    assert not rules.jumps("k", step, {"2022Q1"})  # a known acquisition closed that quarter
    hole = {p: v for p, v in step.items() if p != "2021Q4"}
    assert not rules.jumps("k", hole, set())  # the last quarter before it is not the one before


@pytest.mark.parametrize(("nine_months_restated", "found"), [(False, True), (True, False)])
def test_a_restated_year_less_nine_old_months_is_found(make, nine_months_restated, found):
    """MSFT: fiscal 2023 was restated for new segments two years on, its quarters never were."""
    d = make({"2025Q1": {"revenue": 1}})
    for q in (1, 2, 3, 4):
        p, first = f"2025Q{q}", 5.0 if q == 4 or nine_months_restated else None
        d.conn.execute(
            """INSERT INTO filing_kpis (ticker, metric, fiscal_period, start, "end", value, unit,
               concept, basis, accession, filed, first_value, rounding)
               VALUES ('TST', 'cloud', ?, ?, ?, 9, 'USD', 'x', ?, 'a-9', '2027-01-30', ?, 0)""",
            (p, *SPAN[p], "ytd_diff" if q == 4 else "quarter", first),
        )
    got = rules._year_end_mixes_bases(d, {"cloud"})
    assert [(f.item, f.periods) for f in got] == ([("cloud", ("2025Q4",))] if found else [])


# ---- R12 ----------------------------------------------------------------------------------------
@pytest.mark.parametrize(("lines", "found"), [(("a", "b"), 2), (("a",), 0)])
def test_a_split_filed_under_the_older_axis_is_found(make, tmp_path, monkeypatch, lines, found):
    """AMZN: sales lines read on srt: alone began in 2017Q3. One line of two is an older split."""
    from terminal.metrics.kpis import KpiConfig
    from terminal.sec.xbrl import Fact

    (tmp_path / "x.xml").write_bytes(b"x")
    span = (date(2025, 7, 1), date(2025, 9, 30))
    facts = [
        Fact("us-gaap:Revenues", 5.0, "USD", *span, (("us-gaap:ProductOrServiceAxis", x),))
        for x in lines
    ]
    monkeypatch.setattr(rules, "docs_of", lambda *_: [dict(accession="a", doc="x", filed="2017")])
    monkeypatch.setattr(rules, "path_of", lambda *_: tmp_path / "x.xml")
    monkeypatch.setattr(rules, "parse_instance", lambda _b: facts)
    spec = {"concepts": ["us-gaap:Revenues"], "kind": "flow"}
    metrics = {x: spec | {"dims": {"srt:ProductOrServiceAxis": x}} for x in ("a", "b")}
    d = make({"2025Q3": {"revenue": 10}})
    cfg = KpiConfig(metrics=metrics)
    assert len(rules._older_axis_unread(d, cfg, {"a", "b"})) == found
    named = {"us-gaap:ProductOrServiceAxis": "srt:ProductOrServiceAxis"}
    cfg = KpiConfig(metrics=metrics, axis_aliases=named)
    assert not rules._older_axis_unread(d, cfg, {"a", "b"})


def test_a_6k_figure_among_10q_figures_is_found(make):
    """BAM: June 2024 came from the 6-K of the company that held 25% of the business."""
    facts = [
        ("Assets", None, "2025-03-31", 10, "10-Q", None),
        ("Assets", None, "2025-06-30", 1, "6-K", None),
    ]
    figures = {"2025Q1": {"cash": (10, "Cash#a-0")}, "2025Q2": {"cash": (1, "Cash#a-6k")}}
    got = rules.filings_are_one_business(make(figures, facts=facts)).findings
    assert [(f.item, f.periods, f.source) for f in got] == [("cash", ("2025Q2",), "a-6k")]


# ---- acceptances, the gate, the report ----------------------------------------------------------
FOUND = cs.Finding("R3", "total_debt", ("2025Q2", "2025Q3"), "why", 1.0, 2.0)


def _accepts(**kw):
    return AcceptedFinding(rule="R3", item="total_debt", reason="10-Q: no recourse", **kw)


def test_an_acceptance_covers_its_periods_only():
    out = cs.accept([FOUND], [_accepts(periods=["2025Q2"])])
    assert [(f.periods, f.accepted) for f in out] == [
        (("2025Q2",), "10-Q: no recourse"),
        (("2025Q3",), None),
    ]


def test_an_acceptance_that_matches_nothing_is_a_finding():
    (stale,) = cs.accept([], [_accepts(periods="all")])
    assert stale.rule == cs.STALE
    *_, gone = cs.accept([FOUND], [_accepts(periods=["2025Q2", "2025Q3", "2025Q4"])])
    assert (gone.rule, gone.periods) == (cs.STALE, ("2025Q4",))


def test_the_gate_is_for_reviewed_companies_with_something_unexplained():
    loud, quiet = {"R3": cs.Outcome("", [FOUND])}, {"R3": cs.Outcome("", [])}
    results = {"AAA": loud, "BBB": loud, "CCC": quiet}
    reviewed = {"AAA": date(2026, 1, 1), "BBB": None, "CCC": date(2026, 1, 1)}
    assert cs.gate(results, reviewed) == ["AAA: 1 unexplained"]


def test_the_report_says_what_was_not_checked():
    text = cs.report({"AAA": {"R2": cs.Outcome("not checked: no release on disk")}}, {})
    assert "| · |" in text and "Never checked here: R13" in text


def test_every_rule_a_script_can_check_has_a_function():
    assert set(rules.CHECKS) == {r.id for r in cs.RULES.values() if r.how != cs.READ}


def test_the_store_opened_for_reading_refuses_a_write(tmp_path):
    connect(tmp_path / "t.db").close()
    with pytest.raises(Exception, match="readonly"):
        connect_read_only(tmp_path / "t.db").execute("DELETE FROM quarters")


# ---- the printed page ---------------------------------------------------------------------------
def test_a_footnote_cell_is_not_a_figure():
    """V, INTC and CEG print a footnote cell before the figures, which shifted every column."""
    html = """<table><tr><th class="tl" colspan="2">CASH FLOWS - USD ($)<br> $ in Millions</th>
      <th class="th" colspan="2">9 Months Ended</th></tr>
      <tr><th class="th">Sep. 30, 2026</th><th class="th">Sep. 30, 2025</th></tr>
      <tr><td class="pl"><a onclick="Show.showAR( this, 'defref_us-gaap_Depreciation', window );">
      Depreciation</a></td><td class="th"><sup>[1]</sup></td><td class="nump">12</td>
      <td class="num">(7)</td></tr></table>""".replace("CASH FLOWS", "CASH FLOW")
    kind, columns, lines = parse_page(html)
    assert (kind, [c.months for c in columns]) == (CASH_FLOW, [9, 9])
    assert lines == (Line("Depreciation", "Depreciation", (12 * M, -7 * M)),)


def test_reviewed_companies_have_no_unexplained_finding():
    paths = Paths(ROOT)
    results, reviewed = {}, {}
    for folder in sorted(x for x in paths.companies.iterdir() if (x / "company.yaml").is_file()):
        company = load_company(folder)
        with closing(connect_read_only(paths.db)) as conn:
            results[folder.name] = cs.run(cs.Data(conn, company, paths))
        reviewed[folder.name] = company.config.reviewed
    assert cs.gate(results, reviewed) == []
