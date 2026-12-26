# Data notes

Quirks found in the data, and how the code handles each. Newest at the bottom of each
section.

## SEC companyfacts (all companies)

- **Every filing repeats earlier periods.** A fact appears once per filing that reports it.
  `facts` keeps every row; the key is (concept, unit, start, end), and `is_original` /
  `is_latest` mark the first and last periodic filing. A different value in a later filing
  is logged in `restatements`.
- **Non-periodic forms carry XBRL too.** NFLX's 2026 proxy (DEF 14A,
  0001193125-26-159286, pay-versus-performance table) repeats net income for FY2021-2025
  rounded to millions. Filed later than the 10-Ks, it would have become the "latest"
  value and looked like five restatements. Only 10-K, 10-Q and their amendments get the
  original/latest flags (`PERIODIC_FORMS` in `sec/facts.py`); other forms stay in `facts`.
- **Instant facts have no start date**, and SQLite treats NULLs as distinct in a UNIQUE
  constraint, so a re-run inserted every instant fact again (8,423 duplicate rows on the
  first try). The unique index now uses `IFNULL(start, '')`. The `restatements` table had the
  same hole until Dec 12 (each run logged the balance-sheet restatements again);
  `restatements_uniq` closes it.
- **fy / fp describe the filing, not the period.** Periods come from start and end dates
  only. Fiscal years are the 12-month durations in 10-K filings; the open year starts the
  day after the last fiscal year end. Works for June (MSFT), July (INTU) and 52/53-week
  years (tested).
- **10-Q cash flows are year-to-date.** Q2 = H1 - Q1, Q3 = 9M - H1, Q4 = FY - 9M. Where
  a tagged 3-month value exists (income statement), it is used and the YTD difference is
  kept in `quarters.alt_value` for the decumulation check.
- **A line can be missing in a quarter.** NFLX bought back no stock in Q1 2021 and the
  10-Q has no buyback line, so `buybacks` 2021Q1 is NULL with a reason, not zero, and the
  FY2021 quarter-sum check for buybacks is flagged as not checked.
- **`restatements` still keys on `start`.** Unlike `facts` (which uses `IFNULL(start, '')`,
  above), the insert-only `restatements` table's primary key includes `start` directly.
  Instant facts have NULL start, so every build appends another copy of the same
  balance-sheet restatement (MSFT: 10 copies of the 2017-06-30 Assets row). The check
  report counts each copy, which inflates the restatement flag count; the values are
  unaffected. The same IFNULL key would fix it; not changed here (decision 99).

## Foreign filers (TSM, 2026-12-12)

- TSMC (CIK 1046179) files a 20-F with inline XBRL in `ifrs-full`, NT$ (the 2025 20-F
  package has the usual R pages). Its quarterly results 6-K (Q1 2026, Apr 16) is an HTML
  release and slides with no XBRL; the monthly revenue 6-Ks have none either.
- Quarters (decision 110): `companies/TSM/filed_quarters.yaml`, typed from TSMC's
  quarterly consolidated financial reports (reviewed, NT$ thousands), 2021Q1 to 2026Q3.
  TSMC's 2022 reports restated H1 2021 cost of revenue (Q1 -64,211K, Q2 +37,317K); both
  vintages are typed. Revenue mix from each report's revenue note; 2021 from the 2022
  reports' prior-year columns, 2024Q1 from the Chinese edition, 2024Q2/Q3 and 2025Q1 from
  the next year's prior-year columns. Q4 mix: the annual statements' revenue note less nine months.
- Two accounting bases (decision 312): the 20-F and the 6-K of Oct 18, 2021 follow the IASB's IFRS,
  TSMC's quarters and releases Taiwan's. Tax, profit, equity, current liabilities and (slightly) total
  assets differ; revenue, operating income and cash flow do not. Years 2016-2024 are typed on Taiwan's
  basis from TSMC's annual statements (investor.tsmc.com).
- Debt is four printed lines: short-term loans, long-term liabilities due within a year, bonds payable,
  long-term bank loans. `concept_sums` adds them. TSMC had no long-term bank loans in 2017-2019, and
  NT$22M in 2016. Its management report's "long-term interest-bearing debts" leaves out the current part.
- Guidance against results: the Guidance table on TSMC's quarterly results pages; capital spending
  budgets from the call transcripts on the same pages; wafer shipments from the management reports.
- Depreciation: TSMC tags depreciation and amortization separately; `concept_sums` adds
  them.
- Rates: FRED DEXTAUS (Fed H.10 noon buying rate, NT$ per US$, daily). TSMC's own US$
  figures use its own rate, so they differ slightly from ours (decision 109).
- Qualtrim (read Dec 12 and Dec 25, 2026) turns all history into US$ at one rate, 33.06 then 32.989 NT$
  per US$, so its US$ history is low by up to 18% (2021). In NT$ its revenue, R&D and platform shares equal
  ours. Its errors and definitions: the header of `companies/TSM/crosscheck/qualtrim-2026-12-25.yaml`.
- Revenue by region (chart `report_regions`, typed 2026-12-12): the Net Revenue by Geography
  table of TSMC's quarterly management reports (North America, Asia Pacific, China, Japan,
  EMEA; "customers based in" each), whole percents, every quarter 2021Q1-2026Q3 from the 1Q
  and 3Q reports' current and previous-quarter columns. The 11 quarters that also appear in a
  year-ago column agree with it; every quarter adds to 100. Kept apart from the revenue
  note's headquarters split (`geo_*`): the report has no Taiwan line, so the
  regions do not line up. 2026Q3 matches Qualtrim (79/10/5/3/3).

## Prices and Treasury

- **Tiingo** returns raw (unadjusted) open and close plus `splitFactor` on each split's
  ex-date. We store the raw values and adjust ourselves; the price_splits check compares the
  feed's split events with company.yaml.
- **FRED DGS10** marks days without a value (holidays) as ".": they are skipped, not
  filled.

## NFLX

- **Split.** 10-for-1. Charter amendment filed 2025-11-14 (8-K 0001065280-25-000450, Item
  5.03; announced 8-K 0001065280-25-000407, 2025-10-30); split-adjusted trading from
  2025-11-17. Filings before 2025-11-14 report pre-split share counts and EPS: the Q3 2025
  10-Q (filed 2025-10-22) is the last pre-split filing. 14 facts in the coverage window
  were restated by later filings, all exactly by the split ratio (EPS re-rounded to cents,
  e.g. FY2023 diluted EPS 12.03 became 1.20, not 1.203).
- **Q4 diluted shares** are not tagged; Q4 = 4 x FY - 3 x 9M, both split-adjusted,
  tagged [derived]. Matches the hand-pulled values for all five Q4s.
- **Q4 EPS** is not tagged either; it is derived as Q4 net income / Q4 derived diluted
  shares and tagged [derived]. The eps_rebuild check only runs on filed EPS.
- **Capex** is `PaymentsToAcquirePropertyPlantAndEquipment` (override in company.yaml).
- **Debt.** `LongTermDebtNoncurrent` + `ShortTermBorrowings` (Netflix tags the current
  portion as short-term borrowings). `LongTermDebt` stops in 2021.
- **Cover-page shares** (`dei:EntityCommonStockSharesOutstanding`) are taken from the same
  filing that first reported the quarter, and split-adjusted by that filing's date.
- **Second split.** 7-for-1, paid as a stock dividend on 2015-07-14 (8-K
  0001065280-15-000027). History now starts in FY2015 for the 10-year charts, so both splits
  are in range; every share fact restated across either one matches original x ratio.
- **Expense reclassifications, 2016-2018.** Later filings moved amounts between cost of
  revenue, marketing, technology and development, and G&A, mostly for 2016-2018 (49 restatement
  flags). The latest 3-month values are used and sum to the latest fiscal-year values. Q4
  2016 and Q4 2017 cost of revenue, marketing and G&A are flagged by de-cumulation because
  the 9-month values were never restated; see docs/CHECKS.md. Consequence for the
  Financials "Costs and expenses" chart (2026-12-04): its total is revenue - operating
  income, and in 11 quarters (2015Q4, 2016Q1-Q4, 2017Q1-Q4, 2018Q4, 2019Q4) the four
  stacked lines differ from it, by -$127.9M (2019Q4) to +$80.8M (2015Q4); from 2020Q1 they
  match. Shown as is; not reconciled (the card's note was removed at Lue's request).
- **Buybacks** are missing (not zero) in quarters with no repurchase line: Q1 2021 and some
  quarters of 2019-2020. Their quarter_sum checks are flagged as not checked.
- **No dividends**: neither dividend tag exists, so the dividend chart is empty.
- **EBITDA** = operating income + `DepreciationDepletionAndAmortization` (property,
  equipment and intangibles). Content amortization is an operating cost for Netflix and is
  not added back, which is the usual convention for this company.
- **Company-reported FCF** (Q1 2025 to Q1 2026 shareholder letter, 8-K
  0001065280-26-000137 Ex. 99.1) equals OCF - capex to the million.

## SNPS

- **Software Integrity sold; continuing operations.** The Q2 FY2024 10-Q (filed 2024-05-24)
  is the first filing that restates earlier periods as continuing operations. FY2017-FY2021
  and the FY2022 quarters exist only as first filed (including SIG); FY2022 annual and
  FY2023 on are restated (decision 99). The FY2024 10-K (0000883241-24-000024) Note 3
  states SIG revenue of $465,828,000 for FY2022 and $524,605,000 for FY2023; the
  `restatement_bridge` check ties both to first-filed minus restated revenue exactly.
- **What the restatement changes.** FY2022 revenue is the restated $4,615,714,000 while its
  quarters remain first filed, so `quarter_sum` flags 2022FY "basis break" for every
  additive metric instead of comparing. FY2023 revenue is the restated $5,318,014,000 and
  its quarters are restated: 2023Q1 = restated H1 - restated Q2 = $1,233,497,000; 2023Q4 =
  FY - 9M = $1,467,383,000. The cash flow statement was never
  restated, so its 2023Q1-Q2 lines are as first filed (decision 313).
- **TTM gap.** TTM 2023Q1-Q3 is NULL "basis break": each window mixes first-filed 2022
  quarters with restated 2023 quarters. The site line has a three-quarter gap; the dashed
  marker at 2023Q4 is the first TTM wholly on the new basis.
- **Ansys.** Closed 2025-07-17 (8-K), inside FY2025 Q3. Footprint: none through 2025Q2,
  partial 2025Q3, full from 2025Q4. YoY is blank from 2025Q3 through 2026Q3 because the
  year-earlier period is on the other side of the close; it returns at 2026Q4 (against
  2025Q4, both full).
- 71 distinct restated facts (73 rows: one NULL-start instant fact is duplicated, see
  the note above); check 525 pass, 5 fail (the known $1k decumulation roundings), 128
  flag.

## Phase 5: EDGAR filings

- **Submissions API** (`data.sec.gov/submissions/CIK##########.json`): the `recent` block
  holds about the last 1,000 filings (NFLX: back to August 2023), enough for three years of
  Form 4s. Older filings are in paged files listed under `filings.files`; not read.
- **Form 4 primary documents** are listed with their XSL rendering path
  (`xslF345X06/wk-form4_...xml`). The filed XML is the same file name at the filing root.
- **Form 4 share basis**: shares and prices are as of the trade date. NFLX trades before the
  2025-11-14 split are on the old basis ($1,088.22 a share on 2025-11-04); the terminal
  applies the company.yaml split on read (trade date on or before the effective date).
- **10b5-1**: newer Form 4s (schema X0609) carry `aff10b5One`; older ones say so in a
  footnote. Both are read.
- **One filing, many lines**: a sale under a plan usually comes with option exercises (M)
  and tax withholding (F) in the same filing; only P and S count as open-market trades.
- **Agents**: some NFLX Form 4s are filed by agents (accession prefixes 0001104659,
  0001583109, 0001193119), not the company. They are in the issuer's index all the same.
- **Headcount** is not tagged in XBRL; it is the sentence "As of December 31, 2025, we had
  approximately 16,000 full-time employees." in the 10-K (Item 1, human capital).
- **SIC 7841** "Services-Video Tape Rental" is EDGAR's industry code for Netflix, unchanged
  since the DVD era. Shown as filed.
- **CEO**: Netflix has co-CEOs; both file Form 4s as "Co-CEO".

## Phase 6: filing archive and operating KPIs

- **Submissions pages.** The submissions API's `recent` block holds about 1,000 filings; for
  NFLX that reaches back only to mid-2023 because of Form 4 volume. Older filings are in
  `CIK..-submissions-00N.json` pages listed under `filings.files`; they cover closed date
  ranges and are cached forever.
- **Instance documents.** Inline XBRL filings (mid-2019 on) have `<name>_htm.xml`; older
  ones `nflx-YYYYMMDD.xml`. Contexts in newer files use the default namespace; the reader is
  namespace-aware and maps any `fasb.org/us-gaap/<year>` to `us-gaap` (same for srt, dei).
- **Typed dimensions.** Netflix tags the split of content obligations with a typed member
  (`StatementOfFinancialPositionLocationBalanceAxis` = `nflx:ContentLiabilitiesCurrent`);
  the reader keeps typed members as dimensions, so the total (no dimension) is not confused
  with its parts.
- **Rounded repeats.** The same fact can appear twice, once rounded (decimals -8, e.g. 25.2B
  in the narrative) and once exact (decimals -3, 25,222.8M in the table); the most precise
  is used.
- **Region revenue** is `us-gaap:Revenues` with `srt:StatementGeographicalAxis` (UCAN
  `nflx:UnitedStatesAndCanadaMember`, EMEA `us-gaap:EMEAMember` or the srt member in other
  years, `srt:LatinAmericaMember`, `srt:AsiaPacificMember`), alongside
  `srt:ProductOrServiceAxis = nflx:StreamingMember`. Before 2020 Netflix reported Domestic
  and International streaming segments instead, so regions start with the 2019 10-K.
- **Content cash flows** (additions, change in liabilities) are reported year-to-date in
  10-Qs and for the full year in the 10-K, so quarters are YTD differences (basis
  `ytd_diff`); the fourth quarter is the year minus nine months.
- **Paid memberships** are `nflx:NumberOfPaidMemberships` by region (unit `membership`),
  2019 10-K through the 2024 10-K. Netflix stopped reporting them each quarter in 2025.
- **Qualtrim definitions** (cross-check of 2026-12-04): its "Netflix Content Budget" is
  additions to content assets; "EBITDA" adds back content amortization and keeps
  non-operating items; "Debt" is long-term debt only; "Shares Outstanding" is diluted
  weighted average, with the full-year average shown for Q4; "Total Subscribers" repeats
  301.63M for 2025 Q1 to Q3 and shows the rounded 325M for Q4 2025; "Cash" is cash and
  cash equivalents plus short-term investments (2025Q3 is still about 0.05B above that).

## Income tax and the effective tax rate

- `IncomeTaxExpenseBenefit` (all years) and pre-tax income: `IncomeLossFromContinuing
  OperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest` from 2019, the
  `...MinorityInterestAndIncomeLossFromEquityMethodInvestments` concept before.
- NFLX states its effective rate in every filing (`EffectiveIncomeTaxRateContinuingOperations`,
  whole percents in 10-Qs, 0.1% in 10-Ks); ours ties to it in all 47 periods.
- **2017 Q4 mis-tag**: the 2017 10-K (and the 10-K/A) tag 79,100,000 as Q4 income tax
  (context FD2017Q4QTD, decimals -5). It is the Tax Act charge from the text ("recorded
  $79.1 million as additional income tax expense in the fourth quarter of 2017"), not the
  quarter's total. Excluded in company.yaml; Q4 = FY (73,608) - 9M (19,421) = (54,187)
  thousand. That quarter's effective rate is then -41% (a benefit quarter), so its
  after-tax SBC is larger than SBC; no recent quarter is affected.

## Daily prices: Tiingo vs MarketWatch (NFLX, 2019-01-02 to 2026-12-03, checked 2026-12-04)

- **Tiingo** raw bars carry high, low and volume (the cache had them all along; the
  `prices` table now stores them). Raw prices keep sub-cent prints (e.g. high 1229.9499 on
  2025-09-19).
- **MarketWatch "Download Data" CSVs** are split-adjusted to today's basis (prices and
  volume), shown to the cent. It rounds the raw print to the cent before adjusting, so
  Tiingo 1229.9499 / 10 = 122.995 shows as 123.00 (0.00501 off): 1 open and 4 highs differ
  by under a cent for this reason.
- MarketWatch writes a **placeholder row on 2024-01-01** (market closed): volume 0, all four
  prices = the prior close. Listed by the check, not compared.
- **Real disagreements** (unresolved; need a third source): low on 2019-07-10 (MarketWatch
  37.74 vs Tiingo 36.268), low on 2019-10-11 (27.59 vs 28.234), close on 2019-05-28 (35.48 vs
  35.506).
- **Volume**: 1934 of 1992 sessions agree within 0.5%; the rest differ by up to ~13%
  (e.g. 2020-01-21: 143.5M vs 127.1M). Vendors count consolidated volume differently;
  report only.

## SNPS: Qualtrim and the capex vintage (2026-12-07)

- Qualtrim joins Synopsys's first-filed and restated figures in FY2023 (Q1 as first filed,
  incl. Software Integrity; Q4 = first-filed year minus restated nine months). The terminal
  keeps them apart (decision 99); compare FY2023 only on one basis.
- FY2024 capex: $123,161k in the FY2024 10-K, $139.5M in the FY2025 10-K (latest, used);
  Q4 FY2024 capex is therefore $20.7M, not $4.4M. The filings do not explain the change.
- Q1 FY2019 diluted EPS is $1.01 as filed (twice); Qualtrim shows $0.82.

## CDNS (2026-12-08)

- Fiscal years: 52/53 weeks ending the Saturday nearest Dec 31 through FY2021 (FY2020 ended
  Jan 2, 2021; FY2021 Jan 1, 2022), calendar quarters from FY2022 (decision 101).
- Q4 2025 revenue: FY2025 $5,296.8M (10-K) minus nine months = $1,440.2M (the report
  derived ~$1,437M from the guide's growth rate; Qualtrim $1,440.1M).
- Amortization of acquired intangibles = the operating-expense tag + the cost-of-revenue tag
  (decision 102); the latter is not tagged in the 2017 to Q2 2018 10-Qs (blank).
- FY2024 G&A restated in the FY2025 10-K: $282.3M -> $274.0M (latest used).
- Cost of revenue: no total line or tag. It is the sum of `CostOfGoodsAndServicesSold` over
  its product/service members (product and maintenance + services), which equals Item 7's
  "Total cost of revenue" (FY2025 $722.3M). The 2016 to Q2 2017 10-Qs have no such tag
  (blank).
- Buybacks: the cash-flow line; Qualtrim's FY2017-FY2024 buybacks mix in tax withholding on
  vesting in some years (crosscheck file).
- The revolver ($150M drawn at Sept 30, 2026) is tagged LinesOfCreditCurrent and is not in
  short- or long-term debt.
- Cadence states no per-item tax on its non-GAAP adjustments, only one "income tax effect"
  line (it taxes non-GAAP income at 16.5%); one-offs are taxed at 16.5% each.

## BN (2026-12-12)

- Filings: 40-F each year (IFRS, US$) under CIK 0001001085; quarters furnished on 6-K; only
  the half-year 6-K carries XBRL (six months and three months to June 30, diluted EPS among
  them; decision 118). From Dec 1, 2026 the parent is Brookfield Corporation Ltd. (Bermuda, CIK
  0002161815), which is to file 10-K / 10-Q from fiscal 2026 and use US GAAP from Q1 2027.
- (Dec 21) The new parent's 6-K covers tick Form 20-F, not 10-K, and its F-3ASR treats the
  old 40-F filer as its predecessor; its companyfacts hold no financials yet. It is read
  through `fact_ciks` (IFRS and cover facts only; decision 270).
- The 2019 40-F tags 2018's EPS-note figures on 2017's dates ($3,328M profit, 977.4M shares;
  the 2018 40-F's 2017 column is $1,317M and 980.0M). 2017 is kept as first filed.
- History from 2016 (decision 270): 2016-22 are 40-F years; the half-year 6-K XBRL adds Q1
  and Q2 for 2017-22. Equity before 2023 is tagged only with a dimension, and 2016 diluted
  shares are untagged (blank).
- (Dec 25) Distributable earnings are one basis from 2023Q1. The Q1 2026 revision (FFO from direct
  investments) changed only lines above DE: every 2025 DE line is the same in the 2025 and 2026
  releases. Quarters come from the next year's prior-year column where there is one.
- (Dec 25) Line meanings: net income is "Net income available to shareholders", after preferred
  dividends. Cost of revenue is "Direct costs", which holds wages, overhead and, since the 2021 40-F,
  depreciation (2020: $47,386M first filed, $53,177M refiled), so it starts in 2020. Dividends are common
  only. Stock pay is the equity-based add-back in the DE reconciliation, BN's share; the notes give
  only the year ($120M settled in shares for 2025). Debt is corporate borrowings.
- Diluted EPS divides profit attributable to ordinary equity holders
  (`ProfitLossAttributableToOrdinaryEquityHoldersOfParentEntity`): H1 2023 $119M against
  $189M attributable to shareholders, the gap being preferred share dividends (decision 118).
- Q4 2025 is read from the Q4 2025 release ($0.63 a share); the 2026 releases' LTM columns agree.
- Diluted EPS (IFRS) is small and erratic beside DE ($0.54 vs $0.64 DE before realizations in
  Q3 2026, $0.03 vs $0.59 in Q1); Qualtrim's quarterly net income differs slightly from the
  releases for Q2 and Q3 2026.
- Split: 3-for-2, record Oct 3, 2025, post-split from Oct 10, 2025. Dividend $0.07 a quarter
  after the split ($0.09 before, as Qualtrim lists it).


## CNSWF: Constellation Software (2026-12-12)

- Not an SEC filer: TSX (CSU) and SEDAR+ only; CNSWF is the US OTC line. IFRS, US$ millions.
  Every figure is typed from Constellation's quarterly and annual results releases
  (mfn.se and GlobeNewswire copies; the statements in them are the ones filed on SEDAR+).
- Income statement by nature: no operating income, no cost of revenue, so operating margin
  and gross margin stay blank. Pretax income, net income to owners and EPS are printed.
- EPS is printed once, "basic and diluted". Shares: 21,191,530 in every period
  (Constellation's Q3 2021 statements, notes 12 and 14; every release since: "There was no
  change in the number of shares outstanding"). EPS x shares ties to net income to owners
  within its rounding: net income in whole millions moves EPS by up to $0.024 (decision 160).
- Equity to owners is not printed: capital stock + AOCI + retained earnings, within US$2M of
  total equity less non-controlling interests (rounding).
- The IRGA/TSS membership liability: inside "debt with recourse" in the 2025 and earlier
  releases, its own line from the 2026 releases (decision 122). Its revaluation is a non-cash
  income-statement line every quarter (Q1 2026 a US$76M credit; 2025 a US$440M charge).
- Cash is "Cash"; restricted cash is a separate line (US$299M at Sep 30, 2025) and is left
  out.
- Q1 2025 was restated in the Q1 2026 release (Asseco accounted for differently): net income
  to owners US$136M against US$115M first printed, EPS US$6.41 against US$5.44. The Q2 2025
  release's six months already used the restated figure. The Mar 31, 2025 balance sheet was
  not reprinted and stays as first filed. Q3 2025 carries a US$260M charge on revaluing that
  investment to cost.
- Dec 31 balances are revised by a few million in later releases (Dec 31, 2025 total assets:
  16,171 in the FY2025 release, 16,167 in Q1 2026, 16,171 in Q2, 16,173 in Q3); the latest
  is used.
- Revenue lines and other quarter figures are each rounded to the million: quarters add to
  the year to date within US$2M (2024: 2,353 + 2,468 = 4,821 against 4,822 for six months).
- FCFA2S (free cash flow available to shareholders) is Constellation's own measure, after
  interest, leases and payments to the IRGA/TSS holders; the terminal's FCF (operating cash
  flow less capex) is higher.
- Prices: the TSX line is in C$ (C$3,070.00 on Dec 9, 2026, mfn.se); the terminal reads the
  US$ OTC line from Tiingo (Lue's Mac run, Dec 12: 740 daily bars from 2024-01-02, close
  $2,074.92 on Dec 11).

## V (2026-12-12)

- Share classes: class A (traded), B-1, B-2, B-3 and C common. The B classes convert into
  class A at rates that fall as U.S. covered litigation is paid from the escrow; C (and the
  former series A/B/C preferred) at rates tied to Visa Europe's retrospective responsibility
  plan. Diluted EPS and diluted shares are tagged only for class A (as converted), FY2016 Q1
  to FY2026; the cover page lists every class apart (FY2026 10-K: class A 1,724,473,215;
  B-1 2,180,148; B-2 486,669; B-3 60,589,871; C 9,080,220). Decision 117.
- Fiscal year ends September 30: FY2026 Q1 is Oct-Dec 2025.
- Non-GAAP: Visa adds back litigation provisions, equity-investment marks (from FY2019),
  acquisition-related costs, acquired-intangible amortization and discrete items, and keeps
  stock pay as a cost. The FY2018 releases' reconciliation tables are images; the FY2018
  10-K table and the FY2020 10-K's recast (which added FY2018 equity gains of $98M, no
  quarterly split) are used. FY2018 non-GAAP tax rate: 20.0% as first stated, 20.3% recast.
- The Q1-Q3 FY2019 10-Qs have no non-GAAP table; FY2019 quarters come from the FY2020 10-Qs'
  prior-year columns and Q4 from the FY2020 10-K less nine months.
- AmortizationOfIntangibleAssets is the intangible note's finite-lived amortization ($105M
  FY2026); the release's acquired-intangible amortization ($229M pre-tax, $163M after tax)
  also counts acquired technology, carried in property, equipment and technology (05).
- Revenue lines: one tag per line with no dimension through FY2017 Q3 (v:ServiceFees,
  v:DataProcessingFees, v:InternationalTransactionRevenues, us-gaap:OtherSalesRevenueNet,
  v:ClientIncentives as a positive number; v:OtherRevenueNet in the 10-Ks); us-gaap:Revenues
  by ProductOrServiceAxis member from the FY2017 10-K; RevenueFromContractWithCustomer
  ExcludingAssessedTax from Q1 FY2019, with client incentives negative. ASC 606 adopted
  Oct 1, 2018, modified retrospective.

## ROAD (2026-12-12)

- Two share classes (Class A listed, Class B not): the cover page counts each class and
  tags no total, so market cap uses diluted shares (decision 117). FY2026 diluted 56.25M vs
  57.38M outstanding at Sep 30, 2026: market cap about 2% low.
- Backlog vs remaining performance obligations: ROAD's stated project backlog ($3.29B at Sep
  30, 2026) counts awarded work not yet under contract; the filed RPO ($2.7B) does not. The
  releases round backlog to two decimals in billions, sometimes one ("$3.0 billion at
  September 30, 2025" in the Q1 FY2026 release, "$3.03 billion" in the Q4 FY2025 release).
- AmortizationOfIntangibleAssets is acquired intangibles only and tagged for fiscal years
  only, so owner_eps_full has its add-back in years, not quarters.
- Financing fees for the Lone Star acquisition sit in interest expense; ROAD reconciles them
  per quarter except Q2 FY2025 (adjusted EBITDA only), so Q4 FY2025 is derived from the year.
- Capex is gross purchases of property, plant and equipment; ROAD also sells used equipment
  (proceeds not netted), so FCF here is lower than a net-capex FCF.
- Pretax income is the tagged "income before taxes and earnings from investment in joint
  venture" plus the JV earnings, the base of ROAD's stated effective rate (decision 138):
  Oct-Dec 2018 $1,651K / ($6,499K + $306K) = 24.3% stated. The JV earnings are tagged in
  every period ($1.3M FY2019, then near zero from FY2021); the inclusive concept is tagged
  only for quarters Oct 2021 to Jun 2024 and fills the sum's gaps (no JV quarter for
  Oct-Dec 2022, no pretax-line quarters in FY2023).
- Depreciation (us-gaap:Depreciation) is filed in tenths of a million, everything else in
  thousands: Apr-Jun 2019 is tagged $7.8M, nine months less six months is $7.9M.
  rounding_tolerances.depreciation unit_usd $0.1M (decision 119).
- Release exhibits: ROAD's own filings name the release "exhibit991_earnings....htm"
  (2021-2026); earlier and some later 8-Ks were filed by a print house ("d...dex991.htm").
  Both are archived now (decision 139). Backlog wording is the same in 2021 ("Project
  backlog was $966.2 million at September 30, 2021", 8-K 0001718227-21-000105) as in 2025-26.
- (Dec 25, decision 314) Depreciation and amortization is the cash flow line under ROAD's own tag; the us-gaap tag holds the
  property note's rounded depreciation. Stock pay is the note's total, with the employee purchase plan. Jul-Sep 2023
  pretax income is typed from the Q4 FY2023 release.
- The 10-Ks tag the private and public shares of revenue the wrong way round (FY2026: private 64.5% tagged, 35.5% printed);
  the 10-Qs are right. Fourth quarters are typed from the printed tables.

## AVGO (2026-12-12)

- Two registrants: Broadcom Inc. (CIK 0001730168) from its April 2018 redomiciliation; before
  that Broadcom Limited (CIK 0001649338). companyfacts for 0001730168 carry the FY2017
  comparatives, so coverage starts 2017Q1 with no second CIK.
- (Dec 21, decision 270) Broadcom Limited's facts are now read through `fact_ciks`, so
  coverage starts 2016Q1 (its 8-K12B 0001193125-16-446865: "Holdco is the successor issuer
  to Avago and to Broadcom"). It tagged `AmortizationOfIntangibleAssets` for the
  operating-expense line only (the cost line is `CostOfGoodsSoldAmortization`), so FY2016
  Q1-Q4 and FY2017 Q1-Q3 amortization are excluded (blank). Its FY2016 diluted count
  includes the partnership units (-$1,861M / 383M = -$4.86), so Q2 and 9M FY2016 diluted
  shares are excluded. Q3/Q4 FY2016 dividends read `DividendsCommonStockCash` (common only).
- Net income: NetIncomeLoss through FY2024 (to Nov 3, 2024), then ProfitLoss only; FY2024 both
  $5,895M. Before FY2019 ProfitLoss includes the noncontrolling interest (FY2018 $12,610M vs
  $12,259M to Broadcom), so NetIncomeLoss is listed first.
- Equity: StockholdersEquity ends Nov 2019; the noncontrolling-interest total follows.
  Dividends: preferred dividends were paid Sept 2019 to Sept 2022 (8.00% mandatory
  convertible), so PaymentsOfDividendsCommonStock first (FY2020 $5,235M common of $5,534M).
- Ten-for-one split effective July 12, 2024 (8-K 0001730168-24-000095).
- Rounding: every USD fact in the Q3 FY2026 10-Q instance is a whole million (807 facts), so
  the default tolerance is unit_usd $1M (decision 119, as for META): sums of filed lines can be
  $1M off.
- One-offs: every quarter FY2017-FY2026 (40) has its GAAP-to-non-GAAP reconciliation from the
  release in adjustments.yaml (183 items). The item sums plus GAAP net income equal the
  release's non-GAAP net income in all 40 quarters. Amortization and SBC are not one-offs.
  Discrete tax items are after tax with no pretax amount (AAPL State Aid precedent): the TCJA
  (FY2018, three quarters, Q2 and Q4 derived from the cumulative figures), the
  redomiciliation benefit (Q2 FY2018), the IP-transfer tax charge (Q3 FY2024, $4.5B) and a
  statute-of-limitations release (Q4 FY2025, $2.1B).
- Non-GAAP tax rate per year (company.yaml) = the year's non-GAAP provision / non-GAAP pretax
  income from the Q4 release, used for after-tax amortization. 16% for FY2026.
- Segments: Semiconductor solutions and Infrastructure software from the FY2019 10-K (the CA
  acquisition); FY2018 10-Qs used four older segments. AI revenue is not tagged: it is read
  from each release's CEO quote from Q1 FY2025 (Q4 FY2025 states growth, not dollars).
- Remaining performance obligations jump from $45.0B (Q1 FY2026) to $164.6B (Q2 FY2026) with
  a long-term custom AI accelerator contract.
- Mac run fixes (Dec 12): FY2017 keeps its first-filed operating lines (ASU 2017-07 restated
  the year in the FY2019 10-K, never its quarters; decision 151); Q2 FY2018 amortization is the
  re-filed half year less Q1 ($836M; the first-filed $67M was the operating-expense part only);
  Q4 FY2017 diluted shares stay blank (the nine months count the exchangeable partnership
  units, the year does not); diluted EPS checks divide the basic figure to common while the
  preferred was anti-dilutive (decision 150); FY2023 buyback shares allow 10M for the two
  pre-split quarters filed in whole millions.

## ISRG (2026-12-12)

- Revenue by category: Intuitive's member is `isrg:InstrumentsandAccessoriesMember` (lowercase
  "and"), with `isrg:SystemsMember` and `isrg:ServicesMember`; not in the 2017 schema, so the
  split starts with ASC 606 (2018). Geography uses the standard Domestic / Foreign members.
- ASC 606 on the full retrospective method: the 2018 10-K restates FY2016 (revenue $2,706.5M
  vs $2,704.4M first filed) but no 2016 quarter, and the 2018 10-Qs restate 2017's quarters.
  History starts in 2017 (decision 153). Cost of revenue moved from CostOfRevenue to
  CostOfGoodsAndServicesSold in the Q3 2018 10-Q, and only the new tag carries Q3, nine
  months and FY2017 as restated.
- The FY2021 10-K (filed Feb 3, 2022, after the Oct 2021 3-for-1 split) repeats 2020's
  quarterly diluted EPS as first filed ($2.62, $0.57, $2.60, $3.02) beside a split-adjusted
  FY2020 ($2.94). Decision 152: an unchanged repeat keeps its first filing's share basis.
- The releases' "intangible asset charges" include in-process R&D and similar charges; for
  2017-2021 they exceed AmortizationOfIntangibleAssets as tagged (2019Q1 $30.2M vs $10.0M).
- The release reconciliation carries one tax line at ISRG's calculated non-GAAP rate (2016:
  one line for all tax effects); quarter-implied rates swing 13-48%.
- Procedures, placements and installed base are release text only. Wording changed: systems
  "shipped" to 2021 and "placed" from 2022; lease placements include usage-based
  arrangements in 2018-2021; installed base not stated in 2016 releases; Ion and da Vinci
  procedures stated apart from Q3 2025.
- The 2026Q3 $450M antitrust settlement sits in SG&A; the release states it after tax
  ($347M). IEEPA tariff refunds (2026Q2-Q3) reduce cost of revenue and stay in ISRG's non-GAAP.
## SPGI (2026-12-12)

- Mobility was spun off July 1, 2026 and is discontinued operations from the Q3 2026 10-Q, which restates
  only the three- and nine-month comparatives. The 8-K/A of July 6, 2026 prints 2025 by quarter and 2026Q1 without
  it, so the income statement is without Mobility from 2025Q1 (since Dec 25, 2026; decision 322). Net income,
  cash flow, and 2024 and before are the whole company's.
- Segment recast in the same 10-Q: 451 Research and Maritime & Trade moved from Market
  Intelligence to Energy, some Credit Analytics costs to Ratings; Q3 2025 operating profit
  Ratings $819M -> $818M, Indices $317M -> $313M. Commodity Insights was renamed Energy in
  the FY2025 10-K (member spgi:EnergySegmentMember from Dec 2025; CommodityInsights before,
  Platts before 2022).
- ASU 2023-07 (FY2024 10-K, 2025 10-Qs): segment revenue tagged OperatingSegmentsMember is
  revenue from outside customers, and ReportableLegalEntitiesMember the gross figure the
  releases show; before, OperatingSegmentsMember was the gross figure. Revenue by type within
  a segment is gross in both. kpis.yaml uses the revenue types only.
- Intersegment revenue (~$55M a quarter in 2026) is mostly Ratings' royalty from Market
  Intelligence for ratings data, booked as Ratings non-transaction revenue; the consolidated
  non-transaction line is net of all eliminations.
- Releases: adjusted EPS excludes deal-related amortization (since at least 2017) and the
  "non-GAAP adjustments"; stock pay stays in. 2022Q1-2023Q4 releases print pro forma figures
  for IHS Markit beside the GAAP ones; Q2 2026 printed only pro forma (Mobility out). OSTTRA
  (50% with CME, sold Oct 2025) was equity income inside operating profit.
- XBRL slips (decision 155): buybacks bought late in a quarter and settled in the next are
  tagged as the earlier quarter's cash (Q3 2018 $6M, Q4 2019 $3M, the latter also as 3.0M
  shares); the Q2 and Q3 2021 10-Qs tag the 2021 year-to-date tax rate on the 2020 quarter;
  operating-related expenses for Q1 2019 moved $7M from selling and general in the Q2 2019
  six months. Buyback share counts are filed in tenths of a million.

## Qualtrim cross-check, all companies (2026-12-12)

Read in Lue's Chrome from the chart data Qualtrim's page loads, compared with SEC companyfacts
(earliest-filed figures), the published Dec 11 data and Lue's Dec 12 run output. Qualtrim
keeps a company's first-filed numbers in most places but not all; the differences found:

- Recasts. Qualtrim keeps first-filed cash flows for V (the FY2019 filings recast FY2017-FY2018
  operating cash flow: FY2017 $9,208M to $9,317M, FY2018 $12,713M to $12,941M) while the
  terminal has the recast; for META it shows 2016 as recast in 2017 (ASU 2016-09) while the
  terminal keeps 2016 as first filed.
- Capex. MA: Qualtrim also takes out capitalized software in 2018-2022 and 2026Q3; the terminal
  never does (05). META: Meta restated FY2020, FY2022 and H1 2023 capex later; since
  December 25, 2026 every quarter is net of equipment sold (12).
- EBITDA. Qualtrim's EBITDA is not operating income plus D&A for MA or V (MA differs in both
  directions nearly every quarter; V's 2016Q3 is $673M); stored as a definition for MA, not
  stored for V.
- Qualtrim slips: V SBC 2023Q2-Q3 (214 and 184; the 10-Qs say 223 and 191, which Qualtrim
  shows again for 2025Q3-Q4); MA SBC 2016Q1-Q3 (10/31/25 against 32/42/36); SNPS EPS 2019Q1.
- Cash. Qualtrim's cash includes investment securities for V (not stored).
- TSM: the reading file holds Qualtrim's figures turned back into NT$ (above).


## Qualtrim cross-check, Dec 12 additions (2026-12-13)

Read in Lue's Chrome from the chart data Qualtrim's company page loads (quarters from the Dec
2019 quarter, fiscal labels per company.yaml). US$ filers were checked here against Lue's
Dec 12 Mac run (FCF and SBC; revenue, net income, EPS, buybacks and dividends are left to
`terminal verify`); foreign filers against the typed `filed_quarters.yaml`, in their own
currency (Qualtrim's `meta.original` series). Reading files: SPGI, ROAD, AVGO, ISRG, WM,
MLM, BRK-B, INTC, QCOM, CEG, AXON, CNSWF (`crosscheck/qualtrim-2026-12-13.yaml`).

- Match: AVGO, AXON and QCOM FCF and SBC every quarter (QCOM bar one Qualtrim slip); SPGI,
  WM, MLM FCF every quarter the terminal has; CEG FCF 2023Q1-2026Q2.
- Qualtrim slips, left out of the files: ROAD EPS 2024Q4 (-75 cents beside +$29.3M net
  income); WM SBC 2025Q2-Q4 and 2026Q2 (-100, 0, 0, -52); QCOM SBC 2026Q4 (-15); SPGI SBC
  2026Q2-Q3 (0, a blank); CNSWF EPS 2025Q1 (544 cents; its own net income gives $6.42);
  BRK-B SBC 2023Q3 (1,392; Berkshire reports none).
- Unsettled small differences, stored as definitions: ISRG FCF 2021Q4-2022Q1 ($13.8M and
  $1.4M), BRK-B FCF 2022Q4 ($110M), ROAD SBC 2024Q4, 2025Q3-Q4 (under $1.1M), INTC FCF
  2020Q4-2021Q4 (the quarters of capex for the NAND business Intel was selling).
- Conversion artifacts: Qualtrim's native series are not always the filed figures. Each of
  these quarters is off by one factor on every line, which points to a currency conversion
  on Qualtrim's side, not a different filing: TCEHY revenue and profit 2025Q3 (0.52% low),
  2025Q4 (1.4%) and 2026Q1 (0.6%); CNSWF 2026Q1 (1.4%, though Constellation reports in US$);
  SAFRY H1 2026 (revenue, profit, dividends and buybacks all 2.0% high) and H2 2025 (revenue
  and profit 0.75% low).
  With TSM's flat-rate history, this is why ASML, GFL, TCEHY and SAFRY have no reading file yet (one in the filing currency
  now works: `quarters_reported_currency`).
- ASML (native EUR, 2023Q1-2026Q3): revenue, net income, EPS, dividends and buybacks match
  every quarter; FCF is EUR7-25M apart in nine quarters (cause not settled); SBC: Qualtrim
  shows 35 vs 49 in 2025Q2 and 0 (a blank) in 2026Q2-Q3.
- TCEHY: SBC differs in six quarters (2023Q1 Qualtrim 7,313 vs 5,844): the terminal types the
  operating-profit row of Tencent's non-IFRS reconciliation; Qualtrim's line is likely
  wider. Qualtrim's 2026Q3 FCF of RMB-67.9B follows the capex jump in the release.
- CNSWF: revenue and net income match (2024Q1-2026Q2); Qualtrim's FCF is $12-103M below
  operating cash flow less capex in most quarters (likely lease or interest payments too).
- SAFRY: Qualtrim has half years; FY2024 and H1 2025 match the typed figures (FCF there
  is operating cash flow less PP&E only in H1 2025, so Qualtrim mixes definitions).
- GFL: the terminal has no quarters (40-F years only), so nothing quarterly to compare.
- Qualtrim KPI charts with no terminal chart: SPGI ratings billed issuance and ETF assets;
  ASML sales by technology and by region (kpis.yaml lists them as not built); INTC Foundry
  external vs total revenue. ROAD, WM, MLM, QCOM, CEG, AXON, GFL, TCEHY, CNSWF and SAFRY
  have no KPI charts on Qualtrim.

### Verify on Lue's Mac (Dec 13): the `differs` flags sorted

Lue's run (verify 0 fails for all 12) left 77 `differs` lines. Each was checked against SEC
companyfacts in Lue's Chrome (Dec 13) where the filings decide it:

- Terminal fixes. AVGO Q4 diluted EPS while the preferred was outstanding: no Q4 EPS is
  filed, and the fallback divided net income, not net income to common (Q4 FY2021 $1,989M
  against $1,914M; decision 205); Q4 FY2022 diluted shares and EPS are now blank, since the
  nine months count the preferred as converted and the year does not (435M vs 423M gave
  387M for Q4). AXON FY2021 and FY2022 were re-filed in the Q3 2024 10-Q with no quarter
  re-filed, so Q4 = re-filed year - first-filed nine months mixed two bases (revenue Q4
  2021 $219.8M, Q4 2022 $333.4M against $217.6M and $336.1M); the years stay as first
  filed for the seven lines the build reads (decision 206).
- Definitions, marked in the files: AVGO and MLM buybacks (Qualtrim adds shares withheld
  for employees' taxes on vesting: AVGO FY2023 Q1 $1,188M + $333M = $1,521M); AVGO
  dividends (Qualtrim adds the preferred dividends, about $75M a quarter).
- Re-filed quarters, terminal on the re-filed basis (values left out): MLM revenue 2024Q3-
  2025Q2 (Quikrete exchange as discontinued operations); AXON 2023 (FY2024 10-K).
- Qualtrim slips against the filings (left out): SPGI buybacks 2025Q3 (the six months) and
  2025Q4 (the year); BRK-B buybacks 2024Q4 (the year: $2,562M + $356M); INTC buybacks
  2020Q3-Q4 (the whole $10B accelerated repurchase in Q3; the cash flow statements give
  $8,000M and $2,000M); ISRG EPS 2021Q4 (filed $1.03). Not traced, left out: SPGI buybacks
  2024Q4 ($64M over the filed $1,300M), WM buybacks 2019Q4 ($1M), BRK-B revenue 2019Q4
  (appears to include that quarter's investment gains).
- Fourth-quarter EPS with no filed figure (decision 207): ROAD 2025Q4, INTC 2023Q4, QCOM
  2025Q4, CEG 2023Q4 and 2024Q4, AXON 2020Q4 and 2024Q4, CNSWF 2025Q4. The terminal
  divides by 4 x FY - 3 x 9M diluted shares, an estimate that misses by a few cents (INTC's
  nine months were a loss, on basic shares, and its year a profit). Left out of the files.
- CNSWF: EPS 2024Q1 and 2025Q2 are the reports' own figures (Qualtrim divides its own);
  dividends differ by $1M in four quarters (rounding of $1.00 x 21.19M shares).

## SAFRY (2026-12-12)

- Typed from Safran's consolidated (IFRS) statements, not its adjusted figures. The two
  differ by hedge accounting (huge in 2025: IFRS net income EUR7,177M vs adjusted EUR3,174M,
  mostly the mark-to-market of EUR/USD hedges in financial income), Sagem-Snecma and PPA
  amortization; each is a one-off in adjustments.yaml, and the French surtax (2025: EUR377M,
  H1 2026: EUR322M) is a fourth because Lue's owner EPS excludes it.
- Free cash flow is Safran's definition: operating cash flow less PP&E, intangible assets
  and capitalised R&D (FY2025 EUR3,921M, FY2024 EUR3,189M, H1 2026 EUR2,616M; all tie).
- 2024 is a loss year (EUR-667M IFRS): diluted EPS uses the basic share count, typed as
  diluted shares (416,149,530), so EPS rebuilds to EUR-1.60.
- Q3 2026 IFRS revenue EUR8,890M (nine months EUR26,135M) differs from adjusted EUR9,003M
  (EUR26,574M); the adjusted series is what Safran discusses and would feed the charts.

## ASML (2026-12-12)

- SEC companyfacts holds ASML's 20-F years only (us-gaap, EUR, FY2016-FY2025); the 6-Ks have
  no XBRL, and the 2026 6-Ks give the statements only as pictures. The quarters are typed
  from the five-quarter "quarterly summary" tables of ASML's US GAAP statements (SEC 6-K
  exhibit for 2023, ASML's PDFs for 2024-2026). 2023, 2024 and 2025 quarters add up to the
  20-F years exactly for every typed flow (tests/test_asml_quarters.py).
- Quarters end on a Sunday (decision 128). Q4 balances come from the 20-F, so a Q4 report
  has no instant block. Vintage: the Q4 2023 document shows Dec 31, 2023 current
  liabilities EUR16,274.8M and equity EUR13,452.3M; companyfacts and the 2024 document show
  16,274.7 and 13,452.4 (the 20-F's figures stand).
- The current portion of long-term debt is inside current liabilities in the quarterly
  summary, so short-term debt is blank in Q1-Q3 and net debt at those quarter ends counts
  the long-term line only (at Q3 2026 EUR1,963.0M). companyfacts has LongTermDebtCurrent at
  each year end (Dec 31, 2025: EUR1,681.9M).
- Dividends: companyfacts has PaymentsOfDividends only to FY2018; the typed quarters use the
  same concept from 2023.
- Q3 2026: "Gain (loss) on equity investments" EUR509.7M (the Mistral AI revaluation, per
  the write-up) inside pre-tax income; one-off in adjustments.yaml, tax nil [est].
- ASML stopped reporting quarterly net bookings after Q4 2025 (EUR13,158M); non-current
  contract liabilities (EUR3,570.3M at Jun 28 to EUR9,300.6M at Sep 27, 2026) are charted
  in their place.
- Short-term investments (EUR4,704.2M at Sep 27, 2026) are not in `cash`: the framework has
  no metric for them. Cash plus short-term investments was EUR12,735.1M.

## KKR (2026-12-12)

- KKR's operating measures (FRE, insurance and Strategic Holdings operating earnings, TOE,
  ANI, per adjusted share, AUM, fee-paying AUM, capital raised and invested, uncalled
  commitments, adjusted shares) are typed from the quarterly releases (8-K Ex. 99.1), which
  print US$ thousands for earnings and US$ millions for AUM and flows. The Q3 2026 10-Q
  segment table (R140) matches the release; its element names were not read.
- Each release's prior-year column is used for 2025 Q1-Q3 (2026 basis). They add to the Q4
  2025 release's full year exactly.
- From Q2 2026 K-Series private-equity performance fees are in fee related performance
  revenues (FRE; ~$220M in Q3 2026, $380M in the nine months); earlier quarters not recast.
- ANI excludes all equity-based compensation (time-based, market-condition and insurance
  awards: $195.6M in Q3 2026, ~$755M LTM in the release's reconciliation) and the Asset
  Management "transaction-related and non-operating items" ($236.4M in Q3 2026).
- Q4 2025 ANI includes a $207M net carried-interest repayment obligation ($0.18 a share).
  Q3 2026 insurance OE includes a $26M actuarial charge (Q3 2025: $41M benefit).
- Share count: the cover count rises 1.45x in 2022Q2 (592.6M to 859.8M) because the May 31,
  2022 Reorganization Mergers turned the KKR Holdings units into 266.8M shares of common
  stock. Earlier per-share figures cover only the public float, not the whole firm.
- KKR files in thousands of dollars: a $1K gap between a tagged quarter and the year-to-date
  difference is rounding (decision 167).

## MLM (2026-12-12)

- Discontinued operations twice over: the businesses sold before 2022 (small, 2022-2023) and,
  from Q3 2025, the Texas cement and ready mixed concrete exchanged with Quikrete (restated
  from Q3 2024 in the 10-Qs and FY2023-FY2024 in the 2025 10-K). Q1 and Q2 2024 were never
  restated. Q1 2026 holds the exchange gain ($1,434M, $23.75 a share).
- The releases give per-share amounts for each adjusted EPS item only from 2026 (and Q3 2025
  as a prior-year column); 2024 and Q4 2025 give one per-share figure for several items, and
  no release gives a tax effect per item. After-tax one-offs are per share x diluted shares.
- Aggregates gross profit per ton is printed through Q2 2026; the Q3 2026 release adds cash
  gross profit per ton. The 2026 figures carry inventory markup charges ($0.84 a ton in Q2).
- The Q3 2026 inventory step-up differs between the release's footnotes ($43M) and its
  adjusted EBITDA reconciliation ($38M); the reconciliation is used.
- MLM changed the precision it files at twice: $ thousands through the Q3 2019 10-Q, $ millions
  to one decimal from the FY2019 10-K through the FY2023 10-K, whole millions from the Q1 2024
  10-Q (statement headers, read Dec 12). Lue's Dec 12 run failed 25 decumulations by exactly
  one such unit; company.yaml `rounding_tolerances.default.unit_usd_from` (decision 168).
- Two-class EPS: unvested awards take a share of earnings (tagged as
  ParticipatingSecurities..., $0.6-2.0M a year 2016-2020, 0 from 2022); the numerator for
  common is an mlm: concept outside companyfacts (decision 169).
- The Q2 2018 10-Q tags the six-month 2017 tax rate (26.5%) on a Jan-Mar 2017 context; Q1
  2017 was 25.6%. Excluded in company.yaml `fact_exclusions`.

## INTC (2026-12-12)

- Fiscal years are 52/53 weeks ending the last Saturday of December (Q1 2016 had 14 weeks,
  per its release). Breaks: Intel Security out Apr 2017, Mobileye in Aug 2017, NAND sold to
  SK hynix Dec 29, 2021 (Intel's 2021 non-GAAP already excluded it), Mobileye IPO Oct 2022
  (minority interest from then), Altera deconsolidated Sep 12, 2025.
- Segments recast in 2018, 2022, 2024 (Intel Foundry split out) and 2025. The Q3 2026 10-Q
  members: `intc:ClientComputingAndPhysicalAIGroupMember` (CCPG), `intc:DatacenterAndAIMember`,
  their parent `intc:ClientComputingGroupDatacenterAndAIAndNetworkAndEdgeMember` (Intel
  Products), `intc:IntelFoundryMember`, `us-gaap:AllOtherSegmentsMember`; the Q1 2026 10-Q
  used `intc:ClientComputingGroupMember` for client, aliased to CCPG in kpis.yaml (assumed
  the same segment renamed; check with `terminal survey INTC --match Client`). Older
  segment names (DCG, NEX, IOTG, PSG, NSG) are not charted.
- The releases' amortization line ("acquisition-related adjustments": 2016Q1 $325M, 2025Q3
  $118M, 2026Q3 $72M) is what owner_eps_full adds back; check that the tagged
  intangible_amortization matches it after `terminal run INTC`.
- Loss quarters: the release uses basic shares for GAAP EPS and diluted for non-GAAP EPS
  where non-GAAP is a profit (2017Q4 GAAP 4,683M shares, non-GAAP 4,790M), so per-share
  ties use net income.
- 2022Q4's reconciliation starts from consolidated net loss (-$661M); net loss attributable
  to Intel was -$664M ($3M minority interest, not adjusted).
- Escrowed Shares: Intel's diluted EPS already takes the mark on the escrowed shares counted
  as dilutive out of net income (Q3 2026: $120M gain, so $3,200M / 5,307M = $0.60; Q3 2025:
  $2M loss added back), stated only in the income statement's footnote 1 (10-Q
  0000050863-26-000191). adjustments.yaml records it as in_diluted_eps_musd, so eps_rebuild
  and owner EPS do not count it twice (decision 156).
- D&A: Intel's DepreciationAndAmortization tag is a narrow note item (FY2016 $294M), not
  total D&A; company.yaml drops it, so D&A = Depreciation + AmortizationOfIntangibleAssets
  in every period (FY2016 $6,266M + $1,524M; decision 157).
- Capex in the cash flow statement ("additions to property, plant and equipment") is gross
  of partner contributions; Intel's "net capital spending" subtracts them (2025: $14.6B
  plus $3.0B partner funding = $17.7B gross per the release). The capex chart uses the
  cash flow line.
- 2026Q1 restructuring and other charges ($4,070M) include the Mobileye goodwill impairment
  (Lue's report); the release shows no separate impairment line, and the minority holders'
  share is in the -$882M NCI line.

## GFL (2026-12-12)

- GFL's 6-K releases carry no XBRL; segment revenue and Adjusted EBITDA, the revenue bridge,
  Adjusted FCF and its reconciliation, Net Leverage and share counts are typed from them (C$).
- Net income from continuing operations differs between the 2025 releases and the 2026
  releases' prior-year columns (Q3 2025 C$108.1M vs C$90.4M; Q2 2025 C$274.2M vs
  C$259.7M). Not used in the KPIs; the 40-F is the filed figure.
- The restated 2024 quarters of Adjusted FCF (16.4 / 111.0 / 105.9 / 281.4) do not add to
  the six-month (129.5), nine-month (235.4) or full-year (611.4) figures in the same
  releases, so the series starts in 2025.
- Capex in the Adjusted FCF reconciliation differs from the cash flow statement in some
  2025 periods (FY C$1,123.3M vs C$1,141.4M).
- Net Leverage is management's: TTM Adjusted EBITDA plus run-rate EBITDA of acquisitions
  (C$730.9M at Sep 30, 2026, after SECURE).
- FY2021 revenue was restated (C$5,525.5M first filed, C$5,136.6M in the 2023 40-F).

## CEG (2026-12-12)

- Spun off from Exelon on Feb 1, 2022; Calpine acquired Jan 7, 2026 (an acquisition break in
  company.yaml). Diluted shares 313M in Q4 2025, 354-360M in 2026.
- Adjusted operating EPS is printed from the 2024 releases (with 2023 prior-year columns);
  the 2022-2023 releases reconcile only to adjusted EBITDA, pre-tax. Each reconciling line
  is printed after tax with its tax effect in a second column. The decommissioning line's
  tax column includes the trust funds' own taxes, so it can be larger than the item.
- The Q4 2025 release prints the acquisition-cost line's tax as ($13) against an after-tax
  add-back of $47M; entered as printed (only the after-tax figure is used).
- Nuclear capacity factor in the releases leaves out Salem and South Texas Project;
  nuclear generation includes them (at ownership). Generation by region is printed only
  from the Q3 2026 release.
- The releases print no free cash flow; "free cash flow before growth" is a guidance
  measure on the slides. Operating cash flow is depressed by the receivables program, whose
  collections (deferred purchase price) are investing cash.
- CEG files in millions: the default $1M rounding tolerance applies.

## QCOM (2026-12-12)

- Fiscal year ends the last Sunday of September (52 or 53 weeks; FY2026 ended Sep 27,
  2026). No stock split since 2004. Qualcomm files in millions: the default $1M rounding
  tolerance applies.
- AmortizationOfIntangibleAssets is tagged for full years only (FY2025 $321M, FY2026
  $423M), so owner_eps_full is blank (decision 142).
- Loss quarters (Q1 FY2018, Q4 FY2018, Q4 FY2025) report basic shares as diluted in GAAP
  EPS (1,477M, 1,417M, 1,078M); the releases' non-GAAP EPS uses diluted shares (1,491M,
  1,429M, 1,085M).
- From FY2026 the releases tax non-GAAP items at a fixed rate (13.5% in Q1, 12.5% after);
  before, each reconciliation printed its items' tax effects.
- Discontinued operations (Veoneer's non-Arriver businesses) sit in the other items column
  from Q4 FY2022 to Q4 FY2024.
- QCT revenue by end market (handsets, automotive, IoT) starts in FY2021, with RFFE as a
  fourth line until FY2022.
- The Q1 FY2019 10-Q revised QTL royalty revenue for Q3 FY2017 to Q4 FY2018 (an
  immaterial error; Note 11 lists "As reported / Adjustment / As revised"): for example Q3
  FY2018 pre-tax income $956M to $934M, Q2 FY2018 $358M to $317M. The build uses the revised
  figures; the Q2 and Q3 FY2018 stated tax rates, never re-filed, describe the first ones
  and are flagged in the tie-out (decision 174).

## AXON (2026-12-12)

- Calendar year. No stock split since 2016. Axon files in thousands (decimals -3): the
  $1K rounding tolerance applies.
- Non-GAAP net income starts in the Q4 2017 release; before that the releases reconcile
  only to adjusted EBITDA, so no one-offs are entered for 2016-2017Q3. The 2017 year column
  carries $290K of deal costs that no quarter shows; it is not entered.
- Axon restated 2023 and Q1 2024 (Q3 2023 GAAP net income $59.4M first released, $61.3M
  later), and later releases recast earlier quarters' tax-effect lines; the files follow
  the latest release that prints each quarter.
- Product lines were renamed over time (TASER, Personal Sensors, Platform Solutions,
  Software & Services from 2024); members before that are to confirm with `terminal
  survey`.
- Tariff refunds in Q2 2026 were $47M, of which $18M relates to 2025 costs.
- The FY2019 10-K tags 2017's net income on a Q4 2017 context; the Q3 2024 10-Q and the
  proxies carry a revised FY2021 net income (-$56.3M) never pushed to the quarters; Q1
  2023's stated tax rate predates the FY2024 10-K's revision (decision 176). Intangible
  amortization is filed to $0.1M (decision 177).
- GFL's diluted EPS divides profit to the parent less preferred share dividends, tagged
  AdjustmentToProfitLossForPreferenceShareDividends (C$92.2M / 80.3M / 50.4M, 2023-2025);
  no numerator for ordinary shareholders is tagged (decision 170).

## Foreign listings deep check (2026-12-14)

Lue's "start deep check" (Dec 14): each foreign listing's figures against its own filings in
its reporting currency. ASML was done on Dec 12. Read in the cloud, from the company's own
statements and releases (WebFetch; the filings' own figures, not an aggregator):

- **TSM** 2026Q3 (TSMC's reviewed consolidated statements, NT$ thousands): revenue, cost of
  revenue, R&D, G&A, marketing, operating income, pre-tax, tax, net income to the parent,
  diluted EPS NT$29.43 and diluted shares 25,931,952K; the Sep 30, 2026 balances (current
  debt 213,198,411K = bonds 208,685,841K + bank loans 4,512,570K); nine-month operating cash
  flow, depreciation and amortization. All match. Issued shares 25,932,370K (capital stock
  note). The cash flow statement also gives share-based compensation (NT$340,324K for the
  nine months), still untyped (05). Market cap now from the diluted count (decision 218).
- **TCEHY** 2026Q3 and 2024Q3 (results releases, RMB millions): every typed income line,
  EPS, capex, SBC and balance match; the 2023Q3 prior-year column (restated) matches too.
  FY2025 and FY2024 profit attributable (224,842 / 194,073) and diluted EPS (24.153 /
  20.486) match the annual results announcement's note 6, which also gives the weighted
  diluted counts (9,244M / 9,408M) the derived ones run 0.7% above (decision 218). Q3 2026
  segment revenue adds to total revenue. Tencent's quarterly releases print no cash flow
  statement, so operating cash flow, D&A, FCF and EBITDA stay blank (05).
  Superseded Dec 25, 2026: the HKEX announcements print all of them, and the share counts (decision 316).
- **SAFRY** H1 2026 and H1 2025 (Safran's H1 2026 release, EUR millions, IFRS): revenue
  17,245 / 14,865, net income group share 1,750 / 5,045, diluted EPS 4.21 / 12.07, cash
  6,507, dividends paid 1,390, capex 980 (750 PP&E + 230 intangible and R&D), FCF 2,616 =
  operating cash flow 3,596 less capex. All match. Q3 2026 IFRS revenue 8,890 = nine months
  26,135 less H1.
- **CNSWF** 2026Q3 (results release, US$ millions): every typed income, cash flow and balance
  line matches, including the four debt lines and the membership liability.
- **GFL**: the Q3 2026 release's segment revenue, Adjusted EBITDA and share counts in
  manual_kpis.yaml match; the quarterly ledger is still not typed, so GFL's quarters,
  TTMs and market cap stay blank (the 40-F years are SEC XBRL). The Q3 2026 release prints
  full condensed statements (statement of operations without an operating income line,
  financial position, cash flows), so the ledger can be typed from the releases (05).
- **BN** reports in US$ (no FX); its Q3 2026 distributable earnings segments add to the
  total. Its quarters are typed from the 6-Ks (decision 249).
- FX series directions in company.yaml are right: DEXTAUS, DEXCHUS and DEXCAUS are units per
  US$; DEXUSEU is US$ per euro, inverted (decision 123). Flows at the period average,
  balances at the period-end rate, per-share x shares per ADR (normalize/fx.py).

## Fresh Qualtrim review, all 29 companies (2026-12-14)

Lue's ask (Dec 14): every company against Qualtrim for every metric, and every blank. Read in
Lue's Chrome from the chart data Qualtrim's page loads (revenue, EBITDA, net income, EPS,
FCF with SBC, cash and debt, dividends and buybacks, SG&A and R&D, and the overview's market
cap and multiples), quarters from mid-2015, compared in the page with the published data
(Dec 13 build) and, for the blanks, with Lue's round-eight gap report on v0.6 (01613ca).
Each open blank was then looked up in SEC companyfacts in Lue's Chrome. Qualtrim KPI charts
(segments) were not compared this time.

- Fixed (decisions 223-227): QCOM dividends (all 44 quarters blank) and short-term debt
  (commercial paper missing in 18 quarters, the latest two included, and two blank quarters); AXON 2024Q1 and 2024Q3 debt;
  AVGO 2021Q2 debt; META 2015Q4 debt.
- Definitions, not errors: Qualtrim's cash includes short-term investments (AAPL about 2x,
  GOOGL 5x, MSFT 8x ours); its debt is long-term only for QCOM and leaves leases out
  elsewhere; its EBITDA is not operating income plus D&A (AXON EV/EBITDA 175x ours vs 68x);
  SG&A lines differ where a company splits marketing and G&A (AAPL's one SG&A line is its own
  part since decision 310, until the split it gives from FY2025); TCEHY, TSM and ASML are converted at Qualtrim's
  own rates (TCEHY about 7%, TSM 6%, ASML 7% in recent quarters).
- Already settled earlier (decisions 205-217, the Dec 12-13 notes above): AVGO buybacks and
  preferred dividends, AVGO 2022Q4 EPS, AXON's re-filed years, MA capitalized software, META
  and V recasts, MLM and SNPS restated quarters, SPGI 2026Q3, CNSWF 2025Q1 EPS (restated in
  the Q1 2026 release: $6.41 against the first-printed $5.44 Qualtrim keeps).
- Qualtrim slips seen again: QCOM SBC 2026Q4 (-15), ROAD EPS 2024Q4 (-0.75), ROAD SBC 2018Q4
  (-19.6), WM SBC 2025Q2-2026Q2, ASML SBC 2026Q2-Q3 (0), AMZN R&D 2016Q1-Q2 (161 against
  $3.5B), BAM SBC 2024Q4 (-78) and cash 2024Q4 (12).
- Newer on Qualtrim than in the filings: AVGO Q4 FY2026 (Nov 1, 2026), SNPS Q4 FY2026 (Oct
  31) and CEG Q3 2026 are on Qualtrim from the results releases; SEC has no 10-K or 10-Q for
  them yet (latest XBRL filings: AVGO Sept 10, SNPS Aug 26, CEG Aug 6, read Dec 14), so the
  terminal picks them up when they are filed.
- Lue's choices, applied the same day: AMZN 2017Q2 capex filled at the re-filed $3,113M and
  2017Q1 moved to the re-filed $2,148M so the year adds up (decision 228); MLM and SNPS cash
  and debt in the restated quarters shown as first filed (decision 229); META's $201M Dec 31,
  2015 notes payable kept as debt.
- Blanks left, with the filing reason: AVGO 2017Q4 diluted shares (only nine months and the year, 442M and 421M); GOOGL 2015Q2-Q4
  EPS (per class only, Google Inc. and Alphabet's first filings); BRK-B 2017Q3-Q4 shares and
  2017Q4 EPS (Class A equivalents only); MLM 2024Q3 cash flow and SNPS 2023Q1-Q2 flows,
  and the other balance-sheet lines of those quarters (no figure on the restated
  continuing-operations basis; cash and debt are now first filed, decision 229); CDNS short
  debt (revolver only); GOOGL, AVGO and ISRG D&A, so EBITDA; CEG SBC; BAM and BRK-B
  operating income; the foreign listings' typed gaps (decision 218 choices).

Round 13 (Lue's rebuild of all 29 after the `periods.ttm_across` migration emptied 16
companies' built quarters on his Mac): every company 0 fails. The overview and valuation
blanks that came back with the quarters are the same as the round-8 report and are
documented: BN and GFL market cap and multiples (no dei cover shares in their 40-F
companyfacts, quarters not in XBRL: wait on Lue's foreign fill-in choice), BAM 2026Q3 debt,
EV and P/B (debt tagged only by consolidated-entity axis, equity only with NCI), CEG
SBC-based TTMs (SBC not tagged by quarter), TCEHY FCF and EBITDA (no cash flow statement in
the quarterly releases), CNSWF operating income, EBITDA and SBC (typed only where stated).
AMZN's country chart was dropped (decision 230).

Round 14, Lue's "Fill them in" (Dec 15): the on-purpose blanks filled from the companies' own
filings and releases, each typed figure labelled with its document, Qualtrim only as a
cross-check. CEG annual stock pay from the expense note (decision 231; 2023+ quarters not
filed anywhere, still blank); BAM common equity from 2025Q4 and debt at 2025Q4 and 2026Q3
from the balance sheets (decision 232; debt is the three borrowing lines, $5,987M at Sep 30,
2026, the same as Qualtrim's $5.99B; since decision 311 without the funds' line, $4,311M); CNSWF operating income as revenue less total
expenses (decision 233; SBC still blank, no line in any release); TCEHY D&A from EBITDA,
operating profit and other gains (decision 234; quarterly operating cash flow still blank,
only in the HKEX PDFs). GFL (decision 235): quarters 2024Q1-2026Q3 typed from the 6-K
releases (2025 as first filed; the 2026 releases restate 2025 for acquisition accounting),
with basic shares outstanding at each quarter end as the market cap's share count (436.0M at
Sep 30, 2026, after the SECURE shares) and preferred amounts from the interim statements' EPS
note. Operating income is derived (revenue less cost of sales less SG&A). BN is still
fiscal years only: its 2026 quarters are not in companyfacts at all, so filling it needs the
same full typed ledger from its quarterly reports (05).

## GOOGL (2026-12-20)

- **2025Q4 D&A and TTM/annual EBITDA stay blank (decision 246).** The FY2025 10-K tags no
  total D&A and no `AmortizationOfIntangibleAssets`: its cash flow statement reports only
  "Depreciation of property and equipment" ($21,136M; 2025Q4 $6,040M = year less nine
  months' $15,096M), and the balance sheet has no intangible assets line. The 2026 Q1 10-Q
  reclassified $1,283M of intangibles out of other non-current assets and began disclosing
  amortization expense: 2025Q1-Q3 $122M / $124M / $129M and 2026Q1-Q3 $178M / $367M /
  $375M. No 2025Q4 or FY2025 amortization was filed (the 2025 10-K predates the separate
  note), so 2025Q4 D&A is blank; every TTM or annual window including 2025Q4 has no EBITDA.
  Q1-Q3 2025 and Q1-Q3 2026 quarterly EBITDA exist (2026Q3 $49,320M = operating income
  $40,576M + depreciation $8,369M + amortization $375M).
- **Qualtrim's EBITDA is a different definition.** Its 2026Q2 $147,135M reconciles exactly
  as net income $112,193M + income tax $26,560M + non-operating interest $1,278M +
  depreciation $7,104M: it starts from net income, so it includes the equity-security marks
  in other income ($97,983M that quarter), and it uses the cash-flow depreciation line only
  (no $367M intangible amortization). Our operating EBITDA is operating income + D&A:
  $48,241M for 2026Q2 (operating income $40,770M + D&A $7,471M). See
  `companies/GOOGL/crosscheck/qualtrim-2026-12-11.yaml` and decision 246.
- **No filed EBITDA.** Alphabet's 10-K/10-Q have no EBITDA line and tag no EBITDA concept
  (0 facts; 0 mentions in the 2025 10-K and the 364 archived GOOGL documents). EBITDA is a
  non-GAAP measure computed from the filed operating income and D&A inputs.
- **EBITDA card names the gap and offers Build (decision 247).** The Financials EBITDA card
  shows `Not reported: 2025Q4 intangible amortization not filed` (the latest quarter whose
  operating income is filed but a D&A part is not) and an EBITDA / Build
  switch; Build lists operating income, depreciation, intangible amortization and EBITDA
  (USD millions) from the same series, with `—` where a part is missing and the total
  blank. No value is estimated or added.

## MSFT (2026-12-21)

- FY2017 Q1 average buyback price: the cash flow's "Common stock repurchased" $4,362M
  includes shares repurchased to settle employee tax withholding on vesting awards (equity
  statement $1,374M + $3,003M = $4,377M), while Note 15's 63M shares ("excludes shares
  repurchased to settle statutory employee tax withholding") are the program only
  ($3,550M). Cash / shares = $69.24, above the quarter's closes (51.16-58.30), so
  `buyback_price` flags; program value / shares = $56.35 (Item 2: September 20,076,491
  shares at $57.28). Both inputs are as filed; the flag stays.
- FY2016 is annual only (decision 270): the FY2018 10-K restates the year for ASC 606
  (revenue $91,154M, diluted EPS $2.56), but its quarters exist only as first filed. Cash flow lines are the exception (`annual_only_unchanged`).
- D&A is the cash flow line "Depreciation, amortization, and other" (Dec 25, 2026). FY2024 is as first filed ($22,287M, not the restated $20,958M).

## GE (2026-12-24, decision 310)

- **Operating income is worked out**: revenue less cost of sales (equipment, services, insurance losses),
  SG&A, separation costs and R&D. 2026Q3: 14,118 - 10,116 - 1,114 - 3 - 458 = $2,427M. Years: $3,775M,
  $5,499M and $8,568M for 2023-2025.
- **Operating or not**: the $251M goodwill impairment of 2024Q3 is operating, as US GAAP places it, so it also
  lowers that quarter's EBITDA. Interest, non-operating benefit cost and other income are not. Debt
  extinguishment costs, not operating either, are zero from 2023.
- **Cross-check**: pre-tax income plus interest and non-operating benefit cost, less other income, gives the
  same figure within $2M in all 15 quarters. `terminal check` repeats it, so a new cost line fails there.
- It keeps run-off insurance and separation costs in, so it is not GE's adjusted operating profit
  ($2.99B in 2026Q3; Operations tab). EBITDA starts in 2023Q3: no earlier D&A is filed on this basis.
- **Stock pay** is the 10-K note's expense, by year only: $192M, $286M and $325M. FCF ex-SBC follows for those
  years. Owner EPS does not change; adjusted EPS already bears stock pay.

## SG&A as one line (2026-12-24, decision 310)

- The site drops the combined line where marketing or G&A has a value for the same period and view; the
  database keeps it as filed.
- BN's is not shown (Dec 25): it is a yearly note line inside the direct costs already shown.
- SPGI 2019Q2 is six months less Q1, $380M, not the $387M tagged: the other side of the $7M
  reclassification already handled for cost of revenue. QCOM 2023Q3 is $618M tagged, $616M by difference.
- BRK-B tags SG&A for one segment group only, so it has none.

## BN: whose cash and debt (2026-12-25, decision 311)

- **Cash** is "Cash and financial assets, net", the corporate column of the core liquidity table in the MD&A:
  $2,148M in 2026Q3. The group's $14,238M stays typed but unused. Debt is corporate borrowings, so net debt
  is $13,908M. Another $266.0B is owed by managed entities, "virtually none" with recourse to BN.
- **It starts in Dec 2022.** Earlier reports print the line (2016-2021: $1,207M, 2,255, 2,275, 2,181, 4,456,
  3,522), but BN then owned the whole manager. Cash, net cash and enterprise value are blank before.
- **It includes BN's share of BAM's cash**, as BN states: $2.4B of $2,893M in 2022, $2.0B of $2,013M in 2023,
  $0.3B of $2,863M in 2024, $1.2B of $2,712M in 2025, $1.1B of $2,395M in 2026Q2. The Q3 2026 report gives no amount.

## BAM: what its lines mean (2026-12-25; replaces the BAM notes above)

- **Net income** is the common stockholders' line, which gives the filed EPS: $2,645M in 2026Q3, years
  $2,168M and $2,485M. BAM's `NetIncomeLoss` tag is the line before outside owners ($2,999M). The Q1 2025
  10-Q uses a tag of its own, `bam:NetIncomeAttributableToTheCommonStockholders`.
- **Debt** is corporate borrowings plus those of subsidiaries (from Oaktree): $4,311M at Sep 30, 2026. The
  consolidated funds' borrowings ($1,676M) and cash ($31M) are both left out (decision 311): "there is no
  recourse to the Company for the consolidated VIEs' liabilities" (Q3 2026 10-Q). The `LongTermDebt` tag is a note total before unamortized costs. For
  2024Q1-Q3 it stays blank: no borrowing line is printed, yet $202M was drawn from BN at Jun 30, 2024, so
  zero would be wrong.
- **Operating income** is revenue less every printed cost, including the staff's share of carried interest:
  $1,317M in 2026Q3, equal to the rebuild from pre-tax income in all 11 quarters. It holds carried interest,
  so it is not fee-related earnings. Other income (the Oaktree gain) and associates are outside it.
- **Two entities in 2024.** Before the February 2025 arrangement BAM Ltd held 25% of the business. Its
  6-K balance sheet and FY2024 10-K are not this business; the 2025 10-Qs give the whole one.
  The 2025Q1 operating cash flow is the restated $114M, not the $265M first filed.
- **Fee-bearing capital changed definition in the Q3 2026 release**, which adds partner managers' capital on
  which servicing fees are earned; BAM recast it back to 2024Q3 ($539B old, $564B new that quarter). Both are
  charted; growth never crosses them.
