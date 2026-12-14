"""Dividends and buybacks with no tag (decision 210): companies tag no zero for a payment they
did not make. Zero only when the cash flow statement is tagged for the period and no other
payment of that kind is; a dividend first paid mid-year is the year-to-date."""

from __future__ import annotations

from terminal.company import Company, CompanyConfig, ThesisFile
from terminal.normalize.build import Builder, FactIndex
from terminal.sec.facts import store_facts
from terminal.store import connect
from tests.conftest import payload

Y = "2026-01-01"
ENDS = {1: "2026-03-31", 2: "2026-06-30", 3: "2026-09-30"}
ACCN = {1: "0000000001-26-000001", 2: "0000000001-26-000002", 3: "0000000001-26-000003"}
FILED = {1: "2026-04-28", 2: "2026-07-28", 3: "2026-10-28"}
STARTS = {1: Y, 2: "2026-04-01", 3: "2026-07-01"}


def _row(val, q, start):
    return {
        "end": ENDS[q],
        "start": start,
        "val": val,
        "accn": ACCN[q],
        "filed": FILED[q],
        "form": "10-Q",
    }


def build(tmp_path, ytd: dict[str, dict[int, float]], ocf: bool = True, no_stock_pay=None):
    """`ytd`: concept -> {quarter: year-to-date value}."""
    conn = connect(tmp_path / "t.db")
    fy25 = {"end": "2025-12-31", "start": "2025-01-01", "val": 20_000}
    fy25 |= {"accn": "0000000001-26-000000", "filed": "2026-01-29", "form": "10-K"}
    facts = {"Revenues": [fy25] + [_row(6_000, q, STARTS[q]) for q in ENDS]}
    if ocf:
        ytd = {"NetCashProvidedByUsedInOperatingActivities": {1: 900, 2: 1_900, 3: 3_000}} | ytd
    for c, vals in ytd.items():
        facts[c] = [_row(v, q, Y) for q, v in vals.items()]
    store_facts(conn, "TZF", payload(facts))
    cfg = CompanyConfig(
        ticker="TZF",
        name="Test zero flows",
        cik="1",
        fiscal_year_end="12-31",
        coverage_start="2026Q1",
        history_start=2025,
        no_stock_pay=no_stock_pay,
    )
    company = Company(config=cfg, adjustments=[], manual_kpis=[], thesis=ThesisFile())
    res = Builder(FactIndex(conn, "TZF"), company).build()
    return {
        (q, m): res.values.get(("reported", f"2026Q{q}", m))
        for q in ENDS
        for m in ("dividends", "buybacks", "sbc")
    }


def test_none_tagged_is_zero_when_the_cash_flow_statement_is_tagged(tmp_path):
    v = build(tmp_path, {})
    for q in ENDS:
        assert v[(q, "dividends")].value == 0.0
        assert v[(q, "buybacks")].value == 0.0
        assert "decision 210" in v[(q, "buybacks")].formula


def test_a_dividend_first_paid_in_q2_is_the_half_year(tmp_path):
    """GOOGL's first dividend was paid in its second quarter of 2024."""
    v = build(tmp_path, {"PaymentsOfDividends": {2: 500, 3: 1_000}})
    assert v[(1, "dividends")].value == 0.0
    assert v[(2, "dividends")].value == 500
    assert "none on the cash flow statement" in v[(2, "dividends")].formula
    assert v[(3, "dividends")].value == 500


def test_another_payment_of_the_kind_keeps_the_line_blank(tmp_path):
    v = build(tmp_path, {"PaymentsForRepurchaseOfEquity": {1: 40, 2: 80, 3: 120}})
    assert v[(1, "buybacks")].value is None
    assert "PaymentsForRepurchaseOfEquity" in v[(1, "buybacks")].null_reason
    assert v[(1, "dividends")].value == 0.0


def test_no_cash_flow_statement_keeps_the_line_blank(tmp_path):
    v = build(tmp_path, {}, ocf=False)
    assert v[(1, "dividends")].value is None
    assert "no cash flow statement" in v[(1, "dividends")].null_reason


def test_the_year_of_a_non_payer_is_zero_too(tmp_path):
    """A zero year beside zero quarters keeps the quarter-sum check passing, not flagged."""
    conn = connect(tmp_path / "t.db")
    qs = [
        ("2025-01-01", "2025-03-31"),
        ("2025-04-01", "2025-06-30"),
        ("2025-07-01", "2025-09-30"),
        ("2025-10-01", "2025-12-31"),
    ]

    def row(start, end, val, i):
        form = "10-K" if i == 3 else "10-Q"
        return {"start": start, "end": end, "val": val, "accn": f"0000000001-25-00000{i}",
                "filed": f"2025-{i * 3 + 2:02d}-10", "form": form}  # fmt: skip

    revenue = [row(s, e, 1_000, i) for i, (s, e) in enumerate(qs)]
    revenue.append(row("2025-01-01", "2025-12-31", 4_000, 3))
    ocf = [row("2025-01-01", e, 500 * (i + 1), i) for i, (_, e) in enumerate(qs)]
    payload_ = {"Revenues": revenue, "NetCashProvidedByUsedInOperatingActivities": ocf}
    store_facts(conn, "TZY", payload(payload_))
    cfg = CompanyConfig(
        ticker="TZY",
        name="Test zero year",
        cik="1",
        fiscal_year_end="12-31",
        coverage_start="2025Q1",
        history_start=2025,
    )
    company = Company(config=cfg, adjustments=[], manual_kpis=[], thesis=ThesisFile())
    res = Builder(FactIndex(conn, "TZY"), company).build()
    fy = res.values[("reported", "2025FY", "dividends")]
    assert fy.value == 0.0 and "decision 210" in fy.formula
    quarters = [res.values[("reported", f"2025Q{i}", "dividends")].value for i in range(1, 5)]
    assert quarters == [0.0] * 4


def test_a_dividend_declared_or_received_is_told_apart(tmp_path):
    """A dividend declared says one was paid somewhere (blank); dividend income does not."""
    v = build(tmp_path, {"DividendsCommonStock": {1: 70, 2: 140, 3: 210}})
    assert v[(1, "dividends")].value is None
    v = build(tmp_path / "b", {"InvestmentIncomeDividend": {1: 5, 2: 10, 3: 15}})
    assert v[(1, "dividends")].value == 0.0


def test_money_received_from_an_investee_or_reissued_shares_is_not_a_payment(tmp_path):
    """ROAD and BRK-B tag dividends from equity-method investees, and ROAD tags treasury shares
    it reissued; neither says the company paid a dividend or bought shares (decision 211)."""
    v = build(
        tmp_path,
        {
            "EquityMethodInvestmentDividendsOrDistributions": {1: 5, 2: 10, 3: 15},
            "StockIssuedDuringPeriodValueTreasuryStockReissued": {1: 2, 2: 4, 3: 6},
        },
    )
    assert v[(1, "dividends")].value == 0.0
    assert v[(1, "buybacks")].value == 0.0
    v = build(tmp_path / "b", {"TreasuryStockValueAcquiredCostMethod": {1: 30, 2: 60, 3: 90}})
    assert v[(1, "buybacks")].value is None


def test_stock_pay_is_zero_only_for_a_company_that_grants_none(tmp_path):
    """Berkshire grants no stock awards (decision 212): its stock pay is 0 where nothing of
    the kind is tagged; any other company's missing stock pay stays blank."""
    v = build(tmp_path, {})
    assert v[(1, "sbc")].value is None
    v = build(tmp_path / "b", {}, no_stock_pay="grants no stock awards")
    assert v[(1, "sbc")].value == 0.0
    v = build(
        tmp_path / "c",
        {"AllocatedShareBasedCompensationExpense": {1: 4, 2: 8, 3: 12}},
        no_stock_pay="grants no stock awards",
    )
    assert v[(1, "sbc")].value is None
    assert "AllocatedShareBasedCompensationExpense" in v[(1, "sbc")].null_reason
