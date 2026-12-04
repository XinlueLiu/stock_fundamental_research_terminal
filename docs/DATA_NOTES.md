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
  first try). The unique index now uses `IFNULL(start, '')`.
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
  the 9-month values were never restated; see docs/CHECKS.md.
- **Buybacks** are missing (not zero) in quarters with no repurchase line: Q1 2021 and some
  quarters of 2019-2020. Their quarter_sum checks are flagged as not checked.
- **No dividends**: neither dividend tag exists, so the dividend chart is empty.
- **EBITDA** = operating income + `DepreciationDepletionAndAmortization` (property,
  equipment and intangibles). Content amortization is an operating cost for Netflix and is
  not added back, which is the usual convention for this company.
- **Company-reported FCF** (Q1 2025 to Q1 2026 shareholder letter, 8-K
  0001065280-26-000137 Ex. 99.1) equals OCF - capex to the million.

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
