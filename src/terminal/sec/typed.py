"""Quarterly figures typed from a company's own reports (decision 110).

A 20-F filer's quarterly 6-K reports usually carry no XBRL (TSMC's are an HTML release and
slides), so companyfacts has its fiscal years only. `companies/<T>/filed_quarters.yaml`
holds the quarters, typed from the company's reviewed quarterly statements, and this module
loads them into `facts` as 6-K facts in the company's IFRS (or US GAAP) concepts, so the
build treats them like any filed fact: three-month and year-to-date durations, balances at
the quarter end, Q4 as the 20-F year less the nine months (or a typed Q4, as for ASML). A
report with `form: 20-F` is a fiscal year typed from the audited annual statements, for a
year companyfacts does not carry.

Rows from this file carry `frame = 'typed'`. They are replaced as a set on every build, so a
corrected figure in the file replaces the old one (companyfacts rows are never changed).
"""

from __future__ import annotations

import sqlite3
from datetime import date, timedelta
from pathlib import Path

import yaml

from terminal.normalize.concepts import fact_unit
from terminal.sec.facts import refresh_flags

TYPED = "typed"

# file key -> (IFRS concept, unit kind)
CONCEPTS: dict[str, tuple[str, str]] = {
    "cash": ("CashAndCashEquivalents", "money"),
    # the parent's own cash and financial assets, beside its own debt (Brookfield; decision 311). No
    # ifrs-full element: the name stands in for the company's line, read through concept_overrides
    "corporate_cash": ("CorporateCashAndFinancialAssetsNet", "money"),
    "current_assets": ("CurrentAssets", "money"),
    "total_assets": ("Assets", "money"),
    "short_term_loans": ("ShorttermBorrowings", "money"),
    "current_portion_lt": ("CurrentPortionOfLongtermBorrowings", "money"),
    # notes (bonds) due within a year, a line of its own in Tencent's balance sheet; summed
    # into short-term debt by a company.yaml concept_sums entry (decision 124)
    "notes_payable_current": ("CurrentPortionOfNoncurrentBondsIssued", "money"),
    "current_liabilities": ("CurrentLiabilities", "money"),
    "bonds_payable": ("NoncurrentPortionOfNoncurrentBondsIssued", "money"),
    "lt_bank_loans": ("LongtermBorrowings", "money"),
    "equity_parent": ("EquityAttributableToOwnersOfParent", "money"),
    "revenue": ("Revenue", "money"),
    "cost_of_revenue": ("CostOfSales", "money"),
    # one line for all operating costs (Brookfield's "Direct costs"), as its 40-F tags it
    "direct_costs": ("OperatingExpense", "money"),
    "rd": ("ResearchAndDevelopmentExpense", "money"),
    "ga": ("AdministrativeExpense", "money"),
    "marketing": ("SellingExpense", "money"),
    # one combined line (GFL; decision 310)
    "sga": ("SellingGeneralAndAdministrativeExpense", "money"),
    "operating_income": ("ProfitLossFromOperatingActivities", "money"),
    "pretax_income": ("ProfitLossBeforeTax", "money"),
    "income_tax": ("IncomeTaxExpenseContinuingOperations", "money"),
    "ni_parent": ("ProfitLossAttributableToOwnersOfParent", "money"),
    # what is left of it after preferred dividends, the figure behind EPS (Brookfield)
    "ni_common": ("ProfitLossAttributableToOrdinaryEquityHoldersOfParentEntity", "money"),
    "diluted_eps": ("DilutedEarningsLossPerShare", "per_share"),
    "diluted_shares": ("AdjustedWeightedAverageShares", "shares"),
    # what comes off profit to the parent before diluted EPS (GFL's "Amounts attributable to
    # preferred shareholders"); eps_rebuild reads it as the 40-F tags it (decisions 170, 235)
    "preferred_dividends": ("AdjustmentToProfitLossForPreferenceShareDividends", "money"),
    # what the diluted numerator adds back for instruments assumed converted (GFL's "Effect of
    # dilutive instruments" in the EPS note; decision 235)
    "dilutive_effect_on_profit": (
        "IncreaseDecreaseToProfitLossToReflectDilutiveEffectResultingFromAssumedConversionOfPotentialOrdinaryShares",
        "money",
    ),
    # shares outstanding at the balance-sheet date, as the release prints them (GFL's
    # "Basic shares outstanding"; decision 235). Stored under the dei cover-page concept, so
    # the market cap reads it where the report's accession is the quarter's filing.
    "shares_outstanding": ("EntityCommonStockSharesOutstanding", "shares"),
    "cfo": ("CashFlowsFromUsedInOperatingActivities", "money"),
    # stock pay in the period (Tencent: the share-based compensation column of its non-IFRS
    # reconciliation, operating-profit row; decision 124)
    "sbc": ("AdjustmentsForSharebasedPayments", "money"),
    "depreciation": ("AdjustmentsForDepreciationExpense", "money"),
    "amortization": ("AdjustmentsForAmortisationExpense", "money"),
    "capex": ("PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities", "money"),
    # Purchases of intangible assets, capitalised development included where the report
    # prints it as its own line (Safran; decision 123): concept_sums adds it to PP&E for capex.
    "intangible_purchases": ("PurchaseOfIntangibleAssetsClassifiedAsInvestingActivities", "money"),
    # Depreciation and amortisation as one line (Safran's cash flow statement; decision 123).
    "depreciation_amortization": ("AdjustmentsForDepreciationAndAmortisationExpense", "money"),
    "dividends_paid": ("DividendsPaidClassifiedAsFinancingActivities", "money"),
    # common dividends alone, where the cash flow line includes preferred ones (Brookfield)
    "common_dividends": ("DividendsPaid", "money"),
    "treasury_purchase": ("PaymentsToAcquireOrRedeemEntitysShares", "money"),
    # Equity lines, for a company that prints no "attributable to owners" total (Constellation;
    # decision 121): company.yaml concept_sums adds them up for stockholders_equity.
    "issued_capital": ("IssuedCapital", "money"),
    "aoci": ("AccumulatedOtherComprehensiveIncome", "money"),
    "retained_earnings": ("RetainedEarnings", "money"),
    # Constellation's four printed debt lines (no ifrs-full element splits debt by recourse;
    # these names stand in for the company's own lines, decision 121). concept_sums adds them
    # up for short_term_debt and long_term_debt.
    "debt_with_recourse_current": ("CurrentDebtWithRecourse", "money"),
    "debt_without_recourse_current": ("CurrentDebtWithoutRecourse", "money"),
    "debt_with_recourse_noncurrent": ("NoncurrentDebtWithRecourse", "money"),
    "debt_without_recourse_noncurrent": ("NoncurrentDebtWithoutRecourse", "money"),
    # The IRGA/TSS membership liability: its own line from the 2026 reports, inside "debt with
    # recourse" in the 2025 and earlier reports (decision 122). concept_sums adds it to the
    # debt lines so the totals mean the same thing in both presentations.
    "irga_liability_current": ("CurrentIrgaTssMembershipLiability", "money"),
    "irga_liability_noncurrent": ("NoncurrentIrgaTssMembershipLiability", "money"),
    "debt_with_recourse_incl_irga_current": ("CurrentDebtWithRecourseIncludingIrgaTss", "money"),
    "debt_with_recourse_incl_irga_noncurrent": (
        "NoncurrentDebtWithRecourseIncludingIrgaTss",
        "money",
    ),
}


# file key -> (us-gaap concept, unit kind), for a 20-F filer that reports under US GAAP and
# whose 6-Ks carry no XBRL (ASML; decision 128). The concepts are the ones its 20-F uses in
# companyfacts, so typed quarters and filed years sit in the same candidate lists.
US_GAAP_CONCEPTS: dict[str, tuple[str, str]] = {
    "cash": ("CashAndCashEquivalentsAtCarryingValue", "money"),
    # one balance sheet line for both, and the two borrowing lines beside it (GE)
    "cash_and_restricted_cash": (
        "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents",
        "money",
    ),
    "short_term_borrowings": ("DebtCurrent", "money"),
    "long_term_borrowings": ("LongTermDebtAndCapitalLeaseObligations", "money"),
    "current_assets": ("AssetsCurrent", "money"),
    "total_assets": ("Assets", "money"),
    "current_liabilities": ("LiabilitiesCurrent", "money"),
    "long_term_debt": ("LongTermDebtNoncurrent", "money"),
    "current_portion_lt": ("LongTermDebtCurrent", "money"),
    "equity": ("StockholdersEquity", "money"),
    "revenue": ("RevenueFromContractWithCustomerExcludingAssessedTax", "money"),
    "cost_of_revenue": ("CostOfGoodsAndServicesSold", "money"),
    # the same line under the other tag a 10-Q filer may use (S&P Global), so a typed quarter
    # and the 10-Q's year to date are one concept and the next quarter can be their difference
    "costs_of_revenue": ("CostOfRevenue", "money"),
    "rd": ("ResearchAndDevelopmentExpense", "money"),
    "sga": ("SellingGeneralAndAdministrativeExpense", "money"),
    "operating_income": ("OperatingIncomeLoss", "money"),
    "pretax_income": (
        "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLoss"
        "FromEquityMethodInvestments",
        "money",
    ),
    "pretax_income_before_nci": (
        "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
        "money",
    ),
    "income_tax": ("IncomeTaxExpenseBenefit", "money"),
    "net_income": ("NetIncomeLoss", "money"),
    "diluted_eps": ("EarningsPerShareDiluted", "per_share"),
    "diluted_shares": ("WeightedAverageNumberOfDilutedSharesOutstanding", "shares"),
    "cfo": ("NetCashProvidedByUsedInOperatingActivities", "money"),
    "depreciation_amortization": ("DepreciationDepletionAndAmortization", "money"),
    "depreciation": ("Depreciation", "money"),
    "amortization": ("AmortizationOfIntangibleAssets", "money"),
    "sbc": ("ShareBasedCompensation", "money"),
    "capex": ("PaymentsToAcquirePropertyPlantAndEquipment", "money"),
    "intangible_purchases": ("PaymentsToAcquireIntangibleAssets", "money"),
    "dividends_paid": ("PaymentsOfDividends", "money"),
    "treasury_purchase": ("PaymentsForRepurchaseOfCommonStock", "money"),
}

CONCEPT_MAPS = {"ifrs-full": CONCEPTS, "us-gaap": US_GAAP_CONCEPTS}


def _first_of_month(d: date, months_back: int) -> date:
    m = d.month - 1 - months_back
    return date(d.year + m // 12, m % 12 + 1, 1)


def _fy_start(end: date, fiscal_year_end: str) -> date:
    """The first day of the fiscal year that `end` falls in (a year of whole months)."""
    mm, dd = (int(x) for x in fiscal_year_end.split("-"))
    fye = date(end.year, mm, dd)
    if fye >= end:
        fye = date(end.year - 1, mm, dd)
    return fye + timedelta(days=1)


def rows_of(
    doc: dict, ticker: str, currency: str, fiscal_year_end: str, taxonomy: str = "ifrs-full"
) -> list[tuple]:
    """Fact rows (as `facts` columns) for every figure in a filed_quarters document."""
    concepts = CONCEPT_MAPS[taxonomy]
    scale = float(doc.get("scale", 1))
    units = {
        "money": fact_unit("USD", currency),
        "per_share": fact_unit("USD/shares", currency),
        "shares": "shares",
    }
    out = []
    for r in doc.get("reports", []):
        end = date.fromisoformat(str(r["end"]))
        accession = str(r.get("accession") or f"{TYPED}:{ticker}:{r['period']}")
        filed = str(r["filed"])
        # An annual report's year (`form: 20-F`) is typed when companyfacts lacks it: TSMC's
        # 2025 20-F (Apr 16 2026) reached companyfacts with no 2025 figures. A company with
        # nothing on EDGAR sets `form` once for the file (`QR` quarters, `AR` years; decision
        # 120) and per report where it differs.
        form = str(r.get("form", doc.get("form", "6-K")))
        # A quarter that does not end on a month end (ASML's 13-week quarters end on a Sunday:
        # Jun 28, 2026) gives its three-month start in the file (decision 128).
        three_start = (
            date.fromisoformat(str(r["start"])) if r.get("start") else _first_of_month(end, 2)
        )
        spans = {
            "instant": None,
            "three_months": three_start,
            "year_to_date": _fy_start(end, fiscal_year_end),
        }
        for block, start in spans.items():
            for key, value in (r.get(block) or {}).items():
                if key not in concepts:
                    raise ValueError(f"filed_quarters {r['period']}: unknown figure {key!r}")
                concept, kind = concepts[key]
                v = float(value) * (scale if kind in ("money", "shares") else 1.0)
                out.append(
                    (
                        ticker,
                        taxonomy,
                        concept,
                        units[kind],
                        start.isoformat() if start else None,
                        end.isoformat(),
                        v,
                        form,
                        accession,
                        filed,
                        None,
                        None,
                        TYPED,
                    )
                )
    return out


def store_typed_facts(
    conn: sqlite3.Connection,
    ticker: str,
    path: Path,
    currency: str,
    fiscal_year_end: str,
    taxonomy: str = "ifrs-full",
    typed_first: bool = False,
) -> int:
    """Replace this company's typed facts with the file's. Returns the number of facts.

    With `typed_first` a typed figure wins over an EDGAR one for the same line and period,
    whenever either was filed (company.yaml `typed_first`; decision 312)."""
    conn.execute("DELETE FROM facts WHERE ticker=? AND frame=?", (ticker, TYPED))
    rows = []
    if path.is_file():
        rows = rows_of(
            yaml.safe_load(path.read_text()) or {}, ticker, currency, fiscal_year_end, taxonomy
        )
    conn.executemany(
        """INSERT OR IGNORE INTO facts
           (ticker, taxonomy, concept, unit, start, "end", value, form, accession, filed,
            fy, fp, frame) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        rows,
    )
    refresh_flags(conn, ticker, TYPED if typed_first else None)
    conn.commit()
    return len(rows)
