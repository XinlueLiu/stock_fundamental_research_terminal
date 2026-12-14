"""A debt line the balance sheet does not print (decision 203): companies tag no zero for a
line they do not have, so total debt was blank. Zero only when the balance sheet is tagged
that day and holds no other debt of the kind, that day or at the balance sheet before; a debt
concept the candidates miss is named."""

from __future__ import annotations

from terminal.company import Company, CompanyConfig, ThesisFile
from terminal.normalize.build import Builder, FactIndex, debt_concepts
from terminal.sec.facts import store_facts
from terminal.store import connect
from tests.conftest import payload

Q1 = "2026-03-31"
ACCN = "0000000001-26-000001"


def _row(val, end=Q1, start=None, form="10-Q", accn=ACCN, filed="2026-04-28"):
    r = {"end": end, "val": val, "accn": accn, "filed": filed, "form": form}
    if start:
        r["start"] = start
    return r


def build(tmp_path, balance: dict[str, float], year_end: dict[str, float] | None = None):
    conn = connect(tmp_path / "t.db")
    facts = {
        "Revenues": [
            _row(6_000, start="2026-01-01"),
            _row(20_000, "2025-12-31", "2025-01-01", "10-K", "0000000001-26-000000", "2026-01-29"),
        ]
    }
    facts |= {c: [_row(v)] for c, v in balance.items()}
    for c, v in (year_end or {}).items():  # the 10-K balance sheet, a quarter earlier
        k10 = _row(v, "2025-12-31", None, "10-K", "0000000001-26-000000", "2026-01-29")
        facts.setdefault(c, []).append(k10)
    store_facts(conn, "TDL", payload(facts))
    cfg = CompanyConfig(
        ticker="TDL",
        name="Test debt lines",
        cik="1",
        fiscal_year_end="12-31",
        coverage_start="2026Q1",
        history_start=2025,
    )
    company = Company(config=cfg, adjustments=[], manual_kpis=[], thesis=ThesisFile())
    res = Builder(FactIndex(conn, "TDL"), company).build()
    return {
        m: res.values[("reported", "2026Q1", m)]
        for m in ("long_term_debt", "short_term_debt", "total_debt")
    }


def test_no_current_line_is_zero_and_total_debt_fills(tmp_path):
    v = build(tmp_path, {"Assets": 9_000, "LongTermDebtNoncurrent": 1_500})
    assert v["short_term_debt"].value == 0.0
    assert "decision 203" in v["short_term_debt"].formula
    assert v["total_debt"].value == 1_500


def test_no_debt_at_all_is_zero(tmp_path):
    v = build(tmp_path, {"Assets": 9_000, "AvailableForSaleSecuritiesDebtSecurities": 4_000})
    assert (v["long_term_debt"].value, v["short_term_debt"].value) == (0.0, 0.0)
    assert v["total_debt"].value == 0.0


def test_an_untagged_kind_of_debt_keeps_the_line_blank_and_names_it(tmp_path):
    v = build(tmp_path, {"Assets": 9_000, "CommercialPaper": 700, "LongTermDebtNoncurrent": 1})
    assert v["short_term_debt"].value is None
    assert v["short_term_debt"].null_reason.endswith("the balance sheet tags CommercialPaper")
    v = build(tmp_path / "b", {"Assets": 9_000, "ConvertibleLongTermNotesPayable": 5})
    assert v["long_term_debt"].value is None
    assert "ConvertibleLongTermNotesPayable" in v["long_term_debt"].null_reason
    assert v["total_debt"].value is None


def test_a_line_tagged_a_quarter_earlier_stays_blank(tmp_path):
    """BAM tagged LongTermDebt plainly, then only by consolidated entity: not repaid."""
    v = build(tmp_path, {"Assets": 9_000}, {"Assets": 8_000, "LongTermDebt": 5_000})
    assert v["long_term_debt"].value is None
    assert v["long_term_debt"].null_reason.endswith(
        "LongTermDebt is tagged at 2025-12-31, not at 2026-03-31"
    )
    assert v["short_term_debt"].value == 0.0  # no current debt then or now


def test_current_debt_repaid_since_last_quarter_is_zero(tmp_path):
    """Current debt falls due and is gone a quarter later (MA, META, QCOM): zero, not blank."""
    v = build(
        tmp_path,
        {"Assets": 9_000, "LongTermDebtNoncurrent": 4_000},
        {"Assets": 8_000, "LongTermDebtCurrent": 500, "LongTermDebtNoncurrent": 4_500},
    )
    assert v["short_term_debt"].value == 0.0
    assert "decision 203" in v["short_term_debt"].formula
    assert v["total_debt"].value == 4_000


def test_no_balance_sheet_that_day_stays_blank(tmp_path):
    v = build(tmp_path, {"LongTermDebtNoncurrent": 1_500})
    assert v["short_term_debt"].value is None
    assert v["short_term_debt"].null_reason.startswith("no instant value at 2026-03-31")


def test_debt_concepts_tell_current_from_long_term():
    names = [
        "LongTermDebtCurrent",
        "LongTermDebtNoncurrent",
        "CommercialPaper",
        "DebtInstrumentFaceAmount",
        "LongTermDebtFairValue",
        "us-gaap:LongTermDebt[x=*]",
        "ShortTermBorrowings",
        "OperatingLeaseLiabilityCurrent",
    ]
    assert debt_concepts(names, True) == [
        "CommercialPaper",
        "LongTermDebtCurrent",
        "ShortTermBorrowings",
    ]
    assert debt_concepts(names, False) == ["LongTermDebtNoncurrent"]


def test_debt_and_lease_obligations_is_long_term_debt(tmp_path):
    """WM and AVGO tag long-term debt only with leases folded in (decision 210)."""
    v = build(tmp_path, {"Assets": 9_000, "LongTermDebtAndCapitalLeaseObligations": 5_000})
    assert v["long_term_debt"].value == 5_000


def test_other_than_debt_is_not_debt(tmp_path):
    """ISRG's 'liabilities other than long-term debt' names no debt (decision 210)."""
    v = build(tmp_path, {"Assets": 9_000, "LiabilitiesOtherThanLongtermDebtNoncurrent": 300})
    assert v["long_term_debt"].value == 0.0


def test_an_undrawn_credit_line_is_not_debt(tmp_path):
    """AXON tags LineOfCredit as 0 at year ends: nothing drawn (decision 210)."""
    v = build(tmp_path, {"Assets": 9_000, "LineOfCredit": 0}, {"Assets": 8_000, "LineOfCredit": 0})
    assert v["long_term_debt"].value == 0.0
    assert v["short_term_debt"].value == 0.0


def test_current_debt_is_the_combined_total_less_long_term(tmp_path):
    """Mastercard, June 30 2018: total debt $6,357M beside long-term debt $5,858M and no
    current line; March 2020: the total equals long-term debt, so no current debt (decision
    212)."""
    combined = "DebtLongtermAndShorttermCombinedAmount"
    v = build(tmp_path, {"Assets": 9_000, combined: 6_357, "LongTermDebtNoncurrent": 5_858})
    assert v["short_term_debt"].value == 499
    assert "decision 212" in v["short_term_debt"].formula
    assert v["total_debt"].value == 6_357
    v = build(tmp_path / "b", {"Assets": 9_000, combined: 1_000, "LongTermDebtNoncurrent": 1_000})
    assert v["short_term_debt"].value == 0.0
    v = build(tmp_path / "c", {"Assets": 9_000, combined: 1_000})
    assert v["short_term_debt"].value is None
