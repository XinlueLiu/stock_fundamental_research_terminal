# Checks

Every `terminal check` run writes each result to `checks_log` and a Markdown report to
`data/reports/<TICKER>-checks-<run>.md` (plus `-latest.md`). A value that **fails** is held
back from `show` and `export`, together with everything computed from it (FCF depends on
OCF and capex; FCF ex-SBC on FCF and SBC; per-share series on their base and on diluted
shares). A **flag** goes in the report for review and holds nothing.

| Check | Rule | Tolerance | On mismatch |
| --- | --- | --- | --- |
| quarter_sum | Q1+Q2+Q3+Q4 equals the fiscal-year value, for every additive flow metric plus FCF and FCF ex-SBC | $1M, or company.yaml `rounding_tolerances` (decision 119: `unit_usd` gives the filed precision, half a unit per figure) | fail; flag if a quarter or the FY is missing, or "basis break" when the FY and its quarters are on different bases (decision 99) |
| decumulation | Where a quarter has a tagged 3-month value, the YTD difference for the same quarter equals it | exact (whole dollars), or `rounding_tolerances` (`unit_usd_from` where the filed unit changed, decision 168) | fail |
| company_reported_fcf | Computed FCF equals the company's own FCF in `manual_kpis.yaml` | $1M | fail |
| split_continuity | (1) quarter-on-quarter diluted and cover-page share counts stay within 0.8x to 1.25x (a missed split shows as ~10x); (2) every fact restated across a split equals the original x ratio | 0.1% (+ half a cent for per-share values, which are re-rounded) | fail; flag for a step at an acquisition declared in company.yaml `bases` (decision 154), or at a declared `bases.share_steps` entry that is neither a split nor an acquisition (decision 166) |
| eps_rebuild | Net income (available to common; under the two-class method net income less the participating securities' tagged share, decision 169) / diluted shares equals the reported diluted EPS, where EPS is filed | $0.01, plus net income's rounding tolerance per share where company.yaml gives one (decision 160), plus EPS x diluted shares' rounding / shares where it gives a `diluted_shares` entry (decision 173) | fail |
| restatement | Same period, different value in a later periodic filing (not explained by a split): both are logged in `restatements`, the latest is used | any change; a later value that is only the earlier one rounded to 10^j passes (decision 181) | flag |
| restatement_bridge | For a `bases.restatements` bridge entry: first-filed value minus the restated value equals the divested amount the filing states (`usd`), for the metric and period given | $1M | fail; flag when the metric/period is missing |
| golden | Frozen values in `tests/golden/<ticker>.yaml`: OCF, capex, FCF, SBC, FCF ex-SBC, diluted shares, per-share (reported and clean), TTM per-share (convention a, reported and clean), annual FCF, and the accession each quarter is built from | money 0.0005 $M; shares 0.0005 M; per-share 0.00005 | fail; stop and show the raw facts, never tune code to the number |

Market data (Phase 2):

| Check | Rule | On mismatch |
| --- | --- | --- |
| price_splits | Every split in company.yaml within the price history appears in the price feed on the ex-date (the first session after the effective date) with the same ratio, within a relative 1e-4 (feeds store factors as floats, e.g. 7.00001); other feed split events within 7 days are flagged; a feed split not in company.yaml fails | fail |
| price_values | Every close is positive | fail |
| price_continuity | No split-adjusted move over 40% in a day (an unrecorded split shows up here) | flag |
| price_staleness | Latest close no older than 5 days | flag |
| treasury_values / treasury_staleness | DGS10 within 0-20%; latest no older than 7 days | fail / flag |
| owner_eps_rebuild | Where a one-off is removed, owner net income / diluted shares equals owner EPS (two independent paths) | $0.01, plus net income and diluted-share rounding as eps_rebuild (decision 180) | fail |
| buyback_price | Average buyback price (cash paid / shares repurchased) within the quarter's split-adjusted closing range, 10% margin (cash timing) | flag |
| golden (phase 3) | Spec values: Q3 2026 buybacks, average price, % of FCF, diluted share change; trend tripwire readings and status. Entries marked `pending` in the golden file wait for an input from Lue and report as flags; they are never back-solved | per-value tolerance in the golden file |
| insider_values / insider_price | Form 4 shares and prices are non-negative (fail); open-market prices within 10% of the day's split-adjusted close (flag) | fail / flag |
| estimate_values / estimate_staleness / estimate_cut_chain | Low <= mean <= high and analysts >= 1 (fail); latest snapshot older than 45 days, or a cut chain (flag) | fail / flag |
| lots | Lots have valid dates, shares and costs, every sale is covered by its lots (fail); unknown account (flag) | fail / flag |
| staleness | An [est] manual input for a period that is now filed | flag |
| golden (phase 5) | Next print about 2027-01-19 (as of 2026-11-22), NFLX correlation group; doubt-mode cap, position loss, last clean trim, FY27 revenue revision and debates are `pending` your inputs | per-value tolerance |
| golden (phase 4) | NFLX's approved cases (decision 293): base IRR, 15% entry price, trim and sell-most lines and reverse DCF at 10%, all at 20x; base FY31 owner EPS. Lines need DGS10 on the as-of date (or within 10 days before); without it they report as flags. `pending` entries are flags until Lue's inputs arrive | per-value tolerance in the golden file |
| verify_filing | Every quarterly value built from companyfacts equals the same concept in the archived XBRL instance of the filing that first reported it (EPS on today's share basis); a three-month value in `fact_exclusions` is replaced by the filings' year-to-date difference (decision 184) | fail (0.05%, EPS $0.006) |
| verify_identity | Region revenue sums to total revenue (fail); content obligations = current + non-current content liabilities + off-balance-sheet obligations (flag, $0.15B for rounding) | fail / flag |
| verify_crosscheck | Values in `companies/<T>/crosscheck/*.yaml` (dated third-party readings) match ours within the source's display rounding or 0.5%. A mismatch shows both numbers and any known definition difference | flag only |

The WM and GFL case tests compare the terminal's inputs, return cash flows and report
tables with the approved Dec 23 models (decision 294); they do not replace any filed or
golden values. GFL's site uses the common starting figure for dividends, so model and
site case IRRs are compared within 0.1 percentage point.

De-cumulation across filing vintages: when the YTD difference disagrees with the tagged
3-month value, the check looks at the as-originally-filed values. If the identity holds
there, the latest values just mix vintages after a reclassification (pass, with a note). If
it holds in neither but one of the inputs was restated by a later filing, it is a flag
(the restatement is logged, and quarter_sum still verifies the quarters against the year).
Otherwise it fails.

Accounting-basis breaks (decision 99): a period at/after a restatement uses only facts
filed on/after `first_filing`. Where that leaves no 3-month or stated-rate fact for a
restated quarter (SNPS 2023Q1 cash flow), decumulation, verify_filing and tax_rate_tieout
report a **flag**, not a fail: the check has nothing on the new basis to compare. A FY
whose own value and its quarters are on different bases is a `quarter_sum` flag ("basis
break"), never a mixed sum. `restatement_bridge` verifies the restatement against the
amount the filing states.

| verify_prices_marketwatch | Tiingo daily OHLCV (split-adjusted with company.yaml) vs the MarketWatch CSVs in `data/technical/<t>/`: one row for dates (holiday placeholder rows listed, not compared) and one per field. Prices within half a cent (MarketWatch shows cents; differences under a cent from Tiingo's sub-cent prints are counted separately in the detail); volume within `verification.tolerance` (0.5%) | flag only (a [news]-class source); skipped when the folder is empty |

| tax_rate_tieout | Our effective tax rate (income tax / pre-tax income) vs the rate the filing states for the same period (EffectiveIncomeTaxRateContinuingOperations), within 0.5 points (10-Qs state whole percents); a stated rate in `fact_exclusions` is passed over for the latest other filing's (decision 155) | fail (feeds after-tax SBC) |
| verify_fact_exclusion | Each company.yaml fact exclusion matches a filed fact (and so was left out of the build), with its quoted reason | pass when matched; flag when it matches nothing |

Not built yet: balance sheet identity; Treasury.gov for DGS10 (blocked from the cloud
environment; to run on your machine).

The golden tests also run in pytest (`tests/test_golden.py`) against a frozen copy of the
SEC response in `tests/fixtures/sec/`, so they are hermetic and run on every change.

## `terminal consistency` (decision 315)

Separate from `terminal check`: it writes no `checks_log`, and its findings are questions for a person, not failures. The rules
and what each one can check are in [project/12](project/12-data-review-log.md). Limits chosen for reading, not truth: figures
match within $1M or 0.3%; "Other costs" from 3% of the total; one-offs from 2% of the period's pre-tax income; cash and debt
lines from 5% of cash plus debt; a KPI step of 30% in a line that usually moves 5% or less a quarter.
