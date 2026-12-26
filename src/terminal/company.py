"""Per-company configuration (company.yaml) and the loader for all four company files."""

from __future__ import annotations

import datetime as dt
import re
from datetime import date
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from terminal.judgment.adjustments import Adjustment
from terminal.judgment.estimates import EstimateSnapshot
from terminal.judgment.kpis import ManualKpi
from terminal.normalize.concepts import UNITS

# A research-group folder name: "Group-<number>-<Words-joined-by-hyphens>".
RESEARCH_GROUP = re.compile(r"^Group-(\d+)-([A-Za-z0-9]+(?:-[A-Za-z0-9]+)*)$")


class Split(BaseModel):
    ratio: float
    effective: date  # the legal effective date; filings filed on/after it are post-split
    source: str

    @field_validator("ratio")
    @classmethod
    def _positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("split ratio must be positive")
        return v


class PriceDistribution(BaseModel):
    """A price-feed adjustment event that is not a split (a spin-off paid in shares, such as
    BN's Dec 2022 BAM distribution). Prices are not adjusted for it, as for dividends; the
    price_splits check passes the event instead of failing it."""

    ex_date: date  # the feed's event date
    factor: float  # the feed's splitFactor on that date
    source: str


class KpiDefinition(BaseModel):
    id: str
    label: str
    unit: str
    source: str  # where it comes from: xbrl:<concept>, manual, ...


class Overlap(BaseModel):
    ticker: str
    degree: str = "partial"  # partial | high
    note: str | None = None


class NonGaapTaxRate(BaseModel):
    rate: float
    source: str


class FactExclusion(BaseModel):
    """A filed XBRL fact proven to be mis-tagged, or a three-month value the company never
    re-filed on the basis of its later YTD and annual figures (decision 112), left out of
    the build. Every filing that
    reports `value` for `concept` over start..end is excluded (a 10-K/A repeats its 10-K);
    the build then falls back to the next path (e.g. FY minus nine months). `reason` quotes
    the filing text that proves it. Shown in the check report and the not-verified list."""

    concept: str
    start: date | None = None
    end: date
    value: float
    accessions: list[str] = Field(default_factory=list)  # informational: where it was filed
    reason: str
    decided: str | None = None  # who decided and when, e.g. "Lue, 2026-12-04"
    # True: only the later vintage is left out (`value` is the re-filed figure) and the
    # build keeps the fact as first filed, value and filing date. For a year-to-date figure
    # re-filed on a new basis after the year's 10-K, when the annual figure on that basis is
    # not filed yet (WM's 2026 accretion move, decision 136).
    first_filed: bool = False
    # True: only the first vintage is left out (`value` is the figure first filed) and the
    # build reads the fact as last filed, value and filing date. For a year whose quarters were
    # first filed under this tag a year later, already restated: taken as first filed, the
    # year and its nine months would be on two bases (SPGI's operating cash flow of 2016).
    last_filed: bool = False
    # An accession: the later vintage (`value`) is left out and the build reads the fact as this
    # filing has it. For a year restated twice while its quarters were restated once (Mastercard's
    # operating cash flow of 2016): neither the first figure nor the last is on their basis.
    as_filed_in: str | None = None

    @model_validator(mode="after")
    def _one_vintage(self) -> FactExclusion:
        if self.first_filed + self.last_filed + bool(self.as_filed_in) > 1:
            raise ValueError("fact_exclusions: first_filed, last_filed or as_filed_in, not two")
        return self


class ConceptSum(BaseModel):
    """A metric filed as separate lines (decision 102): each part is built on its own, then
    added per period. `reason` names the filing where the parts add to the stated total."""

    concepts: list[str]
    reason: str
    # The same total as an earlier presentation printed it (decision 122): used for a period
    # where a part of `concepts` is missing and every part of these is filed.
    or_concepts: list[str] = Field(default_factory=list)
    # Lines the statement prints only when there is an amount (commercial paper, the part of
    # long-term debt due within a year). Where no group is complete, a missing one counts as
    # none, as long as another line of its group is filed for the period.
    if_printed: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _if_printed_is_a_part(self) -> ConceptSum:
        if unknown := set(self.if_printed) - {*self.concepts, *self.or_concepts}:
            raise ValueError(f"if_printed: not a part of the sum: {sorted(unknown)}")
        return self


class OperatingIncomeFromCosts(BaseModel):
    """Operating income for a company that prints none but prints every operating cost line
    (decision 310, GE): revenue less cost_of_revenue less `costs`. `if_printed` names operating
    lines the statement shows only in some periods (a goodwill impairment); an untagged one
    counts as none.

    `nonoperating_costs` and `nonoperating_income` are the statement's other lines before tax.
    They rebuild the same figure from pre-tax income, and the `decumulation` check compares the
    two every quarter, so a cost line GE adds later fails the check instead of being missed."""

    model_config = ConfigDict(extra="forbid")
    costs: list[str] = Field(min_length=1)
    # False: the statement has no cost of revenue (BAM), so `costs` is every operating line.
    cost_of_revenue: bool = True
    if_printed: list[str] = Field(default_factory=list)
    nonoperating_costs: list[str] = Field(min_length=1)
    nonoperating_income: list[str] = Field(default_factory=list)
    reason: str

    def concepts(self) -> list[str]:
        return self.costs + self.if_printed + self.nonoperating_costs + self.nonoperating_income


class MarketCapShares(BaseModel):
    """The share count behind market cap when the cover page counts each class apart and
    the classes convert at different rates (decision 117). `basis: diluted` takes the
    quarter's diluted weighted-average shares, which the company states on an as-converted
    basis; `reason` names the filing that says so."""

    basis: Literal["diluted"]
    reason: str


class Bridge(BaseModel):
    """One line of a restatement's bridge check: the first-filed fiscal-year value minus
    the restated one should equal the divested business's own revenue (or another figure)
    in the discontinued-operations note."""

    metric: str
    period: str  # e.g. 2022FY
    usd: float
    source: str  # the note and line that states the figure


class DiscontinuedAmount(BaseModel):
    """The sold business's share of a cash flow line for one period, from the
    discontinued-operations note; `usd: null` where the note gives none for that period."""

    model_config = ConfigDict(extra="forbid")
    usd: float | None
    source: str


class Restatement(BaseModel):
    """A change of accounting basis (a disposal restated as continuing operations, a
    segment recast). Periods before `annual_from` / `quarterly_from` stay as first filed;
    at or after them the build uses only facts whose latest filing is on/after
    `first_filing`, and tags the period with this `id`."""

    id: str
    label: str
    first_filing: date  # filed date of the first periodic report on this basis
    # Accessions of earlier filings that already give figures on this basis: an 8-K with the past
    # quarters recast before the first 10-Q does (SPGI's Mobility spin). Their figures come from
    # filed_quarters.yaml.
    recast_filings: list[str] = Field(default_factory=list)
    annual_from: int  # first fiscal year on this basis
    quarterly_from: str  # first fiscal quarter on this basis, e.g. 2023Q1
    reason: str
    bridge: list[Bridge] = Field(default_factory=list)
    # True: a TTM window that spans the change (quarters as first filed, then quarters on
    # this basis) is summed anyway and marked basis "mixed", for a change whose earlier
    # quarters were never re-filed on the new basis (SPGI's Mobility spin, decision 215).
    # False: that window is blank ("basis break").
    ttm_across: bool = False
    # True: cash and the debt lines of a period on this basis with no balance sheet filed
    # after the change (a disposal restates the income and cash flow statements, rarely the
    # old balance sheets) are taken as first filed, labelled so (MLM, SNPS; decision 229).
    # False: they are blank ("no value on the <id> basis").
    balance_first_filed: bool = False
    # Metrics the restatement did not touch: a disposal moves income statement lines, while the
    # cash flow statement stays the whole company's and net income, EPS, total assets and equity
    # stay as they were. A period no later filing repeats then takes the value first filed.
    # Check first that the periods filed both ways are equal (SNPS).
    unchanged_lines: list[str] = Field(default_factory=list)
    # period -> depreciation and amortization of the sold business. It is inside the cash flow
    # line but not inside restated operating income, so it comes off D&A before EBITDA (SNPS).
    discontinued_da: dict[str, DiscontinuedAmount] = Field(default_factory=dict)
    # True: no multiple before `first_filing`. The restated figures leave out a business the
    # older share price still held (GE before the GE Vernova spin-off), so the two never match.
    multiples_from_here: bool = False

    @field_validator("unchanged_lines")
    @classmethod
    def _known_lines(cls, v: list[str]) -> list[str]:
        if unknown := sorted(set(v) - set(UNITS)):
            raise ValueError(f"unchanged_lines: unknown metric {', '.join(unknown)}")
        return v


class Acquisition(BaseModel):
    """An acquisition closed inside the history. Its closing date sets the footprint of
    each period: none before it, partial for the period that contains it, full after."""

    id: str
    label: str
    closed: date
    source: str


class ShareStep(BaseModel):
    """A one-time change in the share count that is neither a split nor an acquisition:
    units of a holding partnership exchanged into common stock, say (decision 166: KKR's
    reorganization of May 31, 2022 added 266.8M shares). It leaves the footprint as it is,
    so growth comparisons still run across it; split_continuity flags the step for review
    instead of failing it. `source` quotes the filing that gives the share count."""

    id: str
    label: str
    date: dt.date
    source: str


class Bases(BaseModel):
    """Optional company.yaml block: the restatement and acquisition history. With no
    block, every period is `as_first_filed` and comparisons are unrestricted (as today)."""

    restatements: list[Restatement] = Field(default_factory=list)
    acquisitions: list[Acquisition] = Field(default_factory=list)
    share_steps: list[ShareStep] = Field(default_factory=list)


class _Cited(BaseModel):
    """Where a manual profile value comes from: an official document (annual report, 20-F,
    IR page, exchange listing), its URL, and the document's date."""

    model_config = ConfigDict(extra="forbid")
    source: str
    url: str
    as_of: date

    @field_validator("url")
    @classmethod
    def _http(cls, v: str) -> str:
        if not v.startswith(("https://", "http://")):
            raise ValueError(f"url must be http(s), not {v!r}")
        return v


class ProfileText(_Cited):
    value: str = Field(min_length=1)


class ProfileList(_Cited):
    value: list[str] = Field(min_length=1)


class ProfileCeo(_Cited):
    name: str = Field(min_length=1)
    role: str = Field(min_length=1)


class ProfileHeadcount(_Cited):
    value: int = Field(gt=0)  # as_of: the date the count is at, not the document's date


class AcceptedFinding(BaseModel):
    """A `terminal consistency` finding a person has read and explained (decision 315). It stays
    quiet for `periods` only, so the same cause in a new quarter is reported again; "all" is for
    a cause that lies in how the company reports and cannot change by itself."""

    model_config = ConfigDict(extra="forbid")
    rule: str = Field(pattern=r"^R\d+$")
    item: str  # as the finding names it: a metric, a chart trace, a kind of one-off
    periods: list[str] | Literal["all"]
    reason: str = Field(min_length=1)  # with the filing that shows it


class SoftwareSpending(BaseModel):
    """Where the cash flow statement holds cash spent on software the company builds or buys for
    its own use or to sell (decision 324). Free cash flow subtracts it at every company."""

    model_config = ConfigDict(extra="forbid")
    # own_line: a line of its own; concept_overrides names its tag and free cash flow takes it off.
    # in_capex: inside the capex we already subtract.
    # no_line: the filings show no separate cash amount.
    # mixed: a line that holds software and something else; left out of free cash flow.
    where: Literal["own_line", "in_capex", "no_line", "mixed"]
    reason: str = Field(min_length=1)  # what the filing says, with the filing
    # Printed investing lines for software or intangible assets that free cash flow does not
    # subtract, by tag, each explained by `reason`.
    not_subtracted: list[str] = Field(default_factory=list)
    # The first day of the fiscal year from which the statement no longer prints the line because
    # nothing is spent: a year with no tag then counts as zero (own_line only).
    none_since: date | None = None

    @model_validator(mode="after")
    def _own_line_only(self) -> SoftwareSpending:
        if self.none_since and self.where != "own_line":
            raise ValueError("software: none_since needs where: own_line")
        return self


class ManualProfile(BaseModel):
    """company.yaml `profile`, entered by you [L]. Website and description are only here;
    the cited facts are a fallback the Company tab shows when EDGAR (submissions, Form 4,
    the 10-K headcount) gives nothing, as for a company that is not an SEC filer."""

    model_config = ConfigDict(extra="forbid")
    website: str | None = None
    ir_website: str | None = None
    description: str | None = None
    ceo: ProfileCeo | None = None
    hq: ProfileText | None = None
    exchanges: ProfileList | None = None
    industry: ProfileText | None = None
    incorporated: ProfileText | None = None
    headcount: ProfileHeadcount | None = None


class CompanyConfig(BaseModel):
    ticker: str
    name: str
    # None: no SEC filer at all (Constellation, on SEDAR+; decision 121). Every period then
    # comes from filed_quarters.yaml, and the SEC steps (companyfacts, filing index, archive,
    # tie-out) are skipped.
    cik: str | None
    # More issuer CIKs whose Form 4s count as this company's insiders: the new parent after
    # a re-domicile (BN: 0002161815). Only Form 4s are read from them.
    form4_ciks: list[str] = Field(default_factory=list)
    # Display names for Form 4 reporting owners whose filed name `form4.display_name` cannot
    # reorder (filed first-last, or a two-word surname), by owner CIK, each sourced in a
    # comment. The filed name stays in the data.
    insider_names: dict[str, str] = Field(default_factory=dict)
    # More CIKs whose companyfacts are this same reporting entity's: a predecessor registrant
    # (AVGO: Broadcom Limited) or the successor after a re-domicile (BN: Brookfield
    # Corporation Ltd.). Only facts in `taxonomy` (and dei) are read from them, so a switch of
    # accounting basis under the other CIK never mixes into the series (decision 270).
    fact_ciks: list[str] = Field(default_factory=list)
    fiscal_year_end: str  # MM-DD, informational; periods are keyed by dates in the facts
    currency: str = "USD"  # the currency the filings report in (TWD for TSMC)
    taxonomy: str = "us-gaap"  # us-gaap | ifrs-full (a 20-F filer; decision 109)
    # A filer reporting in another currency (decision 109): its figures are translated to
    # US$ with this FRED daily series (units of `currency` per US$, e.g. DEXTAUS), and its
    # per-share figures are per ADR: `adr_ratio` ordinary shares make one ADR.
    fx_series: str | None = None
    # True when the series is quoted the other way, US$ per unit of `currency` (FRED DEXUSEU,
    # US$ per euro; Safran, decision 123): translation uses its reciprocal.
    fx_inverted: bool = False
    adr_ratio: float | None = None
    tier: int | None = None
    correlation_group: str | None = None
    # The folder under companies/phase_research/ that holds this company's research
    # ("Group-6-Semis-and-EDA"): the home page's sections, numbered and named from it.
    research_group: str | None = Field(default=None, pattern=RESEARCH_GROUP.pattern)
    coverage_start: str  # first fiscal quarter of the verified (golden) window, e.g. 2021Q4
    history_start: int | None = None  # first fiscal year built; default: coverage year
    # fiscal year -> why its quarters are left out: the year is built from its annual figures
    # alone, as a 20-F year is (decision 270: MSFT and ISRG FY2016, whose 10-K figures were
    # restated for ASC 606 but whose quarters exist only as first filed). Its quarters stay
    # as empty slots; the year-end balance sheet is kept.
    annual_only: dict[int, str] = Field(default_factory=dict)
    # Metrics the restatement behind `annual_only` left as they were (revenue recognition moves
    # no cash): their quarters are built as usual. Check first that the year is the same in the
    # filings before and after it.
    annual_only_unchanged: list[str] = Field(default_factory=list)
    splits: list[Split] = Field(default_factory=list)
    price_distributions: list[PriceDistribution] = Field(default_factory=list)
    concept_overrides: dict[str, list[str]] = Field(default_factory=dict)
    fact_exclusions: list[FactExclusion] = Field(default_factory=list)
    bases: Bases | None = None  # restatements / acquisitions; see docs/DECISIONS.md 99
    # metric -> {usd, reason, periods?}: the quarter_sum and decumulation tolerance for a
    # figure the company files rounded (the reason quotes the filing); `periods`, when given,
    # limits it to those fiscal periods (e.g. ["2015FY"], for a one-off gap in old filings).
    # `unit_usd` in place of `usd` gives the unit the company rounds to (1e6: whole millions):
    # half a unit per rounded figure compared (decumulation 3, quarter_sum 5). A `default`
    # entry covers every dollar metric without its own (decision 119). `unit_usd_from`
    # ({first fiscal period: unit}) is for a company whose precision changed (decision 168).
    rounding_tolerances: dict[str, dict] = Field(default_factory=dict)
    # metric -> reason: its candidate concepts tag one statement line (the 10-K one tag, the
    # 10-Qs another), so a quarter may be a YTD difference across them (decision 102). Never
    # for a tag that changed meaning (SNPS amortization).
    same_line_concepts: dict[str, str] = Field(default_factory=dict)
    # metric -> {concepts, reason}: the metric is the sum of lines tagged separately (CDNS
    # amortization: operating expenses + cost of revenue); blank when a part is missing.
    concept_sums: dict[str, ConceptSum] = Field(default_factory=dict)
    # Where spending on software sits in the cash flow statement (decision 324). None: nobody has
    # read it yet, which `terminal consistency` reports.
    software: SoftwareSpending | None = None
    # Why a figure typed in filed_quarters.yaml wins over the SEC data for the same line and
    # period (decision 312): the two follow different accounting rules, and a fourth quarter
    # is the year less nine months. None: the figure filed last wins.
    typed_first: str | None = None
    # Operating income worked out from the filed cost lines, where none is printed (decision
    # 310). A tagged operating income always wins. None: it stays blank.
    operating_income_from_costs: OperatingIncomeFromCosts | None = None
    # metric -> why its Financials card is empty, in a short plain sentence shown on the card
    # (decision 310). Not shown where the card has values.
    blank_reasons: dict[str, str] = Field(default_factory=dict)
    # Financials card -> one plain sentence under its title, where the figure would mislead
    # without it (BN: whole businesses, most of them owned by others). Keyed by metric, or by
    # "cash_debt" and "margins" for the two cards that show several.
    card_notes: dict[str, str] = Field(default_factory=dict)
    # Why a debt line with no undimensioned tag is not zero for this company (decision 210):
    # its balance sheet tags debt only by business or entity, so decision 203's zero does
    # not apply. None: decision 203 applies.
    debt_tagged_by_dimension: str | None = None
    # Why this company's stock pay is zero where no stock-pay concept is tagged (decision
    # 212: Berkshire grants no stock awards). None: a missing stock-pay line stays blank.
    no_stock_pay: str | None = None
    # fiscal year -> {rate, source}: the tax rate the company applies to its non-GAAP
    # adjustments. Used for after-tax amortization when given (decision 100), because a
    # quarter's filed effective rate can be negative (SNPS FY2025 Q3: -28%).
    non_gaap_tax_rates: dict[int, NonGaapTaxRate] = Field(default_factory=dict)
    # Market-cap shares from diluted shares instead of the cover page (decision 117, Visa).
    market_cap_shares: MarketCapShares | None = None
    # True: the company files full statements for half years only (Safran), so the build also
    # makes half-year periods (2025H1, 2025H2 = year less H1) and the site, TTM and owner
    # EPS use them instead of quarters (decision 215). Not combined with restatements.
    half_years: bool = False
    # True: the Financials EBITDA card offers a Build view and names the latest quarter whose
    # missing D&A part leaves EBITDA blank (decision 247; GOOGL first: 2025Q4 intangible
    # amortization not filed).
    ebitda_build: bool = False
    # The day this company's figures were last read against its filings under every framework rule
    # (docs/project/12); such a company may have no unexplained consistency finding.
    reviewed: date | None = None
    accepted_findings: list[AcceptedFinding] = Field(default_factory=list)
    kpis: list[KpiDefinition] = Field(default_factory=list)
    # Profile facts not in any filing, each [L] with where you got it.
    profile: ManualProfile = Field(default_factory=ManualProfile)
    overlaps: list[Overlap] = Field(default_factory=list)  # correlation with other holdings

    @field_validator("blank_reasons")
    @classmethod
    def _known_metrics(cls, v: dict[str, str]) -> dict[str, str]:
        if unknown := sorted(set(v) - set(UNITS)):
            raise ValueError(f"blank_reasons: unknown metric {', '.join(unknown)}")
        if empty := sorted(m for m, why in v.items() if not why.strip()):
            raise ValueError(f"blank_reasons: no text for {', '.join(empty)}")
        return v

    @field_validator("annual_only_unchanged")
    @classmethod
    def _known_unchanged(cls, v: list[str]) -> list[str]:
        if unknown := sorted(set(v) - set(UNITS)):
            raise ValueError(f"annual_only_unchanged: unknown metric {', '.join(unknown)}")
        return v

    @field_validator("card_notes")
    @classmethod
    def _known_cards(cls, v: dict[str, str]) -> dict[str, str]:
        if unknown := sorted(set(v) - set(UNITS) - {"cash_debt", "margins"}):
            raise ValueError(f"card_notes: unknown card {', '.join(unknown)}")
        if empty := sorted(m for m, text in v.items() if not text.strip()):
            raise ValueError(f"card_notes: no text for {', '.join(empty)}")
        return v

    @model_validator(mode="after")
    def _software_line(self) -> CompanyConfig:
        own = self.software is not None and self.software.where == "own_line"
        if own != ("software_spending" in self.concept_overrides):
            raise ValueError(
                "software: where: own_line goes with concept_overrides.software_spending"
            )
        return self

    @model_validator(mode="after")
    def _foreign_filer(self) -> CompanyConfig:
        if self.currency != "USD" and not self.fx_series:
            raise ValueError(f"currency {self.currency} needs fx_series (a FRED series)")
        if self.taxonomy not in ("us-gaap", "ifrs-full"):
            raise ValueError(f"taxonomy must be us-gaap or ifrs-full, not {self.taxonomy}")
        if self.adr_ratio is not None and self.adr_ratio <= 0:
            raise ValueError("adr_ratio must be positive")
        if self.fx_inverted and not self.fx_series:
            raise ValueError("fx_inverted needs fx_series")
        return self

    @property
    def sec_filer(self) -> bool:
        return self.cik is not None

    @property
    def research_group_number(self) -> int | None:
        m = RESEARCH_GROUP.fullmatch(self.research_group or "")
        return int(m[1]) if m else None

    @property
    def research_group_name(self) -> str | None:
        """The folder's words as written: "Semis-and-EDA" -> "Semis and EDA"."""
        m = RESEARCH_GROUP.fullmatch(self.research_group or "")
        return m[2].replace("-", " ") if m else None

    @property
    def multiples_start(self) -> date | None:
        """The first day a historical multiple is shown; None: as soon as figures allow."""
        rs = self.bases.restatements if self.bases else []
        return max((r.first_filing for r in rs if r.multiples_from_here), default=None)

    @property
    def coverage_start_year(self) -> int:
        return int(self.coverage_start[:4])

    @property
    def history_start_year(self) -> int:
        return self.history_start or self.coverage_start_year

    def archive_concepts(self) -> list[str]:
        """Every concept the build reads beyond companyfacts' own list: the candidates in
        concept_overrides, the parts in concept_sums (decision 204) and the cost lines of
        operating_income_from_costs (decision 310). A part tagged by
        share class lives only in the filing's XBRL, like an override (decision 117)."""
        names = [c for cands in self.concept_overrides.values() for c in cands]
        for parts in self.concept_sums.values():
            names += parts.concepts + parts.or_concepts
        if self.operating_income_from_costs:
            names += self.operating_income_from_costs.concepts()
        return list(dict.fromkeys(names))


class Tripwire(BaseModel):
    """A company tripwire: fires when the latest reading of `metric` crosses `threshold`.
    `metric` is a stored metric (quarters table), optionally with a suffix: `_yoy` (growth
    vs the same quarter a year earlier, in %) or `_ttm`. A manual KPI works too.
    `needs` names a second condition the latest reading cannot show ("a second quarter in a
    row"): the rule then reads "first sign", not "fired" (decision 318). Once the second
    condition is met, remove `needs` and it fires."""

    id: str
    text: str
    metric: str
    comparison: str  # < | <= | > | >=  (fires when the reading satisfies it)
    threshold: float
    view: str = "reported"
    next_read: str | None = None
    needs: str | None = None


class Premise(BaseModel):
    id: str
    text: str
    status: str = "holding"  # holding | weakening | broken
    evidence: str | None = None
    contradicted_by: list[str] = Field(default_factory=list)  # tripwire ids
    last_reviewed: date | None = None


class Decision(BaseModel):
    date: dt.date
    decision: str
    price: float | None = None
    reason: str
    # passed-ideas log (framework Phase 4): the buy zone at the time, and what future
    # outcome would show the caution was wrong
    buy_zone: str | None = None
    wrong_if: str | None = None


class Debate(BaseModel):
    id: str
    question: str
    resolvable: bool = True
    settling_evidence: str | None = None
    by: str | None = None  # "Q1 2027 print"
    by_date: date | None = None  # when the evidence should be in
    status: str = "open"  # open | resolved
    resolution: str | None = None


class Position(BaseModel):
    """The position card's judgment part; weights come from the portfolio files."""

    mode: str = "normal"  # normal | doubt
    max_weight: float | None = None  # hard cap while in this mode (fraction, 0.04 = 4%)
    target_weight: float | None = None
    deadline: str | None = None  # "Q1 2027 print": doubt mode must resolve by then
    deadline_date: date | None = None
    entered: date | None = None
    notes: str | None = None


class Tranche(BaseModel):
    id: str
    action: str = "buy"  # buy | trim | sell
    size: float | None = None  # portfolio weight points, 0.01 = 1%
    price_gate: float | None = None  # buy at or below / trim or sell at or above
    evidence_gate: str | None = None
    evidence_met: bool | None = None  # your call; null = not judged yet
    not_before: date | None = None  # earliest date (e.g. after a print)
    status: str = "planned"  # planned | done | cancelled


class Checkpoint(BaseModel):
    date: dt.date
    event: str
    kind: str = "event"  # print | event | review | input


class ThesisFile(BaseModel):
    """Filled at each review. Tripwires and premises are evaluated in Phase 3; debates,
    the position card, tranches and checkpoints in Phase 5."""

    premises: list[Premise] = Field(default_factory=list)
    debates: list[Debate] = Field(default_factory=list)
    tripwires: list[Tripwire] = Field(default_factory=list)
    position: Position | None = None
    tranches: list[Tranche] = Field(default_factory=list)
    checkpoints: list[Checkpoint] = Field(default_factory=list)


class Company(BaseModel):
    config: CompanyConfig
    adjustments: list[Adjustment]
    manual_kpis: list[ManualKpi]
    thesis: ThesisFile
    decisions: list[Decision] = Field(default_factory=list)
    estimates: list[EstimateSnapshot] = Field(default_factory=list)


def _read_yaml(path: Path):
    if not path.is_file():
        return None
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_company(company_dir: Path) -> Company:
    cfg = _read_yaml(company_dir / "company.yaml")
    if cfg is None:
        raise FileNotFoundError(f"{company_dir / 'company.yaml'} not found")
    adj = _read_yaml(company_dir / "adjustments.yaml") or []
    kpis = _read_yaml(company_dir / "manual_kpis.yaml") or []
    thesis = _read_yaml(company_dir / "thesis.yaml") or {}
    decisions = _read_yaml(company_dir / "decisions.yaml") or []
    est = (_read_yaml(company_dir / "estimates.yaml") or {}).get("snapshots") or []
    return Company(
        estimates=[EstimateSnapshot.model_validate(e) for e in est],
        decisions=[Decision.model_validate(d) for d in decisions],
        config=CompanyConfig.model_validate(cfg),
        adjustments=[Adjustment.model_validate(a) for a in adj],
        manual_kpis=[ManualKpi.model_validate(k) for k in kpis],
        thesis=ThesisFile.model_validate(thesis),
    )
