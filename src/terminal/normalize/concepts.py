"""Metric definitions: each standard metric maps to an ordered list of candidate XBRL
concepts. The first candidate with a value for a period wins, so tag changes across years
are handled. company.yaml `concept_overrides` replaces the list for one company."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MetricDef:
    name: str
    label: str
    kind: str  # duration | instant
    unit: str  # USD | USD/shares | shares
    statement: str  # income | cashflow | balance | cover | shares
    candidates: tuple[str, ...]
    taxonomy: str = "us-gaap"
    additive: bool = True  # quarters add up to the fiscal year
    share_count: bool = False  # multiply by split ratio for pre-split filings
    per_share: bool = False  # divide by split ratio for pre-split filings


FILED_METRICS: dict[str, MetricDef] = {
    m.name: m
    for m in [
        MetricDef(
            "revenue",
            "Revenue",
            "duration",
            "USD",
            "income",
            ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"),
        ),
        MetricDef(
            "operating_income",
            "Operating income",
            "duration",
            "USD",
            "income",
            ("OperatingIncomeLoss",),
        ),
        MetricDef("net_income", "Net income", "duration", "USD", "income", ("NetIncomeLoss",)),
        MetricDef(
            "pretax_income",
            "Income before income taxes",
            "duration",
            "USD",
            "income",
            (
                "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
                "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments",
            ),
        ),
        MetricDef(
            "income_tax",
            "Provision for income taxes",
            "duration",
            "USD",
            "income",
            ("IncomeTaxExpenseBenefit",),
        ),
        MetricDef(
            "eps_diluted",
            "Diluted EPS",
            "duration",
            "USD/shares",
            "income",
            ("EarningsPerShareDiluted",),
            additive=False,
            per_share=True,
        ),
        MetricDef(
            "operating_cash_flow",
            "Operating cash flow",
            "duration",
            "USD",
            "cashflow",
            ("NetCashProvidedByUsedInOperatingActivities",),
        ),
        MetricDef(
            "capex",
            "Capex",
            "duration",
            "USD",
            "cashflow",
            ("PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"),
        ),
        # Software a company builds or buys for its own use or to sell, where the cash flow
        # statement prints it apart from property (decision 324). Free cash flow subtracts it.
        # Opt-in: elsewhere it is inside the property line and would count twice.
        MetricDef("software_spending", "Spending on software", "duration", "USD", "cashflow", ()),
        MetricDef(
            "sbc",
            "Stock-based compensation",
            "duration",
            "USD",
            "cashflow",
            ("ShareBasedCompensation",),
        ),
        MetricDef(
            "depreciation",
            "Depreciation of property and equipment",
            "duration",
            "USD",
            "cashflow",
            ("Depreciation",),
        ),
        MetricDef(
            "intangible_amortization",
            "Amortization of acquired intangible assets",
            "duration",
            "USD",
            "cashflow",
            ("AmortizationOfIntangibleAssets",),
        ),
        MetricDef(
            "buybacks",
            "Buybacks",
            "duration",
            "USD",
            "cashflow",
            ("PaymentsForRepurchaseOfCommonStock",),
        ),
        MetricDef(
            "buyback_shares",
            "Shares repurchased",
            "duration",
            "shares",
            "shares",
            ("TreasuryStockSharesAcquired", "StockRepurchasedDuringPeriodShares"),
            share_count=True,
        ),
        MetricDef(
            "diluted_shares",
            "Diluted weighted-average shares",
            "duration",
            "shares",
            "shares",
            ("WeightedAverageNumberOfDilutedSharesOutstanding",),
            additive=False,
            share_count=True,
        ),
        MetricDef(
            "cash",
            "Cash and equivalents",
            "instant",
            "USD",
            "balance",
            ("CashAndCashEquivalentsAtCarryingValue",),
        ),
        MetricDef(
            "long_term_debt",
            "Long-term debt",
            "instant",
            "USD",
            "balance",
            ("LongTermDebtNoncurrent", "LongTermDebt", "LongTermDebtAndCapitalLeaseObligations"),
        ),
        MetricDef(
            "short_term_debt",
            "Short-term debt",
            "instant",
            "USD",
            "balance",
            (
                "ShortTermBorrowings",
                "LongTermDebtCurrent",
                "DebtCurrent",
                "LongTermDebtAndCapitalLeaseObligationsCurrent",
            ),
        ),
        MetricDef(
            "cost_of_revenue",
            "Cost of revenue",
            "duration",
            "USD",
            "income",
            ("CostOfRevenue", "CostOfGoodsAndServicesSold"),
        ),
        MetricDef(
            "marketing",
            "Marketing",
            "duration",
            "USD",
            "income",
            ("SellingAndMarketingExpense", "MarketingExpense"),
        ),
        MetricDef(
            "tech_dev",
            "Technology and development",
            "duration",
            "USD",
            "income",
            ("ResearchAndDevelopmentExpense",),
        ),
        MetricDef(
            "g_and_a",
            "General and administrative",
            "duration",
            "USD",
            "income",
            ("GeneralAndAdministrativeExpense",),
        ),
        # One combined line, never split (decision 310). It is kept as filed here; the site
        # leaves it out of a period that also has marketing or G&A (export.sga_once).
        MetricDef(
            "sga",
            "Selling, general & administrative",
            "duration",
            "USD",
            "income",
            ("SellingGeneralAndAdministrativeExpense",),
        ),
        # Compensation printed as a cost line of its own (BAM). Opt-in: no default concept, because
        # elsewhere pay sits inside cost of revenue, marketing and G&A and would count twice.
        # A company whose statement lists it names the tag in concept_overrides.
        MetricDef("personnel", "Compensation", "duration", "USD", "income", ()),
        # Warehouse and delivery costs printed as a line of their own (AMZN). Opt-in for the same
        # reason: elsewhere they sit inside cost of revenue.
        MetricDef("fulfillment", "Fulfillment", "duration", "USD", "income", ()),
        MetricDef(
            "depreciation_amortization",
            "Depreciation and amortization",
            "duration",
            "USD",
            "cashflow",
            ("DepreciationDepletionAndAmortization", "DepreciationAndAmortization"),
        ),
        MetricDef(
            "dividends",
            "Dividends paid",
            "duration",
            "USD",
            "cashflow",
            ("PaymentsOfDividends", "PaymentsOfDividendsCommonStock"),
        ),
        MetricDef("total_assets", "Total assets", "instant", "USD", "balance", ("Assets",)),
        MetricDef(
            "current_assets",
            "Current assets",
            "instant",
            "USD",
            "balance",
            ("AssetsCurrent",),
        ),
        MetricDef(
            "current_liabilities",
            "Current liabilities",
            "instant",
            "USD",
            "balance",
            ("LiabilitiesCurrent",),
        ),
        MetricDef(
            "stockholders_equity",
            "Stockholders' equity",
            "instant",
            "USD",
            "balance",
            ("StockholdersEquity",),
        ),
        MetricDef(
            "shares_outstanding",
            "Shares outstanding (cover page)",
            "instant",
            "shares",
            "cover",
            ("EntityCommonStockSharesOutstanding",),
            taxonomy="dei",
            additive=False,
            share_count=True,
        ),
    ]
}

# Metrics only some companies' files name a concept for (concept_overrides); the site leaves
# them out for everyone else, because a blank there is not a gap.
OPT_IN = frozenset({"personnel", "fulfillment", "software_spending"})

# Metrics computed from filed metrics.
DERIVED_LABELS = {
    "ebitda": "EBITDA (operating income + D&A)",
    "gross_profit": "Gross profit",
    "total_costs": "Total costs and expenses (revenue - operating income)",
    "net_cash": "Net cash (cash - total debt)",
    "fcf": "Free cash flow",
    "fcf_ex_sbc": "FCF ex-SBC",
    "total_debt": "Total debt",
    "fcf_per_share": "FCF per diluted share",
    "fcf_ex_sbc_per_share": "FCF ex-SBC per diluted share",
    "owner_eps": "Owner EPS (diluted EPS minus after-tax one-offs)",
    "owner_net_income": "Owner net income (net income minus after-tax one-offs)",
    "tax_rate": "Effective tax rate (income tax / pre-tax income, as reported)",
    "sbc_after_tax": "SBC after tax (SBC x (1 - effective tax rate))",
    "sbc_after_tax_per_share": "After-tax SBC per diluted share",
    "owner_eps_sbc": "Owner EPS minus after-tax SBC again (SBC counted twice; decision 100)",
    "owner_net_income_sbc": "Owner net income minus after-tax SBC again (decision 100)",
    "amortization_after_tax": "Amortization of acquired intangibles after tax",
    "amortization_after_tax_per_share": "After-tax amortization of acquired intangibles per share",
    "owner_eps_full": "Owner EPS, Nov 14 definition (owner EPS plus after-tax amortization)",
    "owner_net_income_full": "Owner net income, Nov 14 definition (plus after-tax amortization)",
}

UNITS = {
    **{k: v.unit for k, v in FILED_METRICS.items()},
    "fcf": "USD",
    "fcf_ex_sbc": "USD",
    "total_debt": "USD",
    "fcf_per_share": "USD/shares",
    "fcf_ex_sbc_per_share": "USD/shares",
    "ebitda": "USD",
    "gross_profit": "USD",
    "total_costs": "USD",
    "net_cash": "USD",
    "owner_eps": "USD/shares",
    "owner_net_income": "USD",
    "tax_rate": "pure",
    "sbc_after_tax": "USD",
    "sbc_after_tax_per_share": "USD/shares",
    "owner_eps_sbc": "USD/shares",
    "owner_net_income_sbc": "USD",
    "amortization_after_tax": "USD",
    "amortization_after_tax_per_share": "USD/shares",
    "owner_eps_full": "USD/shares",
    "owner_net_income_full": "USD",
}

ADDITIVE = {k for k, v in FILED_METRICS.items() if v.kind == "duration" and v.additive} | {
    "fcf",
    "fcf_ex_sbc",
    "ebitda",
    "gross_profit",
    "total_costs",
    "owner_net_income",
    "sbc_after_tax",
    "owner_net_income_sbc",
    "amortization_after_tax",
    "owner_net_income_full",
}
PER_SHARE = {
    "eps_diluted",
    "fcf_per_share",
    "fcf_ex_sbc_per_share",
    "owner_eps",
    "sbc_after_tax_per_share",
    "owner_eps_sbc",
    "amortization_after_tax_per_share",
    "owner_eps_full",
}
INSTANT = {k for k, v in FILED_METRICS.items() if v.kind == "instant"} | {"total_debt", "net_cash"}


# IFRS filers (20-F, `taxonomy: ifrs-full` in company.yaml; decision 109): the ifrs-full
# element for each metric. The first candidate with a value wins, as for US GAAP. Metrics
# with no common IFRS element are left out (blank unless company.yaml concept_overrides
# names the company's own concept). Acquired-intangible amortization is left out on
# purpose: IFRS "amortisation" covers software and licences, which owner EPS keeps as a cost.
IFRS_CANDIDATES: dict[str, tuple[str, ...]] = {
    "revenue": ("Revenue",),
    "operating_income": ("ProfitLossFromOperatingActivities",),
    "net_income": ("ProfitLossAttributableToOwnersOfParent",),
    "pretax_income": ("ProfitLossBeforeTax",),
    "income_tax": ("IncomeTaxExpenseContinuingOperations",),
    "eps_diluted": ("DilutedEarningsLossPerShare",),
    "operating_cash_flow": ("CashFlowsFromUsedInOperatingActivities",),
    "capex": ("PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities",),
    "sbc": ("AdjustmentsForSharebasedPayments",),
    "depreciation": ("AdjustmentsForDepreciationExpense", "DepreciationExpense"),
    "buybacks": ("PaymentsToAcquireOrRedeemEntitysShares",),
    "diluted_shares": ("AdjustedWeightedAverageShares",),
    "cash": ("CashAndCashEquivalents",),
    "long_term_debt": ("NoncurrentPortionOfNoncurrentBondsIssued", "LongtermBorrowings"),
    "short_term_debt": ("ShorttermBorrowings", "CurrentPortionOfLongtermBorrowings"),
    "cost_of_revenue": ("CostOfSales",),
    "marketing": ("SellingExpense", "DistributionCosts"),
    "tech_dev": ("ResearchAndDevelopmentExpense",),
    "g_and_a": ("AdministrativeExpense",),
    "sga": ("SellingGeneralAndAdministrativeExpense",),
    "depreciation_amortization": (
        "AdjustmentsForDepreciationAndAmortisationExpense",
        "DepreciationAndAmortisationExpense",
    ),
    "dividends": ("DividendsPaidClassifiedAsFinancingActivities",),
    "total_assets": ("Assets",),
    "current_assets": ("CurrentAssets",),
    "current_liabilities": ("CurrentLiabilities",),
    "stockholders_equity": ("EquityAttributableToOwnersOfParent",),
    "shares_outstanding": ("EntityCommonStockSharesOutstanding",),  # dei, as for US filers
}


def candidates_for(
    metric: str, overrides: dict[str, list[str]], taxonomy: str = "us-gaap"
) -> tuple[str, ...]:
    if metric in overrides:
        return tuple(overrides[metric])
    if taxonomy == "ifrs-full":
        return IFRS_CANDIDATES.get(metric, ())
    return FILED_METRICS[metric].candidates


def fact_unit(unit: str, currency: str) -> str:
    """The unit a metric's facts carry for a company filing in `currency`: "USD" ->
    "TWD", "USD/shares" -> "TWD/shares"; shares and ratios are unchanged."""
    return unit.replace("USD", currency) if currency != "USD" else unit


def label(metric: str) -> str:
    if metric in FILED_METRICS:
        return FILED_METRICS[metric].label
    return DERIVED_LABELS.get(metric, metric)
