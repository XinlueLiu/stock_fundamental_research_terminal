# 06. Work log

Newest first. One entry per piece of work: date, what was asked, what was done, where it
lives, what is left.

## 2026-12-26: free cash flow takes off software at all 32 companies (`v0.10`)

- Asked: make free cash flow subtract software everywhere, record every company's answer, and settle MA's $115M tax charge (Lue).
- Changed: MA (2025 $17,159M → $16,433M), ASML (2025 $12,950M → $12,884M) and SNPS (up to fiscal 2023, $2M to $4M a year). The 29 others keep their figures. The list is in 12, the rule is decision 324.
- Code: `software_spending` (`normalize/concepts.py`), `_free_cash_flow` (`normalize/build.py`), `software` in `company.yaml` (`company.py`), a second part of R5 (`checks/consistency_rules.py`), a column in `terminal show`
  and a row in the research cash table where a company has the line.
- MA: the chart of free cash flow with and without software is gone, with its 39 typed figures; the tag gives them. The 2023Q3 tax charge of $115M stays in owner EPS (Lue).
- No case, return, price line or survival sum moved. One gate did: MA's buybacks are 100.1% of free cash flow (96.1% before; the limit is 100%).
- Tests: `test_software_spending.py`, R5 in `test_consistency.py`.
- Left: 05 (six mixed lines, for Lue).

## 2026-12-26: AMZN case start and FTC tax, SPGI report corrections, GE 2024Q1, zero signs (`v0.10`)

- Asked: four jobs from the data reviews; the three on AMZN approved by Lue.
- AMZN: the cases start from $7.41 (was $7.23), the page's own owner EPS. No return, 2031 EPS or exit price moved; growth a year and P/E follow the start (12). The $1.0B civil penalty in the FTC
  settlement is no longer taxed: owner EPS 2025Q3 $1.54 (was $1.52), FY2025 $6.57 (was $6.55). Insurance reserves and server depreciation stay in.
- SPGI: three statements in the December 24 report corrected with a dated note: index sales in 2022, fees on new debt in 2026Q3, and the survival sum if CME sells ($0.4B short, was $0.3B;
  `scripts/steady_survival_dec2026.py`). No return, EPS or case changed.
- GE: cash and debt of 2024Q1 are filled from an 8-K, to $0.1B (new `filed_quarters.yaml`; three line names added in `sec/typed.py`). Two accepted findings are gone.
- Site: a figure that rounds to zero has no sign (META's Base growth read "-0.0%"). `fixed()` and `fmtPts()` in `app.js`, used by `fmtPct`, the return grids and Operations; test `zero_sign.test.cjs`.
- Other companies: the site data of the 29 others is identical, byte for byte. SPGI's differs in one chart text.
- Left: 05 (SPGI's survival inputs hold Mobility).

## 2026-12-25: MA data check (`v0.10`)

- Asked: the full data review of MA under rules R1 to R15.
- Wrong: cross-border growth in four quarters (a split word); G&A of 2016Q4 and 2017Q4, buybacks of 2024Q4 and operating cash flow of 2016Q4 (two bases); owner EPS of 2019Q1, 2022Q1 and 2023Q2 kept tax
  items and a gain. Marketing had no line. Old and new figures, causes and what stays blank: 12. No case was changed; the choices for Lue are in 05.
- Operations: 14 charts. New files `filed_quarters.yaml` and `manual_kpis.yaml` (202 values).
- Code (decision 323): `as_filed_in` in company.yaml (`company.py`, `normalize/build.py`); R2 finds a year restated twice, R10 a figure read past a split word (`checks/consistency_rules.py`, `metrics/textkpis.py`).
- Other companies: all 31 rebuilt, no figure changed.
- Left: V is next.

## 2026-12-25: SPGI data check (`v0.10`)

- Asked: the full data review of SPGI under rules R1 to R15.
- Wrong: 2025 and early 2026 still held Mobility, spun off in July 2026; 2026Q3 had no cash flow; operating cash flow of 2016Q4; EPS and shares of 2022Q4; investment gains were in owner EPS. Old and
  new figures, causes and what stays blank: 12. No case was changed; the choices for Lue are in 05.
- Operations: 12 charts, now with billed issuance, ETF assets, sales, growth and margin by division, the EPS guide and CME's share. New file `filed_quarters.yaml`; `manual_kpis.yaml` has 591 values.
- Code (decision 322): `recast_filings` and `last_filed` in company.yaml (`company.py`, `normalize/build.py`); costs of revenue, pre-tax income, depreciation and amortization can be typed under S&P's tags
  (`sec/typed.py`); S&P's release names (`sec/archive.py`); R2 finds an old year less newer nine months and counts results filings with no release saved (`checks/consistency_rules.py`).
- Other companies: all 31 rebuilt, no figure changed.
- Left for Lue: 05, with one missing quarter found at GE.

## 2026-12-25: META and SNPS case starts, two META legal items (`v0.10`)

- Asked: three jobs approved by Lue.
- META's cases start from $30.70 (was $28.74), on the page's basis; SNPS's from $11.164 (was $11.123). No return, 2031 EPS, exit or 15% price
  moved: every case script prints the same output as before. Growth a year and P/E follow the start (12).
- META: the $1.87B of legal charges of 2023Q2 and the $1.55B release of 2024Q4 are out of owner EPS. FY2023 $16.82 (was $16.10), FY2024 $23.51 (was $24.03).
- The December 24 reports have a dated correction. META's said EPS of $28.74 kept $13.5B of charges; it kept only Q2's $3.58B.
- `scripts/hyperscalers_dec2026.py` adds the difference, so the December 22 scripts still reproduce their own reports. A test ties it to `adjustments.yaml`.

## 2026-12-25: AMZN data check (`v0.10`)

- Asked: the full data review of AMZN under rules R1 to R15.
- Wrong: debt in every quarter from 2020Q2, EPS and share count of 2022Q4, operating cash flow 2015Q4, depreciation 2020Q4 and 2021Q4, capital spending of 2016 on another
  definition, and the business lines, which missed advertising each fourth quarter. Old and new figures, causes and what stays blank: 12.
- Entered: 13 one-offs. No case was changed; the effect on the starting owner EPS is for Lue (05).
- Operations: 16 charts (were seven). New file `filed_quarters.yaml`; `manual_kpis.yaml` has 176 values.
- Code: `fulfillment`, a cost line only a company that names it gets (`normalize/concepts.py`, `site/gaps.py`, the costs chart in `app.js`); `axis_aliases` in kpis.yaml (`metrics/kpis.py`);
  R3 finds loans only the debt note gives, R10 a split under an axis's older name (`checks/consistency_rules.py`).
- Other companies: all 31 rebuilt, no quarterly figure changed. CDNS gained seven KPI points and ISRG two, all 2016: their stored rows were older than their own files, and the
  code before this work writes the same.
- Left for Lue: 05.

## 2026-12-25: gains on stakes are one-time items (`v0.10`, decision 321)

- Asked: apply Lue's rule to MSFT and SNPS, look at the other reviewed companies, write it down for all.
- MSFT: 41 quarterly rows. The case starts from $17.99 (was $18.51): 2031 EPS Bear $18.549, Base $30.708 (30.715), Bull $42.081 (42.094);
  no return moved by 0.01 points. scenarios.yaml, both scripts, the Dec 24 reports and the tests follow.
- SNPS: five rows; capital spending 2024Q4 was right and the R2 check wrong. The case is unchanged.
- Code: `_moved_in_the_quarter` in `checks/consistency_rules.py`; the gate passes without an accepted finding.
- Left: BN, BAM, SNPS's starting figure and the list of 22 companies (05).

## 2026-12-25: META data check (`v0.10`, decision 320)

- Asked: the full data review of META under rules R1 to R15; gains and losses on equity stakes out of owner EPS.
- Wrong: capital spending and free cash flow 2020Q4 to 2022Q4, fourth-quarter EPS and share counts, operating cash flow 2015Q4, and the region
  chart, which missed two regions until 2020 and had the wrong title. Old and new figures, causes and what stays blank: 12.
- Entered: 21 one-offs, 16 of them on equity stakes. No case was changed; the effect on the starting owner EPS is for Lue (05).
- Operations: 18 charts (were 12). New file `filed_quarters.yaml`; `manual_kpis.yaml` has 65 values.
- Code: R2 finds a quarter on two bases, R10 a stack without a part (`checks/consistency_rules.py`); a `ttm` trace reads as an amount (`metrics/operations.py`).
- Left: the gate test fails on SNPS capex 2024Q4, a real finding of the new R2 check, to be fixed at SNPS (05).

## 2026-12-25: MSFT data check (`v0.10`, decision 319)

- Asked: the full data review of MSFT under rules R1 to R15.
- Wrong: debt in 11 quarters, three segments in 2023Q4 and two in 2021Q4, the OpenAI effect in 2026Q3. Filled: depreciation and EBITDA by
  quarter from FY2017, cash flow of the fiscal 2016 quarters. Old and new figures, causes and what stays blank: 12.
- Entered: 12 one-offs with Microsoft's own after-tax amounts. No case or survival input moved.
- Operations: 16 charts (were 13). `manual_kpis.yaml` has 231 values.
- Code: `if_printed` on `concept_sums` and `annual_only_unchanged` (`company.py`, `normalize/build.py`); `own_line_source` on an adjustment (`judgment/adjustments.py`,
  `site/export.py`, the costs chart in `app.js`); R7 knows such a line, and R10 finds a restated year less nine old months (`checks/consistency_rules.py`).
- Left for Lue: 05.

## 2026-12-25: tripwires show "first sign" when a second condition is open (`v0.10`, decision 318)

- Asked: show T1 and T2 in TCEHY's tripwire table without a false "fired".
- Optional `needs:` on a tripwire. The status is decided in one place (`_status` in `judgment/thesis.py`); the table, the report, the
  command line and the newsletter export show what is still missing. A first sign contradicts no premise.
- TCEHY: T1 and T2 are in the table as first signs; T5 and T8 carry `needs` and stay ok; T4 stays fired. T2 reads three
  derived rows, `ai_products_loss`, which a test ties to Tencent's two printed profits.
- No other company has a live tripwire. The two-quarter rules at AVGO, AXON, BRK-B, CP, GE, INTC, MLM, SPGI, V, VMC and WM are comments;
  give them `needs:` if they go live.

## 2026-12-25: TCEHY share count and warning signs, costs chart, NFLX and SNPS one-offs (`v0.10`, decision 317)

- Asked: five jobs approved by Lue.
- TCEHY cases start from 9.15B diluted shares (was 9.20B). At $44.58: Bear 2.2% a year (2.1%), Base 12.1% (12.0%), Bull 24.1% (23.9%).
  scenarios.yaml and the December 24 report are corrected, with a dated note. The survival sum and the multiple script do not move.
- TCEHY warning signs T1 and T2: written in thesis.yaml and drawn on Operations (new chart, loss on new AI products). Not in the
  tripwire table, which knows only "ok" and "fired" (05).
- Costs chart: `cost_lines` places a one-off in its cost line (17 items at AAPL, AMZN, META and NFLX, each read in its filing);
  the rest are drawn as "Excluded, line not given". A comparison of 4.78 million stored values at all 32 companies shows that only
  cost lines and gross profit moved, in the views with an item excluded.
- NFLX: the Warner Bros. fee and loan fees are taxed at 23%; the 2017 Tax Act and the 2020 California allowance are taken out. Owner EPS
  2026Q1 $0.744 (was $0.718), FY2020 $0.658 (0.609), FY2018 $0.252 (0.268), FY2017 $0.143 (0.125). No case moves.
- SNPS: the bridge loan's cost, 2024Q1 to 2025Q3, is taken out. FY2024 owner EPS $10.19 (was $10.01), FY2025 $6.82 ($6.60). FY2026 has
  none, so no case moves.
- Left: 05.

## 2026-12-25: NFLX data check (`v0.10`)

- Asked: the full data review of NFLX as the control case, a root cause for each error, and the Brazilian tax charge taken out (Lue).
- Wrong: technology and development, 2015Q4 to 2019Q4, read from a note's figure. Everything reported from 2023 on was right.
- Entered: the Brazil charge, the Warner Bros. loan fees and the 2022 restructuring. FY2025 owner EPS is $2.66 (was $2.53). No case moved.
- Operations: 16 charts (were 6). `manual_kpis.yaml` has 382 values. New trace option `transform: ttm` (`metrics/operations.py`).
- Rules: R7 reports a fourth quarter whose costs do not add up; R10 compares neighbouring quarters only (`checks/consistency_rules.py`).
- Tests that assumed the fee was Netflix's only one-off now cover all of them.
- Left for Lue (05). Root causes: 12.

## 2026-12-25: TCEHY data check (`v0.10`, decision 316)

- Asked: the full data review of TCEHY under rules R1 to R15.
- Corrected from the HKEX announcements: share counts, capital spending (now cash paid), free cash flow, operating cash flow and 2026
  depreciation. Filled: buybacks and R&D by quarter, 2023 balance sheets. Old and new figures and causes: 12 (new cause P: the
  press release was read as if it were the whole report).
- Operations: 12 charts (were 5), from 2023. `manual_kpis.yaml` has 441 values, each found by script in its announcement.
- Code: the EPS check and R1 use a filed dilution effect without preferred dividends (`checks/rules.py`); R1 also reports a
  share count worked back from EPS (`checks/consistency_rules.py`). It finds nothing at the other 31 companies.
- Left for Lue (05): the share count in the case script, and warning signs T1 and T2.

## 2026-12-25: The six reviewed companies made clean under the rules (`v0.10`, step B of decision 315)

- Asked: fix the two mistakes, enter the one-offs Lue approved for SNPS and ROAD, add the missing notes, read the rules not yet
  read, accept what is known and right, and turn on the gate test.
- Figures: GE net income 2023; BN Q4 EPS and shares 2023-2025 and debt 2016; SNPS and ROAD owner EPS in older years. Values in 12.
  No case, survival input or price moved. The other 26 rebuild to the same figures.
- Site: notes on GE, BAM, ROAD and BN cards; a GE chart of free cash flow as a share of adjusted earnings.
- Code: the consistency check compares Q4 share counts with the release; helpers used across modules lost their underscore;
  `owner_eps_rebuild` lost a parameter that nothing needs any more.
- Then the same day: SNPS's other four "Legal matters" items entered (owner EPS FY2017 $1.08, FY2019 $3.62, FY2021 $4.99), and
  ROAD's 2023Q1 row named as filed, "Gain on facility exchange". No case moved.
- Left (05): the findings of the other 26.

## 2026-12-25: One rule list and `terminal consistency` (`v0.10`, decision 315)

- Asked: turn the causes found so far into one list of rules and an automatic check, and run it on all companies.
  No company figure was changed.
- The list of 15 rules replaces "Causes so far" in 12. The command reads the store, the archived statement pages and the
  releases; `accepted_findings` and `reviewed` are new, unused fields of company.yaml.
- Result: 43 findings at the six reviewed companies, 204 at the other 26. Two are real mistakes at reviewed companies: GE's 2023 net
  income is before preferred dividends ($9,482M against $9,188M filed), and BN's 2024Q4 EPS is $0.15 against $0.17
  released. Neither feeds a case. Sorted list: `data/review/consistency-findings.md` (not in git).
- Code: `checks/consistency.py`, `checks/consistency_rules.py`, `sec/statements.py`, `store.connect_read_only`. Tests:
  `tests/test_consistency.py`; the gate test is skipped until step B.
- Left (05): step B.

## 2026-12-25: BAM Q3 2026 one-offs, two standing rules (`v0.10`)

- Entered at Lue's word: $140M goodwill write-down and $88M gain on Oaktree stakes sold to BWS (Q3 2026 10-Q).
  Owner EPS of 2026Q3 is $0.432 (was $0.400). After-tax amounts equal the pre-tax ones [est]: the 10-Q states neither
  the tax nor outside owners' share. The cases use distributable earnings and did not change.
- Review steps (12): clear one-offs are entered without asking; a new cause is checked at every finished company.

## 2026-12-25: SNPS Q4 FY2026 one-offs (`v0.10`)

- Entered under the existing policy (approved by Lue): restructuring $149.3M and acquisition and divestiture costs
  $5.5M, taxed at 18%. The 10-K less nine months equals the Q4 release. Q4 had no divestiture gain and no
  discontinued operations.
- Owner EPS: Q4 $3.213 (was $2.554), FY2026 $11.123 (was $10.464); trailing P/E 43.2x (was 46.0x) at $480.88.
  The earlier $11.17 estimate matches also leaving out a $9.7M loss on strategic investments; the policy keeps it in.
- `scenarios.yaml`, `scripts/snps_dec2026.py` and the Dec 24 report use $11.123. Bear, Base and Bull returns, prices
  and exits did not move. What did: EPS growth from 2026, the PEG, the two EPS stress rows and the split of
  each return between growth and multiple. The Dec 23 report keeps the old figure.

## 2026-12-25: ROAD data check (`v0.10`, decision 314)

- Corrected depreciation and EBITDA of FY2023-FY2026 and quarterly stock pay; filled Q4 depreciation of 2023 and 2024,
  buybacks and the first quarters of FY2018. Old and new figures and causes: 12 (new cause O: a tag that
  contradicts the printed table).
- Operations: 13 charts (were 6), with guidance against results, the lenders' debt limit, private and public
  work, and organic growth for every quarter from the 10-Qs.
- Code: one line in `sec/typed.py`, so a typed US balance sheet can carry the debt due within a year. Tests in
  `tests/test_road_text.py` and `tests/test_road_quarters.py`. ROAD 0 fails; the other companies' site files are
  unchanged. Cases and survival inputs did not change. Left for Lue: two warning signs in Q4 FY2026 (05).

## 2026-12-25: SNPS data check (`v0.10`, decision 313)

- Filled free cash flow for 2016Q1-2018Q3 and 2023Q1-Q2, corrected EBITDA of 2022-2024 and six Q4 EPS figures.
  Old and new figures and causes: 12.
- Operations: 11 charts (were 7), with guidance against results, regions, and the backlog due within a year.
- Code: `unchanged_lines`, `discontinued_da`, and `filed_from` / `filed_before` for KPIs (decision 313). Tests in
  `tests/test_balance_first_filed.py` and `tests/test_snps_kpis.py`. SNPS 0 fails; the other companies' site
  files are unchanged. Cases and survival inputs did not change. Left: FY2026 Q4 one-offs (05).

## 2026-12-25: BN and BAM, cash and debt of the same company (`v0.10`, decision 311)

- BN: cash is BN's own, typed from the core liquidity table from Dec 2022 (`corporate_cash`). BAM: debt without the
  consolidated funds' borrowings. Notes on both cards say what is left out. Old and new figures: 12.
- Audited all 531 rows typed in the two data checks against their documents: none wrong.
- The cases and survival inputs did not change. BN's enterprise value history now starts in Dec 2022.
- Tests in `tests/test_bam_filings.py`, `tests/test_bn_quarters.py`. BN and BAM 0 fails; the other companies'
  site files are unchanged. Left for Lue: BN's share of BAM's cash inside BN's line (05).

## 2026-12-25: TSM data check (`v0.10`, decisions 310, 312)

- Fixed from TSMC's statements: debt (every borrowing line), and Q4 profit, tax and EPS of 2021-2024, which
  mixed two accounting bases. Q4 revenue shares are exact now. Old and new figures and causes: 12.
- Operations: 12 charts (were 8): guidance against results, the capital budget, wafer shipments.
- Code: `typed_first` in company.yaml (decision 312); cross-checks in the filing currency. Tests in
  `tests/test_tsm_quarters.py`, `tests/test_tsm_mix.py`.
- The cases did not change. Left for Lue: the debt in the survival sum (05).
- Later the same day: Q4 profit and EPS of 2021-2025 read in TSMC's earnings releases (all equal ours), and
  estimated filing dates replaced by SEC filing dates. Cause M and a line in step 8 added to 12.
- Checks: TSM 0 fails; the other 31 site files are unchanged.

## 2026-12-25: BN data check (`v0.10`, decision 310)

- Fixed from the filings: net income (after preferred dividends), costs. Filled: stock pay, dividends, buybacks.
  Operating income and EBITDA stay blank, now with a reason. Old and new figures, causes and Qualtrim's
  errors: 12. Line meanings: DATA_NOTES.
- Operations: 12 charts (were 5), DE from 2023Q1; each part of BN's sum of the parts has one.
- The cases did not change. 2025 owner EPS reads $0.489 (was $0.507), as filed ($0.49); trailing P/E 41.1x (was 40.4x).
- Code: typed keys `ni_common`, `direct_costs`, `common_dividends`; `card_notes`, a sentence under a card's
  title. Tests in `tests/test_bn_quarters.py`, `tests/test_bn_de.py`, `tests/test_sga_and_blanks.py`.
- Checks: BN 0 fails. Left for Lue: which cash belongs in BN's net cash (05).

## 2026-12-25: BAM data check (`v0.10`, decision 310)

- Fixed from the filings: net income, debt, 2024 cash. Filled: operating income, EBITDA, pay, 2024Q2 free cash
  flow. Old and new figures, causes and Qualtrim's errors: 12. Line meanings: DATA_NOTES.
- Operations: 11 charts (were 7), most back to 2024Q1; growth never crosses the fee-bearing capital change.
- Framework tab: return on capital 23.6% and net debt / operating income 1.3x now have values and pass. EV/EBITDA 20.6x.
  Owner EPS, P/E and the scenarios did not change.
- Code: `personnel` (opt-in), `cost_of_revenue: false`, a second-quarter rule (nine months less Q1 less Q3), and
  a filing tie-out that reads a company's own concepts first. Tests in `tests/test_bam_filings.py`.
- Checks: BAM 0 fails; the other 31 site files changed only by the day's date. BN, GFL and INTC have the
  same net income mismatch: listed in 05, not touched.

## 2026-12-24: Other costs in the costs chart (`v0.10`, decision 310)

- "Other costs" (grey) is the total less the drawn lines: WM $819M, ISRG $450M, AVGO $555M, MLM $80M in the
  latest quarter; also AMZN, CDNS, MA, SNPS, V and others. `otherCosts` in app.js; no data changed.

## 2026-12-24: Blanks filled from filed lines (`v0.10`, decision 310)

- New metric `sga`, its own part of the costs chart at 14 companies; quarters typed from the releases for
  GFL (all) and ASML (from 2024Q4). Never beside marketing or G&A for the same period.
- GE: operating income worked out for 15 quarters and 3 years, within $2M of pre-tax income rebuilt. New on
  its tabs: EBITDA, total costs, operating margin 18.1%, EV/EBITDA 35.5x, return on capital 29.4% and net
  debt / operating income 1.1x (both gates pass). Stock pay and FCF ex-SBC by year. Piotroski, owner EPS
  and the cases did not change.
- `blank_reasons` in company.yaml shows why a card is empty; a test lists the six companies still to review.
- Filed oddities handled: SPGI 2019Q2 (exclusion) and QCOM 2023Q3 ($2M tolerance).
- Checks: 0 fails at the 14 companies; 1,326 Python and 124 Node tests pass, Ruff clean. The other 18
  company files on the site are byte-identical. Costs, stock pay and operating income cards viewed in light and dark.
- Left: question 5 and the empty cards in 05.

## 2026-12-24: Constellation, BAM and BN published; all 32 companies done (`v0.10`, decisions 307-309)

- New Bear, Base and Bull for CEG, BAM and BN: scripts, survival sums, r2 reports, scenarios and tests.
  Base return a year at Dec 18 / 22 / 24: CEG 9.1/8.6/8.5%, BAM 11.7/11.3/10.8%, BN 10.6/10.4/9.9%.
- Removed what they replaced: `capital_survival_dec2026.py`, the old case classes in
  `ordinary_bears_dec2026.py` and the decision 302 tests. A test now requires all three cases for
  every company.
- Framework (309): official sources and call transcripts only, no analyst estimates, a story behind
  every case, KPIs chosen from the story, a reason for every blank. Trial data check on GE is in 05.
- Checks: 1,313 Python tests pass, Ruff clean.

## 2026-12-24: Berkshire's cases published in two parts (`v0.10`, decision 306)

- New Bear, Base and Bull: `scripts/brkb_dec2026.py`, `scripts/brkb_survival_dec2026.py`,
  `scripts/brkb_multiple_history.py`, the BRKB Dec 24 r2 report and `companies/BRK-B/scenarios.yaml`.
  Return a year at the Dec 18 / 22 / 24 close: Bear 2.3/2.0/1.9%, Base 6.7/6.4/6.3%, Bull
  11.3/11.0/10.9%. Before, at Dec 18: -0.6, 4.0 and 6.5%. 15% price at Base's exit: $349 to $396.
- Home at Dec 18: Base 4.0 to 6.7%, status "sell most" to "trim". The gate still fails on growth.
- Investments grow from $313.78 a share today to each case's own in 2031. New opt-in
  `base.non_core_grows` (engine, Scenarios, `terminal value`): today's multiple and the gate use today's
  figure, the exit uses 2031's, and Your scenario follows the same growth for other holding periods.
- Proven error fixed: the Q3 2026 currency loss after tax is $343M as filed, not our estimate of $354M
  (decision 219). The 10-Q's three quarters add up to its nine months. Q3 owner EPS goes from $6.099 to $6.094
  and the last four quarters from $21.552 to $21.547.
- Checks: 1,303 Python and 122 Node tests pass, Ruff clean; `check BRK-B` 407 pass, 0 fail, 91 flag. Only
  BRK-B, the manifest and the summary changed on the site; the other 31 company files are byte-identical.
- Left: the weak points in 05; Base and Bull of BAM, BN and CEG.

## 2026-12-24: Canadian Pacific Kansas City's cases published (`v0.10`, decision 305)

- New Bear, Base and Bull: `scripts/cp_dec2026.py`, `scripts/cp_survival_dec2026.py`, the CPKC Dec 24
  report and `companies/CP/scenarios.yaml`. Return a year at the Dec 18 / Dec 24 close: Bear
  0.2/-0.9%, Base 11.1/9.9%, Bull 17.0/15.7%. Base at 22x is 8.4/7.2%.
- 305 quotes 7.4% for Base at 22x: that run also buys shares back at 22x prices. The site and the report's
  table keep the 25x path's EPS and change only the exit, which gives 7.2%.
- Currency: C$ EPS and dividends are divided by one rate, C$1.4339. The page uses each quarter's average
  rate, so its FY2026 owner EPS should read about 3% above the $3.53 in scenarios.yaml.
- Found on the way: errors in the Dec 12 report, listed in the new one (debt, nine-month EPS, the
  November loan, the Mexican concession, CN's agreement with UP).
- Checks: 1,298 Python and 122 Node tests pass, Ruff clean; `check CP` 590 pass, 0 fail, 59 flag. Only CP,
  the manifest and the summary changed on the site. 20 page views (500 and 1400 px, light and dark) are clean.
- Left: the weak points and what to score in 05.

## 2026-12-24: Canadian Pacific Kansas City (CP) added, cases pending (`v0.10`)

- Asked: add CP as GE and VMC were added, without Bear / Base / Bull. `companies/CP/`: 107 one-offs
  from the non-GAAP text of the 10-Ks and the Q3 2026 10-Q, ten Operations charts from the releases,
  quarters from 2017. Home lists it with the infrastructure names as pending.
- Currency: built in C$ and translated as GFL is, flows at the quarter's average DEXCAUS, balances at
  the period-end rate. The Operations tab stays in C$; fuel is in US$ per gallon, as filed.
- KCS: equity-accounted from Dec 14, 2021, consolidated from Apr 14, 2023. Every chart it breaks says so.
- Owner EPS is within a cent of CP's core adjusted EPS in all 39 quarters. Stock pay is deducted once,
  inside CP's figure.
- Shared code: a 6-K SEC cannot serve is named and skipped instead of stopping the run (`sec/sixk.py`);
  the filing tie-out compares a foreign filer in its own currency (`checks/verify.py`; CP is the first
  such filer with an XBRL archive); shares issued late in a quarter are also expected in the next one's
  weighted average (`split_continuity`).
- Checks: 590 pass, 0 fail, 59 flag; `verify` 1 pass. 1,288 Python and 122 Node tests pass, Ruff clean. The
  other 31 company files on the site are byte-identical.
- An axis can say `lower_is_better: true`, which colors a rise red; CP's operating ratio and leverage use it.
- GE's Operations tab gains its own adjusted operating profit, since GE files no operating income.
- 44 page views (Home, CP's nine tabs, GE Operations; 500 and 1400 px, light and dark) without errors or
  cut-off labels.
- Left: Lue's choices and the gaps (05), the cases.

## 2026-12-24: GE and Safran's shared cases published (`v0.10`, decision 304)

- New Bear, Base and Bull for both, from one set of engine inputs; reports GE Dec 24 and SAFRY Dec 24 r2.
  Return a year at the Dec 18 / Dec 22 close, Bear, Base, Bull: SAFRY 2.6/1.7, 13.1/12.1, 16.5/15.6%;
  GE -6.8/-7.2, 4.0/3.4, 8.1/7.6%.
- Triumph (Dec 22, $570M) is in Safran's model and adds under 0.1 point to each case.
- GE's two closes match Tiingo, and its $8.05 start is the measure the page uses ($6.14 against
  GE's $6.13 for nine months).
- Checks: 1,281 Python and 121 Node tests pass, Ruff clean. Only GE and SAFRY changed on the site.
- Left: the weak points in 05; CPKC; Base and Bull of BAM, BN, CEG and BRK-B.

## 2026-12-24: GE Aerospace (GE) added, cases pending (`v0.10`)

- Asked: add GE as VMC was added, without Bear / Base / Bull. `companies/GE/`: one-offs from GE's
  adjusted EPS table for 15 quarters, ten Operations charts, history from 2023. Home lists it
  beside SAFRY as pending.
- Owner EPS is within 1.1 cents of GE's adjusted EPS in every quarter; the first nine months of
  2026 come to $6.14, against $6.13. Stock pay is deducted once, inside GE's figure.
- GE recast its segments in January 2026: 2025Q1-Q3 come from the 2026 releases and 10-Qs, and
  2025Q4 stays blank, because only the old segments were printed.
- Shared code: `archive` finds an Exhibit 99 named only by ticker and quarter
  ("ge3q2026earningsrelease.htm"; GE and SPGI); a restatement can start the multiples at its first
  filing (02); `owner_eps_rebuild` leaves a one-off inside the EPS numerator in, as owner EPS does.
- Checks: 178 pass, 0 fail, 389 flag. 1,272 Python and 121 Node tests pass, Ruff clean. The other
  30 company files on the site are byte-identical.
- 40 page views (Home and nine tabs, 500 and 1400 px, light and dark) without errors or cut-off labels.
- Left: Lue's choices and the gaps (05), the cases (304), CPKC.

## 2026-12-24: Bears for BAM, BN, CEG, BRK-B and SAFRY, and BAM's dividend (`v0.10`, decision 302)

- New ordinary-downturn Bears, lower Bear exits and December 24 reports for the five. All 30 companies
  now have a Bear built under 295 and 296. Base and Bull are unchanged except through BAM's dividend;
  they are still the December 13 and 14 research. CEG has no Bull.
- Bear, Dec 22 close, before and after: BAM 5.2 to 7.9% a year, BN 2.6 to 4.6%, CEG 3.5 to 0.8%, BRK-B
  1.4 to -0.8%, SAFRY 6.8 to 0.2%. BAM's Base 12.7 to 12.1%, Bull 16.0 to 15.0%.
- Dividends: `base.dividend_path` states one amount a year, and a case may state its own. It reaches the
  cases, exit grid, price lines, reverse DCF, stress rows, Home, `terminal value` and "Your scenario"
  (02). In the engine the fixed dividend and the path are now the same yearly list.
- The five files lost their probabilities, as in every rebuilt company, so their weighted returns are gone.
- New scripts: `ordinary_bears_dec2026.py` (shared sums), one for each company, and
  `capital_survival_dec2026.py`. The old Bears are stress tests at the new, lower exits; none of the tests
  breaks a moat.
- Survival: BRK-B yes; BN and SAFRY probably; BAM probably, with a dividend cut of about a third; CEG
  probably, using its whole credit line, and $3.2B short if cut to junk.
- Found on the way: BAM's Bull was approved as 14.9% from a wrong price ($51.40, not $51.29); it is 15.0%.
- Checks: pytest 1263 passed, Ruff clean, Node 121 passed. Site rebuilt: 25 company files are
  byte-identical, and only these five moved. 84 page views (Home, and four tabs of the five, at 500 and
  1400 px, light and dark) without errors or cut-off labels.
- Safran's 55.9% fall in 2020, first marked unverified, is now sourced from a copy of its 2020 report.
- Left (05): Base and Bull of the five, a CEG Bull, Safran's record before 2020 and the loan limits.

## 2026-12-24: Financials charts back to full size, deal labels removed (`v0.10`, decision 303)

- Asked: what are "Calif. sale" and "Houston sale" on VMC's Financials, and can they go. They marked
  Vulcan's business sales. Removed for every company; the card notes name them instead.
- Cause of the small charts: a chart with a label set only its top margin, which replaced the site's
  other three with Plotly's 80 px. `layout()` now merges margins. VMC's plots go from 84 to 128 px
  tall and 412 to 476 px wide; charts with a restatement label go from 84 to 104 px.
- Checks: 120 Node tests; seven companies' Financials and Valuation in the browser, no errors.

## 2026-12-24: Cloud, Tencent and steady-company Bears published (`v0.10`, decisions 300, 301)

- New ordinary-downturn Bears and December 24 reports for MSFT, GOOGL, AMZN, META, TCEHY, MA, V,
  CNSWF, ISRG and AXON. SPGI's Bear follows the new spending path. AAPL's and NFLX's cases did not
  change; their reports gained a survival answer. Base and Bull are unchanged everywhere.
- Bear, Dec 22 close, before and after: MSFT -4.9 to -3.2% a year, GOOGL -11.3 to -3.9%, AMZN -19.9
  to -15.2%, META -13.5 to -19.7%, TCEHY -2.7 to +2.2%, MA -2.8 to +0.9%, V -3.2 to +1.1%, CNSWF
  -3.5 to +6.1%, ISRG -16.9 to -8.0%, AXON -25.9 to -17.4%, SPGI -2.2 to -2.0%.
- Survival: yes for MSFT, AMZN, MA, V, SPGI, CNSWF, ISRG and AAPL; probably for GOOGL, TCEHY and
  NFLX; doubtful for AXON; unverified for META. New `scripts/cloud_survival_dec2026.py` and
  `scripts/steady_survival_dec2026.py` hold the sums.
- The chips' "old Bear" stress tests keep the old spending path as `OLD_BEAR_SPENDING`; the output of
  the TSM, AVGO, INTC and QCOM scripts is identical to before.
- Found while writing the reports: CNSWF's free cash flow to shareholders fell 14% in 2020-22, so
  "never fell" was wrong; with that fall it still has $4.3B left. AXON's credit line can end before
  its 2031 notes, so it is not counted.
- Checks: pytest 1202 passed, Ruff clean, Node 120 passed. Site rebuilt: only those eleven Bears
  moved among 30 companies. 80 page views (Home, and Overview, Valuation and Scenarios of 13
  companies, at 500 and 1400 px, light and dark) without errors. Three older case names are cut
  off by 10 to 25 px at 500 px: GOOGL Base, CNSWF Bull and NFLX Bear (05).
- Left: BRK-B, SAFRY, BN, BAM and CEG still have older Bears; the open points are in 05.

## 2026-12-24: Seven chip Bears published (`v0.10`, decision 299)

- Published the approved chip Bears: new Dec 24 reports for TSM, AVGO, ASML, QCOM, INTC, SNPS and
  CDNS, updated scripts and `scripts/chips_survival_dec2026.py` for the survival sums (no return).
  Base and Bull are unchanged, and the four hyperscalers and all other companies are unchanged.
- Bear, Dec 22 close, before and after: TSM −8.9 to −4.3% a year, ASML −12.8 to −9.2%, AVGO −15.1
  to −2.7%, QCOM −20.4 to −20.5%, INTC −18.9 to −18.9%, SNPS −15.7 to −9.5%, CDNS −21.1 to −12.9%.
  Lue had first been shown −2.1 / −9.3 / −12.7% for AVGO / SNPS / CDNS; those still priced
  buybacks at the old exits. The approved exits now drive both (corrected in decision 299,
  `e9433d2`). Dec 22 Base / Bull: TSM 11.0 / 19.8%, ASML 9.9 / 23.3%, AVGO 10.1 / 23.3%, QCOM 4.4
  / 19.1%, INTC −7.4 / 11.8%, SNPS 9.9 / 16.6%, CDNS 2.4 / 7.8%.
- Shared Bear: the four cloud companies spend as published to 2028, cut 20% in 2029, stay flat in
  2030 and add 10% in 2031. Bear exits: AVGO 15× (was 12×), SNPS and CDNS 18× (were 15×); TSM
  18×, ASML 20×, QCOM 12× and INTC $20 a share stay. Separate stress tests keep the lower exits
  for customers designing their own chips (AVGO 12×) and AI replacing engineers' work or licences
  (SNPS and CDNS 15×); China falls are their own tests. Approved exceptions: QCOM's Bear falls
  62% against a worst of 50%, because the lost customer worth 22% of sales leaves before the
  downturn; INTC falls 32% before depreciation against an ordinary 37%, but its Bear is valued on
  book.
- Survival of each worst downturn: yes for TSM, ASML, QCOM and SNPS; probably for AVGO, INTC and
  CDNS. ASML was tested on 2008-09, not 2000-01 (EUR 542M profit to a EUR 546M loss), which does
  not scale. In review its starting cash went from an untraceable EUR 8.5B to the filed 12.7B,
  which moves it from probably to yes. INTC needs factory spending near $14B a
  year; CDNS breaks its 3.5× debt limit if sales fall 47%; AVGO is short if profit halves and all
  guarantees are paid.
- Outstanding evidence: the slump timing, AVGO's 54% chip margin and guarantee-loss assumption,
  ASML's refund terms and the unsigned China export bill (S. 6088), QCOM's and CDNS's uncharged
  refinancing, undisclosed loan limits for QCOM and SNPS, INTC's factory spending, SNPS's AI
  judgment, TSM's AI share of HPC and fitted asset lives; each Dec 24 report lists its weak
  points and signals.
- Display fixes: shortened AVGO's acquisition markers and GFL's Base and Bull labels. At 500 px
  GFL's exit-return plot widened from 107 to 162 px; the existing narrow TSM and QCOM grids
  were unchanged (64 px).
- Checks: local site rebuilt for 30 companies; no other company's Home or research-date returns
  changed. All seven Scenarios tiles matched the Dec 18 approved Bear IRRs. Home still uses
  trailing yield for TSM and ASML, so those Home figures differ from the cash-flow IRRs.
  The Dec 22 figures were checked in the models, not against local site prices.
- Pytest: 1187 passed; Ruff: `All checks passed!`; Node: 120 passed, 0 failed.
  `terminal check` pass/fail/flag: TSM 303/0/100, ASML 143/0/189, AVGO 637/0/75, QCOM 618/0/95,
  INTC 548/0/49, SNPS 647/0/151, CDNS 667/0/51. Chrome: 134 page views, 0 console errors.
  Reset preserved the fixed RSI axis and double-click reset inside the dialog; double-click on
  the inline chart did not reset it. No clipped valuation axis was found to test.

## 2026-12-24: Privacy fix in an older report (`v0.10`)

- Removed one word about a holding from the Nov 29 VMC report, and `test_research_public.py` now
  catches that form. The research itself did not change.

## 2026-12-24: MLM, VMC and ROAD cases, new Bears for WM and GFL (`v0.10`, decision 298)

- Published the approved cases as they were: scripts, five Dec 24 reports, `scenarios.yaml`. VMC is
  no longer pending. WM's and GFL's Base and Bull did not change.
- Bear, Dec 22 close, before and after: MLM -27.6 to -12.0% a year, VMC -34.5 to -13.8%, ROAD -48.1
  to -18.0% (drafts, never published); WM -8.9 to -9.2%, GFL -18.8 to -17.4%. Reason: Bear is an
  ordinary recession with debt refinanced at higher rates (296).
- Dec 22 Base / Bull: MLM 4.6 / 13.7%, VMC 4.6 / 14.6%, ROAD 12.2 / 22.3%.
- A full 2008-11 is a stress case with no return, in each script and report, with the survival
  answer.
- Tests tie YAML and reports to the scripts, and check the size, recovery, shared slump, dearer debt
  and survival figures. For MLM and VMC the test compares tons, not yearly growth, because Bear
  grows faster than Base while it recovers. ROAD's old 6.29 / 2.65 pins now come from its script.
- 1,166 Python and 120 Node tests pass, Ruff clean; the other 25 companies' Home rows did not change.
  Home, and all nine tabs of the five, opened; Home, Scenarios, Valuation and Technicals in both
  themes at 1400 and 500 px, console clean.
- Left: the signals at the next prints, the weak points in 05, the other Bears (296).

## 2026-12-24: Vulcan's settings (`v0.10`, decision 297)

- Lue approved: no amortization added back, one `us-construction` group for MLM, ROAD and VMC,
  VMC at tier 2. Config and docs only; no site figure changes.
- Left: the five recession Bears (296), then approval of the MLM, ROAD and VMC cases.

## 2026-12-24: Vulcan (VMC) added, cases pending (`v0.10`)

- Asked: add VMC like MLM, without Bear / Base / Bull. `companies/VMC/`: 95 one-offs from
  Vulcan's reconciliations, seven Operations charts, four marked breaks. Home lists it beside
  MLM as pending.
- Clean EPS is within a cent of the reported adjusted EPS in all 43 quarters. Checks: 669 pass,
  0 fail, 63 flag, mostly restatements.
- `long_term_debt` drops the default that left out the current part ($400M at Q3 2026).
- Shared changes: `archive` no longer stops at one filing SEC cannot serve (04); every second
  acquisition label on a chart sits one row higher, so close deals (VMC, MLM) stay readable.
- 1,144 Python and 120 Node tests pass, Ruff clean. Home and all nine VMC tabs opened in both
  themes at 1400 and 500 px, console clean.
- Left: Lue's choices and the gaps (05).

## 2026-12-24: WM and GFL cases (`v0.10`, decision 294)

- Published the Dec 23 model inputs and reports, without changing the approved scripts.
  Dec 22 model Bear / Base / Bull: WM −8.9 / 7.7 / 12.1%; GFL −18.8 / 6.0 / 15.2%.
- Case stakes inherit the existing default unless explicitly set. GFL's three values
  flow through Scenarios, the latest-close breakdown and Home; the buy zone uses Base.
  No filed or golden values changed. The old GFL pins were replaced with checks against
  the approved model.
- The Technicals buy zone had left out stakes for payout companies. BRK-B's 15% price at 19x
  there goes from $277 to $349, the figure Scenarios already showed. Its returns and TCEHY's
  are unchanged.
- The site labels GFL's starting cash FY2026, but $1.19 is 2027's (294).
- Left: recheck the reports' signals at the next prints. BRK-B, SAFRY, MLM, ROAD, BN, BAM
  and CEG still use older Bears.

## 2026-12-23: NFLX, CNSWF, AAPL, ISRG, AXON and MA rebuilt (`v0.10`, decision 293)

- Exits now follow growth, and a weaker moat lowers them. Bear / Base / Bull at the December 22
  closes: NFLX −3.4 / 16.0 / 28.1%, CNSWF −3.5 / 14.3 / 26.0%, AAPL −13.0 / −3.3 / 5.4%, ISRG
  −16.9 / −0.3 / 5.7%, AXON −25.9 / −2.2 / 10.7%, MA −2.8 / 8.0 / 10.4%. Only NFLX's Base
  reaches 15%.
- MA's margin now comes out of its cost lines. AXON's report adds a growth check.
- NFLX's Phase 4 golden values moved from the December 14 report to these cases.
- 1,124 Python and 118 Node tests pass, Ruff clean. Home and all nine tabs of the six companies
  opened, console clean; Home and Scenarios looked at in both themes, wide and narrow.
- Visa's 10-K checked for the same grants, tax deals and merchant suits: risks added to its report,
  cases unchanged.
- Left: earnings signals; the companies still on older Bears (05).

## 2026-12-23: Software fourth on Home (`v0.10`)

- Lue: Software, Subscriptions & Devices goes right under Payments & Benchmarks. `HOME_GROUPS` in
  `site/export.py` sets the order.
- Tests and Ruff pass; Home checked in both themes.

## 2026-12-23: MA, V and SPGI get a real Bear (`v0.10`, decision 292)

- Lue asked whether they needed revisiting. Base barely moves; Bear now loses money. Bear / Base /
  Bull at the December 22 closes: SPGI −2.2 / 10.4 / 13.9%, MA −2.7 / 8.1 / 10.7%, V −3.2 / 7.8 /
  11.1%. None reaches 15%, even in Bull.
- Filings checked: payments to banks hide no cost; legal, layoff and deal costs come back every
  year and now count; the older reports deducted stock pay twice.
- New models, reports and signals; `test_chip_scenarios.py` is now `test_model_scenarios.py` and
  covers both groups.
- 1,110 Python and 118 Node tests pass, Ruff clean. Home and all nine tabs of the three companies
  opened in both themes, console clean.
- Left: earnings signals from late January; older, milder Bears in the other groups (05).

## 2026-12-23: All seven chip companies on one set of rules (`v0.10`, decision 291)

- New models, reports, signals and tests for ASML, SNPS, CDNS, QCOM and INTC; TSM and AVGO get new
  exits. Bear / Base / Bull at the December 22 closes: TSM −8.9 / 11.0 / 19.8%, AVGO −15.1 / 10.1 /
  23.3%, ASML −12.8 / 9.9 / 23.3%, SNPS −15.7 / 9.9 / 16.6%, QCOM −20.4 / 4.4 / 19.1%, CDNS
  −21.1 / 2.4 / 7.8%, INTC −18.9 / −7.4 / 11.8%. No Base reaches 15%.
- A case can now state a value a share (`exit_price`) when it ends in a loss, as Intel's Bear does.
- ASML's 2026 EPS counted stock pay twice; fixed to $44.67. QCOM's dividend is now held flat, as
  for the others.
- 1,105 Python and 118 Node tests pass, Ruff clean. Home and all nine tabs of the seven companies
  opened in both themes, console clean.
- Left: earnings signals from mid January; older, milder Bears outside chips and hyperscalers (05).

## 2026-12-23: Semiconductors second on Home (`v0.10`)

- Lue: the chip companies belong right below the hyperscalers because they are related.
  `HOME_GROUPS` in `site/export.py` sets the order; the group dots' colors follow position.
- Tests and Ruff pass; Home checked in both themes.

## 2026-12-23: AVGO rebuilt on the hyperscalers' spending (`v0.10`, decision 290)

- At $391.05: Bear −12.0% (15×), Base 11.9% (20×), Bull 25.9% (25×). Home before: 2.7 / 17.4 / 23.9%.
- From the Dec 16 10-K: Broadcom guarantees leases on its own AI racks (caps $72B), may lend
  to customers, and has $96.5B of purchases committed for fiscal 2028.
- Lue confirmed Base: AI sales hold near $225B after 2028.
- 1,091 Python and 118 Node tests pass, Ruff clean; Home and eight AVGO tabs checked in both
  themes, console clean.
- Left: ASML, SNPS, CDNS, QCOM and INTC, then the comparison of all seven.

## 2026-12-23: TSM rebuilt on the hyperscalers' spending (`v0.10`, decision 289)

- At $355.06, Home goes from 2.5 / 12.7 / 19.8% to −13.0 / 7.8 / 18.6% (exits 15×, 20×, 25×).
  The report and Scenarios tab show −12.4 / 8.5 / 19.3%: they discount dividends that grow
  with EPS, while Home adds the trailing dividend yield.
- What was missed: before depreciation TSM kept 67–69% of sales in 2020–25 and 73% in 2026.
  Most of the record margin is depreciation arriving late.
- Broadcom's 10-K read for the next step; its figures are in 05.
- 1,087 Python and 118 Node tests pass, Ruff clean; Home and eight TSM tabs checked in both
  themes. `v0.10` was already on `main` and live before this (closes of Dec 22).
- Left: AVGO, then ASML, SNPS, CDNS, QCOM and INTC on the same rules.

## 2026-12-23: Simpler case bar on Home (`v0.10`, decision 288)

- Lue found five marks per bar too many but wants to see Bear, Base, Bull and the distance to
  0% and 15%. `caseBar` in `app.js` now draws a coloured bar with one Base line.
- Then asked for a plainer, Apple-like tile: small "Base" beside the big number, rounded bar,
  unnamed Bear and Bull returns under it, one key line at the top.
- 1,083 Python and 118 Node tests passed; Ruff clean. Home looked at in both themes; eight
  TCEHY tabs opened, no console errors.
- Left: bars of companies outside the hyperscalers and TCEHY rest on older, milder Bears (05).

## 2026-12-23: Hyperscaler Bear at 20×, Bull at 25× (`v0.10`, decision 287)

- At December 21 closes, Bear / Base / Bull: MSFT −4.9 / 11.6 / 18.7%, AMZN −19.7 / 7.1 /
  16.9%, GOOGL −11.3 / 5.5 / 15.6%, META −13.3 / −1.1 / 17.4%. Forecasts did not change.
- New script prints each stock's owner-multiple history from the local database; the shared
  report shows the medians and lows.
- 1,083 Python and 117 Node tests passed; Ruff clean. Home and eight tabs for each of the
  four checked in the browser in both themes, no console errors.
- Left: AVGO on the same backdrop, then the other companies' Bear cases (05).

## 2026-12-23: TCEHY Base and Bull exit at 15× (`v0.10`, decision 286)

- At $44.58: Bear −2.8% (10.5×), Base 12.0% and Bull 23.9% (15×). At today's 10.5× Base is
  6.1%. Buybacks now cost more as the multiple rises, so the 12.5% quoted earlier was high.
- New script rebuilds the core multiple for 902 days from the quarterly results: median
  20.4×, 2026 median 14.8×, 9.9× on Dec 18.
- 1,083 Python and 117 Node tests passed; Ruff clean. Home and eight TCEHY tabs checked in
  the browser in both themes, no console errors.
- Left: case multiples for MSFT, AMZN, GOOGL and META (05).

## 2026-12-23: TCEHY rebuilt on the shared rules (`v0.10`, decision 285)

- New report, model and test file (`tcehy_dec2026`), with stories, signals and a first
  reading. At $44.58: Bear −2.8%, Base 6.1%, Bull 17.0% (Dec 14 at $44.77: 1.5%, 8.2%,
  10.7%, plus Erosion 3.8%).
- Read the Q3 2026 and Q3 2024 results, the 2026 interim report, the 2024 and 2025 annual
  reports and the Q3 2026 and Q4 2025 calls. New: infrastructure running costs more than
  doubled in a year, and other contracted commitments rose from RMB55B to RMB280B in six
  months. The Dec 14 AI-loss path was too low for the depreciation its spending implies.
- 1,082 Python and 117 Node tests passed; Ruff clean. Home and eight TCEHY tabs checked in
  the browser in both themes, no console errors.
- Left: the exit multiple and stake questions in 05.

## 2026-12-23: All four hyperscalers rebuilt on one set of cases (`v0.10`, decision 284)

- New report, model and test file (`hyperscalers_dec2026`). Base at December 21 closes:
  MSFT 11.6% (was 9.9%), AMZN 7.1% (11.6% in the Dec 12 report, at $249.72), GOOGL 5.5%
  (2.6%), META −1.1% (−0.2%).
- Two-year margins on new sales came from the filings: MSFT 76%, GOOGL 58%, AWS 72%, Amazon
  stores 13%, Meta apps 50%. The Dec 22 and 23 engines gained optional inputs; their own
  reports still reproduce.
- 1,079 Python and 117 Node tests passed; Ruff clean. Home and eight tabs for each of the
  four checked in the browser in both themes, console clean.
- Left: META's $50B of AI sales in Bull is a judgment. AVGO's Base outgrows these spending
  paths; TSM and ASML are unchecked (05).

## 2026-12-23: Case stories and signals added to the hyperscaler reports (`v0.10`, decision 283)

- MSFT, GOOGL, AMZN and META's current reports now hold the Bear, Base and Bull story, the
  signals that separate them and a first reading on September-quarter data. Demand reads
  Base to Bull at all four; META's new sales earn 35% before depreciation against a 49%
  average, and AMZN's fulfillment and shipping share shows no robot savings yet.
- No case numbers changed. Rebuilding the three cases on these stories is next (05).

## 2026-12-23: AMZN rebuilt on the shared hyperscaler rules (`v0.10`, research only)

- New report and model from the Q3 10-Q and FY25 10-K: Base 2031 EPS $12.61 against the
  Dec 12 report's $17.31. At $269.62 Base returns 0.6% at 22× and 3.2% at 25×. With the
  Dec 12 inputs and depreciation the model gives $17.18, so the change is explained.
- The terminal keeps the Dec 12 cases until Lue decides the exit multiple (05).

## 2026-12-23: MSFT exits at 25× (`v0.10`, decision 282)

- MSFT's three cases moved from 22× to 25×, EPS unchanged: −0.8%, 9.9% and 18.2% at
  $458.76, tied to the model by test. GOOGL and META stay at 22×.
- 1,070 Python and 117 Node tests passed; Ruff clean. Home and eight MSFT tabs checked in
  the browser, console clean.

## 2026-12-23: SPGI exits at 25× (`v0.10`, decision 281)

- SPGI's three cases moved from 22× to 25×; EPS and probabilities unchanged. At the Dec 11
  close they match the report's own 25× column (7.4%, 11.2%, 15.0%).
- 1,065 Python and 117 Node tests passed; Ruff clean. Home and eight SPGI tabs checked in
  the browser (tabs in both themes), console clean.
- Withdrew the proposed 10% growth test for 25×. MSFT, GOOGL and META exits are in 05.

## 2026-12-23: GOOGL adopts the Dec 22 cases; exit-multiple rule reviewed (`v0.10`, decision 280)

- Replaced the Nov 22 GOOGL scenarios with the Dec 22 Bear/Base/Bull at 22×, flat $0.88
  dividends, no weights, tied to the model by test. The local build has closes only
  through Dec 18 ($282.49): −10.9%, 3.1% and 13.2%; Base 15% line $164.47; the gate fails.
  The consensus-path and video-risk cases were dropped; they stay in the Nov 22 report.
- Lue keeps 25× as the exit ceiling. Checked it against stored GAAP P/E history and the
  framework's rule; the proposed test for who earns 25× is in 05, not applied.
- 1,065 Python and 117 Node tests passed; Ruff clean. Home (dark) and eight GOOGL tabs
  (both themes) checked in the browser, console clean.

## 2026-12-22: GOOGL rebuilt on the MSFT and META rules; portfolio caution check (`v0.10`)

- New research-only GOOGL report and model: at $290.16 and 22×, Bear −11.4%, Base 2.6%,
  Bull 12.6%; Base 15% price $164. The terminal keeps the Nov 22 cases until Lue decides.
- First pass kept the old $320–360B spending with flat margins and gave Base −0.4%. That
  stacked two cautions, so Base spending is $300B a year, in line with MSFT per new
  dollar of sales. Bull now earns the cash margin recent filings show.
- Compared Base assumptions across the 29 companies on Home. Uneven exit multiples and
  AVGO's AI growth against flat hyperscaler spending are in 05 for a decision.

## 2026-12-22: MSFT adopts the Dec 22 cases; original META report reviewed (`v0.10`, decision 279)

- Replaced the Dec 15 MSFT scenarios with the Dec 22 Bear/Base/Bull at 22×, flat $3.92
  dividends, no weights, Dec 21 price of record. At $458.76 the annual returns are −3.20%,
  +7.14% and +15.27%, tied to the model by test. The local build has closes only through
  Dec 18 ($452.15): Base 7.5%, 15% line $323.88, PEG gate fails.
- Read the original Dec 12 META report against r2 and the filings. The conclusion holds,
  and r2 keeps its numbers. Gaps to fix after Q4 results are in 05: the New Mexico
  penalty, AI revenue in Bull and the undisclosed server share.
- 1,058 Python and 117 Node tests passed; Ruff clean. Home and eight MSFT tabs checked in
  the browser, console clean.

## 2026-12-22: Connect phase research to the original thesis (`v0.10`)

- Updated the local `phase-research` skill after comparing the original MSFT
  report, Dec 15 forecast and Dec 22 proposal. Require lead-owned judgments,
  explicit links from business debates to model drivers, conditional checks
  on reinvestment and comparable return bridges. A focused revision does
  not supersede the original business review. No framework, report or site edits.

## 2026-12-22: Microsoft AI investment rebuild (`v0.10`, research only)

- Added the Group 1 December 22 MSFT proposal and offline model. Compared
  demand with commissioned equipment after renewals, checked post-exit needs,
  removed automatic Base margin expansion and separated longer building lives
  from physical equipment replacement. At the Dec 21 $458.76 close, 22× Base
  gives 7.14% and a $323.88 PV at 15%. The FY27-based PEG still fails there.
- Verified the Base cash and valuation bridge; 1,058 tests including research
  privacy passed and Ruff was clean. No terminal or prior report edits.
  Review the assumptions before adopting; commands in 04, open items in 05.

## 2026-12-22: META adopts the r2 Stock cases (`v0.10`, decision 278)

- Replaced the old scenarios with unweighted Bear/Base/Bull at 22×, $2.10 annual
  dividends and no separate stakes. Dec 21 is the price-of-record date; the local
  build has closes only through Dec 18 ($712.46), not the $722.49 comparison.
  Only FY26E–31 owner EPS endpoints carry over. The terminal gate uses FY26E and
  Base growth, not the report’s case-specific FY27 EPS and FY27–31 growth.
  Updated Operations explanations and scenario tests. At $722.49 the three annual
  returns are −13.76%, −0.20% and +8.43%; Base at the local $712.46 is +0.08%.

## 2026-12-22: Home compares Base returns (`v0.10`, decision 277)

- Switched Home tiles, sorting and Clear 15% to the latest-close Base breakdown.
  Missing Base stays blank with a hover reason. Kept weights and extra cases on
  Scenarios, not in the Home summary. Added six display groups for 29 companies
  without changing the eight research folders. Added coverage and return tests.
  Verified all 29 tiles against their company exports. 1,041 Python and 117 Node
  tests passed; Ruff clean. Home checked in both themes at 500 and 1400px; console
  clean across all NFLX and META tabs. Remaining Home follow-ups are in 05.

## 2026-12-22: META investment-response scenarios (`v0.10`)

- Added the [r2 research note](../../companies/phase_research/Group-1-Hyperscalers/META-Phases-1-4-Dec22-2026-r2.md),
  offline scenario extension, inputs and tests. Preserved the Dec 22 reconstruction
  at `9937a41`. No site or company settings changed. See 04 for commands.
- Tested delayed cuts, sustained reinvestment, server replacement through FY33
  orders and lagged company-wide returns. Installed-mix Base FY31 after-SBC cash
  falls by $25.22B with unchanged EPS. Recheck capacity and service economics at
  Q4; see 10. Not a new market snapshot or full rerun.

## 2026-12-22: META research-only reconstruction (`v0.10`)

- Rebuilt Phases 1–3 from FY25 and Q1–Q3 filings, guidance, financing terms and
  December product news. New dated Group 1 report, standalone model, scenario inputs
  and tests. Reproduction in 04; open evidence in 10. The $230B FY27 case is a
  sensitivity, not verified consensus. Separated spend-only runs, correlated outcomes,
  replacement exposure and the Dec 21 fixed 22× comparison without stakes across
  three server mixes from the Dec 18 capped framework example with stakes.
- No change to the earlier report, terminal settings, weights, decision layer or site code.

## 2026-12-21: Home page: weighted latest-close returns only (`v0.10`, decision 276)

- At Lue's request, removed the research-date price toggle and `terminal.homeBasis` (old value ignored,
  not migrated), then chose weighted-only: Home ranks and shows only the
  probability-weighted return at the latest close (`scenarios.today.weighted_irr`). No
  Base only badge or base-case fallback; a null weighted return (GOOGL, ISRG, MSFT, WM:
  "No probabilities in research") shows an em dash, with the research's existing
  `probability_note` in the tile tooltip. Tiles stay present; numeric returns sort first
  (negative before null), and only numeric weighted returns are eligible for Clear 15%.
  Bear/base/bull latest-close returns stay in the tooltip; heading, banner, case bar,
  sorting and tooltip are latest close. `data/summary.js` drops the research-price fields
  and the Base-only note. Company Scenarios untouched (payload keeps research-date `irr`
  / `weighted_irr`; UI unchanged).
- Spot checks against the full payloads: NFLX 17.7689% (17.8%) at $61.53 (cases 11.8% /
  18.5% / 22.3%); GOOGL `expected` null with "No probabilities in research" at $282.49
  (cases -3.4% / 8.5% / 14.0%; Base case 8.5% below 15%). Clear 15%: NFLX 17.8%, AVGO
  15.8%, CNSWF 15.8%.
- Tests: `tests/test_home_summary.py`, `tests/home_page.test.cjs` (stale
  `terminal.homeBasis` ignored, nulls after negatives, Base case 20% not eligible for
  Clear 15%, notes, tooltip). 1013 pytest, 117 Node, Ruff clean. Browser (headless Chrome
  CDP): Home at 1400 and 500px light/dark, tile/Back/Forward/banner/logo links, console
  clean on Home and all nine NFLX tabs; screenshots looked at.

## 2026-12-21: Home page, design B (`v0.10`, decision 275)

- Lue chose design B of three real-data mockups (ranked table, grouped tiles, morning
  brief), then asked for less small text. `research_group` in every company.yaml (the
  phase_research folder; number and name parsed from it, tested against the folders).
  `terminal site` writes `data/summary.js` (~22 KB; one row per company from the exported
  payload: both price bases, base-only fallback, cases, status, gate, zone, research age,
  next print). No ticker in the address (or `#home`) shows the groups as tiles sorted by
  expected return, a "Clear 15%" line and a research-date toggle; logo and dropdown Home go
  there; deep links unchanged.
- Spot checks against the company files and the database: MA 7.38% and CEG 10.41% at the
  research-date price; NFLX 17.8% today (close $61.53, Tiingo); BRK-B "sell most".
- Tests: `test_home_summary.py`, `tests/home_page.test.cjs`. 1013 pytest, 116 Node, Ruff
  clean. Browser: light and dark at 1400 and 500px, tile -> company -> Back/Forward, console
  clean on home and all NFLX tabs; no real phone.

## 2026-12-21: Insider card, ADR note and one amount format (`v0.10`)

- Lue asked why TSM's insider dots sit below the price line. They are Taipei ordinary-share
  trades on the ADR basis (5 shares per ADR, decision 268); the ADR trades at a premium.
  Lue chose to say so on the card. `form4.trades` adds `per_adr` (the ADR ratio on a
  converted line, else 1), exported with each trade; the subtitle adds the note only when a
  plotted line was converted (TSM; ratio from the data), and those hovers say "per ADR
  equivalent". Checked: Chuang's sale, 40,000 ADR-equivalent shares at $349.15 = $14M.
- Amounts on the card use `fmtMoney(v, true)`: $14M, $3.5M, $822K, $3.8K, $640; "—" for none
  (was "$822,089.40" and "$0.00" beside "$14M"). The summary drops empty amounts.
- Follow-up (Lue: dots on the line): converted lines are drawn at that day's ADR close (last
  close on or before the trade date, `closeOnOrBefore`); the hover keeps the price and value
  paid and adds the ADR close and a derived "worth at the ADR close". Size, table and totals
  stay on the paid value. Chuang's May 19 sale: drawn at $392.61 (Tiingo close), paid $349.15.
- Tests: `test_form4_plans.py` (per_adr, export fields), `tests/insider_card.test.cjs`.
  Browser: TSM light/dark at 500, 659 and 1400px; MSFT dark desktop; console clean.

## 2026-12-21: December scenario refresh, one return basis (`v0.10`, decisions 273-274)

Lue's Dec 21 answers, case by case (decision 274). Every number checked against the quoted
report section and the Tiingo close on `as_of`; each case IRR recomputed outside the engine.

| | as_of close | Weighted (engine / report) | Notes |
|---|---|---|---|
| BRK-B | Dec 11 $560.72 | 4.64% / 4.6% | ex-stakes $21.88, $145 stakes, 19x |
| SAFRY | Dec 10 $84.42 | 9.73% / 9.1% | 25x; report at derived $86.28 and May dividends |
| GFL | Dec 11 $41.13 | 6.71% / 6.6% | central $5.19 stakes for every case |
| BN | Dec 11 $41.62 | 8.16% / 8.0% | Management-like as Bull; ex-carry at 17.1x |
| BAM | Dec 11 $51.21 | 11.71% / 10.0% | report taxes and grows dividends |
| CEG | Dec 11 $225.93 | 10.41% / 10.4% | Political bear 30 / Base 40 / Haircut 30 |
| QCOM | Dec 11 $155.65 | 6.53% / 6.4% | |
| MA | Dec 11 $661.33 | 7.38% / 7.4% | report's owner EPS basis $19.74 |
| V | Dec 11 $429.40 | 6.42% / 6.4% | $12.87 |
| SPGI | Dec 11 $459.89 | 8.45% / 8.4% | $17.37; $4.15 dividend read as FY27 |
| MSFT | Dec 15 $422.28 | none (base 11.85% / 12.0%) | Dec 15 proposal, 22.8x, flat $3.92 |
| SNPS | Dec 17 $474.32 | 9.80% | decision 248 anchor; at $435: 11.72% / 11.7% |

- Engine (decision 273): with stakes, the Return breakdown total and hold/trim/sell status
  now use the whole-share return the tiles show (`today_view`'s `cash_basis`). BRK-B at
  $576.17: base breakdown 5.28% -> 4.05%, status trim -> sell most. GFL 9.42% -> 8.40%,
  hold. AXON totals equal its tiles, still sell most. 23 of 29 exports identical; NFLX,
  SAFRY, TCEHY gain only `no_exit` ("No exit (stress reference)").
- MSFT kpis.yaml `scenario_warning` removed (the adopted proposal is on the current base).
- Tests: `test_brkb_safry_gfl_scenarios.py`, `test_december_scenarios.py`,
  `test_december_scenarios_bn_bam_ceg_qcom.py`, `test_scenario_return_basis.py`; updated
  `test_scenario_cases.py`, `test_brkb.py`, `test_gfl_kpis.py`, `test_bn_de.py`,
  `test_ceg.py`, `test_qcom.py`, `test_visa.py`. Scenarios checked in Chrome for all 12
  (light/dark, 500px).
- Left: 05 (dividend method, GFL per-case stakes, gate basis, conditional caps, MSFT labels).

## 2026-12-21: 6-K earnings releases (`v0.10`, decision 272)

- Lue chose reading each 6-K's own release. New `sec/sixk.py` classifies every 6-K since
  `price_start` from its main document (lowest EX-99 by the SGML header, else the 6-K
  after its cover signature) by headline or lead sentence, checking the subject against
  the registrant's name at filing time. New table `earnings_releases`;
  `position.dated_releases` merges them with 8-K Item 2.02 for earnings reactions, buy-zone
  expiry, next print and the calendar. ASML 48, BN 48, GFL 27, TSM 47, BAM 8 (2022Q4-
  2024Q3). First fetch 2,876 SEC requests, cached. Tests: `test_sixk.py` (28).

## 2026-12-21: History from 2016, BN's new parent (`v0.10`, decision 270)

- MSFT and ISRG start at FY2016 (annual only, `annual_only`: ASC 606 restated the year, not
  its quarters). AVGO starts 2016Q1 from Broadcom Limited (CIK 0001649338) via `fact_ciks`,
  with a Feb 1, 2016 Broadcom Corporation break and ten amortization plus two share-count
  values excluded with quoted reasons. BN starts 2016 (40-F years; 2017-22 Q1/Q2 from
  half-year 6-K XBRL), with the Dec 2022 asset-manager distribution as a break (Lue). BN
  also reads the new parent's CIK 0002161815 (IFRS and cover facts only). CEG keeps 2023
  (decision 146, Lue). `eps_rebuild` honours `fact_exclusions`.
- Spot checks: MSFT FY2016 revenue $91,154M; ISRG 2016 $2,706.5M; AVGO FY2016 $13,240M
  (quarters sum to it); BN 2018 $56,771M. Checks: MSFT 702/0/131, ISRG 569/0/100, AVGO
  638/0/74, BN 161/0/74. Tests: `test_history_sources.py`.

## 2026-12-21: QCOM latest revenue, MSFT 2017Q1 buyback flag (`v0.10`)

- QCOM 2026Q4 revenue was present ($10,322M = FY $43,120M less nine months; the release
  prints 10,322; quarters sum to the year). No change. MSFT 2017Q1: the flag is two filed
  numbers on different bases (cash repurchases include tax withholding; the 63M shares are
  the program only). Kept and explained in DATA_NOTES.

## 2026-12-21: Company-tab names, dates, BAM insiders, ticker dropdown (`v0.10`, decision 271)

Three fixes to the Company tab.

- **Insider names.** Form 4 `rptOwnerName` is EDGAR's "LAST FIRST MIDDLE" order, often in
  capitals. `form4.display_name` shows it as "First Middle Last": all-capital names
  re-cased (O'Brien, Lavizzo-Mourey, McBrady), mixed-case names left as the filer spelled
  them (McGrath, Van den hove), a lone initial gets its point, Jr./Sr./II-IV go last, and
  surname particles stay together ("Aart de Geus", "Yann Le Pallec"). Chinese names are
  filed family name first too, so "Wei Che-Chia" reads "Che-Chia Wei" (TSMC's 20-F: "C.C.
  Wei"). Entities and joint filings' entity owners stay as filed. Seven people the rule
  can't place have a sourced company.yaml `insider_names` entry, keyed by owner CIK: GOOGL
  Sergey Brin, MA Sachin J. Mehra (both filed first-last), CEG Ashish K. Khandpur, CDNS
  Alberto Sangiovanni-Vincentelli, V Kelly Mahon Tullier, INTC April Miller Boise, INTC
  Lip-Bu Tan. The filed name stays as `insider_filed`. A person is now identified by owner
  CIK for single-owner filings, so GOOGL's John L. Hennessy, INTC's Steve Sanghi and META's
  Tracey Thomas Travis (each filed under two spellings) count once. All 493 names across
  the 23 companies with Form 4s were checked by eye. The display names apply on the site
  (Profile CEO, chart hovers, by-insider table), `terminal company` and the report.
- **Headcount dates.** A filed as-of date that is a day is shown in ISO ("December 31,
  2025" becomes 2025-12-31, the same as the manual dates), and the filing's words are kept
  in `as_of_filed`. BRK-B's "the end of 2025" and SNPS's "fiscal 2026 year-end" are shown
  as filed.
- **BAM insiders.** All 8 Form 4s in BAM's index from the last 3 years list BAM Ltd. as one
  of the reporting owners, and the issuer is someone else: Brookfield Real Estate Income
  Trust (CIK 0001713407; 7 filings, e.g. 0001193125-26-139182) or Oaktree Acquisition Corp.
  III Life Sciences (0000950170-24-119552). EDGAR's issuer ownership page for BAM's CIK
  lists no reporting owners. Its CEO Bruce Flatt and Vice Chair Cyrus Madon have no BAM Form
  3 or 4 under their own CIKs (their latest are for Brookfield Corp Ltd.). BAM's 10-K has
  no Section 16(a) section. So no `form4_ciks` entry applies. The filings pass records
  other-issuer Form 4s (`filing_text_facts` key `form4_other_issuer`), and an empty insider
  card says why (`insiders.reason`; also `terminal company` and `terminal gaps`).
- **Ticker dropdown.** `renderControls()` sets the dropdown from `state.t`, so a hash-only
  change (Back, an edited link) no longer leaves the old ticker showing.
- Files: `sec/form4.py`, `metrics/profile.py`, `pipeline.py`, `company.py`, `cli.py`,
  `site/export.py`, `site/gaps.py`, `site/static/app.js`; company.yaml for GOOGL, MA, CEG,
  CDNS, V, INTC. Tests: new `test_insider_names.py` (with BAM's 0001193125-26-139182 in
  `tests/fixtures/form4/`), updated `test_filing_consistency.py`, `test_form4_plans.py`,
  `test_phase5.py`, `test_profile_manual.py`, one Node test in `ui_hybrid.test.cjs`.
  `terminal filings --offline` re-run for BAM, ASML, GFL, then the site built.
- Left: 05 (insider display names).

## 2026-12-21: Company-tab data gaps (`v0.10`, decisions 267-269)

Lue: fill the Company-tab gaps, starting from CNSWF's near-empty tab. Four parts.

- **Cited manual profiles (267).** `company.yaml` `profile` is a strict model
  (`ManualProfile`): website, description, plus ceo / hq / exchanges / industry /
  incorporated / headcount, each with source, url and as_of. They fill only what EDGAR
  submissions, Form 4 titles and the annual-report headcount leave blank, shown with a
  linked [L] note (`metrics/profile.py: with_manual`). Filled: full profiles for CNSWF,
  SAFRY, TCEHY; CEO for ASML, BAM, BN, BRK-B (Greg Abel, CEO since Jan 1, 2026, per the
  FY2025 10-K), GFL. New `news.yaml` for CNSWF (19), SAFRY (18), TCEHY (17): the companies'
  own releases, Dec 2025 to Dec 2026, headlines and links only. Tests:
  `test_profile_manual.py`.
- **Headcount from 20-F and 40-F.** The filings pass reads the latest 10-K, 20-F or 40-F
  (a 40-F's Exhibit 99 documents in order; 99.1 is the annual information form). Rule:
  the stated year-end total headcount; no FTEs, averages, undated figures or sums. ASML
  44,175, TSM 90,557, GFL approximately 15,000, all at Dec 31, 2025. BN stays blank (no
  dated total). Files: `sec/filings.py`, `pipeline.py`, `metrics/profile.py`;
  tests in `test_filing_consistency.py`, `test_filings_lock.py`.
- **Insider trades (268).** TSM's 347 lines are genuine TSMC Form 4s; 277 code-P lines are
  ESPP-administrator buys, now marked `espp` from their own footnotes and counted apart
  (365 days: 41 buys $3.49M, 2 sales $13.97M, 277 plan buys $1.07M). Ordinary-share lines
  are in ADR equivalents (shares ÷ 5, price × 5); they sit a median 11% below the ADR
  close, the ADR premium. BN's old CIK's 45 Form 4s are Brookfield as an owner of other
  stocks; its insiders file under successor CIK 0002161815, read through the new
  `form4_ciks` (8 Form 4s, 20 lines). New `insider_trades.espp` column; table rebuilt
  offline for every ticker, line counts unchanged. Tests: `test_form4_plans.py` with
  unedited filings in `tests/fixtures/form4/`.
- **Piotroski (269).** CDNS cost of revenue = sum of `CostOfGoodsAndServicesSold` over its
  product/service members (equals Item 7's total, FY2025 $722.3M): 6/9, and gross margin
  now shows on Financials. Partial scores where an input is absent in every year: MA 8 of
  8, V 7 of 8, BN 7 of 8, CEG 6 of 8, BRK-B 2 of 6. n/a details and blank reasons name the
  missing input, years or acquisition. Tests: `test_piotroski.py`.
- Checks: full site build, pytest, Ruff, Node, Company tab in Chrome for the changed
  tickers (light/dark, 500px). What is left: 05 (BAM Form 4s, manual-profile refresh,
  blank Piotroski cases).

## 2026-12-21: AAPL, ROAD and META Phase 4 reruns (`v0.10`, decision 266)

- AAPL, Dec 14 rerun: $8.82 FY26 clean EPS, direct FY31 Bear/Base/Bull EPS
  $10.46 / $13.07 / $15.65, 25/50/25 in table order and a 25x decision exit. The
  terminal keeps its filing-derived dividend payout. Weighted IRR is −0.47% at the
  Dec 11 close ($338.65), −0.42% at the Dec 18 close ($337.76).
- ROAD, Dec 12 rerun: $2.65 FY26 base, direct FY31 Bear/Central/Bull EPS
  $4.77 / $6.29 / $8.23, 25/50/25 and a 20x decision exit, with no dividends.
  Weighted IRR is +10.60% at the Dec 11 close ($76.14), +11.36% at the Dec 18 close
  ($73.58). The four extra paths stay outside that blend; the terminal's FY26 basis
  is distinct from the report's FY27/FY28 comparisons.
- META, Dec 12 rerun: $30.34 FY26E base, $2.10 in annual cash dividends, and Lue's 22x
  decision exit. The report's §3.2 explicitly gives 25/50/25 for Bull/Base/Plateau
  and discusses substituting Bear for Plateau as a different blend. The terminal shows
  Bear separately, with its probability null and an explicit exclusion from weighting.
  Unknown standard-case probabilities still block the blend. The engine's weighted IRR
  is +4.35% at the Dec 9 close ($651.17), +2.48% at the Dec 18 close ($712.46).
- The 29-company site built; 847 Python and 106 Node tests passed, and Ruff lint and
  whitespace checks were clean. Headless Chrome had no page-console errors across all
  nine META tabs. Checked the Bear label, weighted return, Plateau disclosure and calculator
  reset, light/dark layouts at desktop and 500px, plus weighted AAPL and ROAD and the
  MSFT missing-probabilities row.

## 2026-12-21: TCEHY FY31 haircut stress (`v0.10`)

- Added the Dec 14 report's §3.5 haircut: 20% off FY31 Base core EPS, or RMB26.52,
  separate from flat FY26 EPS and excluded from case weights. Dividends, stakes
  and main-case results are unchanged. At the $44.77 Dec 11 close, returns are
  3.3154% at 10x and 4.4083% at 10.7x. The computed 10.7x exit is $51.8519
  ($51.9 rounded to one decimal; the report prints $51.8).
- Site rebuilt for 29 companies. All nine TCEHY tabs were console-clean; checked
  Details and light/dark layouts. The commit's isolated tree passed 843 pytest
  and 106 Node tests, Ruff lint and whitespace checks. A concurrent shared-tree
  run had one failure in the unrelated META placeholder test.

## 2026-12-21: TCEHY Phase 4 Dec 14 rerun (`v0.10`, decision 265)

- Verified the stored Dec 11 Tiingo TCEHY close is $44.77 and DGS10 is 4.88%.
  The report confirms one ADR per ordinary share. Converted its RMB figures at 6.7088:
  FY26 core EPS RMB22.13; FY31 Bear/Base/Bull/Erosion RMB22.00/33.15/38.13/25.61,
  weighted 15/50/20/15%; annual cash RMB4.54; held-flat stakes RMB64.1. The rule fixes
  10.7x. Replaced the old retreat and 13.6x figures; 9.5x is the report's lower-multiple
  test. At 10.7x the dated 15% entry is $33.31, trim is $45.43 and sell-most is $52.13.
- Added a mutually exclusive flat annual dividend model. Whole-ADR base IRR at the
  dated close is 8.2063%; mean case IRR is 7.0458%, versus 7.2241% when taking one IRR
  on weighted exit cash flow (the report's 7.2%). At the latest stored close of $43.40
  (Dec 18), base and weighted returns are 8.8992% and 7.7317%, with hold status on the base.
  Technicals uses the $33.31 entry at the fixed multiple. Existing payout models'
  behavior is preserved. See 05 for the different gate basis and the unresolved FY31
  haircut stress and legacy technical zones.
- Checks: the 29-company site built; 837 pytest and 106 Node tests passed; Ruff was clean.
  Headless Chrome showed no console errors across all nine TCEHY tabs and a TSM payout
  check. Checked Scenarios in light, dark and at 500px; changing the calculator to three
  years gave $37.40 at 15%, reset restored $33.31, and Technicals showed the same $33.31
  buy-zone ceiling. The other 28 scenario exports and technical entry zones exactly match
  `f523d34` on the same database.
- Review follow-up: a valid cash-flow IRR remains available to the status check even when
  price-only CAGR is unavailable. The breakdown leaves the dependent effects blank. The
  reverse DCF uses a supplied flat amount (including zero) ahead of payout, matching the
  cash-flow helper. An offline TCEHY fixture distinguishes the exact Dec 11 report inputs
  from prior and latest market rows. The actual Tiingo and FRED rows were also checked in
  the local database. The regression tests supply the IRR to the breakdown directly;
  the existing solver still requires a positive exit. Full suite: 843 pytest and 106 Node
  tests, with Ruff clean. Verified all 29 exports in the rebuilt site manifest, then
  rechecked all nine TCEHY tabs, the calculator, Technicals, and TSM's payout in Chrome.

## 2026-12-21: NFLX Phase 4 Dec 14 rerun (`v0.10`, based on `2405090`)

- Moved the scenario date to Dec 11 and removed the manual quote. The stored Tiingo
  close is $61.89 and FRED DGS10 on that date is 4.88%. The report's FY26 scenario
  starting EPS is $3.06; direct FY31 Bear/Base/Bull EPS are $5.96 / $7.19 / $8.42,
  with weights 25/50/25.
- Kept 18/20/22x case inputs with the active 20x cap (18/20/20x applied). On Dec 11
  that produces a site-weighted return of 17.63%. The report values its $7.19 weighted
  EPS at common 20x / 18x exits (18.37% / 15.90%); those also equal the base-case band.
  The site tiles, exit-multiple grid and stress table use the latest close when
  available; the sensitivity grid and dollar lines use the dated snapshot inputs.
- Rebased only the Phase 4 golden block. At 18x / 20x: 15% entry $64.34 / $71.49,
  7.88% trim $88.57 / $98.41, 4.88% sell-most $101.99 / $113.32. Reverse DCF at 10%
  and 20x implies 10.25% EPS growth; flat FY26 EPS at 18x returns −2.30%. Verified
  independently using five-year geometric returns and discounted exits. Offline
  fixtures verify both market inputs resolve on Dec 11.
- Kept the legacy −15% stress on FY26 EPS. The report's separate §3.5 haircut is
  20% off FY31 base EPS ($5.752 after the haircut; returns 10.84% / 13.20% at
  18x / 20x). Driver verification stays pending: the rounded assumptions and the
  terminal's buyback/share timing do not reproduce the report's path. WBD adjustments
  and the Phase 3 basis were left as they were.
- Checks: the site built; 835 pytest and 106 Node tests passed; Ruff was clean.
  Headless Chrome showed no console errors on all nine NFLX tabs. Checked Scenarios in
  light and dark and at 500px: at the latest stored $61.53 close, tiles show 11.8% /
  18.5% / 22.3%, weighted 17.8%; the price lines match the Dec 11 snapshot. The haircut
  has no single selected exit, so its returns are in the grid and stress table.

## 2026-12-21: Chart history and Operations cleanup (`v0.10`, based on `2405090`)

- Financials, Operations and Valuation start at the first plotted fiscal period or day
  inside the selected range, in the grid and expanded chart. Zero counts as data. Later
  blanks and disclosure markers stay in place, range badges use the shortened chart
  extent, and CAGR bands continue to use full history.
- Eight ids now use `capital_return`: AAPL, ASML, BRK-B, CDNS, META, MSFT, SAFRY and TSM.
  Six charts already used it, for 14 altogether. An existing valid `op:capital_return`
  choice wins; if the valid old `op:buybacks`, `op:cash_returns`, `op:shareholder_returns`,
  `op:capital` and `op:sbc_shares` choices agree, that range carries forward. The legacy
  `op:shares` key is shared with other share-count charts, so it isn't migrated.
- Removed ten Operations duplicates: generic EPS (AXON, ISRG, MA, MLM, ROAD, SPGI),
  standalone diluted shares (CEG, INTC, MLM), and ROAD FCF vs SBC (the same two series as
  Financials → Free cash flow → FCF & SBC). ROAD's write-up compares TTM SBC with TTM
  FCF, with a 15% threshold (FY2026: $38.4M / $161.8M, 24%). Company-specific EPS, mixed
  share and capital-return charts, and stock-pay ratios and comparisons with additional
  series stay on Operations.
- The standard Financials Stock-based compensation card was already wired to `sbc`; added
  tests through that card and its export. The site built all 29 companies. SBC has values
  for 25 in Quarterly and TTM and 26 in Annual. CEG's Annual card has values; BN, CNSWF
  and SAFRY have no SBC values in this local build.
- Checks: 835 pytest and 106 Node tests pass; ruff clean. Chrome console clean on all nine
  tabs of ASML, GOOGL and ROAD. ASML Revenue starts 2023Q1 (Quarterly, 15 points and
  "3.8Y of data" on 10Y), 2023Q4 (TTM) or FY2016 (Annual). ASML P/E starts Jan 24, 2024
  (730 trading days and "2.9Y of data" on 10Y). GOOGL's EBITDA keeps its 2025Q4 gap on
  All. Checked range migration, matching expanded charts, zoom/reset and light/dark
  screenshots.

## 2026-12-21: Fundamentals history from 2016 where filings allow (`v0.10`, not committed: lead to review; decision 262 proposed)

- Asked (Lue, via the lead): a common 2016 start (`history_start`) wherever the filings
  allow; shorter real histories keep theirs. 2015 starts (AMZN, GOOGL, META, NFLX) left.
- Moved to 2016, rebuilt and checked (pass / fail / flag before → after; fails 0 both):
  SNPS 2017 → 2016 (585/0/149 → 648/0/150; +4 quarters, FY2016); CDNS 2017 → 2016
  (578/0/45 → 634/0/46; +4 quarters); ASML 2023 → 2016 (111/0/12 → 144/0/188; FY2016-FY2022
  from the 20-Fs, 28 quarter slots blank: the 6-Ks carry no XBRL); TSM 2021 → 2016
  (302/0/13 → 304/0/99; FY2016-FY2020 from the 20-Fs, 20 quarter slots blank). The one new
  SNPS and CDNS flag is quarter_sum depreciation 2016FY (no quarterly depreciation tag, as in
  2017-2025). ASML's and TSM's new flags are quarter_sum "FY or a quarter missing" on the
  annual-only years and restatement-log lines (ASML: the ASC 606 restatement of FY2016-17 in
  the 2018 20-F, "latest is used").
- Spot checks: SNPS FY2016 revenue $2,422.532M (`Revenues`, 10-K 0000883241-16-000027);
  CDNS FY2016 $1,816.083M (10-K 0000813672-17-000006 first filed, same in 0000813672-19-000008;
  quarters 447.862 + 453.021 + 446.220 + 468.980); ASML FY2016 net sales EUR 6,875.1M as
  restated for ASC 606 (20-F 0000937966-19-000007: "6,794.8 / 80.3 / 6,875.1"), $7,608.1M at
  DEXUSEU; TSM FY2016 revenue NT$947,938.3M (20-F 0001193125-19-108390), $29,414.9M at DEXTAUS.
- ASML company.yaml: `operating_cash_flow` second candidate `...ContinuingOperations` (the
  2016-2018 20-Fs' tag; FY2016 EUR 1,665.9M); `dividends` second candidate
  `PaymentsOfOrdinaryDividends` (FY2019 on; FY2023-25 now tie to the typed quarters, three
  flags gone); four `fact_exclusions` for the minus-signed stated tax rates of FY2016-17
  (both vintages each; ASML re-tagged positive from the FY2020 20-F; text quoted). FY2016 R&D
  is not tagged: blank. TSM company.yaml: D&A `or_concepts` DepreciationExpense +
  AmortisationExpense for FY2016-20 (equal to the cash flow lines where both exist); diluted
  shares FY2016, 2018, 2019 not tagged: blank; SBC before 2019 not tagged.
- Code: `FactIndex` (`normalize/build.py`) keeps every exclusion listed for one concept and
  period (one per vintage); before, the last one silently replaced the others. Test
  `tests/test_asml_history.py`.
- Tried and reverted (05 B lists what each needs): MSFT (FY2016 quarters restated inside the
  year, so neither first-filed nor latest is consistent), ISRG (a `bases` ASC 606 break
  blanks zero-filled flows and buyback shares in later periods), AVGO (FY2016 annual-only,
  built as one "2016Q1"). Not tried, by their documented reasons: BRK-B, CEG, ROAD, BN, GFL,
  BAM, CNSWF, SAFRY, TCEHY. GFL's quarters start 2024Q1 because its 6-Ks carry no XBRL and
  the typed ledger (decision 235) begins with the continuing-operations basis (2024 =
  prior-year columns of the 2025 releases); FY2022-23 are 40-F years only.
- Checks: 834 pytest, ruff clean (5 files of other agents' work need `ruff format`), 101
  Node tests, `terminal site` built. Browser (OpenCode, file://): ASML Financials Annual All
  2016FY-2025FY, 5Y CAGR now filled, 10Y "—"; Quarterly All draws 2016Q1-2022Q4 empty (screenshot);
  SNPS quarterly 10Y CAGR filled; TSM annual 2016FY on; CDNS TTM from 2016Q4; no errors
  on any tab of the four companies.
- Left: the Quarterly/TTM blank span for annual-only years (site, app.js: trim leading
  empty periods or type the quarters); the hard cases in 05 B.

## 2026-12-21: One scenario case set for all 29 companies (`v0.10`, not committed: lead to review; decision 259 proposed)

- Asked (Lue, via the lead): Bear / Base / Bull in that order everywhere, by id; "Central"
  renamed Base; a missing case shown as "Not in research"; a probability row that is never
  hidden; weights only where the research states them; `entry_price: null` everywhere (the
  Tiingo close on `as_of`), with a before/after table.
- Engine (`valuation/scenarios.py`): `ordered()` puts bear, base, bull first and the extra
  cases after in file order, so every consumer (tiles, Return breakdown, heatmap, CLI,
  report) gets one order. `missing_cases()` lists the standard ids a file lacks, exported
  as `missing_cases` and never valued. `weights()` takes probabilities only from the file:
  none → "No probabilities in research"; an extra case without one counts 0 (decision
  248); a standard case without one, while others have one, leaves the set unweighted.
  Each case carries `case` (Bear / Base / Bull). `today.weighted_irr` is the weighted IRR
  at today's close, the same return the tiles show. Before, any null (SAFRY's management
  floor) blanked the weighted return; SAFRY now gets 8.8% at the as-of close.
- Site (`app.js`, `styles.css`): standard cases are headed Bear / Base / Bull, followed by
  the research name when it differs ("Bear · AWS slows 2028"); a missing case is a dashed
  "Not in research" tile in its slot; one row under the tiles gives the weighted return
  with its weights, or the reason. The exit-multiple heatmap lists its rows bear, base,
  bull from the top (before, Plotly drew the first row at the bottom). Return breakdown
  uses the same names. `gaps.py` lists each placeholder; the CLI and the Markdown report
  print the reason in place of "— (set probabilities)".
- Yaml: GFL and ROAD `label: Central` → `Base` (comment keeps the write-up's word).
  `entry_price: null` in 26 files, the old quote kept in the comment. NFLX keeps $63.95:
  with the Tiingo Nov 10 close ($63.26) two Phase 4 goldens would fail (base 20x and
  re-rating 18x; the sell-most and flat-stress checks were flags). The Dec 14 rerun later
  superseded that basis (see the NFLX refresh above).
- Before / after (old quote → Tiingo close on as_of; base IRR at that price): unchanged
  for 24 companies (quote = close). SAFRY $88.26 → $87.57 (−0.78%), base 8.7% → 8.9%;
  TCEHY $44.63 → $44.77 (+0.31%), base 10.2% (weighted 10.2% → 10.1%); NFLX kept (−1.08%
  if it moved). No company is more than 5% off. CNSWF, SNPS were already null.
- Research check (two read-only agents): every non-null probability matches its report
  except TCEHY (three differ, `retreat` unsourced). CEG, ISRG, MA, NFLX, QCOM, BAM, BN, META,
  AAPL, BRK-B, SPGI, V and WM state weights the yaml leaves null. Most reports were rerun
  Dec 12-14 after the yaml, so many case figures are behind; all listed in 05 ("Scenario
  case set"), none changed.
- Tests: `tests/test_scenario_cases.py` (order by id for the engine and all 29 files,
  placeholders per company, weights rules, weighted return at today's close, null entry
  everywhere but NFLX, no "Central"); `tests/card_notes.test.cjs` (headings, placeholder
  tiles, the note row, the weighted row). 834 pytest, ruff clean, 101 Node tests.
- Browser (built site, `uv run terminal site`): Scenarios for MSFT, CEG, AMZN, NFLX, GFL
  (also SAFRY, TCEHY) in light and dark; console clean clicking all 9 tabs for the five;
  narrow at 500 px (headless Chrome's smallest viewport), tiles wrap two a row with no
  overlap. Weighted rows match the tiles by hand (AMZN 0.25×4.2 + 0.5×10.4 + 0.25×13.0 =
  9.5%).
- Left: Lue's answers in 05 (missing cases, mappings, unrecorded weights, TCEHY weights,
  NFLX price); decision 259 text; commit.

## 2026-12-21: Operations in the reporting currency, auto-scaled; remembered chart ranges (`v0.10`, not committed: lead to review; decisions 260 and 261 proposed)

- Asked (Lue, via the lead): (A) every Operations chart in the company's reporting currency,
  never mixed (ASML's cash and buyback charts and all of TSM's money charts were US$);
  (B) Operations money axes scaled like Financials, one scale per chart from the series
  shown; (C) a range chosen on a card kept when switching companies and between visits,
  2Y for untouched cards, Technicals and Insider the same; a range longer than the data
  degrades gracefully with a truthful label.
- A: `build` now also writes the untranslated build's reported quarters and halves to a new
  table `quarters_reported_currency` (`normalize/build.write_reported_currency`, called from
  `pipeline.build`; empty for US$ filers). `operations.Pool` reads `core:` from it for a
  foreign filer and raises "run `terminal build T`" when the rows are missing, rather than
  drawing US$ under a € axis. No FX back-conversion: the values come from filed_quarters.yaml
  as built before decision 109's translation. kpis.yaml presentation only: ASML
  `cash_conversion`, `shareholder_returns` and TSM `revenue_margins`, `capex_depreciation`,
  `cash_returns`, `rd` prefix `$` → `€` / `NT$`, subtitles and "how" text say EUR / NT$ as
  filed. SAFRY (€), TCEHY (RMB), GFL (C$) were already all in their own currency (manual
  inputs; TCEHY's core uses are a ratio and a share count). The Operations tab says once
  "Operations in reported currency: EUR. Financials are translated to US$." Rebuilt ASML,
  TSM, GFL, SAFRY, TCEHY (quarter counts unchanged).
- B: `opScaleAxis` / `opScaledAxes` in `app.js`: an axis with a currency prefix and a
  K/M/B/T suffix picks M, B or T from the largest value in range (a stack from its tallest
  column); kpis.yaml div/suffix still give the stored unit; hovers and bands unchanged.
  Ticks before → after: GFL segments `C$0M … C$2,000M` → `C$0B … C$2B`, leverage right axis
  `C$…M` → `C$0B C$5B C$10B`; SAFRY segment income `€0M … €2,000M` → `€0B … €2B`, FCF
  `€0M … €3,000M` → `€0B … €3B`, net income → `€0B €2B €4B`; CNSWF revenue `$0M … $3,000M`
  → `$0B … $3B`, net debt → `$0B $2B $4B`; ASML cash `$…B` → `€0B €5B €10B`; TSM revenue
  `$0B …` → `NT$0T … NT$1.5T`, capex `NT$0B … NT$400B`; TCEHY unchanged (`RMB 0B … RMB 200B`).
- Traced: ASML 2026Q3 buybacks €4,071.0M (filed_quarters.yaml `treasury_purchase: 4071.0`,
  ASML Q3 release); TSM 2026Q3 revenue NT$1,494.2B (`revenue: 1494243284`, NT$ thousands,
  TSMC Q3 statements); TCEHY 2026Q3 FCF RMB −78,833M (test); GFL, SAFRY, CNSWF values are the
  manual inputs as before.
- C: `chartRanges` saved to `localStorage` (`terminal.ranges`), restored at boot; key per card
  (`fin:revenue`, `op:segments`, `co:insider`), no ticker; an unknown or not-offered value
  falls back to the card's default. Technicals' `state.tr` was already in `terminal.state`.
  `plot()` measures the years drawn (`dataYears`: quarters/halves/years by count, dates by
  span plus step) and `rangeTag` shows "2.8Y of data" (title "Range 10Y: the data covers
  2.8Y, all shown.") in the card's title row and the dialog when the data is shorter.
- Tests: pytest `test_reported_currency.py` (RMB core, error without rows, US$ clears, every
  kpis.yaml money prefix matches the company currency); `test_googl_evidence` fake context
  gains `company`. Node `op_scale_ranges.test.cjs` (scales, stack, refs, hovers, saved
  ranges, fallback, Technicals state, data-years note). 834 pytest, 101 Node, ruff clean.
- Browser (OpenCode, local server): Operations ASML, TSM, SAFRY, GFL, TCEHY, CNSWF ticks as
  above, console clean; AAPL Revenue 10Y, Insider 5Y, Technicals 5Y → CEG: Revenue 10Y
  "2.8Y of data", Insider 5Y "4.9Y of data", Technicals 5Y "4.9Y of data" on all four cards;
  reload keeps all three; dialog shows the tag; ASML and CEG all tabs console clean; light
  and dark screenshots, narrow (one column) panel.
- Not fixed, reported: generic Operations charts differ by company (buyback charts named
  `capital_return` / `cash_returns` / `shareholder_returns` / `buybacks`; EPS, share-count
  and SBC charts on some companies only). Proposal in the lead's report.

## 2026-12-21: Share-count ticks; 11-year prices and fixed CAGR slots (`v0.10`, not committed: lead to review; decision 256 proposed)

- Asked (Lue, via the lead): (1) share-count axes with inline scaled ticks like the money
  axes (14d65e7), no rotated "M shares" title; (2) the same CAGR windows for every company:
  AAPL's Price card showed five CAGRs, CEG three, CNSWF two, because `pipeline.prices`
  fetched from `history_start_year`.
- Share axes: `finPlot()` in `app.js` scales "M shares" like "$M" (one scale per chart from
  the plotted bars), with `opAxis` and no prefix. AAPL Diluted shares: ticks `0 2000 4000`
  under a rotated "M shares" title before, `0B 5B 10B 15B` after (dialog `0B … 14B`); a
  sub-billion count reads `500M`. Hover unchanged (`14,630.318 M shares`); the YoY axis keeps
  `%`. No other tab plots share counts on a titled axis (Operations share charts already use
  kpis.yaml suffixes; Technicals volume keeps its `M` suffix).
- Price depth: `pipeline.PRICE_HISTORY_YEARS = 11`, `price_start(today)` = Jan 1 eleven
  years back (2015-01-01 now; `TERMINAL_TODAY` honoured), for every company and SPY. Refetched
  with one shared Tiingo session (the `update` price step, 30 calls). Starts before → after:
  2015-01-02 for AAPL (was 2016-01-04), AMZN (same), ASML (2023-01-03), AVGO (2017-01-03),
  AXON (2016-01-04), BN (2023-01-03), BRK-B, CDNS, ISRG, MSFT, SNPS (2017-01-03), CNSWF,
  SAFRY (2024-01-02), GOOGL, META, NFLX (same), INTC, MA, MLM, QCOM, SPGI, V, WM (2016-01-04),
  TCEHY (2023-01-03), TSM (2021-01-04); listed later: BAM 2022-12-01 (was 2024-01-02), CEG
  2022-02-02 (2023-01-03), GFL 2020-03-03 (2022-01-03), ROAD 2018-05-04 (same).
- Splits the deeper prices reach: `price_splits` failed for V (4-for-1, 2015) and BN (3-for-2
  in 2015 and 2020, plus Tiingo factors 1.007 on 2021-06-28 and 1.237 on 2022-12-12 for the
  BAM Re and BAM spin-offs). Added to company.yaml with quoted filings (V 8-K
  0001193125-15-025534; BN 6-K 0001102624-15-000551 and 0001171843-20-002265). New optional
  `price_distributions` list (company.py `PriceDistribution`, check in `checks/market.py`):
  a listed feed event passes as "a distribution, not a split" and does not adjust prices; one
  that matches no feed event is flagged. BN lists both spin-offs (6-Ks 0001171843-21-004541,
  0001193125-22-302324). Rebuilt BN and V: quarters identical. All 29 checks: 0 fail.
- Fixed slots: `cagrSpans()` and `priceCagrSpans()` return all five years; a slot the data
  does not reach is `{ y, missing }`, drawn "—" with the tooltip "no 5Y CAGR: price history
  starts 2022-02-02" / "history starts 2025Q1" / "no value for 2024Q3" (`missingStart()`).
  `*` break markers and the "needs a positive start and end" title are unchanged. The
  Operations amount band shows Latest + the five slots when none has a number (was Latest
  alone for a short series); the change band always shows vs 1Y/3Y/5Y. Node sweep of every
  band in the built site: 29 price bands, 3,338 Financials bands, 431 Operations CAGR bands
  all 5 slots; 220 change bands all Latest + 3; 29 Latest + 5.
- Price CAGRs now (close 2026-12-18): CNSWF 1Y -17.4%, 2Y -20.0%, 3Y -6.4%, 5Y +2.7%
  (2021-12-17 $1,743.34 → $1,992.00), 10Y +16.0% (2016-12-16 $453.00); CEG -24.2%, +10.1%,
  +31.9%, —, — (listed 2022-02-02). Price-card slots with a number went up for ASML, AVGO,
  BAM, BN, BRK-B, CDNS, CNSWF, GFL, ISRG, MSFT, SAFRY, SNPS, TCEHY, TSM; BAM and CEG (5Y,
  10Y), GFL and ROAD (10Y) show "—" for spans before their listing.
- Other numbers that moved (export diff, same DB before the refetch): beta (60 months where
  there were fewer) ASML 1.54 → 1.81, BAM 0.78 → 1.13, BN 1.52 → 1.58, CEG 1.73 → 1.13,
  CNSWF 0.74 → 0.98, GFL 0.63 → 0.66, SAFRY 0.85 → 1.04, TCEHY 0.50 → 0.27. MSFT valuation
  history gains 50 points (2016-10-20 to 2016-12-30, basis FY2017 Q1; TTM multiples blank).
  No other valuation history gained a point. Technicals: drawdowns, open gaps and earnings
  reactions span the 11 years; MA200 etc. now filled at the start of TSM's 5Y window; the
  3Y/5Y ranges of short-history names are complete; tiles and buy zones unchanged. New check
  flag: MSFT `buyback_price` FY2017 Q1. Not from the depth: ASML, GOOGL and MSFT had stale
  closes (Dec 15-16) and moved to Dec 18 (MSFT and GOOGL owner P/E crossed 25x, so their
  gate reads fail at today's price). Site data 43 → 44 MB.
- Tests: pytest (price start fixed and not read from history_start; distribution pass / stale
  flag / no adjustment; BN company files), Node (`fin_cards`: share ticks, Price and Financials
  five slots with reasons; `ops_cagr` updated to fixed slots). 821 pytest, 95 Node, ruff clean.
  Browser (OpenCode, local server): AAPL, CEG, CNSWF Overview light and dark; AAPL Diluted
  shares card, hover and dialog; CEG at 360 px (five slots wrap 3 + 2, no overlap; a single
  row would push "+31.9%" past 52 px cells); AVGO Operations at 360 px; console clean on
  every tab of the three companies.
- Left: see 05 ("From the 11-year price history"). A cached Tiingo file is reused without
  `--refresh` (the nightly `update` refreshes every company, so it fetches the new depth on
  its first run).

## 2026-12-21: Cross-company filings consistency (`v0.10`, not committed: lead to review)

- Asked (lead session, from an audit): earnings markers cut short for heavy filers, headcount
  missing for 10 10-K filers, no news for 6-K filers, 6-K earnings markers, the orphan
  `KKR.js`, and whether TSM's 347 insider trades are real.
- Full filing index: `pipeline.filings()` now stores `sec/archive.all_filing_rows()` (the
  `recent` block plus the numbered older pages, cached forever) instead of only `recent`
  (about 1,000 filings, mostly Form 4s). The latest 10-K is picked by date. Earnings
  reactions now start at the price history (2015) for every company: GOOGL 12 → 45
  (from 2015-10-22), META 10 → 48, NFLX 13 → 50, AMZN 24 → 48, MSFT 24 → 47, CDNS 28 → 48,
  AAPL 46 → 49 (from 2015-01-27); AVGO, CEG, ROAD, BAM unchanged (their SEC history starts
  later). Side effect: the Form 4 loop now covers the whole 3-year insider window; META's
  insider lines 3,018 → 5,640 (228 Form 4s were missing). NFLX 1,844 → 1,835 and AXON
  807 → 803 are the window's start moving to 2023-12-21 since the last filings run.
- Headcount: `sec/filings.py` `HEADCOUNT` is now one pattern per 10-K wording, each
  returning the number, the as-of date as stated and the qualifier (`Headcount`).
  `metrics/profile.py` exports `as_of`, `qualifier` and `headcount_reason`. The Company tab
  shows "more than 5,100" for AXON and the reason when blank. New values (latest 10-K):
  AAPL 167,000 (September 26, 2026; 0000320193-26-000026), AXON more than 5,100
  full-time (December 31, 2025; 0001628280-26-011360), CEG 15,339 total employees (table,
  December 31, 2025; 0001868275-26-000032), INTC 85,100 (December 27, 2025;
  0000050863-26-000011), MA 39,800 persons (December 31, 2025; 0001141391-26-000013),
  META 78,865 (December 31, 2025; 0001628280-26-003942), MLM 9,600 (January 31, 2026;
  0001193125-26-059193), QCOM 57,000 full-time, part-time and temporary workers (September
  27, 2026; 0000804328-26-000128), SPGI 44,500 permanent employees (December 31, 2025;
  0000064040-26-000013), and BRK-B 387,800 (the end of 2025; 0001193125-26-083899).
  ROAD and BAM stay blank with a reason (05). Existing values unchanged.
- News: `judgment/news.py` lists 6-K, 20-F and 40-F (and amendments) like 8-Ks, titled by
  form. ASML, BN, GFL, TSM 0 → 60. CNSWF, SAFRY, TCEHY show "No news: not an SEC filer …"
  (`news_reason` in the company export) instead of an empty table.
- 6-K earnings markers: not added; an earnings 6-K cannot be identified from the index (05).
- `KKR.js`: written by a build on Dec 12 before KKR was removed (decision 191); builds only
  overwrote the files they wrote. `site/export.py` `remove_stale_exports()` now deletes any
  `<TICKER>.js` the manifest does not list; it removed `KKR.js` in this build.
- TSM insiders: genuine TSMC Form 4s, mostly ESPP purchases priced per common share (05).
- Tests: `tests/test_filing_consistency.py` (older index pages, ten 10-K wordings from the
  filed text, ROAD not summed, foreign-form news, empty reason, stale exports);
  `test_phase5` parser test updated for the named tuple. Commands run: `terminal filings`
  for all 29 companies, `terminal site`. pytest 820 passed, 1 failed (`test_bn_de` BN
  splits, another agent's BN work in progress); ruff: 1 E501 in `tests/test_phase2.py`
  (another agent's); my files pass ruff check and format. Node tests 95/95. Browser:
  GOOGL Technicals 45 releases from 2015-10-22; AAPL, META Company headcount with as-of;
  ASML news lists 6-K / 20-F; every tab of ASML, GOOGL, META, AAPL, CNSWF, TSM opened with
  no page errors.

## 2026-12-21: One YoY rule for Overview and charts (`v0.10`, decision 243; new decision proposed)

- Asked (Lue): the Overview Metrics card left Revenue and Earnings growth (Q, YoY) blank
  ("—") when the year-ago quarter sat across an acquisition or restatement (BAM, CEG, GFL,
  MLM, SPGI), while the Financials YoY line showed the reported figure with an open marker.
  Overview now uses the same rule.
- Done: `metrics/valuation.py` `quarter_bases()` computes the quarterly YoY across a basis
  break and records it in `QuarterBasis.yoy_crossed`; `snapshot()` adds
  `revenue_yoy_q_x` / `earnings_yoy_q_x`. In `app.js`, `adjBases()` drops the same-key
  gate, and `yoyCell()` marks a crossed value `*`. Its tooltip names the quarter pair and
  the breaks (from `crossedBreaks`), and the card adds the `crossLine` footnote. "—"
  remains only when there is no year-earlier value above zero. Its tooltip gives that
  reason, such as AXON earnings: "2025Q3 net income is not above zero (-$2M)". The gap
  report (`site/gaps.py`) no longer lists a basis break as a blank reason.
- Values (Overview = Financials YoY, also recomputed from `data/terminal.db`): CEG 2026Q2
  revenue +23.0%* (7,504 vs 6,101 $M), earnings −38.9%* (513 vs 839), across Calpine
  2026-01-07. MLM 2026Q3 revenue +28.3%* (2,369 vs 1,846), earnings −38.2%* (256 vs 414),
  across Quikrete exchange 2026-02-23 and Lhoist NA 2026-08-21. BAM revenue +71.6%*, earnings
  +333.4%*; GFL +25.2%*, −118.6%*; SPGI −5.4%*, +5.4%*. AXON and QCOM earnings stay "—".
  Every rebuilt company's Overview YoY equals its Financials YoY for the basis quarter.
- Unchanged: gates, scores, tripwires (`judgment/thesis.py`), the framework and
  valuation medians still leave a cross-break pair out (decision 99); no
  Framework result changes. The export's `valuation_bases` still strips `_yoy_q`.
- Checks: site rebuilt; pytest 803 passed, 2 failed (`test_bn_de` BN splits and
  `test_phase5` headcount parser, both in files another agent is editing). Ruff: 1 E501 in
  `tests/test_phase2.py` (same). Node: 95 passed. In headless Chrome, CEG, MLM, AXON and
  SPGI had clean consoles on all nine tabs. Checked the CEG/MLM light and dark screenshots
  and MLM with an exclusion on (earnings −38.9%*). New tests are in `tests/test_basis.py`,
  `tests/test_gaps.py` and `tests/overview_yoy.test.cjs`.
- Left: not committed (lead agent commits). KKR's site file is stale (Dec 12) and
  absent from the manifest, so it was not checked.

## 2026-12-21: Financials money ticks (`v0.10`, decision 255)

- Financials charts now share Operations' tick styling for dollar values. Dollar totals use
  millions, billions or trillions according to the displayed series; per-share charts use
  dollars. This covers the standard charts, Owner EPS and FCF modes, costs, cash vs debt,
  and expanded charts. Shares, percentages and GOOGL's EBITDA Build table keep their units.
- Chrome check: AVGO quarterly revenue tick `20k` with `$M` became `$20B`; the 2026Q4
  revenue hover still reads `35,442.000 $M`. AVGO Operations' ticks were unchanged.
  Checked the AVGO modes, range, reset and expansion, INTC's millions and negative ticks,
  and the GOOGL Build table. All nine AVGO tabs were clear of browser warnings and errors;
  reviewed light, dark, and narrow screenshots.
- Rebuilt the site for all 29 companies; 802 pytest and 88 Node tests passed. Ruff lint
  passed; the separate format check flagged four pre-existing Python files.

## 2026-12-21: CNSWF scenario basis labels (`v0.10`, decision 254)

- Scenarios and the Technicals buy zone now label CNSWF's measure normalized free cash
  flow available to shareholders per share (FCFA2S/share), and its multiple
  price-to-FCFA2S. Other companies keep their wording. Tested that the labels change
  neither the calculator nor the valuation, gate and buy-zone results.
- All 29 companies rebuilt, 802 pytest and 85 Node tests passed, Ruff clean. Checked all
  nine tabs for CNSWF and NFLX in Chrome; reviewed light, dark and narrow views.

## 2026-12-21: Site cleanup and exclusion ranking (`v0.10`, decisions 252–253)

- Aligned chart cards, moved repeating notes into title help, made the return breakdown
  and tripwire tables full width and scrollable, and showed the reason for uncomputed
  Piotroski scores. Scenarios prioritize Bear/Base/Bull by ID with other cases collapsed.
  Tencent's T4 uses Tencent's reported unit: RMB −13.7B.
- Featured adjustments by standalone reported TTM P/E impact at the latest close or in
  the last five years. The remaining switches stay individually usable under More
  adjustments. AVGO: 5 of 21 featured; its IP transfer tax charge moved P/E from
  146.72x to 79.65x on Dec 3, 2024, checked against the reported valuation basis.
- Site rebuilt for all 29 companies and checked without prices. 797 pytest and 84 Node
  tests passed, Ruff clean. Checked light/dark desktop and narrow browser views, with no
  console errors across the nine tabs tested.

## 2026-12-21: Redact older tracked material (`v0.10`)

- Removed personal details from the current copies of the investment framework, AXON
  configuration comments, onboarding notes and project docs. Reworded the AAPL R&D
  tooltip to describe the filed expense and ratio only. No exported figures changed.
- The original framework is in the ignored `portfolio/` directory; older published Git
  revisions still contain the previous text. No remote history was changed. The hosted
  tooltip changes on the next rebuild and publish from the released source.
- Checks: 797 pytest tests, Ruff and `git diff --check` passed.

## 2026-12-21: Finish privacy review before publication (`v0.10`, decision 250)

- Removed holding status, personal decision history and remaining personal references from
  the research reports. Removed Apple references from peer and supplier reports; AAPL's
  own report cites the official filing for the claims it retains. Updated the phase-research
  skill and added synthetic guard cases for uncited claims and rumors.
- Verified all 39 research files were reviewed and that the original backup is git-ignored.
  Replaced the earlier local research commit before publication. Older released history
  outside the research folder is a separate review.

## 2026-12-20: Phased research committed without personal data (`v0.10`, decisions 250, 251)

- Asked (Lue): commit the research reports (the site's scenario figures come from them)
  with weights, cost basis and account lines removed; then drop edge / blind-spot sections
  and "public information only" reminders.
- Done: originals backed up byte-identical to `portfolio/phase_research_originals/`; 32
  files redacted in place (full diff reviewed; employer and residence lines removed too);
  `.gitignore` tracks the folder; `tests/test_research_public.py` guards it; the skill and
  docs 01/02/03/04/08/10/README reworded; ruff excludes the folder. Decision 56's "never
  saved" corrected: switch choices are remembered (decision 251).
- Left: `MSFT_forecast_Dec15_2026.py:212` uses `debt_old_bal` / `debt_new_bal`, never
  defined (ruff F821); Lue's script, not changed.

## 2026-12-20: BN quarters typed from the 6-K interim reports (`v0.10`, decision 249)

- Asked (Lue): BN showed almost nothing (only Q1/Q2, no TTM, no market cap).
- Done: `companies/BN/filed_quarters.yaml` (2023Q1-2026Q3, 11 filed documents),
  `market_cap_shares: diluted` in `company.yaml`, `tests/test_bn_quarters.py` (14 tests).
  2026Q3: TTM revenue $78.8B, TTM diluted EPS $1.02, market cap $97.0B, P/E 40.4x, P/B
  2.26x. BN check: 125 pass, 0 fail, 10 flags (unchanged). Spot-checked 2026Q3 revenue
  $20,691M, 2025Q1 diluted shares (1,543.5M x 1.5 split) and the 2026 H1 XBRL lines.
- Left: FY2026 (new parent CIK); Q4 buybacks; 2024Q4 derived diluted shares look high (05).

## 2026-12-20: Scenario cases by id; CNSWF, SNPS, AMZN, TSM (`v0.10`, decision 248)

- Asked (Lue, review items 1, 8, 13, 16): bear / base / bull for every company, CNSWF
  scenarios from the Dec 15 report, SNPS re-based after its 10-K, TSM dotted Q4 lines.
- Done: `companies/CNSWF/scenarios.yaml` (FCFA2S basis); SNPS FY0 $10.464 at $474.32
  (bear 4.7%, base 10.9%, bull 13.5% at 25x, checked by hand); AMZN bear / base / bull from
  the Dec 12 report (5.2 / 11.4 / 14.1% at $252.39); TSM `bridge: q4` on the six
  headquarters series. `tests/test_scenario_cases.py`. 05 SNPS item updated.
- Left: the other companies' latest reports carry bear / bull figures the yaml files do not
  yet hold or hold stale (SPGI, CEG, SAFRY, META, TCEHY, BAM, BN, BRK-B; MSFT only if Lue
  adopts the Dec 15 forecast). CNSWF's report says 15.4% weighted; its own cases weight to
  15.05% (Lue to check).

## 2026-12-20: FRED API key; TCEHY tripwires read Tencent's own figures (`v0.10`)

- Asked (Lue): fix the hosted site's FRED downloads (Lue added the `FRED_API_KEY` secret);
  from the review, TCEHY's T4 read -45,896,338,280.30 and T5/T8 "no data".
- Done: `prices/treasury.fetch_csv` uses FRED's API when `FRED_API_KEY` is set and writes
  the graph CSV's layout, so the cache and `parse` are unchanged; errors never carry the
  URL (the key). `nightly.yml` passes the secret. `judgment/thesis.py` reads a
  `manual:<metric>` tripwire from the typed figure: TCEHY T4 now reads Tencent's own net
  cash (RMB -13.7B at 2026Q3, still fired: Tencent reported net debt; the built `net_cash`,
  cash less debt in US$, was negative every quarter since 2024), T5 ads +19% and T8
  domestic games +11% (ok; `_yoy` names had no built base series). Tests in
  `test_phase2.py` and `test_phase3.py`; 04 and 05 updated.
- Left: confirm a nightly run on `main` fetches through the API.

## 2026-12-20: Nightly #29 red: FRED 403 on the exchange-rate fetch (`v0.10`)

- Asked (Lue): why the nightly shows failed. All 29 companies' checks passed (0 fail) and
  the site was published; only "Report a failed update" failed. FRED answered the runners
  with 403 (every run since 2026-12-19; the Mac gets 200). `treasury` already exits 75 on
  FRED, but `fetch` for the five foreign filers (ASML, GFL, SAFRY, TCEHY, TSM) crashed with
  a traceback and exit 1 after storing the SEC facts.
- Done: `pipeline.fetch` records a FRED failure as `fx_error` and keeps the SEC result;
  `cli.fetch` prints it and exits 75, so the job warns instead of failing. Tests in
  `tests/test_nightly_resilience.py`. 04 (exit-75 cases) and 05 (open item) updated.
- Left: the fix reaches the nightly only when it reaches `main` (Lue's release). FRED
  still refuses the runners, so DGS10 and the exchange rates go stale on the hosted site
  until another source is chosen (05).

## 2026-12-20: GOOGL EBITDA card: named gap and Build view (`v0.10`, decisions 246, 247)

- Asked (Lue, Google only): the blank GOOGL EBITDA card should say why, and offer a Build
  switch showing operating income + depreciation + intangible amortization = EBITDA, with
  the missing part as `—` and the blank total. No estimate; definitions unchanged.
- Done: `ebitda_build: true` in `companies/GOOGL/company.yaml` (`CompanyConfig.ebitda_build`,
  decision 247); `export.py` ships `financials: {ebitda_build, ebitda_gap}` (read from the
  exported series; a held-back value is not a filing gap; GOOGL: 2025Q4 intangible
  amortization) and `null` for every other company; `app.js` splits `finCard` into
  `drawFin`, names the gap in the blank card ("Not reported: 2025Q4 intangible amortization
  not filed"), adds the note under the quarterly chart and the EBITDA / Build switch
  (`ebitdaCard`, `drawEbitdaBuild`, `table()`), and clears the note in the expanded dialog
  (`expandChart` selector). The Build table's `scroll ebitda-build` wrapper lets its numeric
  headers wrap (`styles.css`: `.ebitda-build th.n { white-space: normal; }`, scoped to that
  table only; cells stay nowrap), so all five columns fit the Compact card. No series
  values changed. Recaptured `docs/images/googl-financials.png` (1500x1000, Compact, TTM,
  dark).
- Checks: `uv run pytest -q` 745 passed; `uv run ruff check .` clean; `node --test
  tests/*.test.cjs` 77 passed; `uv run terminal site` rebuilt; headless Chrome (1500x1000):
  Compact Build table 446 px in a 446 px `.scroll` (scrollWidth == clientWidth, 0
  overflow, EBITDA column visible; headers wrap to two lines, 50 px), Comfortable 672 in
  672 and expanded dialog 1358 in 1358 (headers one line, 31 px); GOOGL TTM / Quarterly /
  Annual in EBITDA and Build, note and table values, NFLX no switch, 0 console errors on
  all nine tabs (GOOGL, NFLX, MSFT, BAM, SAFRY, TCEHY, ISRG) and 29 Financials tabs;
  light/dark screenshots inspected. README TTM screenshot visually unchanged (the CSS
  targets `.ebitda-build` only, absent in the TTM empty state); not recaptured.
- Docs: decision 247, DATA_NOTES GOOGL bullet, 02 Financials row, 05 blank note, this entry.

## 2026-12-20: GOOGL EBITDA blank and Qualtrim's definition (`v0.10`)

- Asked (Lue): Qualtrim shows a TTM EBITDA for GOOGL; why is ours blank, and does the SEC
  filing have EBITDA?
- Found: Alphabet files no EBITDA (a non-GAAP measure; 0 facts and 0 mentions in the
  archived filings). Our D&A needs depreciation + intangible amortization (decision 95).
  The FY2025 10-K reports only "Depreciation of property and equipment" ($21,136M) and no
  intangible amortization; the 2026 Q1 10-Q reclassified $1,283M of intangibles out of
  other non-current assets and began disclosing amortization (2025Q1-Q3 $122M / $124M /
  $129M; 2026Q1-Q3 $178M / $367M / $375M). 2025Q4 amortization was never filed, so 2025Q4
  D&A and every TTM/annual EBITDA window that includes it stay blank (decision 214
  extended).
- Qualtrim's EBITDA is a different definition: 2026Q2 $147,135M = net income $112,193M +
  income tax $26,560M + non-operating interest $1,278M + depreciation $7,104M (includes
  the equity-security marks; no intangible amortization), against our operating EBITDA
  $48,241M (operating income $40,770M + D&A $7,471M). Recorded in decision 246 and
  `docs/DATA_NOTES.md`.
- No data change; do not back-solve 2025Q4. Docs only: decision 246, DATA_NOTES GOOGL
  section, 05-open-items blank note, and `docs/project/README.md` development branch to
  `v0.10`. Verified `uv run pytest -q` and `uv run ruff check .` pass.

## 2026-12-20: Root README: GOOGL Financials, Operations and Technicals screenshots (`v0.10`)

- Asked: replace the landing-page screenshots with the latest three screenshots of
  Alphabet (GOOGL): Financials, Operations and Technicals.
- Done: captured the three tabs from the rebuilt local site at 1500x1000, Compact, TTM,
  dark theme (`docs/images/googl-financials.png`, `googl-operations.png`,
  `googl-technicals.png`), updated the `README.md` links/alt text/caption and removed the
  old ASML images (`final-dark-compact.png`, `final-light-compact.png`).
- Checked why GOOGL's TTM EBITDA card stays "Not reported": the FY2025 10-K reports only
  "Depreciation of property and equipment" ($21,136M) and no separate intangible
  amortization (that line appears in the 2026 10-Qs: $122M / $124M / $129M for 2025Q1-Q3
  and $178M / $367M / $375M for 2026Q1-Q3), so 2025Q4 amortization cannot be derived and
  TTM/annual EBITDA stay blank. Q1-Q3 2025 and Q1-Q3 2026 quarterly EBITDA exist. No data
  change; do not back-solve 2025Q4.
- Verified: screenshots inspected, links resolve, headless console clean, `uv run pytest -q`
  and `uv run ruff check .` pass.

## 2026-12-20: Company review wrap-up: shared site fixes, open items, review sheet (`v0.10`)

- Closed the shared site defects the 29-company review found:
  - the footer says `Filings: non-SEC company reports.` when `company.yaml` has `cik: null`
    (CNSWF, SAFRY, TCEHY); `company_data` exports `sec_filer`;
  - `terminal show` names `H2 diluted shares = 2 x FY - H1` for half-year filers;
  - margin and multiple lines break at a restatement by drawing each basis run as its own
    trace (`basisRuns`) instead of nulling the first value on the new basis;
  - a bar chart with no year-earlier values leaves out the YoY trace and its empty right axis;
  - a Financials card blank in the selected view reads `Not reported in this view; see
    Annual` when the annual view has figures (TCEHY buybacks).
- Tests: `tests/fin_cards.test.cjs` covers the Annual pointer, the YoY-less bar and the
  restatement split; `tests/test_site.py` checks `sec_filer`; `tests/test_half_years.py`
  checks the half-year `show` footnote. 73 node tests pass, 742 pytest pass, ruff clean.
  Rebuilt `data/site`; headless Chrome checked every Financials tab (29 companies) and all
  nine tabs for NFLX, SAFRY, TCEHY and MLM with 0 console errors or exceptions. Light and
  dark screenshots checked for TCEHY's Annual pointer and footer, SAFRY's YoY-less bars and
  MLM's quarterly margin break.
- Regenerated `data/review/README.md` from the final `data/review/review.json` (both
  git-ignored): 8 no number (2 short history, 3 missing year-earlier, 3 negative latest),
  56 marked across a break, 2 near-duplicate, 3 with 3+ chip rows, 13 busy. Spot-checked the
  newly drawn MLM 2025Q2 net margin: net income $328M / revenue $1,609M = 20.4%, matching the
  database rows and the export.
- Docs: `05-open-items.md` section E consolidates 26 questions for Lue, the fixed and open
  shared site items, and post-filing data cleanups; `11-company-review.md` records the
  review result and its lessons (EX99 name patterns, decision 244, sips crop offsets,
  review-sheet workflow); `03-phases.md` records `v0.9` as the release on `main` and
  `v0.10` as the development branch.
- `v0.9` was pushed and `main` fast-forwarded to it (`383e3c8`) before this wrap-up commit,
  so the wrap-up is committed on `v0.10`, branched from `main`.
- Left: Lue's answers to section E (especially combined SG&A in the Costs stack, double-click
  reset, half-year edge cases and `unaffected_by` in the CAGR band).

## 2026-12-20: Brand mark, header and favicon (`v0.9`)

- Replaced the header's `◆` character with Lue's chosen mark (02A): a rounded diamond
  with an upright four-point star cut out of it, drawn as one `evenodd` path in
  `currentColor` so it keeps the existing accent colour in both themes.
- Same 13 px box and 7 px gap as before, so the wordmark does not move. It is
  `aria-hidden`; the accessible name is still the "Zentrinsic" text.
- Added `favicon.svg` (same path, accent in light and dark) and its link. The export
  copies it, and `test_site.py` now asserts the file and the link.

## 2026-12-20: Company review, WM (`v0.9`)

- Kept 2025 operating costs on the first-filed basis, the same as D&A and the FY2025 10-K
  ($15,012M). The 2026 10-Qs re-filed nine months without landfill accretion ($11,213M against
  $11,319M), which had made Q4 $3,799M instead of the $3,693M the Q4 release prints.
- Filled FY2024 Q4 Healthcare Solutions ($403M revenue, -$69M operating income) from the
  FY2024 10-K; it is the only quarter with Stericycle, closed Nov 4, 2024.
- Segments now run from 2023Q1 with Corporate and Other in the stack, East and West tiers
  include the subsegment tags and the member rename, and revenue by line reaches 2026Q3 on
  the net basis (the six lines with or without the Collection and Disposal axis). The stack
  adds to filed totals: $6,846M for 2026Q3, $5,893M for 2024Q4.
- Spot-checked 2026Q3 against the 10-Q segment note (East $2,417M, West $2,354M, C&D
  $5,579M, income from operations $1,542M) and the 2025 Q4 release ($3,693M operating
  costs). Check 567 pass / 0 fail / 35 flag; console clean on all 9 tabs.

## 2026-12-20: Company review, V (`v0.9`)

- Client-incentive growth now draws all 40 quarters. Visa files incentives as
  contra-revenue, so the year-on-year transform was rejecting a negative base; growth now
  uses the magnitude. Older quarters come from the annual tag less nine months, and the
  early fourth quarters from the annual `VolumeAndSupportIncentives` tag.
- Class A buybacks (44 quarters) and filed marketing (44 quarters) fill from the older
  class-specific and `MarketingAndAdvertisingExpense` tags. The Class C payment stays out,
  so FY2016 Q3 is $1,535M, not Qualtrim's $1,705M.
- Spot-checked FY2026 Q4: incentives $5,123M vs $4,248M = +20.60% (release rounds +21%),
  gross revenue +15.30%, marketing $711M, buybacks $4,021M. Gross profit stays blank: no
  filed cost-of-revenue line. Check 588 pass / 0 fail / 35 flag.

## 2026-12-20: Company review, TSM (`v0.9`)

- Stock pay now fills every quarter and fiscal year from the cash-flow adjustment in each
  6-K (FY2021-24 from the 20-F facts, FY2025 from the audited 6-K). It was a missing input,
  not a zero; owner EPS and every other Financials line are unchanged.
- Spot-checked: 2026Q3 NT$103,298K (nine months less six months) = US$3.228M, and FY2025
  NT$1,246,070K = US$39.702M with Q4 US$5.577M.
- Node mix now focuses 7nm and below (78.70% of wafer revenue) rather than 2nm, R&D focuses
  the intensity ratio, Capex ÷ D&A is named for its denominator, and both geography labels
  read in full. Check 302 pass / 0 fail / 13 flag.

## 2026-12-20: Company review, TCEHY (`v0.9`)

- Financials now shows operating cash flow and parent cash dividends for all 15 quarters,
  plus annual buyback payments for FY2023-25. Quarterly and TTM buybacks stay blank:
  Tencent prints annual and interim totals only.
- Filled both missing Q4 company-defined FCF points (2024Q4 RMB4.5B, 2025Q4 RMB34.0B),
  FY2023 capex and stock pay, so the Operations FCF chart runs 11 quarters. Latest TTM
  FCF is US$4.939B; the definition separates it from Tencent's own figure, which also
  deducts media content and lease payments.
- Spot-checked against the Q3 2026 HKEX results (capex RMB81,433M, outflow RMB69.1B) and
  the FY2025 annual report (buybacks RMB73.312B = US$10.200B). Check 122 pass / 0 fail.

## 2026-12-20: Company review, SNPS (`v0.9`)

- Recovered FY2023 Q2–Q4 continuing-operations segment figures from legacy XBRL
  tags. EDA, product mix and revenue by type start at FY2023 Q2, the first
  consistently supported quarter on that basis. Removed the legacy IP trace.
- FY2023 Q2 revenue by type totals $1,262.744M, matching the filing. EDA and
  Design IP estimates use filed percentages against that same revenue. Financials
  and the underlying total-revenue series are unchanged.
- Chart definitions identify Ansys and the divestitures and distinguish reported
  time-based growth from organic growth. Three SNPS regressions added.

## 2026-12-20: Company review, SPGI (`v0.9`)

- Clarified the 2017 revenue comparatives and the intentional FY2025 Q4 segment
  margin gap (decision 244). Cash conversion is the focus at 118.2% for 2026Q2;
  the 2026Q3 cash-flow gap remains under decision 217.
- Operations uses the same Owner EPS as Financials ($5.09 in 2026Q2), not the
  company's adjusted EPS. The missing 2026Q3 value and possible ASR disclosure
  are in 05. Shared issues: a margin point is dropped at a basis break, combined
  SG&A is missing from the cost stack, and grid double-click does not reset zoom.

## 2026-12-20: Chart gaps, axes and GOOGL ad metrics (`v0.9`)

- Operations keeps missing quarters and half years on the axis as gaps, not zeros.
  A series that stops before the company's latest reported period now says when it
  ended even if it is the only series (NFLX paid memberships, 2024Q4).
- GOOGL only (decision 245): faint dashed lines connect Q3 to Q1 across a missing
  Q4 for paid clicks, cost per click, impressions and cost per impression. The note
  identifies the inferred trend. No Q4 marker, hover value or change to calculations.
  Network revenue keeps its separate dotted line.
- Right axes use round ticks rather than lining up with the left grid. Category axes
  open on the same bounds regardless of marker size, keeping Financials quarter labels
  consistent. Updated 07 to the shipped Plotly version (4.1.1).

## 2026-12-20: Company review, QCOM (`v0.9`)

- From FY2024 the 10-Qs use `qcom:HandsetsMember` while the 10-Ks still use
  `qcom:MobileHandsetsMember`. Both give $5,754M for FY2023 Q1. The alias restores the
  series through FY2026 Q4 ($24,072M less $18,934M = $5,138M, down 26.2% year over year).
- Qualcomm folded RF front-end revenue into its three end markets. The chart starts at
  FY2022 Q1, the first quarter recast on that basis. Only the full year was recast for
  FY2021, so subtracting the original nine months would give a misleading Q4. The three
  markets total $37,208M for FY2026, matching QCT. Two tests in `tests/test_qcom.py`.
- Open: the reverse of decision 244 (only the year recast), extreme effective tax rates
  distorting after-tax stock pay, and combined SG&A missing from the Costs stack.

## 2026-12-20: Company review, ROAD (`v0.9`)

- Organic vs acquired growth ended at Q3 FY2025 because ROAD stopped splitting quarters.
  From Q4 FY2025 its releases give organic growth for the fiscal year only (8.4%, 7%). The
  exception is Q2 FY2026: "including 11 percent organic revenue growth" (organic only).
  Older wordings now read too, giving 11 quarters with organic growth since Q2 FY2022.
  The patterns require quarterly wording so full-year figures aren't read as quarters. The dollar
  split adds Q3 FY2025 ($235.7M acquisitions, $25.8M existing markets).
- Adjusted EBITDA, Margins chart: the generic pattern read a year, a half year or an
  outlook as a quarter. Q4 FY2022 $111.2M (the year) is now $39.4M, Q3 FY2021 $105.0M (the
  outlook) is now $29.0M, and Q4 FY2020 $98.4M (the year) is now blank. Also added: Q2
  FY2021 $11.0M, Q2 FY2022 $7.8M, Q3 FY2022 $37.6M. All 16 previously correct points
  are unchanged. Q2 FY2018
  states only six months ($24.5M) in its text; the quarter, $8,016K, comes from the
  release's reconciliation table and is typed in `manual_kpis.yaml` (8-K
  0001193125-18-182534; margin 6.7%). Q4 FY2020, FY2021, FY2025 and FY2026 stay blank:
  their releases reconcile the fiscal year only. Tests in `tests/test_road_text.py`.
- Owner EPS is now the focus of the "Reported vs owner EPS" chart. The growth chart's
  explain no longer says filed growth is blank across Lone Star; those quarters carry "*".
- For the lead: nine earnings releases, Dec 2018 to Feb 2022, are not archived. Their
  names ("earningsrelease-q12019.htm", "pressrelease_020422.htm") don't match the Exhibit
  99 pattern. Buybacks for Q3 FY2024 are tagged only as `road:` (an extension concept), so
  Q3 and Q4 FY2024 are blank, and the TTM card with them.

## 2026-12-20: Company review, SAFRY (`v0.9`)

- SAFRY, Operations: the filed Group total in "Revenue by segment" is named "Total", so the
  band reads it (1Y +14.7%: €9,003M against €7,852M in Q3) rather than a summed total that
  stops at Q2 2026 (the Q3 release gives segments only in a picture). "Recurring operating
  income by segment" focuses the Group margin (2026H1 18%, +1.4 pts; "Operating margin stood
  at 18.4% of revenue, up 1.4pt").
- Half years checked: labels, spacing and like-for-like growth are right. Financials TTM has
  two points only until the 2024H1 IFRS figures are typed (05, SAFRY item 5).

## 2026-12-20: Company review, MLM; no fourth quarter across a recast (`v0.9`)

- Operating KPIs, all companies (decision 244): a fourth quarter derived as the year less
  nine months is left blank when the nine months were recast after the year was filed.
  Blanks: MLM 2025Q4 East/West, SPGI 2025Q4 Ratings and Indices operating profit, MSFT
  2017Q4 old segments, GOOGL 2019Q4 Google Network. Test in `tests/test_phase6.py`.
- MLM, segments: the members were guesses and matched nothing. Now
  mlm:BuildingMaterialsBusinessEast/WestGroupMember, with mlm:MagnesiaSpecialtiesMember
  aliased to mlm:SpecialtiesMember (renamed Q3 2025, same figures). All six series start at
  2025Q1, the first quarter recast to the 2026 groups (Texas moved from West to East). Q3
  2026: East $1,020M, West $987M, Specialties $362M revenue.
- MLM, text: organic mix-adjusted ASP with the footnote mark set apart (2026Q2 3.7%).
- MLM, Operations focus: owner EPS (GAAP $25.06 in Q1 2026 from the Quikrete gain). The
  restatement label is shorter ("Texas cement and concrete to Quikrete").

## 2026-12-20: Company review, MSFT (`v0.9`)

- MSFT, seat growth: seats are counted at the period end, so a 10-K's growth is the fourth
  quarter's (`instant: true` on both definitions). The old definition gains 2021Q4 to 2026Q4
  (FY2022 10-K 14% = the Q4 release's "seat growth of 14%") and 2022Q1 ("driven by seat
  growth, up 17%").
- MSFT, cloud gross margin: FY2024 Q2 from "Microsoft Cloud gross margin percentage of 72% was
  relatively unchanged"; fourth quarters FY2020 to FY2023 from the Q4 releases (2022Q4 69%,
  "decreased slightly to 69%"); 2024Q4 69% from the call (manual, stated). The Microsoft
  Cloud line now has all 21 quarters. `tests/test_msft_text.py`.
- MSFT, Operations focus: net income ex OpenAI marks (1Y +18.1%: $36,422M against $30,833M)
  and Azure actual growth rather than the guide.

## 2026-12-20: Company review, META and NFLX; archive exhibit names (`v0.9`)

- Archive, all companies: the Exhibit 99 name pattern also matches Workiva's "x" before
  "ex" ("meta-09302026xexhibit991.htm", "amzn-20220331xex991.htm"). `terminal archive`
  refilled META 34, AMZN 40, AVGO 27, AXON 22 and NFLX 8 earnings releases (WM's one match
  was already kept). New text figures: AVGO AI revenue 2025Q1 to 2026Q4 (2026Q4 $22.3B, "AI
  semiconductor revenue of $22.3 billion increased 245%"), META impressions and price per ad
  for the fourth quarters from 2022Q4. AMZN, AXON and NFLX figures unchanged.
- META, text figures: DAP and headcount read from the 10-Q / 10-K text (`instant: true`),
  which states the same figures as the release; DAP now runs 2019Q4 to 2026Q3 (3.64 billion),
  headcount 2016Q4 to 2026Q3 (66,775). The 10-Q impression and price-per-ad patterns also
  match the wording from 2022 ("Ad impressions delivered across our Family of Apps in the
  third quarter of 2026 increased by 10%"); fourth quarters 2016 to 2021 stay blank (only
  the release states them, in older wording). `tests/test_meta_text.py`.
- META, Operations focus: capex incl. finance leases, free cash flow (Meta), owner net
  income (GAAP swings +264% over a year from the Q3 2025 tax charge).
- NFLX: reviewed, no change. Paid memberships end 2024Q4; no filing since tags them.

## 2026-12-20: Company review, MA (`v0.9`)

- Archive, all companies: the Exhibit 99 name pattern now matches Workiva's "exx991x"
  ("ma09302026-exx991xearnings.htm"). Every MA release after Q4 2019 had been skipped, so
  GDV, cross-border and switched-transaction growth ended in 2019. `terminal archive MA`
  refilled 39 releases; the three series now run 2016Q4 (switched 2017Q1) to 2026Q3. Only
  MA's filings use this naming.
- MA, text patterns: cross-border growth from the Q1 releases' Key Business Drivers table
  (2026Q1 13%, as released) and the 2022 rebate wording ("increased 26%"). Rebate growth is
  still missing 2020Q1 and 2022Q4 (question for Lue).
- MA, Operations: "Rebates and incentives" opens on the current definition (from 2023;
  2026Q3 18%, "Payment network rebates and incentives increased 18%").
- Docs: `11-company-review.md`, the per-company review checklist, for one agent per company.

## 2026-12-20: Company review, ISRG (`v0.9`)

- Site, all companies: an Operations axis with `decimals` in kpis.yaml now formats its ticks
  with them (ISRG's Ion installed base read "1,118.7" systems; now "1,119"). Before, only %
  and x axes did.

## 2026-12-20: Company review, GOOGL and INTC (`v0.9`)

- GOOGL: no change (Lue's pilot). Noted for Lue: "Free cash flow and funding" opens on total
  debt (1Y +434%) rather than free cash flow.
- Site, all companies: stacked Operations bars use Plotly's relative mode. "stack" adds bars
  in trace order whatever their sign, so INTC's 2024Q3 Foundry loss (-$5.8B) was drawn from
  Products' +$3.3B down across zero and hid Products; losses now stack below zero.
- INTC, Operations: "Where the operating income comes from" had two totals, the bars' sum
  and the filed GAAP line; the line is now named "Total" (GAAP named in the subtitle).

## 2026-12-20: Company review, GFL (`v0.9`)

- Site, all companies: a break label near the right edge (GFL's "SECURE Waste
  Infrastructure acquired" at the last quarter, BAM's Oaktree) made Plotly widen the category
  axis to fit the text, so every Financials bar sat in the left half of its chart. Labels in
  the outer half of a chart now point toward the middle (`basisMarkers`); the GFL ranges are
  back to the data (-0.5 to 7.5). Test in `tests/fin_cards.test.cjs`.
- Site, all companies: Operations axes no longer shorten with SI letters (GFL net debt,
  C$11,400M on a "C$ M" axis, read "C$10.13l" and "C$4.97k"), and long prefixed tick labels
  get the margin they need instead of being cut at the left edge. A band label wider than its
  cell wraps instead of running into the next one.
- GFL, Operations: "Adjusted EBITDA margin by segment" focuses the company margin after
  corporate costs (2026Q3 31.5%, -0.1 pts*) instead of Canada.

## 2026-12-20: Company review, CEG and CNSWF (`v0.9`)

- CEG: no change. The filing-based charts end at 2026Q2: SEC companyfacts (fetched Dec 21)
  has nothing from the Q3 2026 10-Q, though its XBRL is in the archive (05 lists "CEG
  2026Q3" among the blanks). Noted for Lue: reading core metrics from the archived instance
  when companyfacts lags would close it.
- CNSWF, Operations: "Organic growth" now focuses organic growth (2026Q3 2%, -3.0 pts from
  5%) instead of total revenue growth, which includes acquisitions; "Net debt" focuses the
  net debt line (1Y +15.9%) instead of gross debt.

## 2026-12-20: Company review, CDNS (`v0.9`)

- Operations: "Inventory" had two totals, the chips' sum of raw materials and finished
  goods (1Y +60.2%) and the filed total line, which also holds work in process. The line is
  now named "Total", so it is the chart's one total chip (1Y +56.8%, 5Y +34.6%).
- Noted for Lue: the three revenue charts (product group, region, over time vs point in
  time) open on the same Total, the same CAGR row three times, as at AAPL and AVGO.

## 2026-12-20: Company review, BRK-B (`v0.9`)

- Operations: "Earnings per class B share" now focuses operating EPS (2026Q3 $5.94, -$0.31
  vs a year earlier) instead of GAAP EPS, which swings with the marks on the stock
  portfolio; "Buybacks and book value" focuses book value per class B share ($356, +$32)
  instead of buybacks, which are lumpy and often zero (no 1Y or 2Y figure).
- Financials: total debt stays blank (Berkshire tags debt by business segment only; the
  null reason says so).

## 2026-12-20: Company review, BN (`v0.9`)

- Operations: "DE by business" opened on the stacked bars' Total, which leaves out corporate
  costs (+17.7%); now `focus: DE before realizations`, BN's own total (2026Q3 $1,496M vs
  $1,333M, +12.2%). "Realized carried interest" now focuses the twelve-month line (+1.4%,
  $588M vs $580M) instead of one lumpy quarter.
- Financials: BN's XBRL is a half-year filer's (an H1 6-K and the 40-F), so the TTM view is
  blank on almost every card. Site, all companies: toggle cards (FCF, Owner EPS) and
  multi-line cards (Margins) with no numbers in the view read "Not reported" instead of a
  blank card or empty axes. Noted for Lue: make BN a half-year filer like SAFRY
  (`half_years: true`, decision 215), which gives it a TTM of two halves.

## 2026-12-20: Company review, AVGO and AXON (`v0.9`)

- AVGO: no change. Noted for Lue: EBITDA is blank for FY2020 to FY2024 quarters because the
  10-Qs tag intangible amortization only together with right-of-use amortization
  (`avgo:Amortizationofintangibleandrightofuseassets`); using it would mix lease cost in.
- AXON, axis units: ARR read "$1.5BM" (no `div`), bookings "$15MB" (`div: 1e3` and a
  `scale: 1e-6` on RPO, from an older unit). Both now in plain dollars.
- AXON, RPO: the XBRL tag is missing from Q4 2024 to Q2 2026 and in every 10-K; every 10-Q
  and 10-K since 2020 states it in the text ("we had approximately $10.2 billion of remaining
  performance obligations"). A `text_metrics` pattern fills 2018Q3 to 2026Q3; 1Y +25.9%.
- AXON, segment margin: the software segment's member was named wrong in kpis.yaml; it is
  axon:SoftwareAndSensorsSegmentMember to FY2025 and ...SoftwareAndServicesSegmentMember from
  Q3 2026 (same Q3 2025 figure, $234,322K), now a `member_aliases` entry. The 2023 figures
  under that member are the pre-recast segment, so the new `first:` option on a KPI metric
  starts it at 2024Q1 (it had derived a 2023Q4 of $28.2M across the two). 2026Q3 75.0%.
- `metrics/kpis.py`: `first` on a KPI spec; test in `test_phase6.py`. `test_axon.py` named the
  wrong member too; it now uses the filed one and accepts list and `text:` references.

## 2026-12-20: Company review, ASML (`v0.9`)

- Site, all companies: an Operations band whose focused series stops before the rest of the
  chart says so ("Last reported 2025Q4; the chart runs to 2026Q3."). ASML's bookings end
  with 2025Q4 (no longer reported) and their "1Y CAGR +85.6%" read as the latest quarter's.
  Test in `tests/ops_cagr.test.cjs`.
- Noted for Lue: "Cash from operations" shows 1Y CAGR +1978.5% because quarterly operating
  cash flow swings with customer down payments; a quarter-on-quarter CAGR of a lumpy flow
  says little.

## 2026-12-20: Company review, AMZN (`v0.9`)

- Operations: the backlog chart ended at Q2 2020 (Amazon stopped tagging
  RevenueRemainingPerformanceObligation), so its "1Y CAGR +63.3%" was six years old. Every
  10-Q and 10-K since states the figure in the revenue note; a `text_metrics` pattern reads
  it (32 quarters, 2018Q4 to 2026Q3; equal to the XBRL where both exist, $34.1B and $41.0B
  in 2020). Now 2026Q3 $578B vs $200B: 1Y +189.0%, 3Y +63.2%.
- `text_metrics` gains `instant: true`: a balance's 10-K figure is stored for the fourth
  quarter, not the fiscal year (`metrics/textkpis.py`; tests in `test_onboarding.py` and
  the new `test_amzn_text.py`).
- Checked: online stores growth falling to +1.6% in 2026Q3 is the filed table ($68,470M vs
  $67,407M), not a data fault.
- Site, all companies: a Financials card of filed zeros only reads "None: zero in every
  period shown" (Amazon's buybacks and dividends) instead of empty axes.

## 2026-12-20: Company review, AAPL (`v0.9`)

- Operations: "Products gross margin" focused the tariff-refund bars (two points, so only a
  latest value); now `focus: Products gross margin` (2026Q4 37.2% vs 36.2% a year earlier,
  +1.0 pts, from the filed products gross profit and net sales).
- Site, all companies: the costs card legend wraps two entries to a row (fixed half-width
  entries) instead of a scrolling one-per-row column; two labels shortened to fit ("Tech &
  development", "General & admin").
- Noted for Lue: the three revenue charts open on the same Total, so the same CAGR row
  shows three times.

## 2026-12-20: Company review, BAM (`v0.9`)

- Operations: every growth figure checked against `manual_inputs` (FRE 864/754 +14.6%, FBC
  682/581 +17.4%, borrowings 3,466/1,486 +133.2%, DE/share 0.47/0.41 +14.6%, 2Y +11.2%).
  "Dividend vs DE" now focuses the dividend (`focus: Dividend declared`, 1Y +14.9%); it
  showed DE per share, the same figures as the chart above it.
- Financials: buybacks were blank in every quarter. BAM tags its "Purchase of treasury
  shares" line only as PaymentsForRepurchaseOfEquity (Q3 2026 10-Q: Q3 $10M, nine months
  $586M), now a `concept_overrides` entry; TTM 2026Q3 $813M vs $185M. `terminal check BAM`:
  131 pass, 0 fail.
- Site, all companies: a Financials card whose periods are all blank reads "Not reported"
  instead of empty axes (BAM EBITDA, operating income); the costs stack leaves untagged
  lines out of the legend, drops the Total marker when there is no total and says so under
  the plot. New `tests/fin_cards.test.cjs`.

## 2026-12-20: Operations review sheet; growth across breaks shown, marked (`v0.9`, decision 243)

- Review sheet (ignored `data/review/`): a screenshot of every company's Operations tab and
  `README.md` with flags per chart (no growth number and why, near-duplicate series, 3+ chip
  rows, 7+ chips); script `data/googl-pilot/review-sheet.mjs`. First pass: 49 flags, 28 of
  them charts left with only a latest value by a basis break (BAM, MLM, CEG, GFL, SPGI, ROAD).
- Lue: show the growth anyway, marked as not organic, on Operations and Financials. Done in
  `app.js` (`crossedBreaks` names the breaks from `D.bases`; `cagrSpans`, the change row, the
  YoY line with open markers, hover "*"), `site/export.py` (YoY across a break exported with
  `yx`), `metrics/operations.py` (growth lines continue, tagged `across`). Gates and medians
  unchanged (decision 99). Charts without a number: 28 -> 0 from breaks; 5 remain (3 short
  histories, 2 negative latest values).
- Checked: BAM fee-related earnings 2026Q3 $864M vs 2025Q3 $754M = +14.6%* (manual inputs,
  BAM press releases); MLM revenue footnote names the Quikrete exchange, Lhoist and the
  restatement; no console errors on all 29 companies. 714 pytest (2 new), 53 Node tests (one
  rewritten for the new rule), Ruff clean.
- Left: Lue's company-by-company review from `data/review/README.md`.

## 2026-12-20: Mac rerun of all 29 companies (`v0.9`)

- Asked: rerun every company (the open "rerun on the Mac" items in 05).
- Done: `terminal run <T> --refresh` and `verify` for all 29, then `prices --refresh` and
  `check` for the 18 whose closes were from Dec 7-11, then `site` and `gaps`. Result: 0
  check fails and 0 verify fails for every company; no stale-price flags. 05 now opens
  with the summary (closed: AVGO 208, Qualtrim reruns, TCEHY 162, QCOM tax fails, first
  runs of INTC/GFL/CEG/AXON, TSM market cap, ROAD round ten).
- Snag: `--refresh` re-downloads FRED DGS10 on every company, and FRED answered 403 after
  a few runs (rate limit), stopping 20 runs at the Treasury step. They were rerun without
  `--refresh` on the copy fetched earlier that day. FX files for GFL, TCEHY and TSM date
  from Dec 11-12 (they cover every period end through 2026Q3).
- Left: prune the old per-company rerun wording in 05 during the company-by-company
  review; consider fetching FRED once per batch instead of once per company.

## 2026-12-20: Operations hover card (`v0.9`, decision 242)

- Asked: Plotly's per-trace hover labels look dated and overlap on stacked charts. Three
  mockups (one card, values in the chips, hovered series only; `data/googl-pilot/mockups/
  hover-all.png`); Lue chose the single card. Built by the lead (coder out of usage).
- Done: `app.js` `opHoverModel` (rows from the export: Total, stacked bars top to bottom,
  amounts, rates after a divider, focus tinted, gaps as "not disclosed"), `opShowHover`
  (positioned from the hover event's `bbox` and the drag layer, no private Plotly fields;
  flips left at the card edge, insets on narrow screens; its own copy inside the dialog),
  a shaded column band; hides on unhover, scroll, redraw, dialog close and a tap elsewhere.
  Taps open it through `plotly_click` (a tap sends no hover). Operations traces use
  `hoverinfo: "none"`. Removed `stack_total` (NFLX, GFL) with `syncStackTotal` and
  `opAddStackTotal`.
- Checked: GOOGL Segments 2026Q1 and Revenue by line 2025Q2 rows against the database
  (Search $54.19B, YouTube $9.80B, Network $7.35B, Subscriptions $11.20B, Cloud $13.62B);
  all 11 GOOGL charts show a card; NFLX region total $12.87B; dialog, dark, 390px and touch
  tap/tap-away in headless Chrome; no console errors on all 29 companies. 712 pytest, 53
  Node tests (6 new in `tests/ops_hover.test.cjs`), Ruff clean. Screenshots in ignored
  `data/googl-pilot/ops-hover-*.png`.
- Left: Financials keeps Plotly's hover (Lue to decide). "Total" on Revenue by line is the
  sum of the lines ($96.2B in 2025Q2), not reported revenue ($96.4B: hedging gains).

## 2026-12-20: Operations focus chips and CAGR band (`v0.9`, decision 241)

- Asked: Operations charts had no growth rates, unlike Financials. Piloted on GOOGL: a
  per-series CAGR table first, then (Lue found it too busy) three mockups of the Segments
  card; Lue chose A, focus chips, for every company.
- Done: `metrics/operations.py` exports `measure` per trace (amount / pct / multiple /
  ratio), `k` per point and an optional validated chart `focus:`; `app.js` draws chips
  instead of the legend, fades non-focused traces, and one band for the focused series
  (shared `cagrSpans` with Financials, which is unchanged). GOOGL `owner_earnings` opens
  on Owner net income. Focus survives range, theme, density and the expanded dialog.
- Checked: GOOGL Cloud revenue CAGRs, Cloud margin (36.2%, +49.1 pts vs 5Y) and Total
  debt (+434.4% 1Y, +41.4% 10Y) against the database. 712 pytest, 47 Node tests, Ruff
  clean; headless Chrome on all 29 companies, no console errors or overflow. Screenshots
  in ignored `data/googl-pilot/ops-chips-*.png`; mockups in `data/googl-pilot/mockups/`.
- Left: GOOGL backlog keeps the Google Cloud dots (about 99% of the total; Lue: keep for
  now). Chips wrap to three rows on one CDNS chart and on GOOGL Funding at phone width.
  Other companies not reviewed one by one yet.

## 2026-12-20: Start v0.9 (`v0.9`)

- `main`, `v0.8` and `origin/main` were all at `a9911b4`: v0.8 is released. Branched
  `v0.9` from `main` and moved the development-branch pointers in README, 03, 04 and 08.
- Committed the empty `manual_kpis.yaml` stubs that onboarding wrote for AVGO, INTC,
  ISRG, ROAD, SPGI and WM (the other companies' stubs were already tracked).
- Next: Operations charts get the growth-rate row the Financials charts have, then the
  Mac rerun of all 29 companies (05, B).

## 2026-12-18: Charts first for every company (`v0.8`, decision 240)

- Lue approved the Google layout for all companies, including future ones. Operations
  captions now open in the title box (caption, then definition and method) on all 29,
  whether or not the company has research. A chart with no definition keeps its caption.
- Research `presentation` defaults to `compact`. Removed GOOGL's override. MSFT and ASML
  now get the on-demand Cash flow, EPS bridge and Sources controls too. Restored Google's
  original definition wording, since its captions now open in the box and would repeat.
- Title box is capped to the screen height and scrolls. Tests for omitted presentation,
  explicit cards, no research, missing definition, tiles and caption order.
- Exported data matched the pre-change copy in `data/compact-rollout/before-site/`
  for 26 companies byte for byte. MSFT and ASML differ only in `presentation`; GOOGL
  only in its restored definition wording. Chrome: 218 rendered Operations charts on all 29
  companies show definition titles and no captions. All tabs on MSFT, AAPL, ASML
  without console errors; MSFT popover shows the caption first. The expanded dialog
  was not re-checked (same code path as the pilot). 707 pytest and 29 Node tests passed;
  Ruff clean. `ruff format --check` flags `tests/test_googl_evidence.py`, which was
  already unformatted before this change.

## 2026-12-18: Google Operations chart titles (`v0.8`)

- Removed subtitle rows from the 11 pilot charts and their expanded views. Kept
  `sub` in the export and added units, scope and reference lines to the title
  definitions. Hover previews them; click or tap keeps them open.
- Added a rendering regression test. Chrome: both themes, all nine tabs, all 11
  definitions, touch, expand, zoom/reset and MSFT/ASML captions checked. Operations
  and Financials traces matched `data/googl-pilot/baseline.json`. Only the known
  favicon 404. Local screenshots in `data/googl-pilot/`. 707 pytest and 26 Node
  tests passed; Ruff clean.

## 2026-12-18: Google data-first pilot (`v0.8`, decision 239)

- GOOGL alone opts into `research.presentation: compact`. Replaced dated cards on six
  tabs with Sources, EPS bridge (Financials), Cash flow (Operations), and applicable
  stale and forecast warning buttons. Tables reuse the gated values and keep notes
  under Info. Opening a panel preserves chart zoom. Wait for Lue's review before rollout.
- Recorded the decision and updated 02-architecture. Corrected the current
  `main` pointers in 03 and 04: `main` now includes README-only `23560ff` beyond `v0.7`
  at `0f7efd5`; development remains `v0.8`, no release change.
- Rebuilt the local site and a separate `--no-private` copy (29 null positions, no
  private research path markers). Pytest 707 passed, Node 25 passed, Ruff clean.
- Chrome, light and dark: all nine GOOGL tab counts match `data/googl-pilot/baseline.json`
  (40 charts). Operations and Financials match all 25 chart titles, subtitles, ranges
  and 71 trace signatures. Checked eight SEC links, warnings, keyboard and Info,
  adjustments, tab and company switches, and all six MSFT/ASML cards. At 375px,
  tested touch on EPS, cash and forecast basis; scoped wide scenario tables to
  scroll within their cards. Checked zoom at both ends, Reset, expand, double-click,
  re-render and fixed RSI bounds. No JS errors or warnings; existing favicon 404.
  Screenshots in ignored `data/googl-pilot/after-{operations,financials,cash}.png`.

## 2026-12-18: Root README landing page (`v0.8`)

- Asked: replace the stale root README manual with a concise GitHub landing page for
  Zentrinsic (link, dark then light ASML Financials Compact screenshots, features, uv
  quickstart, privacy/Tiingo cautions, docs/test pointers); docs only.
- Done: rewrote `README.md` with the [Open Zentrinsic](https://zentrinsic.pages.dev/)
  link, two clickable screenshots copied from ignored `data/asml-views/` to
  `docs/images/` (1500x1000), features and quickstart; updated the root README pointer in
  `docs/project/README.md`. No code or site changes.
- State: `main` now matches `v0.7` at `0f7efd5` (pushed); local development branch is
  `v0.8`. Deployment of `0f7efd5` is unconfirmed.
- Verified: README links/images resolve; `uv run pytest -q` 706 passed; `uv run ruff check .`
  clean.

## 2026-12-18: Chart-first hybrid layout (`v0.7`)

- Recorded Lue's choice of the hybrid layout in decision 238 and 02-architecture.
- Implemented in the static site: minimal light theme, ink/teal dark theme without a
  sidebar, Compact (3 columns) by default with a persisted Comfortable (2) / Compact (3)
  toggle, and automatic 2- then 1-column fallbacks on narrow screens. Dark chart series
  keep accent, teal, green and violet distinct; Reset stays visible and dims until zoomed.
- Dated research cards now show a concise summary row with key figures and any warning
  or stale notice; headings state units/period ("Owner EPS bridge (USD)", "Quarterly
  cash investment"), and all tables, notes and SEC links stay in the native details
  disclosure with a 12px gap before the next card. Guarded the scenario-details resize
  handler so a hidden-tab toggle cannot reject. Dark dropdown options set explicit
  panel/ink colours.
- Verified: rebuilt site; pytest 706 passed; ruff clean; Node 17 passed; headless Chrome
  57 checks passed across ASML, GOOGL, MSFT and AAPL in both themes and all nine tabs,
  wide (1500×1000) and narrow (390×844), density persistence, disclosures, adjustment,
  view and zoom/expand/reset edge cases. Console had no errors apart from the existing
  `/favicon.ico` 404. Final screenshots: ignored
  `data/asml-views/final-light-compact.png`, `final-dark-compact.png`,
  `final-light-comfortable.png`.

## 2026-12-17: ASML research cards and shared renderer QA (`v0.7`)

- The shared cash and EPS headers now identify translated core values as USD.
  Scenarios and Framework distinguish the TTM end date from the frozen fiscal base.
  ASML shows TTM ended 2026-09-27 (full owner EPS unavailable) and FY2026 base
  EPS $44.15. The warning explains the Q4 substitution and limits the known repeat
  SBC deduction to FY2026E. FY2031 treatment is unknown.
- Checked the rebuilt site in headless Chrome. Inspected screenshots and console for
  all nine ASML tabs in light and dark. No visible card overlap or JavaScript errors;
  `/favicon.ico` returned 404 on load. Q3 clean EPS stayed $13.352309 across quarterly,
  TTM and annual views. Operations showed USD millions for cash and €8.3732bn systems
  plus €3.2888bn installed base on the manual chart, matching the Q3 inputs.
- Switched through MSFT, GOOGL, TSM (no research card) and back to ASML on Financials,
  Operations and Scenarios. Pytest: 706 passed; Ruff clean; Node: 6 passed, including
  missing dates and scenarios.
- Both the full local build and a separate temporary `site --no-private` export
  completed for all 29 companies. All exported positions were null, with no separate
  portfolio payload or private research path markers in the cards. Prices were enabled,
  both no-index files passed inspection and the corrected ASML review matched the local
  build. Nothing published. Pilot review with Lue remains pending.

## 2026-12-16: Development moves to `v0.7`; ASML business and earnings audits

- Completed the private ASML light refresh through Phases 1–3. Forecasts remain frozen.
- `main` matches the preserved `v0.6` at `db11470`. Development moved to `v0.7`
  from that commit. This confirms the branch state only; deployment is unverified.
- [ASML business audit](research-audit/ASML.md): compared Q3 2026 results with guidance
  and reviewed High-NA EUV testing and China exposure. Production economics and export
  restrictions remain open (05). ASML takes priority over paused MSFT work (10).
- [ASML earnings audit](research-audit/ASML-earnings.md): checked Q4 2025–Q3 2026
  directly against four SEC 6-Ks and cross-checked TTM totals against the FY2025 20-F
  and nine-month statements. Reconciled EUR filings to USD terminal values using
  DEXUSEU (quarterly rates for flows and EPS, period-end rates for balances).
- `check ASML`: 111 passed, 12 incomplete FY2023–25 sums, 0 failed. `verify ASML`:
  1 pass, **zero quarterly comparisons** in the archive. The terminal's PP&E-only FCF
  exceeds ASML-basis TTM FCF by €162.9m in intangible purchases. Q3 current debt
  and net cash remain unverified. Forecasts frozen.

## 2026-12-16: GOOGL light refresh, audits and site evidence (`v0.6`)

- Refreshed on Lue's Mac: `fetch --refresh`, `archive` (0 new; 82 filings), `build`,
  `filings` (1,013 indexed; 11 new Form 4s filed 2026-12-16, no P/S), `prices --refresh`
  ($266.00 on 2026-12-16), `treasury --refresh` (DGS10 4.84% on 2026-12-15).
- `check GOOGL` 661 pass / 0 fail / 38 flag; `verify GOOGL` 9 pass / 6 flag / 0 fail.
  Latest 10-Q 0001652044-26-000084 (2026-10-29, Q3 2026). Audits:
  [GOOGL](research-audit/GOOGL.md), [earnings](research-audit/GOOGL-earnings.md).
- Private light refresh through Phase 3. Added dated 2026Q3 evidence on six tabs,
  including Search volume vs price and a calendar-aligned Cloud/AWS/recast Azure
  growth chart. Clarified the 21% convention versus rounded release effects, the
  missing Q4 2025 amortization and September TTM vs fiscal exit. Forecasts frozen.
- Rebuilt all 29 companies; 703 tests passed, Ruff clean. Checked all nine GOOGL tabs in both themes,
  screenshots, 2Y/All, stale and missing data, and a clean browser console.
  The `--no-private` build excluded position and portfolio data. The frozen scenarios
  retain their existing report source labels.
- Open items in 05: tax basis, Q4, verification flags, future-dated Form 4 and forecast basis.

## 2026-12-15: MSFT cloud growth vs AWS and Google Cloud (`v0.6`, decision 237, uncommitted)

- Asked: an Operations chart of Azure (recast only) vs AWS vs Google Cloud quarterly
  growth, aligned by calendar quarter, as reported, clearly not market share.
- Added `company: <T>` to Operations traces (`metrics/operations.py`): the trace is
  computed in the peer's own pool and placed on MSFT's quarter ending the same month.
  New chart `cloud_peers` in `companies/MSFT/kpis.yaml`: Azure from
  `[kpi:azure_revenue, manual:azure_revenue]` (FY26 Q1 on), AWS from AMZN
  `kpi:aws_revenue`, Google Cloud from GOOGL `kpi:cloud_revenue`, all `transform: yoy`.
  The `research:` block, forecasts and scenarios are unchanged.
- Verified Sep 2025 to Sep 2026 against the cached 10-Q XBRL: Azure 22,384 to 33,165,
  AWS 33,006 to 45,984, Google Cloud 15,157 to 30,709 (USD M); computed Azure growth
  rounds to Microsoft's stated 40/39/40/42/48%. See
  [the audit](research-audit/MSFT-cloud.md). Tests: `tests/test_msft_cloud_peers.py`.
- `terminal site` rebuilt; 697 tests pass, Ruff clean. Checked MSFT Operations in light
  and dark (screenshots), the 2Y and All ranges, and the console on all nine MSFT tabs.
- Left: Lue to review and commit.

## 2026-12-15: MSFT forecast proposal (private) and management evidence (`v0.6`)

- A driver-built FY27-FY32 owner EPS proposal (bear/base/bull, depreciation from capex
  vintages, sources and uses to FY32) is in the git-ignored research folder; its script
  reproduces the corrected $18.513445 TTM base. `scenarios.yaml` is unchanged: adopting
  the proposal is Lue's decision (05).
- Management evidence: `research-audit/MSFT-management.md` (facts only, no scores).
- Prices refreshed to the Dec 15 close; DGS10 to Dec 14.

## 2026-12-15: MSFT business review follow-up (`v0.6`, local only)

- Lue approved further development of the pilot. Added an optional typed business
  review to the dated evidence card on Company and Framework. It separates recast
  segment drivers from hypotheses about switching costs and enterprise distribution,
  with tests for cash reinvestment, Copilot renewals and backlog conversion.
- Checked the September 2026 Microsoft, Amazon and Alphabet 10-Qs. The
  [audit](research-audit/MSFT.md) shows Azure's share of the combined increase;
  the site cites the filings and explains the scope differences without a share estimate.
  The legacy warning remains; the forecast still awaits joint review.
- Rebuilt 29 companies; only MSFT exported the review. Verified the `--no-private`
  export, 691 passing tests and clean Ruff. Checked all nine tabs in both Chrome
  themes (clean console), inspected both cards in screenshots, and tested stale,
  missing and literal HTML-like text, warning-only and review-only states, and
  switching to NFLX. The no-evidence test uses an empty KPI configuration so it
  stays valid as more companies gain reviews.

## 2026-12-15: MSFT FY27 Q1 filing corrections and evidence UI (`v0.6`, decision 236)

- Corrected FY26 OpenAI net income effects in `companies/MSFT/adjustments.yaml`:
  Q2 +$7,583M replaces rounded prose; Q3 −$14M replaces the FY25 comparative.
  The four quarters tie to +$4,963M in the annual release. Added a period and
  annual reconciliation test in `tests/test_msft_openai.py`.
- Rebuilt MSFT: FY27 Q1 TTM full owner EPS fell from $18.59 to $18.51.
  `terminal check MSFT`: 697 pass, 109 flags, 0 fail. `terminal verify MSFT`:
  13 pass, 0 flags, 0 fail. See [the filing audit](research-audit/MSFT.md).
- The pilot UI pairs dated FY27 Q1 evidence from `companies/MSFT/kpis.yaml`
  with SEC citations and warns that valuation still uses a legacy base. Missing
  or withheld values stay blank. The $17.23 base and forecast await joint review
  with Lue; the filing corrections do not change scenario inputs.
- Fixed a missing `NC` argument in the Scenarios details renderer. Built all 29 names;
  689 tests passed, Ruff clean. Checked all nine MSFT tabs in light and dark Chrome,
  including missing and stale data, with a clean console. Pilot awaiting Lue's review.

## 2026-12-15: private phase-research foundation and audit (`v0.6`)

- Asked (Lue): use the December framework, review every report and reconcile company pages.
- Read 32 reports and compared the 29 existing companies with their local exports. See
  `research-audit/` for the eight groups. CPKC, VMC and GE remain research-only. The
  comparisons are not filing verification. MSFT is the first pilot; no forecast changes.
- Added the local-framework skill and ignored the research tree. Reports are read-only;
  new runs get separate files. Decisions remain deferred. See 04 for scope and 10 for progress.
- Fixed CLI fallback discovery and tested it through `portfolio` with a research folder
  sorting first. The nightly filter already requires `company.yaml`.
- Verified 33 ignored files, zero tracked. Site built; manifest and nightly discovery
  agree on 29 companies. A stale local `KKR.js` is outside the manifest.
  684 tests passed, Ruff clean. No UI changes; browser checks inapplicable.

## 2026-12-15: reviewer inherits the lead's model (`v0.6`, config)

- Asked (Lue): have the reviewer follow the lead when switching between GPT and Opus.
- Done: removed the fixed Opus model from `.opencode/agents/reviewer.md`. Permissions
  unchanged; coder and explore stay on DeepSeek. Updated 04 and 08.
- Checks: a new reviewer reported `openai/gpt-6.3-astra`, matching the lead. Site built,
  684 tests passed, Ruff clean. No site changes or browser checks.

## 2026-12-15: round 14b, GFL's quarterly ledger typed (`v0.6`, cloud)

- Asked: the same brief, GFL and BN share counts.
- Done: `companies/GFL/filed_quarters.yaml`, 2024Q1-2026Q3 and the 2024 and 2025 years from
  the 6-K releases and interim statements (decision 235); typed keys `shares_outstanding`,
  `preferred_dividends` and `dilutive_effect_on_profit`; `rules.ifrs_common_shares` adds the
  dilutive effect back. New `tests/test_gfl_quarters.py` (sums, EPS, the cover share count,
  the build and the EPS check). 684 tests pass.
- Left: BN (no 2026 quarters in companyfacts; needs a typed ledger); a Qualtrim cross-check of
  GFL's quarters on Lue's Mac (the gaps report); Lue's Mac rebuild.

## 2026-12-15: round 14, the on-purpose blanks filled from filings (`v0.6`, cloud)

- Asked (Lue, Dec 14: "Fill them in"; coordinator brief): type the remaining blanks from the
  companies' own filings, labelled, Qualtrim as a cross-check only; CNSWF scenarios stay
  blank; push and send one Mac block with the AMZN round-14 confirm.
- Done: CEG annual SBC (decision 231, company.yaml override); BAM common equity and debt
  (232, new `companies/BAM/filed_quarters.yaml`); CNSWF operating income (233); TCEHY D&A
  (234). Tests: `operating_income` and `depreciation_amortization` added to the CNSWF and
  TCEHY sums.
- Left: BN and GFL quarters and share counts; CEG 2023+ quarterly SBC and TCEHY quarterly
  operating cash flow (not in any filing or release the build can read); Lue's Mac rebuild.

## 2026-12-14: round-13 rebuild sorted, AMZN country chart dropped (`v0.6`, cloud)

- Asked (coordinator, from Lue's rebuild of all 29): sort the new overview and valuation
  blanks into fixable and on purpose; decide the AMZN geography chart.
- Done: the blanks match the round-8 report and are all documented (DATA_NOTES, "Fresh
  Qualtrim review"); none can be filled from filings. AMZN's net sales by country chart and
  its five metrics removed from `companies/AMZN/kpis.yaml` (decision 230): country sales
  are tagged in the 10-K only, full years, with no rest-of-world member.
- Left: Lue's foreign fill-in choice (BN, GFL, TSM, TCEHY), CNSWF scenarios, Lue's Mac
  rebuild of AMZN.

## 2026-12-14: Lue's three Qualtrim-review choices applied (`v0.6`, cloud)

- Asked (Lue, Dec 14): "1. yes fill it 2. show figures as first filed ... 3. keep 201m".
- Done: AMZN 2017Q2 capex from PaymentsForProceedsFromProductiveAssets at the re-filed
  $3,113M, with 2017Q1 on its re-filed $2,148M so the 2017 quarters add to the year
  (decision 228, company.yaml only). New restatement flag `balance_first_filed`
  (`company.py`, `normalize/build.py`): cash and debt of a restated period with no balance
  sheet on the new basis are taken as first filed, labelled; on for MLM and SNPS (decision
  229; `tests/test_balance_first_filed.py`). META's $201M stays (decision 227).
- Left: Lue's Mac rerun of AMZN, MLM, SNPS, QCOM, AXON, AVGO and META and the gap report.

## 2026-12-14: fresh Qualtrim review of all 29 companies (`v0.6`, cloud)

- Asked (Lue, Dec 14): "do a fresh review for every single company, each one opens qualtrim
  for every metrics and check, and check for white spaces as well".
- Done: read every company's Qualtrim charts and overview in Lue's Chrome and compared them
  with the published data; each open blank (round-eight gap report) looked up in SEC
  companyfacts. Fixed: QCOM dividends, blank in every quarter (decision 223); QCOM
  short-term debt missing commercial paper in 18 quarters and blank in two (224); AXON
  2024Q1 and Q3 debt (225); AVGO 2021Q2 debt (226); META 2015Q4 debt (227). Findings in
  DATA_NOTES "Fresh Qualtrim review, all 29 companies".
- Left: Lue's Mac rerun of QCOM, AXON, AVGO and META (build, check, verify) and the gap
  report; Lue's choices in 05 (AMZN 2017Q2 capex, MLM and SNPS restated-basis blanks).

## 2026-12-14: META's 2019 Altera tax charge out of owner EPS (`v0.6`, cloud)

- Asked (Lue, Dec 14: "Take it out").
- Done: decision 222: the $1.11B Q2 2019 Altera tax charge is a tax-only one-off in
  `companies/META/adjustments.yaml`. 2019 owner EPS about $8.55 (was $8.17) [by hand].
- Left: rerun META on the Mac. Lue, Dec 14: the Q3 2026 youth-litigation charge stays a
  one-off ("Keep it out").

## 2026-12-14: META's Scenario A is the base case (`v0.6`, cloud)

- Asked (Lue, Dec 14: "Fix META too", then "Scenario A"): META's gate line was blank because
  no scenario had the id `base`.
- Done: decision 221: Scenario A's id is now `base` (label, 22x exit and FY2031 owner EPS
  unchanged). By hand: growth about 11.8% a year, owner P/E 22.2x, PEG about 1.9 vs 2.
- Left: rerun `terminal value META` on the Mac; the Q2 2019 Altera charge is still Lue's call.

## 2026-12-14: BRK-B base scenario id (`v0.6`, cloud)

- Asked (via the coordinator, after Lue's 7:03 AM rerun, 407 pass / 0 fail): why the gate's
  PEG says growth is not positive, and why the weighted IRR is blank.
- Done: scenario id `consolidated` to `base` (decision 220), so the gate and the lines read it.
- Checked: gate now 4.6% growth, PEG 5.6 (veto); weighted IRR blank by design (no
  probabilities). META also has no `base` scenario, so its gate has the same blank.
- Left: Lue's rerun of BRK-B.

## 2026-12-14: BRK-B Q3 2026 FX and the FX step (`v0.6`, cloud)

- Asked (Lue, Dec 14, XBRL print pushed as c04a406): add Q3 2026 FX, recompute 2031.
- Done: 2026Q3 FX $(354)M after tax from the XBRL pre-tax $(459)M; owner EPS $21.81 and
  FY2031 $27.3 (decision 219); tests tie the XBRL rows and the base.
- Checked: the XBRL figure matches the notes in 2020-2022; IRRs 1.4% at 22x, 4.0% at 25x.
- Left: roll the four quarters when Q4 2026 is filed.

## 2026-12-14: foreign listings deep check (`v0.6`, cloud)

- Asked (Lue, Dec 14, "start deep check"): check every foreign listing against its own
  filings in its home currency, as ASML was on Dec 12.
- Done: TSM 2026Q3, TCEHY 2026Q3, 2024Q3 and FY2024-FY2025, SAFRY H1 2026 and H1 2025, CNSWF
  2026Q3 and GFL's Q3 2026 release KPIs read against the companies' own statements; every
  typed figure matched (DATA_NOTES "Foreign listings deep check"). ADR ratios and FX series
  directions confirmed. Decision 218: TSM's market cap from the diluted count (TSMC prints no
  cover-page shares, so 2026Q3 market cap, EV and multiples were blank). Test in
  tests/test_share_classes.py.
- Checked: tests and ruff pass.
- Left (05): rerun TSM on the Mac; Lue's choices on typing GFL and BN quarters, TSM SBC and
  TCEHY's printed diluted counts.

## 2026-12-14: META older one-offs out of owner EPS (`v0.6`, cloud)

- Asked (Lue, Dec 14, "yes leave them off": the 2017 tax, 2019 FTC and 2022-23 restructuring
  charges).
- Done: nine adjustments in `companies/META/adjustments.yaml`, each read in the filing in
  Lue's Chrome: 2017Q4 Tax Act $2.27B (tax only); 2019Q1 and Q2 FTC accruals $3.0B and $2.0B
  (not deductible); restructuring 2022Q3 $413M, 2022Q4 $4,198M, 2023Q1 $1,144M, Q2 $780M, Q3
  $380M, Q4 $1,148M (after tax from Meta's stated EPS effects; Q3 and Q4 2023 at the
  quarter's rate [est]).
- Effect [derived, by hand from companyfacts]: owner EPS 2017 $6.16 (GAAP $5.39), 2019 $8.17
  ($6.43), 2022 $9.93 ($8.59), 2023 $16.04 ($14.87). TTM to 2026Q3 ($30.95) and both cases'
  IRRs are unchanged.
- Left (05): the Q2 2019 Altera tax charge ($1.11B) for Lue; recheck the own-history median
  on the Mac.
## 2026-12-14: SAFRY exit at 25x (`v0.6`, cloud)

- Asked (Lue, Dec 14): "safry give owner earnings 25x".
- Done: companies/SAFRY/scenarios.yaml: every case exits at 25x on owner EPS; the
  dead-anchor (20x) and own-history (22.9x) caps set to null as Lue's exception, so the
  engine does not cut 25x back; price lines at 20x and 25x. At $88.26 on $2.981 (29.6x),
  with dividends at 40%: base 8.7% a year, normalizes 6.3%, bull 10.6%, management floor
  4.2%; weighted 8.6% (was 4.1% at 20x). Base 15% entry $67.17.
- Not checked: entry price against Tiingo (05, SAFRY item 3).

## 2026-12-14: gap report round twelve (`v0.6`, cloud)

From Lue's round-eleven run (f11ad50: ASML no blanks, SAFRY H1 2025 cash and debt filled)
and the Q3 2026 SPGI cash flow statement (round-twelve textscan).
- Decision 217: SPGI 2026Q3 operating cash flow, capex and SBC left blank: the nine months
  are continuing operations only, H1 is as first filed with Mobility in; fills itself when
  the Q2 2027 10-Q restates H1 2026. No code change.
- Left (stated nowhere or by design): SAFRY SBC and Piotroski, SAFRY TTM multiples before
  2025H2; ROAD 2023Q4/2024Q4 D&A; SPGI quarterly growth across the spin; CNSWF scenarios
  (Lue's research); D&A quarters GOOGL, MSFT, AVGO, ISRG tagged only for the year.

## 2026-12-14: gap report round eleven (`v0.6`, cloud)

From Lue's round-ten Mac run (on d22ab71: ROAD, SPGI, SAFRY and ASML 0 fails; SAFRY
Operations tab and ASML systems chart show).
- Decision 216: ASML market cap on diluted shares (no cover page in the quarterly 6-Ks);
  SAFRY's June 30, 2025 balance sheet typed; SAFRY net income checked (hedge gain, not FX);
  SAFRY SBC, ROAD 2023Q4/2024Q4 D&A left blank with reasons.
- Tests: one in `tests/test_share_classes.py`, four in `tests/test_safry_figures.py`.
- Left: the Mac run (ASML 2026Q3 multiples, SAFRY 2025H1 cash and debt, SPGI's 2026 cash
  flow facts for Q3 FCF and SBC).

## 2026-12-14: gap report round ten (`v0.6`, cloud)

From Lue's four choices (Dec 14) and the round-nine ROAD run (on 508e030: ROAD 0 fails, but
FY2023 and FY2024 D&A unchanged).
- Decision 215: SPGI TTMs across the Mobility spin summed on a mixed, labelled basis
  (`ttm_across`); SAFRY half years as periods (`half_years`; `Half` periods, cadence in the
  store, valuation, owner EPS, FX); SAFRY's eight Operations charts from 132 typed release
  figures; ROAD's two D&A years left out whole; ASML's installed-base share in euros over
  euros; SAFRY filed dates. CNSWF scenarios left blank (Lue).
- Tests: `tests/test_half_years.py`, `tests/test_safry_charts.py`, three in
  `tests/test_basis.py`.
- Left: the Mac run (ROAD concept for $79.1M and $92.9M, SPGI and SAFRY on the site), and
  the charts looked at in the browser.

## 2026-12-14: gap report round nine (`v0.6`, cloud)

From Lue's round-eight Mac run (`mac-run-2026-12-14-gaps-round8.txt`, on 01613ca: all 29
companies 0 fails; ROAD first-quarter D&A filled).
- Decision 214: ROAD's FY2023 and FY2024 annual D&A excluded with `first_filed` (the latest
  figures are the prior year's depreciation; the FY2024 release prints $79.1M and $92.9M).
- The D&A tag list shows GOOGL, MSFT, AVGO and ISRG tag the missing quarters' depreciation or
  amortization only for the year: left blank, not estimated.

## 2026-12-14: gap report round eight (`v0.6`, cloud)

From Lue's round-seven Mac run (`mac-run-2026-12-13-gaps-round7.txt`, on 9b2679a: 28 of 29
companies 0 fails; BAM 1, EPS 2024Q1). Round seven's fixes all show filled.
- Decision 213: a first quarter tagged only inside the half-year is the half-year less Q2
  in the build (ROAD D&A Q1s) and in the EPS check's numerator (`leading_numerators`, BAM
  Q1 2024 $441M); tests in `tests/test_first_quarter.py`.
- Left: D&A quarters for GOOGL, MSFT, AVGO, ISRG (their D&A concepts in the Mac block);
  BRK-B debt by segment.

## 2026-12-14: gap report round seven (`v0.6`, cloud)

From Lue's round-six Mac run (`mac-run-2026-12-13-gaps-round6.txt`, on 008bee4: 28 of 29
companies 0 fails; BAM 1, EPS 2024Q1).
- Decision 212: current debt is the combined debt total less long-term debt where no
  current line is tagged (MA; test in `tests/test_debt_lines.py`); `no_stock_pay` in
  company.yaml makes untagged stock pay 0 (BRK-B; test in `tests/test_zero_flows.py`;
  09-adding-a-company names the field); INTC cash override; QCOM operating cash flow
  `same_line_concepts`; GOOGL dividend caption confirmed in its comment.
- Left: BAM 2024Q1 EPS (numerator data in the Mac block); D&A quarters for GOOGL, MSFT,
  AVGO, ISRG, ROAD; BRK-B debt by segment.

## 2026-12-14: gap report round six (`v0.6`, cloud)

From Lue's round-five Mac run (`mac-run-2026-12-13-gaps-round5.txt`, on 2239ab0: 28 of 29
companies 0 fails; BAM 1, EPS 2024Q1).
- Decision 211: dividends from equity-method investees and reissued treasury shares are not
  payments (ROAD, BRK-B; test in `tests/test_zero_flows.py`); GOOGL dividends read both tags
  (`same_line_concepts`); QCOM operating cash flow override; BAM 2024 capex facts from the Q2
  2025 10-Q excluded against the later filings, for Lue's review.
- Left: BAM 2024Q1 EPS (query the per-share facts, prefixed names); BRK-B debt parts and SBC;
  D&A for GOOGL, MSFT, AVGO, ISRG, ROAD; INTC cash; MA short-term debt; GOOGL 2015 dividends.
  The round-six Mac block prints each.

## 2026-12-13: gap report round five (`v0.6`, cloud)

From Lue's round-four Mac run (`mac-run-2026-12-13-gaps-round4.txt`, on be5b94e: 14 of 15
companies 0 fails; BAM 5).
- Decision 210: dividends and buybacks with no tag are 0 when the cash flow statement is
  tagged and no other payment of that kind is (quarters and years; a dividend first paid in
  Q2 is the year to date). Tests in `tests/test_zero_flows.py`.
- Debt (decision 210): "OtherThan" is not debt (ISRG); a debt tag filed as 0 is not debt
  (AXON); `LongTermDebtAndCapitalLeaseObligations` (and its current part) are defaults (WM,
  AVGO, CEG); AXON convertible notes override; BRK-B `debt_tagged_by_dimension` (no false
  zeros). Tests in `tests/test_debt_lines.py`. 09-adding-a-company names the new field.
- The dividend yield note says "no dividends" when the TTM is 0.
- Left: BAM capex 2024 and 2024Q1 EPS need the filings' own figures (Mac block); BRK-B debt
  parts and SBC; D&A for GOOGL, MSFT, AVGO, ISRG, ROAD; INTC cash; QCOM OCF 2016-2017.

## 2026-12-13: gap report round four (`v0.6`, cloud)

From Lue's round-three Mac run (`mac-run-2026-12-12-1724-gaps-round3.txt`, on 40c2f15: all
29 companies run, the only fail BAM eps_rebuild 2024Q1). MA net income fills; CDNS debt
holes 28 to 23.
- Decision 209: the previous-balance-sheet guard of decision 203 is for long-term debt only,
  so current debt that fell due is 0 (test in `tests/test_debt_lines.py`).
- GOOGL class C diluted shares: `goog:CapitalClassCMember` (us-gaap did not load).
- Overrides: BAM capex, BRK-B cash, QCOM and V equity (`tests/test_visa.py` updated).
- Left open: GOOGL D&A (only `Depreciation` tagged), CEG SBC (only the expense note, to
  2025), BRK-B SBC (to check that Berkshire reports none), BAM equity after 2025-09-30
  (only the total with noncontrolling interest, which BAM has), long-term debt in ISRG,
  AVGO, AXON and WM (reasons in the Mac block's `show`), BAM 2024Q1 EPS rebuild. Lue's four
  choices stay open. 625 tests pass; ruff clean.

## 2026-12-13: AVGO owner EPS check for Q4 FY2021 (`v0.6`, cloud)

- Asked (via the coordinator, after Lue's Dec 13 run of `terminal run AVGO`): one new fail,
  owner_eps_rebuild 2021Q4, $0.4568 against $0.4743; AVGO should run with 0 fails.
- Done: the check took a preferred claim only where a numerator is filed for the exact
  period, so the Q4 that decision 205 divides to common was rebuilt from net income. It now
  uses the same year-to-date difference (rules.py `derived_numerators`, decision 208).
  Decisions 205-207 written into DECISIONS.md (the previous commit cited them only).
- Checked: 625 tests pass, ruff clean; a test with the run's figures.
- Left (05): `terminal run AVGO` and verify on the Mac.

## 2026-12-13: the Qualtrim `differs` flags sorted and fixed (`v0.6`, cloud)

- Asked (Lue, Dec 13, by running verify for the 12 and printing the `differs` lines): sort
  each into terminal bug, Qualtrim error or definition, fix the terminal's at the source.
- Done: checked the lines against SEC companyfacts (Lue's Chrome). Fixes: a quarter with
  no filed EPS divides net income to common where it is tagged (build.py
  `_eps_to_common`, decision 205); AVGO's nine-month FY2022 diluted shares left out (two
  dilution bases); AXON's re-filed FY2021 and FY2022 kept as first filed for seven lines
  (decision 206). Crosscheck files: definitions for AVGO buybacks and dividends and MLM
  buybacks; Qualtrim slips, re-filed quarters and estimated Q4 EPS left out with notes
  (decision 207). Findings: DATA_NOTES "Verify on Lue's Mac (Dec 13)". Tests for both fixes.
- Checked: 609 tests pass, ruff clean.
- Left (05): `terminal run AVGO AXON` and verify for the 12 on the Mac; the differs grep
  should print nothing; AVGO 2022Q4 EPS is now a blank on the dashboard.

## 2026-12-13: Qualtrim review of every company (`v0.6`, cloud)

- Asked (Lue, Dec 13): review each company against its Qualtrim company page for data
  accuracy and for blanks.
- Done: read Qualtrim (in Lue's Chrome, the page's own chart data) for the 17 companies with
  no reading file; reading files for SPGI, ROAD, AVGO, ISRG, WM, MLM, BRK-B, INTC, QCOM, CEG,
  AXON and CNSWF (`crosscheck/qualtrim-2026-12-13.yaml`); FCF and SBC checked against Lue's
  Dec 12 run, the foreign filers in their own currency against `filed_quarters.yaml`.
  Findings, Qualtrim slips left out of the files and the conversion artifacts that keep
  ASML, GFL, TCEHY and SAFRY without a file: DATA_NOTES "Qualtrim cross-check, Dec 12
  additions". The first 13 companies stand as checked Dec 12; BAM and BN are other work.
- Checked: verify's comparison run on Lue's Dec 12 cash flow figures for the 12 files (FCF
  and SBC: matches or stated definitions only); 604 tests pass, ruff clean.
- Left (05): `terminal verify` on the Mac for the 12, which checks revenue, net income, EPS,
  buybacks and dividends for the first time.

## 2026-12-13: gap report round three (`v0.6`, cloud)

From Lue's round-two Mac run (`mac-run-2026-12-12-1656-gaps-round2.txt`: BAM 111 pass and 1
fail, GOOGL, META and MA 0 fails; market cap now fills for all four).
- Decision 203: a debt line with no tag is 0 when the balance sheet that day and the one
  before show no debt of that kind; else blank, naming the concept found
  (`Builder._debt_line_absent`, `debt_concepts`, `FactIndex.instants_at`,
  `balance_date_before`). Tests: `tests/test_debt_lines.py`.
- Decision 204: concept_sums parts archive-load (`CompanyConfig.archive_concepts`); GOOGL
  diluted shares = total, else class A + class C; EPS falls back to class A. Test in
  `tests/test_share_classes.py`.
- MA net income: NetIncomeLoss, then ProfitLoss (companyfacts has no NetIncomeLoss for MA).
  Unchecked until the Mac run.
- Left open: BAM debt (dimensional only), CEG SBC, GOOGL D&A, BRK-B lines, QCOM and V
  equity; the Mac block's fact query names their tags. Lue's four choices stay open.
- Checked that `qualtrim-differs-fix.patch` (AVGO, AXON; decisions 205-207) still applies on
  top. 613 tests pass; ruff clean.

## 2026-12-13: nightly job survives rate limits and outages (`v0.6`, cloud)

- Asked (Lue, Dec 13): Nightly site run #15 published but failed. Cause: `update` made two
  Tiingo calls per company (its own and SPY), so the 51st call of the hour (SPGI) got 429,
  `prices` raised and `update` stopped: SPGI, TCEHY, TSM, V and WM got no new prices,
  checks or technical map. Separately, a KKR document returned SEC 502 three times in
  `archive` (the later `update` archived it).
- Done: one Tiingo session per `update` (SPY once: 31 calls for 30 companies); 5xx and
  network errors retried (Tiingo 3 tries, SEC 5); after a 429 no more calls. Provider-side
  failures are `transient` and exit 75; `update` runs each step through `_update_step`,
  keeps going, and prints `skipped:` / `failed:` lines. The workflow treats 75 as a
  warning (run summary), anything else as a failure, as before (04).
- Checked: `tests/test_nightly_resilience.py` (7 tests); the workflow's shell step run with
  stub commands (75 -> warning, 1 -> fail); 613 tests pass, ruff clean.
- Rerun on `main` (run 49049489872, Dec 13): all 29 companies priced and checked with 30
  Tiingo calls, no skipped downloads; one BAM check fails, so the job is red for that
  alone. The per-company "Network calls" line printed a running total in the shared
  session; it now counts each company's own calls.

## 2026-12-13: gap report round two (`v0.6`, cloud)

- Asked (Lue, Dec 13, by running the gap report on the Mac): fix what it found, with the
  blanks the Qualtrim review found (SPGI 2026Q3 and MLM 2024Q3 cash flow, CEG 2026Q3 and
  SBC, GFL quarters, TCEHY operating cash flow).
- Done: `[axis=*]` overrides add a concept over one axis's members (decision 201); BAM reads
  class A EPS and diluted shares and the summed cover count; GOOGL, META and MA the summed
  cover count, so their market cap and multiples have shares. The gap report lists single
  missing quarters of core metrics (decision 202).
- Checked: tests for the class sum (tests/test_share_classes.py) and the holes
  (tests/test_gaps.py); full suite and ruff. The real effect waits on Lue's Mac run.
- Left (05): MA net income empty in every view; BAM operating income, capex and debt
  concepts; CEG SBC; debt concepts for ISRG, WM, META, ASML; BRK-B cash and debt at 2026Q3;
  QCOM and V P/B; SPGI TTMs across the continuing-ops break (Lue's choice); GFL and BN
  quarters (no XBRL); GOOGL diluted shares and D&A.

## 2026-12-13: gap report for blank spots (`v0.6`, cloud)

- Asked (Lue, Dec 12): BAM shows no metrics and empty Operations and Valuation tabs, SAFRY
  many blanks; check every company, root-cause each blank and supply the fix.
- Done: `terminal gaps` (src/terminal/site/gaps.py, decision 200) with tests
  (tests/test_gaps.py). Root causes found so far, from the configs, Lue's Mac runs and
  SAFRY/TCEHY/CNSWF rebuilt here with stand-in prices: BAM and SAFRY were never re-run on
  the Mac after their files landed (no `terminal run` for either in the Dec 12 runs), so
  BAM's seven manual-series Operations charts have no rows in the database; SAFRY reports
  half years, so every TTM and the Metrics panel are blank (engine choice in 05) and it
  has no kpis.yaml; TCEHY's typed quarters lack D&A and operating cash flow (EBITDA, FCF and
  their multiples blank); CNSWF's lack operating income and SBC, and it has no
  scenarios.yaml.
- Checked: 604 tests pass, ruff clean.
- Left (05): Lue's Mac run of the gap report for every company, then round two (BAM share
  count, operating income and debt concepts from `terminal onboard BAM`).

## 2026-12-12: KKR removed (`v0.6`, cloud)

- Asked (Lue, Dec 12): delete the KKR tab and related information.
- Done: removed companies/KKR/ and tests/test_kkr_kpis.py; the share-step and rounding tests
  moved to tests/test_share_steps.py with inline fixtures; KKR's open items dropped (decision 191).
- Checked: 597 tests pass, ruff clean.
- Left: on the Mac, the local database still holds KKR rows (harmless; the site lists only
  companies with a folder).

## 2026-12-12: BRK-B FY2031 owner EPS (`v0.6`, cloud)

- Asked (Lue, Dec 12): use $27.8 for 2031.
- Done: consolidated scenario FY2031 owner EPS $27.8 (decision 190); test pins it.
- Checked: IRRs at $560.72: 1.8% at 22x, 4.4% at 25x.
- Left: after the FX step, recompute FY2031 as base x 1.046^5.

## 2026-12-12: BRK-B owner EPS re-based (`v0.6`, cloud)

- Asked (Lue, Dec 12): use the filings' amortization.
- Done: base owner EPS $22.20 (FY2024 $531M, $0.25 a share; decision 189); test updated.
- Checked: IRRs 2.3% at 22x, 4.9% at 25x unchanged (they rest on FY2031 $28.5 [L]).
- Left (05 item 2): Lue's fx4.txt scan for Q3 2026 FX, then the FX step.

## 2026-12-12: BRK-B amortization and Q3 FX (`v0.6`, cloud)

- Asked (Lue, Dec 12, scans pushed as e3eafc1, 373 pass / 0 fail): add Q3 2026 FX and
  amortization, re-base owner EPS.
- Done: acquisition amortization one-offs 2022Q1-2024Q4; 2024Q4 FX to the FY2024 table's
  $1,151M (decision 188); tests find each filed amount in its filing.
- Checked: Q3 2026 FX is not in the 10-Q's MD&A text; amortization not printed from 2025.
- Left (05 item 2): one notes scan for Q3 2026 FX; Lue's amortization pick; then re-base
  owner EPS (still $22.57).

## 2026-12-12: BRK-B FX and float (`v0.6`, cloud)

- Asked (Lue, Dec 12, textscans pushed as 2e0fbef): add FX on non-dollar debt, amortization
  and float.
- Done: FX one-offs 2018Q1-2026Q2 and float 2017Q1-2026Q3 (decision 187); float on the
  Treasury Bills chart; tests find every value in the filing text.
- Checked: each filed FX figure in its filing; derived quarters recomputed; float matches
  the stated figure in all 39 filings. Not done: Q3 2026 FX and 2024-2026 amortization.
- Left (05 item 2): two more textscans; then re-base owner EPS (FX and amortization).

## 2026-12-12: BRK-B after the Mac run (`v0.6`, cloud)

- Asked (Lue, Dec 12, via the 1:55 PM PT run, 373 pass / 0 fail / 90 flag): finish cash and
  T-bills, the portfolio, FX, amortization and float; apply Lue's three choices.
- Done: Treasury Bills, stocks at market value and stocks by industry from XBRL (two charts);
  owner EPS base corrected to $22.57, each quarter over its own class B shares (decision
  186); correlation group `brookfield`; look-through recorded as decided in the write-up.
- Checked: the industry split adds to the Insurance and other total ($335,515M); tests and
  ruff pass. Not checked: the KPI lines on the Mac (prefixes not seen).
- Left (05): FX, amortization and float wait on windowed textscans; the Mac rerun.

## 2026-12-12: BRK-B from the filings (`v0.6`, cloud)

- Asked (Lue, Dec 12: pushed companies/BRK-B/sources, a51fbd5): fix the two revenue fails
  and the class B tags, build the one-offs, re-base owner EPS and the Operations charts.
- Done: company.yaml history from 2017, FY2020 revenue as first filed, class B overrides on
  the Equivalent Class B member (decision 159); adjustments.yaml with 39 quarters of
  investment gains plus the Tax Act gain, the 2025 impairments and the 2020Q2 goodwill
  charge, and manual_kpis.yaml with nine after-tax series per quarter, 2017Q1-2026Q3, from
  the MD&A tables (decision 178); kpis.yaml with six Operations charts; owner EPS base $22.59
  (decision 179). tests/test_brkb.py re-reads the source dump and checks every value.
- Checked: all 40 tables add to their printed net earnings; FY2025 operating EPS $20.62 as
  in the write-up; TTM $47,234M. Not checked: the Mac run (no SEC here), so the class B
  member's prefix and the 0-fail result are not seen yet.
- Left (05): the rerun, FX and amortization from the MD&A text, cash / T-bills / equity
  portfolio / float charts, Lue's choices.

## 2026-12-12: MLM after the second Mac run (`v0.6`, cloud)

- Asked (Lue, Dec 12, via the rerun: 437 pass, 14 fail, 263 flag): fix the fails at the
  source and look at why there are so many flags.
- Done: two-class EPS numerator (decision 169); owner_eps_rebuild rounding and MLM's
  diluted-share unit (decision 180); the Q2 2018 10-Q's 26.5% tagged on Q1 2017 excluded;
  precision-only restatements pass (decision 181). Tests in tests/test_mlm_text.py and
  tests/test_restatement_precision.py.
- Checked: the participating-securities amounts and 2016 EPS against companyconcept and the
  FY2016 10-K; the Q1 2017 rate against the Q1 2017 and Q1 2018 10-Qs.
- Not checked: `terminal run MLM` with the fixes (no SEC access here), so the flag count after
  decision 181 is not known.
- Left (05): the Mac rerun.

## 2026-12-12: ISRG verify after the second Mac run (`v0.6`, cloud)

- Asked (Lue, Dec 12, via the rerun: 550 pass, 2 fail, 81 flag): fix the verify_filing
  fail on cost of revenue 2017Q3 and its summary, by recording the restatement, not by
  loosening the check.
- Done: verify_filing reads later filings under the concept the build used as well as its
  own (decision 182), so the Q3 2018 10-Q's restated $239.7M under
  CostOfGoodsAndServicesSold counts as a restatement; the summary fail followed from it.
  Test in tests/test_phase6.py.
- Left (05): rerun `terminal run ISRG && terminal check ISRG && terminal verify ISRG`.
## 2026-12-12: SPGI verify fix (`v0.6`, cloud)

- Asked (Lue, Dec 12, via the main chat): the second Mac run had 2 fails, both
  `verify_filing` on 2019Q2 cost of revenue; make verify consistent with decision 112
  rather than loosening it.
- Done: `filing_tieout` takes company.yaml `fact_exclusions`; a quarter whose first-filed
  three-month value is excluded is tied to the filings' year-to-date difference instead
  (decision 184, CHECKS.md). Two tests in `tests/test_spgi_checks.py` with XBRL instances
  holding the three 2019 10-Qs' figures: $898M - $439M = $459M passes, the excluded $452M
  fails.
- Checked: the figures against the Q1 and Q2 2019 10-Q income statements (earlier today).
- Not checked: the Mac re-run.
- Left (05): re-run `terminal run SPGI` and `check SPGI`; the 88 flags.

## 2026-12-12: QCOM after the Mac run (`v0.6`, cloud)

- Asked (Lue, Dec 12, via the Mac run): fix QCOM's two check fails (594 pass, 91 flag).
- Done: tax_rate_tieout 2018Q2 and 2018Q3: the stated rates come from the first-filed
  10-Qs, and Qualcomm's Q1 FY2019 10-Q revised those quarters' royalty revenue, pre-tax
  income and tax; each rate ties to its own filing's figures (-5 / 358, -263 / 956). The
  check now recomputes from the stated rate's own filing before failing and flags a match
  (decision 174, checks/framework_checks.py; tests in tests/test_qcom.py). Applied on top of
  the SPGI and CNSWF fixes (SPGI-CNSWF-fixes.patch).
- Left (05): rerun `terminal run QCOM && terminal check QCOM` on the Mac; review the flags.

## 2026-12-12: GFL run fixes (`v0.6`, cloud)

- Asked (Lue, Dec 12, the Mac run): 2 fails (eps_rebuild 2024FY and 2025FY) and 7 passes;
  fix at the source and say why so few checks ran.
- Done: the EPS rebuild takes tagged IFRS preferred share dividends off profit to the parent
  (decision 170, test in tests/test_gfl_kpis.py); why only fiscal-year checks run, and the
  entry price moved to the run's Dec 11 close $41.13 (decision 171).
- Checked: GFL's 40-F XBRL for profit to the parent, diluted EPS and the preferred dividend
  tag (companyconcept and companyfacts, read Dec 12); both years tie within $0.01.
- Not checked: `terminal run GFL` with the fix (no SEC access here).
- Left (05): the Mac re-run; typed quarters.
## 2026-12-12: AXON after the Mac run (`v0.6`, cloud)

- Asked (Lue, Dec 12, via the Mac run: 570 pass, 13 fail, 112 flag): fix AXON's fails at
  the source.
- Done: three company.yaml fact_exclusions (decision 176: the FY2019 10-K's Q4 2017 net
  income context holding the year's figure; FY2021 net income kept as first filed over
  the 2024 revision; Q1 2023's stated tax rate on the first-filed figures) and a $0.1M
  rounding unit for intangible amortization (decision 177). Two tests in
  tests/test_axon.py build the facts as filed.
- Checked: the facts against SEC companyfacts (NetIncomeLoss 2017 and 2021,
  WeightedAverageNumberOfDilutedSharesOutstanding 2021, Q1 2023 tax, pre-tax and stated
  rate, AmortizationOfIntangibleAssets 2016 and 2026).
- Left: rerun `terminal run AXON` and `check AXON` on the Mac to confirm 0 fails.
## 2026-12-12: MLM after the Mac run (`v0.6`, cloud)

- Asked (Lue, Dec 12, via the Mac run: 399 pass, 44 fail, 271 flag): fix MLM's fails.
- Done: the 25 printed fails were decumulations off exactly one filed unit; MLM filed in
  thousands to Q3 2019, $0.1M from the FY2019 10-K to FY2023, whole millions from Q1 2024.
  `rounding_tolerances` entries may now give `unit_usd_from` (decision 168, checks/rules.py,
  tests in test_normalize.py and test_mlm_text.py); MLM's company.yaml cites the headers.
  594 tests pass, ruff clean.
- Left (05): the other 19 fails and the 271 flags are only in the Mac's report; rerun MLM
  and read the report's summary table.
## 2026-12-12: KKR after the Mac run (`v0.6`, cloud)

- Asked (Lue, Dec 12, via the Mac run: 199 pass, 2 fail, 32 flag): fix KKR's two fails at
  the source.
- Done: split_continuity shares_outstanding 2022Q2 (592.6M to 859.8M): the May 31, 2022
  Reorganization Mergers, 266,759,143 shares issued for KKR Holdings (Q2 2022 10-Q equity
  statement), not a split and not an acquisition. New company.yaml `bases.share_steps`, read
  by split_continuity, flags a declared step (decision 166; KKR's entry quotes the filing).
  decumulation sbc 2024Q3 ($184,668K tagged vs $184,669K from YTD): KKR files in thousands,
  so `rounding_tolerances.default.unit_usd: 1000` (decision 167). Tests in
  tests/test_kkr_checks.py. SPGI-CNSWF-fixes.patch applied first (SPGI's acquisition step).
- Left: Lue reruns `terminal run KKR` and `check` on the Mac (expect 0 fails), then
  `onboard` and `verify`; the choices in 05 are unchanged.
## 2026-12-12: CNSWF Operations charts (`v0.6`, cloud)

- Asked (Lue, Dec 12): build the six Constellation charts proposed in kpis.yaml.
- Done: companies/CNSWF/kpis.yaml: revenue by type (stacked) with maintenance and other
  recurring as a share of revenue; organic growth as reported and adjusted for currency
  against total revenue growth; FCFA2S and FCFA2S per share; acquisitions vs FCFA2S; net
  income against the IRGA/TSS membership liability charge; debt (including the liability),
  cash and net debt. All read manual_kpis.yaml and the core figures already built, so no new
  code and no new decision. tests/test_cnswf_charts.py builds every chart and checks Q3 2026
  against the release.
- Left (05): rerun `terminal run CNSWF && terminal check CNSWF && terminal dashboard` on the
  Mac and look at the charts; no tripwire lines until the research gives thresholds.

## 2026-12-12: CEG run fixes (`v0.6`, cloud)

- Asked (Lue, Dec 12, after the Mac run): "so i did those. what should i do now?"; CEG had 7
  fails.
- Done: CEG's dollar figures rounded to whole millions (decision 172, the five $1M
  decumulation fails); eps_rebuild allows for diluted shares filed in whole millions where
  company.yaml says so (decision 173, FY2024 and FY2025). Built on the SPGI and CNSWF fixes.
- Checked: the two EPS gaps against the quarterly share counts (2025 average 313.5M) and
  the printed EPS; a test keeps a real miss failing.
- Not checked: the re-run (Lue's Mac); the 3 flags; why 2026Q3 is missing from the build.
## 2026-12-12: ASML after the Mac run (`v0.6`, cloud)

- Asked (Lue, Dec 12): "so i did those. what should i do now?" after `terminal run ASML`
  stopped twice with "database is locked" after "593 filings indexed".
- Done: the filings pass left its insider_trades delete uncommitted when a company has no
  10-K and no Form 4s (ASML files a 20-F); it now commits at its end (decision 164).
- Checked: tests/test_filings_lock.py fails before the fix and passes after; full suite and
  ruff.
- Not checked: the rest of `terminal run ASML` past the archive step (needs SEC access).

## 2026-12-12: ISRG after the Mac run (`v0.6`, cloud)

- Asked (Lue, Dec 12, via the Mac run): fix ISRG's 15 check fails at the source.
- Done: eps_rebuild and owner_eps_rebuild 2020Q1-Q4: the FY2021 10-K repeats 2020's
  quarterly EPS unsplit; a repeat that equals the first-filed value now keeps the first
  filing's split basis (decision 152, normalize/shares.py, test in tests/test_normalize.py).
  quarter_sum 2016FY (revenue, net income, gross profit, total costs): ASC 606 full
  retrospective restated FY2016 but not its quarters; history starts in 2017 (decision 153).
  quarter_sum 2017FY cost of revenue and gross profit: the CostOfGoodsAndServicesSold tag
  goes first (decision 153). decumulation buyback_shares 2017Q3: a 0.3M tolerance for that
  quarter (decision 153).
- Left (05): rerun `terminal run ISRG && terminal check ISRG && terminal verify ISRG` on the
  Mac; the companyfacts figures give a 2017Q3 buyback residual of 0.1M, not the run's 0.3M.

## 2026-12-12: INTC after the Mac run (`v0.6`, cloud)

- Asked (Lue, Dec 12, via the Mac run): fix INTC's four check fails at the source.
- Done: D&A 2016FY and EBITDA 2016FY quarter_sum: Intel's DepreciationAndAmortization tag
  is a narrow note item, so company.yaml drops it and D&A is depreciation + intangible
  amortization (decision 157). eps_rebuild and owner_eps_rebuild 2026Q3: Intel's diluted
  EPS already leaves out the $120M Escrowed Shares gain (10-Q footnote 1); new adjustment
  field in_diluted_eps_musd, used by eps_rebuild and owner EPS (decision 156). Tests in
  tests/test_intc.py.
- Left (05): rerun `terminal run INTC && terminal check INTC` on the Mac.
## 2026-12-12: SPGI run fixes (`v0.6`, cloud)

- Asked (Lue, Dec 12, via the main chat): SPGI's first Mac run had 11 fails; fix them at
  the source.
- Done: six `fact_exclusions` in `companies/SPGI/company.yaml`, each quoting the filing
  (buybacks bought in Q3 2018 and Q4 2019 but paid the next quarter; the "$3 million"
  tagged as 3.0M shares; the Q2 2019 cost-of-revenue quarter superseded by a $7M
  reclassification in the six months; the Q2 and Q3 2021 10-Qs' 2021 rates tagged on the
  2020 quarters); a 100,000-share rounding tolerance for buyback shares; `tax_rate_tieout`
  honors exclusions and `split_continuity` flags a step at a declared acquisition
  (decisions 154-155, CHECKS.md). `tests/test_spgi_checks.py` builds the 2018-2019
  quarters from the filed facts.
- Checked: each fact and sentence in the filings (Lue's Chrome): Q3 2018 10-Q, Q1 2019 and
  Q2 2019 10-Q income statements, Q1 2020 10-Q and FY2020 10-K buyback notes, Q2 and Q3 2021
  10-Q tax notes; all 168 buyback share facts are whole hundred thousands.
- Not checked: the Mac re-run (no SEC access here); the 88 flags.
- Left (05): re-run `terminal run SPGI` and `check SPGI`.

## 2026-12-12: BRK-B after the Mac run (`v0.6`, cloud)

- Asked (Lue, Dec 12, via the Mac run of AVGO ... BRK-B): fix the two BRK-B revenue
  fails at the source and finish the one-offs, owner EPS base and Operations charts as far
  as the run output allows.
- Done: `terminal textscan --full` (decision 158) so the MD&A after-tax table can be
  written from every archived filing; test in tests/test_cli.py.
- Read from the run (243 pass, 2 fail, 86 flag): close $560.72 on Dec 11 matches
  scenarios.yaml; diluted shares are blank in every quarter, so the class B share and EPS
  candidates in company.yaml did not match any tag; OCF is blank for 2016.
- Not done, and why: the revenue fails, the class B tags, the investment-gain one-offs,
  the owner EPS re-base and the Operations KPIs all need the filings' own figures, which
  the run output does not print and this session cannot fetch. Left (05): the Mac commands
  that write them to companies/BRK-B/sources/.
## 2026-12-12: CNSWF EPS check fixed after the Mac run (`v0.6`, cloud)

- Asked (Lue, Dec 12): ran CNSWF on the Mac (107 pass, 4 fail, 10 flag); the coordinator
  asked to fix the four eps_rebuild fails at the source.
- Found: the share count is exact and EPS has no preferred claim; the gap is net income
  printed in whole US$ millions (FY2024 731 / 21.19M = 34.495 against 34.48).
- Done: eps_rebuild adds net income's rounding tolerance per share where company.yaml gives
  one (decision 160); test on CNSWF's own file (all 11 filed EPS pass, 2025Q2 still fails
  at a flat $0.01). 537 tests pass.
- Left (05): rerun on the Mac; the 10 flags not looked at from here (the report is on the
  Mac).

## 2026-12-12: AXON added (`v0.6`, cloud)

- Asked (Lue, Dec 12): "also build these companies", with the AXON Phases 1-4 + 3.5 full
  redo (Nov 9, 2026); the files are often out of date, so check prices and numbers.
- Done: `companies/AXON/` (company, adjustments, scenarios, thesis, kpis, manual_kpis,
  decisions, estimates). 130 one-offs from every release reconciliation 2017Q4-2026Q3,
  taxed at each year's non-GAAP rate (decision 148); the write-up's FY2031 paths (bear
  $7.41 / base $14.50 / bull $19.27, 20/55/25) at 22x from the Dec 11 close $394.08, base
  FY2026 owner EPS $1.60, $23 a share of investments (decision 149); ten Operations
  charts; ARR, net revenue retention and future contracted bookings 2024Q1-2026Q3 by hand.
  tests/test_axon.py rebuilds every release, the yearly owner net income and the product
  members.
- Checked: every quarterly reconciliation ties, and quarters sum to the years 2018-2026;
  Q3 2026 against the 10-Q and release (revenue $908.6M by line, adjusted gross margin
  59.2%, 9M non-GAAP net income $432.0M and EPS $5.21, ARR $1.75B, NRR 126%, bookings
  $15.8B, contract assets, RPO, shares, notes, 9M free cash flow -$74.5M), all as the
  write-up. The price differs (see decision 149).
- Not checked: `terminal run / check / verify AXON` (no SEC access here); the 10-K's 2025
  stock pay $634.2M (the release reconciles $610.2M); older product members; Qualtrim.
- Left (05): the Mac run and Lue's choices.

## 2026-12-12: QCOM added (`v0.6`, cloud)

- Asked (Lue, Dec 12): "also build these companies", with the QCOM Phases 1-4 write-up
  (fresh re-derivation, Nov 4, 2026); the files are often out of date, so check prices and
  numbers.
- Done: `companies/QCOM/` (company, adjustments, scenarios, thesis, kpis, manual_kpis,
  decisions, estimates). 182 one-offs from all 44 release reconciliations FY2016Q1-FY2026Q4
  (QSI, acquisition-related, restructuring and other items, discontinued operations, tax
  items), so owner net income is non-GAAP less after-tax stock pay every year (decision
  142); the write-up's FY2031 cases (bear $6.54 / base $11.35 / bull $16.13, no weights,
  decision 143) at 18x from the Dec 11 close $155.65, base FY2026 owner EPS $7.73; five
  Operations charts. tests/test_qcom.py rebuilds every release, the yearly owner net
  income and the segment members on FY2026 facts.
- Checked: each release's reconciliation (all 44 quarters tie exactly); FY2026 against the
  10-K (revenue $43,120M; QCT $37,208M, EBT $10,101M; QTL $5,556M, EBT $4,022M; handsets
  $24,072M, automotive $6,004M, IoT $7,132M); FY2026 non-GAAP net income $11,309M less
  stock pay $3,011M = $7.73; the dividend $0.92 a quarter; the segment members in the
  FY2026 schema; amortization tags (annual only).
- Not checked: `terminal run / check / verify QCOM` (no SEC access here); the segment EBT
  concept and older end-market members; Qualtrim readings.
- Left (05): the Mac run and Lue's choices.

## 2026-12-12: CEG added (`v0.6`, cloud)

- Asked (Lue, Dec 12): "also build these companies", with the CEG Phases 1-4 fresh pass (Nov
  4, 2026, before the Q3 print); the files are often out of date, so check prices and numbers.
- Done: `companies/CEG/` (company, adjustments, scenarios, thesis, kpis, manual_kpis,
  decisions, estimates) and tests/test_ceg.py. 118 one-offs from 15 quarterly
  reconciliations 2023Q1-2026Q3 (decision 146); the write-up's five paths at 22x, base FY2026
  owner EPS $11.77; seven Operations charts.
- Checked: every quarter's GAAP + items = adjusted operating earnings (to the dollar);
  FY2023-FY2024 against the twelve-month columns; the Q3 2026 print (adjusted $5.06, guide
  raised to $12.50-12.80, no 2027 guidance until February); the Calpine close (Jan 7, 2026);
  the segment members in the Q3 2026 10-Q schema; the Dec 11 close $225.93 (a news report).
- Not checked: `terminal run / check / verify CEG` (no SEC access here); consensus, the
  dividend and the stock-pay figure (as in the write-up).
- Left (05): the Mac run and Lue's choices.
## 2026-12-12: GFL added (`v0.6`, cloud)

- Asked (Lue, Dec 12): "also build these companies", with the GFL Phases 1-4 + 3.5 write-up
  (first run, Nov 11, 2026); the files are often out of date, so check prices and numbers.
- Done: `companies/GFL/` (company, manual_kpis, kpis, scenarios, thesis, adjustments,
  decisions, estimates) and tests/test_gfl_kpis.py. A 40-F filer in C$ read like BN, with
  the Environmental Services sale as a restatement and SECURE as an acquisition break
  (decision 144); 205 release values 2024Q1-2026Q3 and six Operations charts (revenue by
  segment, segment margins, core price and volume, Adjusted FCF vs owner FCF, net
  leverage, shares; decision 145); the write-up's three cases at 22x with stakes at C$3.5B
  from the Dec 8 close $41.05 (decision 145).
- Checked: the write-up's Q3 2026 figures against the Q3 release (all match); every quarter
  against the releases' segment, bridge, FCF, leverage and share tables, the quarters
  against the printed years and nine months (tests); FY2019-FY2025 revenue in the 40-F XBRL.
- Not checked: `terminal run / onboard / check / verify GFL` (no SEC access here); the ES
  divested revenue for the restatement bridge; the Dec 11 close.
- Left (05): the Mac run, the bridge line, typed quarters, tier, tripwires.

## 2026-12-12: ROAD run fixes (`v0.6`, cloud)

- Asked (Lue, Dec 12, pasting the Mac run): 4 fails and a backlog pattern that matched 2 of 9
  releases; fix at the source.
- Done: pretax income as the sum of the pretax line and the JV earnings, the base of ROAD's
  stated rate (decision 138); depreciation tolerance for its $0.1M filing unit (decision
  119); the Exhibit 99 name pattern takes "exhibit991_..." and the archive refills 8-Ks
  kept without their exhibit (decision 139, tests in tests/test_phase6.py).
- Checked: the three stated rates against tax / (pretax + JV earnings) and the depreciation
  figures in the 10-Qs (companyconcept, read Dec 12); ROAD's exhibit names in three 8-K
  indexes (2021, 2025, 2026); the 2021 Q4 release's backlog sentence.
- Not checked: `terminal run ROAD` with the fixes (no SEC access here).
- Left (05): the Mac re-run.

## 2026-12-12: INTC added (`v0.6`, cloud)

- Asked (Lue, Dec 12): "also build these companies", with the INTC Phases 1-4 + 3.5 write-up
  (fresh run, Nov 24, 2026); the files are often out of date, so check prices and numbers.
- Done: `companies/INTC/` (company, adjustments, scenarios, thesis, kpis, decisions,
  estimates). 181 one-offs from all 43 release reconciliations 2016Q1-2026Q3, each pre-tax
  item at the year's non-GAAP rate plus a per-quarter tax true-up, so owner_full net income
  is non-GAAP less after-tax stock pay every year (decision 126); the report's FY2031 cases
  (bear $0.80 / base $3.44 / bull $5.78, 25/50/25) at 13x from the Dec 11 close $54.65, base
  FY2026 owner EPS $1.06 [L]; six Operations charts (Intel Products segments with margins,
  Intel Foundry loss, segment profit, gross margin, capex vs depreciation and cash flow,
  diluted shares). tests/test_intc.py rebuilds every release's reconciliation, the yearly
  owner net income, and the segment members on Q3 2026 facts.
- Checked: each release's reconciliation (all 43 quarters; 2018Q2 $1M off in the release);
  Q3 2026 against the release and 10-Q (revenue $16,513M, DCAI $7,318M, Intel Foundry loss
  $1,853M, non-GAAP gross margin 44.1%, EPS $0.60 GAAP / $0.52 non-GAAP); 2026 non-GAAP EPS
  $0.29 + $0.42 + $0.52 + $0.25 guide = $1.48; 9M stock pay $1,894M; the Nov 23 close
  $59.66 = the report; the segment members in the Q1 and Q3 2026 schemas.
- Not checked: `terminal run / check / verify INTC` (no SEC access here); tagged
  amortization against the releases; Qualtrim readings; the report's 13.0x own-history
  median (partly an aggregator).
- Left (05): run on the Mac; Lue's choices (restructuring, NAND 2021, the margin-flat case,
  thesis, the passed-ideas entry).
## 2026-12-12: MLM added (`v0.6`, cloud)

- Asked (Lue, Dec 12): "also build these companies", with the MLM Phases 1-4 + 3.5 write-up
  (Nov 29, 2026); the files are often out of date, so check prices and numbers.
- Done: `companies/MLM/` (company, adjustments, scenarios, thesis, kpis, manual_kpis,
  decisions, estimates). The Quikrete exchange as a continuing-operations restatement from Q3
  2024 (annual from FY2024, decision 134) and, with Lhoist North America, as acquisition
  breaks; 31 one-offs 2022-2026 (decision 135); the write-up's bear / base / bull FY2031
  owner EPS ($20.88 / $31.15 / $41.16, 25/50/25) at the 20x dead-anchor exit from the Dec 11
  close $561.00, base FY2026 owner EPS $15.68 [L, est]; nine Operations charts (six XBRL
  segment series, three release text figures, release tables Q1 2023-Q3 2026 in
  manual_kpis.yaml). tests/test_mlm_text.py tests the patterns and ties the Q3 2026 items to
  the release's adjusted EPS.
- Checked: the Q3 2026 release and the write-up's figures (nine-month revenue $5,678M,
  adjusted EBITDA $1,809M, EPS $9.55 / adjusted $12.48, debt $12,823M, cash $140M, segments,
  2026 guidance); the Lhoist close (Aug 21, 2026, about $7B cash and 10,953,543 shares, 8-K);
  the reconciliations in the Q1 2024-Q3 2024, Q4 2024, Q3 2025, Q4 2025 and Q1-Q3 2026
  releases; discontinued operations per quarter 2022-2026 from the 10-Q / 10-K XBRL;
  `uv run pytest -q` (497 passed) and `uv run ruff check .` clean.
- Not checked: terminal run / onboard / check / verify (no SEC archive or Tiingo here); the
  segment concepts and the old Magnesia Specialties member; release wording before Q4 2025.
- Left (05): the Mac run, the restatement bridge, pre-2022 one-offs, Lue's choices (stock pay
  deducted twice in the write-up's owner EPS, base year, correlation group, Lehigh West).

## 2026-12-12: WM check fails fixed (`v0.6`, cloud)

- Asked (Lue, Dec 12): "seems like wm has a lot of error?" after the first Mac run (525 pass,
  21 fail, 36 flag).
- Done: found the two causes in SEC companyconcept and the Q3 2026 10-Q (decision 136). Capex
  now reads the cash flow tag only (`concept_overrides`); 2025 D&A stays as first filed
  through three `first_filed` fact exclusions, a new option (company.py, build.py, the
  exclusion line in the check report). Test `tests/test_wm_capex_dda.py`.
- Checked: 495 tests and ruff pass; FY2022 capex $2,587M = the cash flow statement; 2025 D&A
  quarters $656M / $708M / $729M / $770M add to the FY2025 10-K's $2,863M.
- Not checked: the rerun on the Mac; the 36 flags.
- Left (05): WM entry (rerun; undo the D&A entries after the FY2026 10-K).

## 2026-12-12: ASML added (`v0.6`, cloud)

- Asked (Lue, Dec 12): "also build these companies", with the ASML Phases 1-4 + 3.5 write-up
  (Nov 24, 2026); the files are often out of date, so check prices and numbers.
- Done: `companies/ASML/` (company, filed_quarters, adjustments, scenarios, thesis, kpis,
  manual_kpis, decisions, estimates). Quarters 2023Q1-2026Q3 typed from the five-quarter
  tables of ASML's US GAAP statements (the 6-Ks have no XBRL); decision 128 (us-gaap typed
  quarters, a typed three-month start, Sunday quarter ends in the calendar). One one-off
  (the Q3 2026 Mistral gain, EUR509.7M, tax nil est). The write-up's FY2031 cases (bear
  EUR40.94 / base EUR80.30 / bull EUR100.96) at 25x, converted at $1.08, from the Dec 11
  close $1,313.11; base FY2026 owner EPS EUR40.88 ($44.15). Six Operations charts (system
  vs installed-base sales, margins with T1, units and sales per system, bookings and down
  payments, cash conversion, buybacks and dividends). tests/test_asml_quarters.py.
- Checked: 2023-2025 quarters against the 20-F years in companyfacts (12 flows, all exact);
  EPS against net income and shares; every Q3 2026 figure in the write-up against the
  statements (all match; its net cash leaves out the current portion of debt).
- Not checked: `terminal run / check / verify ASML` (no SEC access here); the 20-F's own
  dividend concept from FY2019; the write-up's 35.4x median.
- Left (05): run on the Mac; Lue's choices (tier, correlation group, exit rule exception,
  Mistral tax, history start); the technology, end-use and region mix.

## 2026-12-12: KKR added (`v0.6`, cloud)

- Asked (Lue, Dec 12): "also build these companies", with the KKR Phases 1-4 write-up (Nov 30,
  2026); the files are often out of date, so check prices and numbers.
- Done: `companies/KKR/` (company, adjustments, scenarios, thesis, kpis, manual_kpis,
  decisions, estimates). No new code. Release measures typed from four quarterly releases
  (8-K Ex. 99.1) for 2024Q4-2026Q3: management fees, FRE, insurance and Strategic Holdings
  operating earnings, TOE, ANI, the per-share figures, AUM, fee-paying AUM, capital raised
  and invested, uncalled commitments, adjusted shares (120 values); eight Operations charts
  from them. The write-up's base case (FY2031 owner EPS $9.84) at 18x from the Dec 10 close
  $87.98, base FY2026 owner EPS $5.69 [L] (ANI ex-USI less after-tax equity pay); premises
  L1-L5 and debates D1-D4 in thesis.yaml. No one-offs entered (USI not reported yet; the Q4
  2025 clawback sits inside ANI; reasons in adjustments.yaml). tests/test_kkr_kpis.py.
- Checked: the quarters against the releases' own totals (2025 full year, LTM to Q3 2026,
  TOE = FRE + insurance OE + Strategic Holdings OE every quarter); Q3 2026 segments against
  the 10-Q segment table (equal); the write-up's figures against the releases (differences
  in scenarios.yaml: nine-month FRE/share $3.88 not $3.87, adjusted shares 922.2M and +2.4%
  not ~925M and +2.6%, clawback $207M net not $350M). Engine at $87.98: base 13.3% at 16x,
  16.0% at 18x; 15% entry $91.63 at 18x.
- Not checked: `terminal run / onboard / check / verify KKR` (no SEC access here); the 10-Q
  MD&A (the Q3 impairment and reserve release); the segment XBRL element names; Qualtrim
  readings; the Dec 11 close.
- Left (05): run on the Mac; Lue's choices (correlation group, D3 half-tier, exit multiple
  after the price drop, the other four cases' FY2031 figures, the clawback, tripwires).

## 2026-12-12: ISRG added (`v0.6`, cloud)

- Asked (Lue, Dec 12): "also build these companies", with the ISRG Phases 1-4 + 3.5 write-up
  (Nov 20, 2026); the files are often out of date, so check prices and numbers.
- Done: `companies/ISRG/` (company, adjustments, scenarios, thesis, kpis, decisions,
  estimates). Two 3-for-1 splits (Oct 2017, Oct 2021) from the 8-Ks; 145 one-offs from all 43
  release reconciliations 2016Q1-2026Q3, after tax at each year's implied non-GAAP rate
  (decision 120); the write-up's FY2031 cases (bear $12.17 / base $15.39 / bull $17.98) at 25x
  from the Dec 10 close $395.64, base FY2026 owner EPS $9.26 [L]; eight Operations charts
  (five XBRL revenue series, nine release text figures: procedure growth, placements, leases,
  installed base, Ion, da Vinci 5). tests/test_isrg.py rebuilds every release's
  reconciliation and tests the text patterns on the sentences read.
- Checked: each release's reconciliation (GAAP + items = non-GAAP, all 43 quarters); Q3 2026
  against the 10-Q (revenue $3,048.7M; I&A $1,797.4M, systems $769.1M, services $482.2M; US
  $2,063.0M, OUS $985.7M) and the release (GAAP EPS $1.49, non-GAAP $3.00, 9M non-GAAP
  $8.30, 9M litigation $461.2M); the revenue members in the 2017, 2020 and 2026 schemas;
  tagged amortization 2016-2021 in companyfacts; the Dec 10 close on Intuitive's investor
  site (the write-up used $407.06 at Nov 19).
- Not checked: `terminal run / check / verify ISRG` (no SEC access here); the text patterns
  on every release; Qualtrim readings; the report's ~50x own-history median.
- Left (05): run on the Mac; Lue's choices (tariff refunds, litigation, the 20x dead-anchor
  cap, thesis tripwires, the passed-ideas entry).
## 2026-12-12: AVGO check fails fixed (`v0.6`, cloud)

- Asked (Lue, Dec 12): ran AVGO on the Mac (511 pass, 27 fail, 42 flag); the main chat
  asked for causes at the source, not looser tolerances.
- Done: every fail traced in Broadcom's filings. 19 EPS / owner EPS fails (FY2020-FY2022): the
  preferred-era numerator is tagged basic only; eps_numerators now falls back to it (decision 150). FY2017
  operating lines: restated by the FY2019 10-K (ASU 2017-07) with no restated quarters;
  fact_exclusions with `first_filed: true` keep the first-filed year (decisions 136, 151). FY2018
  amortization, D&A, EBITDA: Q2's $67M is the operating-expense part; excluded (decision
  112). Q4 FY2017 diluted shares (2 EPS fails): nine months and year on different bases; the
  nine months excluded. FY2023 buyback shares: a 10M tolerance for two pre-split quarters in whole
  millions. tests/test_avgo_filings.py.
- Not checked: the Mac re-run (no SEC access here); the 42 flags.

## 2026-12-12: AVGO added (`v0.6`, cloud)

- Asked (Lue, Dec 12): "also build these companies", with the AVGO Phases 1-4 + 3.5 write-up
  (Dec 11, 2026); the files are often out of date, so check prices and numbers.
- Done: `companies/AVGO/` (company, adjustments, scenarios, thesis, kpis, decisions,
  estimates). One-offs for all 40 quarters FY2017-FY2026 from the releases' GAAP-to-non-GAAP
  reconciliations (183 items); the write-up's bear / base / bull / guide-miss FY2031 owner EPS
  ($19.63 / $38.54 / $50.57 / $30.37; 25/50/25, guide-miss 0) at 22x from the Dec 11 close
  $350.80, base FY2026 owner EPS $10.75 [derived]; eight Operations charts (segments, segment
  profit, AI revenue, RPO, revenue type, working capital, stock pay vs FCF, capital return).
  tests/test_avgo_text.py tests the AI revenue pattern on the sentences read.
- Checked: FY2026 figures against the Q4 release (revenue $106,531M, GAAP net income $45,466M,
  non-GAAP $57,903M, EPS $9.31 / $11.72, amortization $7,948M, SBC $8,328M): all equal the
  write-up. Each quarter's items against its release (sums equal non-GAAP net income in all
  40). XBRL concepts, segment members and RPO in companyfacts and the Q3 FY2026 10-Q instance.
  The price: the write-up's $322.66 was the Dec 10 close.
- Not checked: `terminal run / check / verify AVGO` (no SEC access here); the FY2026 10-K (not
  filed yet); Qualtrim readings.
- Left (05): run on the Mac; Lue's choices (F1-F3, chip-designer fit, correlation group, the
  owner EPS basis of the cases).
## 2026-12-12: CNSWF (Constellation Software) added, no-SEC-filer path (`v0.6`, cloud)

- Asked (Lue, Dec 12): "based on our framework, add the attached stocks respectively", with
  the CNSWF management score; then "lets try others?".
- Done: decision 121 (`cik: null`: no SEC steps; figures typed from the company's own
  releases as `QR` / `AR`; equity and debt lines added with concept_sums) and decision 122
  (`or_concepts`: a total printed in two layouts, for the membership liability that left
  "debt with recourse" in 2026). `companies/CNSWF/`: company.yaml, filed_quarters.yaml
  (2024Q1-2026Q3 from eight releases, with the restated Q1 2025 and revised Dec 31 balances
  as later figures), manual_kpis.yaml (revenue by type, FCFA2S, membership-liability charge,
  acquisitions, organic growth), adjustments (none, two candidates noted), thesis,
  decisions, estimates, kpis (charts proposed). tests/test_cnswf_quarters.py cross-foots the
  file and checks the built Q4s against the releases' Q4 headlines.
- Checked: quarters add to the year to date within US$2M; EPS x 21,191,530 ties to net income
  to owners for every period; the built 2024Q4 and 2025Q4 revenue, net income and operating
  cash flow equal the annual releases' Q4 figures; equity lines tie to total equity less
  non-controlling interests within US$2M.
- Not done: scenarios (no valuation inputs in the research), Qualtrim readings (no Chrome
  here), the Mac run (no SEC or Tiingo access here), charts (wait for Lue's OK).
- Left (05): CNSWF items 1-7.
## 2026-12-12: SPGI added (`v0.6`, cloud)

- Asked (Lue, Dec 12): "also build these companies", with the SPGI Phases 1-4 write-up
  (Nov 2, 2026, after the Q3 print); the files are often out of date, so check prices and
  numbers.
- Done: `companies/SPGI/` (company, adjustments, scenarios, thesis, kpis, decisions,
  estimates). IHS Markit (Feb 28, 2022) declared as an acquisition break; the Mobility
  spin-off (July 1, 2026) as a restatement from 2026Q3 / FY2026, the first quarter the 10-Q
  restates; 43 one-off entries (each quarter's net non-GAAP adjustments, 2016Q1-2026Q3, plus
  Mobility's 2026Q3 discontinued operations); the write-up's base case only (FY2031 owner EPS
  $30.58 at 22x) from the Dec 11 close $459.89, base FY2026 owner EPS $17.83 (guide
  midpoint); six Operations charts (Ratings transaction vs non-transaction, Indices revenue
  types, Ratings and Indices margins from XBRL; cash conversion, capital return, EPS).
- Checked: the write-up's Q3 2026 figures against the Q3 2026 release and 10-Q (revenue
  $3,678M, GAAP EPS $4.45, adjusted $4.58, FY2026 guide, segment revenue and operating
  profit, revenue by type, 9M FCF $3,299M, SBC $127M); the 43 releases' reconciliations tie
  GAAP net income + adjustments + deal-related amortization to adjusted net income within
  $1M (2022Q2: $12M, a pro forma divestitures line); the XBRL members and dimensions of the
  revenue-type and segment facts in every 10-Q and 10-K 2016-2026 (Lue's Chrome); one chart
  value each: Ratings Q3 2026 transaction $677M and non-transaction $594M, Indices
  asset-linked $375M, Ratings and Indices operating profit $834M and $388M (10-Q
  0000064040-26-000058); the Dec 11 close on Yahoo Finance's price history.
- Not checked: `terminal run / check / verify SPGI` (no SEC access here); Qualtrim readings;
  the itemized non-GAAP lines (entered as one net figure a quarter).
- Left (05): run on the Mac; Lue's choices (bear and bull FY2031 figures, the stock-pay double
  count, dead-anchor 20x on Feb 9, correlation group, splitting the one-off items).

## 2026-12-12: BRK-B scaffold (`v0.6`, cloud)

- Asked (Lue, Dec 12): "also build these companies", with the BRK.B Phases 1-4 write-up
  (Oct 2, update Oct 8, 2026); the files are often out of date, so check prices and numbers.
- Done: `companies/BRK-B/` (company, adjustments, scenarios, thesis, decisions, estimates).
  Class B EPS and shares through concept_overrides on the class B member (Visa pattern,
  decision 117); market cap from class B equivalent shares; the write-up's consolidated
  case (FY2031 owner EPS $28.5 at 22x) from the Dec 11 close $560.72.
- Checked: the Dec 11 close (quote page, official closing price). Nothing else: www.sec.gov,
  data.sec.gov and berkshirehathaway.com are not reachable from that session.
- Not checked: every Berkshire number and tag; `terminal run / check / verify BRK-B`.
- Left (05): the Mac run and survey; one-offs for 43 quarters; re-based owner EPS;
  Operations KPIs; look-through method (Lue).

## 2026-12-12: ROAD added (`v0.6`, cloud)

- Asked (Lue, Dec 12): "also build these companies", with the ROAD Phases 1-4 + 3.5
  write-up (Nov 7, 2026); the files are often out of date, so check prices and numbers.
- Done: `companies/ROAD/` (company, adjustments, scenarios, thesis, kpis, decisions,
  estimates). Lone Star (closed Oct 30, 2024) declared as an acquisition break; the four
  quarters of Lone Star financing fees as one-offs; the write-up's bear / central / bull
  FY2031 owner EPS ($4.80 / $6.40 / $8.49, 25/50/25) at 20x from the Dec 11 close $76.14,
  base FY2026 owner EPS $2.65 [derived]; eight Operations charts (two XBRL series, five
  release text figures). tests/test_road_text.py tests the patterns on the sentences read.
- Checked: FY2026 figures against the 10-K and the Q4 release (revenue $3,674.1M, net income
  $142.1M, diluted EPS $2.53, FCF $161.8M, adjusted EBITDA $523.5M, backlog $3.29B, debt
  $1,895.7M); the fees in the Q1 FY2025, Q3 FY2025, Q4 FY2025 and Q1 FY2026 releases; the
  Lone Star closing 8-K; the Dec 11 close on the company's investor site.
- Not checked: `terminal run / check / verify ROAD` (no SEC access here); the text patterns
  on releases before FY2025; revenue by customer type; Qualtrim readings.
- Left (05): run on the Mac; Lue's choices (correlation group, deal costs, diesel cases).
## 2026-12-12: Safran added (SAFRY, `v0.6`, cloud)

- Asked (Lue, Dec 12): add the companies from the attached Phases 1-4 reports; Safran's is
  the Nov 9 report.
- Done: on top of the no-SEC-filer path (decision 121, Constellation's commit), the euro
  series the other way round (`fx_inverted`, FRED DEXUSEU) and two typed cash flow lines
  (decision 123). `companies/SAFRY`: company.yaml (cik null, EUR, 1 ADR = 1/4 share,
  capex = PP&E + intangibles + capitalised R&D, market cap from diluted shares),
  filed_quarters.yaml (FY2024, FY2025, H1 2025, H1 2026, Q3 2026 revenue, from Safran's
  statements and releases), adjustments.yaml (hedge accounting, Sagem-Snecma and PPA
  amortization, French surtax, by half year), scenarios.yaml (the report's four FY2031
  cases at 1.085, entry $88.26, exit 20x by the dead-anchor rule). tests/test_safry_figures.py
  cross-foots the file (FCF and EPS as Safran states them; the one-offs give adjusted net
  income) and builds it with a constant rate.
- Not checked: `terminal run SAFRY` (no FRED or Tiingo here); Qualtrim.
- Left (05, SAFRY): half-year support, the dead-anchor decision, price check, charts.

## 2026-12-12: WM added (`v0.6`, cloud)

- Asked (Lue, Dec 12): "also build these companies", with the WM Phases 1-4 + 3.5 report
  (session two, Nov 13, 2026).
- Done: `companies/WM/` (company, adjustments, scenarios, thesis, decisions, estimates,
  kpis). company.yaml by hand from SEC (CIK 0000823768); Stericycle (closed Nov 4, 2024)
  declared as a basis break. adjustments.yaml: 92 items, WM's own non-GAAP reconciliation in
  each earnings release 2016Q1-2026Q3 (decision 115 precedent); every quarter's GAAP net
  income less the items equals WM's adjusted net income. scenarios.yaml: the report's FY2031
  cases ($10.59 / $13.46 / $16.13 at 25x) as written, entry $240.53 (Dec 11 close), FY2026
  base $8.82 [est]. kpis.yaml: four Operations charts (segments, East vs West, revenue by
  line, free cash flow).
- Checked: Q3 2026 revenue, income from operations, net income, EPS, nine months' cash flow,
  capex and stock pay against the 10-Q, and nine months' adjusted EPS against the releases:
  all equal the report. No position sizing in the repo.
- Not checked: `terminal run / check / verify WM` (no SEC access here), the KPI axes, the Q4
  consensus and the amortization estimate.
- Left (05): WM entry.

## 2026-12-12: Tencent's Operations charts (`v0.6`, cloud)

- Asked (Lue, Dec 12): "Build all five" (the proposed TCEHY charts).
- Done: companies/TCEHY/kpis.yaml: revenue by segment, games and social growth (with the T8
  line), Weixin users, net cash and capex (with the T4 line), owner vs non-IFRS EPS, all in
  RMB as filed or as ratios. Nested traces in a ratio / diff / sum (decision 163) and a
  test. Checked: every chart's points from an offline build (owner EPS 2026Q3 RMB6.41).
- Not checked: the charts in a browser (screenshot and console) on the Mac.

## 2026-12-12: Tencent's FCF check fails fixed (`v0.6`, cloud)

- Asked: fix the 9 `company_reported_fcf` fails from Lue's first Mac run of TCEHY (101 pass,
  9 fail, 3 flag).
- Done: the cause was the metric name, not the build: Tencent's quarterly releases print no
  operating cash flow, so no FCF is computed, and Tencent's FCF is a different definition.
  Renamed to `tencent_fcf` (decision 162); test added. Offline rerun with a flat rate: 97
  pass, 0 fail, 4 flag (2023 capex and stock pay quarter sums, no prices, DGS10 age).
- Left (05): rerun on the Mac.

## 2026-12-12: Tencent added (`v0.6`, cloud)

- Asked (Lue, Dec 12): "based on our framework, add the attached stocks respectively", with
  the Tencent phase write-up; then "these are not built?" and "lets try others?".
- Done: built on the Constellation patch (decision 121, in the combined stack); decision
  124 (three-month-only quarters, `sbc` and `notes_payable_current`); decision 125
  (`base.non_core_per_share`, engine and Scenarios tab). companies/TCEHY: 18 typed reports
  (2023Q1-2026Q3 and FY2023-FY2025, from Tencent's releases, every one cross-footed), 15
  one-offs (non-IFRS items other than stock pay), 185 typed KPI rows, thesis tripwires
  T3/T4/T5/T8, five scenarios at 10.7x from the Dec 11 close. Tests: tests/test_tcehy_quarters.py
  and a decision 125 test in tests/test_phase4.py.
- Checked: four quarters add to each year 2023-2025; adjustments rebuild owner profit;
  the build gives 15 quarters with no quarter_sum or eps_rebuild fails (flat FX); the engine
  reproduces the report's returns with its own inputs (10.3 / 8.0 / 15.9% against 10.2 / 7.9
  / 15.7%).
- Not checked: FRED FX, Tiingo prices, `terminal check` (all on the Mac); Qualtrim.
- Left (05): Mac run, the 13.6x exception, charts on Lue's OK.

## 2026-12-12: every company checked against Qualtrim (`v0.6`, cloud)

- Asked (Lue, Dec 12): "verify each company we have with qualtrim data", after the Mac run of
  all 13 (0 verify fails; flags: AAPL 14, AMZN 4, BAM 25, CDNS 31, GOOGL 8, MA 79, META 25,
  NFLX 23, SNPS 22).
- Done: read Qualtrim's chart data in Lue's Chrome (the page's own chart-flex calls, a few per
  company) and compared each stored reading with the published Dec 11 data, Lue's run output
  and SEC companyfacts. New `companies/V/crosscheck/qualtrim-2026-12-12.yaml` (8 series,
  FY2016Q1-FY2026Q4; EPS in cents so display_decimals 0 still checks to the cent). MA: revenue
  and net income added; FCF and EBITDA carry a `definition` (capitalized software; Qualtrim's
  EBITDA base); SBC 2016Q1-Q3 noted. META: notes for the 2016 recast and the restated-capex
  quarters. DATA_NOTES: one section for what Qualtrim does differently.
- Checked: V revenue, net income, dividends and buybacks match SEC every quarter; V FCF gap is
  the FY2019 operating cash flow recast (companyfacts vintages). MA's FCF gap is
  PaymentsToAcquireSoftware exactly in the quarters checked (2021Q4-2022Q4, 2026Q3). AMZN,
  MSFT, NFLX, CDNS and SNPS readings match apart from definitions already stated. TSM stays
  without a file.
- Not checked: `terminal verify` itself (no SEC access here); BAM and BN beyond their files
  (their threads own them).
- Left (05): MA capitalized software in FCF (Lue); META mixed-vintage 2022Q4 capex; GOOGL
  2025 buyback quarters; AAPL 2016-2017 FCF and dividends; rerun verify on the Mac.

## 2026-12-12: META rounding tolerance from the filed precision; Operations charts built (`v0.6`, cloud)

- Asked (Lue, Dec 12): ran every company on the Mac, then "build those operation charts and
  verify each company we have with qualtrim data"; "yes ok build them". META's first run: 70
  check fails, all $1M, $2M or $10M differences.
- Done: decision 119: a `rounding_tolerances` entry may give `unit_usd` (the unit the company
  rounds to); the tolerance is half a unit per rounded figure compared (decumulation 3,
  quarter_sum 5), a `default` entry covers every dollar metric, and a built metric without an
  entry adds its parts' (checks/rules.py, tests in test_normalize.py). META sets default $1M
  (every dollar concept it files is in whole millions) and depreciation $10M (us-gaap:Depreciation
  in tens of millions: 2019 Q1-Q3 $3,810M vs nine months $3,820M), so decumulation allows
  $1.5M ($15M depreciation) and quarter_sum $2.5M ($25M; gross profit $5M). No other company
  sets these, so their checks are unchanged. `companies/META/kpis.yaml`: the twelve
  Operations charts; the Qualtrim crosscheck gets FoA and RL revenue and operating income
  (2020Q4-2026Q3) and FoA other revenue (2022Q1-) as `filing_kpis` series.
- Checked: every us-gaap dollar concept META's build reads is filed in whole millions and
  Depreciation in tens (companyfacts, Lue's Chrome); simulated over 2015-2026 the largest
  YTD-difference and quarter-sum misses are $1M and $10M. FoA + RL revenue = total revenue in
  every quarter but Qualtrim's 2025Q4 ($1M). Fixed the FoA margin text (27% with the Q3 2026
  charge, 42% without, 49% a year earlier) and Q3 2025 FoA operating income ($24,967M).
- Not checked: the other 45 fails in Lue's run log (not seen here; the coordinator's note says
  all rounding); the charts against built data (no SEC access here).
- Lue kept 22x as META's exit multiple for both cases (Dec 12, "keep 22"; scenarios.yaml).
- Left (05): rerun META on the Mac; older one-offs and youth litigation for Lue. Qualtrim checks for the other companies are not part of this entry.

## 2026-12-12: BN Operations charts on, Q1 EPS check fixed (`v0.6`, cloud)

- Asked (Lue, Dec 12): "build those operation charts and verify each company we have with
  qualtrim data"; "yes ok build them". Lue's Mac run of BN: 16 pass, 3 fail (Q1 2023-2025
  `eps_rebuild`), 2 flag; verify 6 pass, 0 fail.
- Done: decision 118 (a 40-F year's half-year 6-K lands in Q2 instead of making a six-month
  Q1; EPS rebuilt from IFRS profit to ordinary equity holders, after preferred dividends).
  `companies/BN/kpis.yaml`: the five drafted charts, now drawn. Tests: tests/test_normalize.py
  (half-year calendar), tests/test_foreign_filer.py (Q2 figures and EPS on a BN-like 40-F
  filer), tests/test_bn_de.py reads the live charts. pytest and ruff clean.
- Checked: the IFRS figures on SEC's companyconcept for BN (H1 2023 $119M to ordinary holders,
  $189M to shareholders; diluted EPS $0.08, split-adjusted $0.053).
- Left (05): `terminal run / verify / check BN` on Lue's Mac; exit multiple; the missing
  cases' FY2031 owner EPS.
## 2026-12-12: BAM Operations charts, 2025 operating cash flow check (`v0.6`, cloud)

- Asked (Lue, "yes ok build them", after the Mac run: BAM 79 pass, 2 fail, 44 flag).
- Found: the two fails (quarter_sum 2025FY and decumulation 2025Q3, operating cash flow,
  $7M) are BAM's own filings: nine months 2025 $1,395M less Q3 $745M is $650M, but six months
  is filed as $643M, and every later filing repeats both sides. Not our bug, not a later
  revision. Kept the filed figures; a $7.5M tolerance for 2025Q3 and 2025FY only
  (company.yaml), for operating cash flow and the two FCF lines.
- Done: `companies/BAM/manual_kpis.yaml` typed from seven quarterly releases (FRE and DE with
  per-share, 2024Q1-2026Q3; fee-bearing capital, fundraising, uncalled commitments, dividend
  declared, corporate borrowings, 2025Q1-2026Q3) and seven charts in `kpis.yaml`; test:
  tests/test_bam_kpis.py (quarters add to the releases' twelve-month figures).
- Left (05): realized carry, deployment and fee-bearing capital by strategy not charted
  (no consistent source); FRE margin left out (fee revenues restated).

## 2026-12-12: V charts back to FY2016; amortization tag checked (`v0.6`, cloud)

- Asked (Lue, Dec 12): the survey output after the charts; Lue's Mac run of V: 549 pass,
  0 fail, 19 flag. The coordinator asked to extend the charts to the older names and check
  the amortization tag.
- Done: kpis.yaml reads the revenue lines' older tags (no dimension before the FY2017 10-K,
  from the Q1 FY2017 10-Q's statement; client incentives negated to join), so the line,
  incentive and gross-revenue charts start in FY2016. The Q1 FY2017 lines add to the filed
  $4,461M net revenue (tests/test_visa.py). Amortization: the tag is finite-lived intangibles
  only ($105M FY2026), Visa's add-back also counts acquired technology ($229M); kept,
  documented (company.yaml, 05). ASC 606: modified retrospective (company.yaml).
- Not checked: the old tags against every FY2016-FY2017 filing (the Q1 FY2017 10-Q only).
- Left: `terminal run V` on Lue's Mac.

## 2026-12-12: V Operations charts (`v0.6`, cloud)

- Asked (Lue, Dec 12): "build those operation charts" ("yes ok build them"); Lue's Mac run of
  V before this: 379 pass, 0 fail, 19 flag, verify 1 pass.
- Done: `companies/V/kpis.yaml`, six charts: revenue by line (service, data processing,
  international transaction, other) with net revenue; client incentives growth against
  gross revenue growth (the thesis-breaker); value-added services with growth and Lue's
  15% line; U.S. against international with the international share; operating cash flow
  against net income; buybacks and dividends against operating cash flow.
  tests/test_visa.py: the files load, FY2026 items tie to non-GAAP net income, every chart
  series is defined, the members match. 357 tests, ruff clean.
- Not checked: the members in filings before FY2026 (written in the cloud; no archive here).
- Left (05): `terminal survey V --match Revenue` and `terminal run V` on Lue's Mac.

## 2026-12-12: V added: class-tagged EPS and shares, one-offs, scenarios (`v0.6`, cloud)

- Asked (Lue, Dec 12, "based on our framework, add the attached stocks respectively", with
  the Visa Phases 1-4 run of Nov 2; "still in 0.6"). Lue, Dec 11: the report's prices and
  numbers are to be checked.
- Done: decision 117: a `concept_overrides` entry may name one dimension member
  (`us-gaap:X[axis=member]`), loaded from the archived filing instances, and company.yaml
  `market_cap_shares: {basis: diluted}` takes market-cap shares from as-converted diluted
  shares (tests/test_share_classes.py). `companies/V/`: company.yaml (CIK 0001403161, FY
  ends Sep 30, tier 1, from FY2016, class A EPS and diluted shares, Visa Europe acquisition
  June 21, 2016, non-GAAP tax rates FY2017-2020 and FY2026); adjustments.yaml (Visa's own
  non-GAAP items, 108 in 40 quarters FY2016-FY2026); scenarios.yaml (entry $429.40, the
  Dec 11 close [cf]; base owner EPS $13.19 FY2026; payout 0.24 from the $0.78 dividend; the
  report's three FY2031 cases at 25x, 22x as stress); blank thesis, decisions, estimates.
- Checked: the FY2026 Q4 release against the report (revenue, GAAP and non-GAAP EPS, cash
  flow, buybacks, dividend); FY2026 items sum to $1,647M after tax, and with $163M
  amortization give non-GAAP $25,314M; class A EPS x diluted shares = net income in the
  filings read; the Dec 11 close; BioCatch terms. 353 tests, ruff clean.
- Not checked: no data built here (no SEC access in the cloud); the Dec 11 close against
  Tiingo; Qualtrim (Lue's Chrome disconnected mid-session); revenue-line members before
  FY2026; the amortization tag.
- Left (05): run on Lue's Mac; the cases' SBC double count; litigation and severance
  treatment; the chart list; correlation group; Qualtrim readings.

## 2026-12-12: BN added: 40-F path, distributable earnings, scenarios, Qualtrim readings (`v0.6`, cloud)

- Asked (Lue, Dec 12, "based on our framework, add the attached stocks respectively", with
  the BN Phases 1-4 report of Nov 9; "still in 0.6"). Lue, Dec 11: the report's prices and
  numbers are to be checked.
- Done: the 40-F path (decision 116: `40-F` in PERIODIC_FORMS and the annual-only calendar;
  Operations quarters past the filed calendar where a reported manual figure covers them).
  `companies/BN/`: company.yaml (old CIK 0001001085, ifrs-full, US$, tier 2, `brookfield`
  group with BAM, history from 2023, the Oct 2025 3-for-2 split); manual_kpis.yaml (DE
  before realizations, per share, the four segment lines, realized carry, LTM DE and carry,
  2025Q1-2026Q3, and corporate borrowings from Dec 2025, from the Q1-Q3 2026 releases);
  scenarios.yaml (entry $41.62, the Dec 11 close [cf]; base owner EPS $2.67 = TTM total DE
  per share $2.72 less $0.05 stock pay; dividend payout 0.105; the report's base $4.07 and
  ex-legacy-carry $3.75 FY2031 owner EPS at the rule's 15.6x); adjustments.yaml empty (BN is
  valued on DE); blank thesis, decisions and estimates; five Operations charts drafted in
  `proposed/kpis.yaml`, held for Lue's OK (09 step 2); `crosscheck/qualtrim-2026-12-12.yaml`.
- Checked: every DE figure against the Q1, Q2 and Q3 2026 releases (segments add to the
  total; the three releases' LTM columns give the same Q4 2025; tests/test_bn_de.py) and
  against Qualtrim's BN KPI charts in Lue's Chrome (all 2025Q1-2026Q3 values match, the
  derived Q4 2025 included). The report's Nov 12 scorecard against the Q3 release: DE before
  realizations per share +14% (N1 clean), Wealth Solutions DE +22% (N9 clean), carry $222M
  in the quarter and $588M LTM (N6: quarter below $250M, LTM above $400M). The drafted charts
  build through 2026Q3 on a store with the 40-F years only. 350 tests, ruff clean.
- Found: the Dec 1, 2026 reorganization (new Bermuda parent, CIK 0002161815, NYSE BN from
  Dec 3; 10-K from FY2026 and US GAAP from Q1 2027 per market coverage). Its F-3 counts
  1,759.6M Class A plus 723.8M issuable on exchange of the Canadian exchangeable shares,
  2,483.4M in all, against 2,346.9M shares and equivalents in Q3: +5.8%, above the report's
  +2.4% worst case, or a different count (05).
- Not checked: no data built here (no SEC access in the cloud); the Dec 11 close against
  Tiingo; BN's 40-F concepts.
- Left (05): run on Lue's Mac; the chart list; the exit multiple; the other cases; the
  share count; the CIK switch and the US GAAP break.

## 2026-12-12: META added: one-offs, scenarios, Qualtrim readings (`v0.6`, cloud)

- Asked (Lue, Dec 12, "based on our framework, add the attached stocks respectively", with
  the META Phases 1-4 report of Nov 2; "still in 0.6"). Lue, Dec 11: the report's prices
  and numbers are to be checked.
- Done: `companies/META/`: company.yaml (CIK 0001326801, tier 2, ai-capex-megacaps, no
  splits); adjustments.yaml (Q3 2025 $15.93B tax charge, Q1 2026 $8.03B tax benefit, Q2 2026
  $3.58B legal and severance, Q3 2026 $9.89B attorneys general charge, each from Meta's 8-K
  Ex. 99.1); scenarios.yaml (base TTM owner EPS $30.95 [derived], the report's A $54.02 and
  B $30.51 FY2031 owner EPS at 22x, entry $687.34, the Dec 11 close on Qualtrim); blank
  thesis, decisions, estimates and manual_kpis; `crosscheck/qualtrim-2026-12-11.yaml`.
- Checked (SEC filings read in Lue's Chrome): quarterly EPS, net income, revenue, operating
  income, tax and shares in companyfacts; the one-off amounts in the releases; segment,
  revenue-type and geography members in four XBRL instances. At $687.34 the engine gives A
  9.8 / 11.9 / 14.3% at 20 / 22 / 24.5x (15% entry $547 / $600 / $668), B -2.0 / -0.2 /
  2.0%; at the report's $606.73 it matches the report within 0.6 points (five years vs
  5.16). Twelve Operations charts drafted and resolved on an empty store, held for Lue's OK.
  330 tests, ruff clean.
- Not checked: no data built here (no SEC access in the cloud); the Dec 11 close against a
  second source.
- Left (05): run on Lue's Mac; the chart list waits for Lue's OK; the exit multiple; the
  older one-offs; thesis-breakers.

## 2026-12-12: MA Operations charts (`v0.6`, cloud)

- Asked (Lue, "yes ok build them", after the full run on the Mac: MA 0 fails).
- Done: `companies/MA/kpis.yaml`, eight charts: payment network vs services (XBRL members
  read in the Q3 2026 10-Q), payment network assessments (10-Q MD&A table, Q1-Q3), rebates
  and incentives growth, net revenue vs GDV, the three volume drivers (release text),
  cash conversion with the report's 90% line, buybacks / dividends / debt, reported vs
  adjusted EPS. Text patterns written from release sentences of nine quarters 2016-2026,
  tested in tests/test_ma_text.py. textkpis: "decline" now reads as negative (MA 2021:
  "Cross-border volume decline of 17%").
- Left (05): run `archive` / `run MA` and check with `survey` and `textscan`; fourth-quarter
  assessments.

## 2026-12-12: MA added (`v0.6`, cloud)

- Asked (Lue, "based on our framework, add the attached stocks respectively", with the
  Nov 2026 MA Phases 1-4 report; "still in 0.6").
- Checked first: the Q3 2026 release figures in the report match the 8-K (revenue, operating
  income, GAAP and adjusted EPS, 9M cash flow, buybacks, dividends). ASC 606 was adopted on
  the modified retrospective method (no basis change). The dividend rose to $1.00 a quarter
  on Dec 1, 2026.
- Done: `companies/MA/` (company.yaml; 70 one-off items from all 43 quarterly releases,
  2016Q1-2026Q3, each quarter tying GAAP to adjusted net income within $1M, decision 115;
  intangible_amortization left blank; the report's three cases at 25x from the Dec 11 close
  $661.33, base 7.6% and 15% entry $478 in the engine; thesis / decisions / estimates empty;
  Qualtrim readings in `crosscheck/qualtrim-2026-12-12.yaml`, read in Lue's Chrome).
- Left (05): run on Lue's Mac; the report's SBC double count; litigation treatment; the
  Operations chart list waits for Lue's OK.

## 2026-12-12: BAM added (`v0.6`, cloud)

- Asked (Lue, "based on our framework, add the attached stocks respectively", with the
  Nov 9 Phases 1-4 report; "still in 0.6").
- Checked first: BAM files 10-K / 10-Q in US GAAP since 2025 (CIK 0001937926; 40-F before),
  so no foreign-filer path is needed. The Feb 2025 arrangement makes the old whole asset
  manager the predecessor, so 2024 quarters are comparable. The Q3 2026 release figures in
  the report match the 8-K (fee revenues, FRE, DE, carry, FBC, fundraising, dividend).
- Done: `companies/BAM/` (company.yaml with the Oaktree acquisition from Jul 31 2026; the
  Q3 2026 Oaktree remeasurement gain out of owner EPS, decision 114; the report's base case
  and an ex-carry case at 22x from the Dec 11 close $51.21; thesis / decisions / estimates
  left empty; Qualtrim readings in `crosscheck/qualtrim-2026-12-12.yaml`, read in Lue's
  Chrome, four Qualtrim quarters differ from the 10-Qs).
- Left (05): run on Lue's Mac; the Operations chart list waits for Lue's OK; bear and
  other cases; the gain's tax; unrealized carry.

## 2026-12-12: TSM revenue by region, every quarter (`v0.6`, main fast-forwarded)

- Asked (Lue, "Add the chart", after the Qualtrim comparison listed Q4 geography as missing).
- Done: typed the Net Revenue by Geography table of 12 TSMC quarterly management reports
  (1Q and 3Q, 2021-2026; current and previous-quarter columns) into
  `companies/TSM/manual_kpis.yaml` as `region_*` (stated, whole percent, 115 values); new
  chart `report_regions` (stacked bars) after `customer_regions`. Year-ago columns
  cross-checked (11 quarters agree); test: tests/test_tsm_mix.py (each quarter 99-101).
  DATA_NOTES (Foreign filers). Also `ruff format` on one line of tests/test_phase3.py.
- Left: the headquarters chart (`customer_regions`) still has no fourth quarters (the 20-F
  revenue note, 05).

## 2026-12-12: GOOGL deploy checks (`v0.6`, main fast-forwarded)

- Asked (Lue, "how to fix them?", the nightly deploy's 7 GOOGL fails, run 48943356979).
- Found and fixed: (1) decumulation Q3 2025 revenue and cost of revenue, $1M rounding
  (year-to-date figures in whole millions): `rounding_tolerances` $1.5M. (2) quarter_sum
  2015FY capex, fcf, fcf_ex_sbc, $23M: Q1-Q2 2015 filed only before the Q3 2016 10-Q's
  reclassification: a $25M tolerance for 2015FY alone (new `periods` key). (3) eps_rebuild
  and owner_eps_rebuild Q3 2026, $2.12 vs $2.14: preferred dividends come before common;
  the rebuild now divides net income to common where filed (decision 113). Base owner EPS
  $10.82. Tests: tests/test_phase3.py.
- Left: Q4 2026 has no filed to-common figure (decision 113); recheck after the FY2026 10-K.

## 2026-12-12: AAPL dividends quarter_sum, nightly deploy (`v0.6`, `main`)

- Asked (Lue, after the nightly from `main` failed twice on Dec 12): fix the two AAPL
  `quarter_sum dividends` fails (FY2016 $11,965M vs $12,150M, FY2017 $12,753M vs $12,769M).
- Found: Apple's FY2017 filings re-file larger dividend payments for FY2016 and the first
  half of FY2017 (YTD and annual figures only). Three three-month values on the first-filed
  basis (Q3 and Q4 FY2016, Q2 FY2017) won over the re-filed YTD differences.
- Done: the three values are in AAPL `fact_exclusions` with the superseding filings; FY2016
  quarters $2,898 / $2,879 / $3,281 / $3,092M, FY2017 $3,130 / $3,004 / $3,365 / $3,270M (FY2017
  matches Qualtrim; FY2016 Q1-Q3 differ because Q1-Q2 were never re-filed). Decision 112;
  `tests/test_aapl_dividends.py` builds the filed facts. `main` fast-forwarded to `v0.6`.
- Left: GOOGL's seven fails in the same run are the GOOGL task's. Not rerun in CI from here.

## 2026-12-12: TSM against Qualtrim (`v0.6`)

- Asked (Lue): did we check TSM (and the others) against Qualtrim; any differences; which
  KPIs Qualtrim has that we don't.
- Done: read qualtrim.com/app/insights/TSM in Lue's Chrome (read only, the chart data the
  page loads) and FRED DEXTAUS there; compared with filed_quarters.yaml at each quarter's
  rate and the FCF Lue's Mac run printed. Findings in DATA_NOTES (Foreign filers):
  Qualtrim uses one rate (33.06) for all history; in NT$ everything matches except
  Qualtrim's FCF for 2023Q4 and 2026Q3, which don't add up to TSMC's own statements.
- Qualtrim KPI charts vs ours (titles read the same day): TSM - Qualtrim has Q4 geography
  (management-report regions) and NT$ platform amounts; AAPL, AMZN, NFLX, CDNS - nothing
  we lack; GOOGL - Waymo weekly paid rides; MSFT - 365 consumer subscribers; SNPS -
  operating margin by segment, recurring revenue %, revenue by region (we have China only).

## 2026-12-12: TSM home-market insider lines, restatement rows once (`v0.6`)

- Asked (Lue's Mac run after the 2021-2024 lines: 261 pass, 0 fail, 76 flags, then the
  flag breakdown): 20 `insider_price` flags, all 2026-10-07, "79.39 x 5 vs close 472.20";
  45 restatement flags where the build logged 21; 3 `quarter_sum` buybacks.
- Found: the 2026-10-07 lines are TSMC's employee stock purchase plan buying Taiwan-listed
  common (Form 4 0001046179-26-000672: NT$2,524.2277 a share at NT$31.795 = $79.39). Times
  5 that is $397 against a $472 ADR: the ADR's premium to the Taiwan shares (19% that day),
  not a bad price. The earlier lines passed only because the premium was small then.
- Done: for an ADR issuer only lines in the depositary shares are held against the close;
  home-market lines are counted in the pass line as not compared
  (`checks/breadth_checks.py`, `comparable`). Tests: tests/test_insider_adr.py.
- Done: the `restatements` table now has a unique index on `IFNULL(start, '')`, like
  `facts`; connect folds the rows earlier builds duplicated (8 balance-sheet facts x 4 runs
  on Lue's Mac). Closes the open item from decision 99. Tests:
  tests/test_restatement_rows.py.
- Left as expected: sbc and fcf_ex_sbc (untyped), and buybacks for 2021, 2023 and 2025
  (TSMC bought none, so no quarter carries the line). Expect about 32 flags.

## 2026-12-12: TSM insider prices per ADR, 2021-2024 lines (`v0.6`)

- Asked (Lue's flag list after the 2025 year was typed): 20 `insider_price` flags, each
  "Form 4 price 70.14 vs close ~340".
- Done: TSMC's insiders report ordinary shares, the close is per ADR; the check now
  compares the price times `adr_ratio` unless the line's security is the depositary share
  (`checks/breadth_checks.py`). Tests: tests/test_insider_adr.py.
- Then (Lue's query): the 8 `quarter_sum` flags a year for 2021-2024 were sbc, depreciation,
  buybacks, marketing, g_and_a, depreciation_amortization, fcf_ex_sbc and ebitda: the 20-F
  years in companyfacts lack those lines, so Q4 was blank. Typed as partial 20-F years
  (marketing, G&A, depreciation, amortization, treasury purchases) from TSMC's 2022Q4 and
  2024Q4 consolidated statements; sbc stays untyped (and so fcf_ex_sbc). Tests check each
  year is at least the nine months.
- Restatement flags from accession 0001193125-21-301021 (a 6-K of 2021-10-18 with XBRL):
  first-half 2021 restated by TSMC (income tax NT$2.94B lower, profit NT$2.93B higher,
  current liabilities NT$11.8B higher, equity NT$11.9B lower, EPS 10.57 -> 10.68); the
  rest is that filing rounding to NT$0.1M. The latest is used; no change.

## 2026-12-12: TSM 2025 year typed (`v0.6`)

- Asked (Lue's Mac queries, via the coordinator): the 2025 20-F (filed 2026-04-16) is in
  companyfacts with a single fact and no 2025 revenue, profit or cash flow, so 2025Q4 was
  blank.
- Done (decision 110): a `filed_quarters.yaml` report can be `form: 20-F`, a fiscal year
  typed from the audited statements; 2025 typed from TSMC's 2025 consolidated statements
  (diluted shares 25,930,557K from the unconsolidated statements' EPS note). Q4 2025 comes
  out at TSMC's released NT$1,046,090,421K revenue and NT$19.50 EPS. Tests:
  tests/test_tsm_quarters.py.
- Checked: 295 tests, ruff clean; scratch build 23 quarters, 0 fails, 2025Q4 EPS filled.

## 2026-12-12: TSM first Mac run fixes (`v0.6`)

- Asked (Lue, via the first `run / check / verify TSM` on the Mac): only 19 quarters; one
  fail (`eps_rebuild` 2022FY 6.4253 vs 6.4048); 2024Q1 diluted shares and every quarter's
  SBC blank; archive 0 filings; 73 flags and 1 verify check.
- Real problems, fixed: (1) FY EPS was translated at the year's simple average rate while
  FY net income uses the quarters' effective rate; in 2022 the NT$ fell about 15% and
  profit was weighted to the later quarters, a 0.3% gap. `normalize/fx.py` now translates
  the year's EPS at net income's effective rate (decision 109). (2) 2024Q1 diluted shares
  were not typed: derived as 2 x H1 - Q2 = 25,929,856 thousand (rebuilds NT$8.70).
  (3) The calendar stopped at the last 20-F year found (2024), so the typed 2026 quarters
  were dropped; `normalize/periods.py` now runs a 20-F filer's calendar on while typed
  quarters of the next year exist (decision 110). Tests: tests/test_foreign_filer.py.
- Expected for a 20-F filer: archive 0 filings (it reads 10-K / 10-Q XBRL instances; TSMC's
  6-Ks have none, its KPIs are in manual_kpis.yaml), so `verify` has one check; most flags
  are `quarter_sum` "FY or a quarter missing" (a year without its 20-F, or a metric with no
  quarters) and `restatement` (TSMC's later reports restating comparatives; the latest is
  used).
- Not known then: why the 2025 20-F year was missing (answered in the next entry).
- Checked: 293 tests, ruff clean; scratch build 23 quarters, 0 fails.

## 2026-12-12: dividends in the return math (`v0.6`)

- Asked (Lue): why TSM's 15% price was $307 when the report said ~$350; then "Add
  dividends".
- Done (decision 111): `valuation/scenarios.py` discounts each year's dividend (payout x
  owner EPS) with the exit price in every IRR and entry price; payout from
  `base.dividend_payout` or the filings' TTM dividends; `terminal value` prints it; the
  site's Scenarios tab uses the same math and says the payout. TSM's payout 32.1% from
  the declared NT$9 dividend. Tests: tests/test_dividends.py (7); the report's ~$350 at 21x
  is reproduced ($348).
- Effect at the Dec 11 closes (base case): TSM 20x 13.3% -> 15.1%, 15% entry $306.96 ->
  $332.62 (scratch build); AAPL and GOOGL estimated with their current dividends ($1.06
  and $0.86 a share TTM): AAPL -0.4% -> 0.0%, entry $164.69 -> $169.16 at 25x; GOOGL 9.2%
  -> 9.6%, entry $207.82 -> $212.01 at 20x; AMZN pays none, unchanged. Exact figures come
  from `terminal value` on Lue's Mac.
- Checked: 292 tests, ruff clean; site math checked against the engine in node. Not
  opened in a browser.

## 2026-12-12: TSM exit multiple 20x (`v0.6`)

- Asked (Lue): "Actually let's put 20x" (after choosing 19.5x, the rule at today's price).
- Done: scenarios.yaml exits 20x, lines and stress at 18x / 20x; the header records 20x as
  Lue's exception to the rule (between today's 19.5x and the 21.4x median). Base case at
  $330.97: 13.3% a year without dividends; weighted 12.5%; 15% entry $306.96.

## 2026-12-12: TSM onboarded (`v0.6`, cloud)

- Asked (Lue): add TSM like AMZN, GOOGL and AAPL; quarters typed from 2021.
- Done: `sec/typed.py` and `companies/TSM/filed_quarters.yaml` (decision 110), 2021Q1 to
  2026Q3 plus two 2021 restatements; company.yaml (TWD, ifrs-full, DEXTAUS, 5 shares per
  ADR, depreciation as a concept sum); adjustments.yaml (Q2 2026 VIS disposal gain,
  NT$63,202M pre-tax, out of owner EPS); scenarios.yaml (the report's cases, Dec 11 close
  $330.97, owner EPS $16.98 [est]); seven Operations charts; revenue mix in
  manual_kpis.yaml. Tests: tests/test_tsm_quarters.py, tests/test_tsm_mix.py.
- Checked: a trial build in a scratch home with a flat test rate passes every check
  (0 fail); Q2 2026 owner EPS matches the hand figure; all seven charts draw. Not run
  against SEC's real 20-F facts (05).

## 2026-12-12: foreign filers, step 1 of TSM (`v0.6`, cloud)

- Asked (Lue): add TSM. TSMC files a 20-F under IFRS in NT$; the ADR is 5 shares. Lue
  chose full support and the Fed's daily NT$ rate (decision 109).
- Done: IFRS concept map (`concepts.IFRS_CANDIDATES`); `ifrs-full` facts and 20-F / 6-K
  forms read; 20-F years get calendar quarters; `normalize/fx.py` translates to US$ per
  ADR before writing; `fetch` loads the FRED series; `company.yaml` gains `fx_series` and
  `adr_ratio` (checked: another currency needs a series). `eps_rebuild` also checks
  translated EPS. Tests: tests/test_foreign_filer.py (9).
- Found: TSMC's quarterly 6-K reports carry no XBRL (the Q1 2026 results 6-K is HTML and
  slides; the 2025 20-F has inline XBRL). Built today, TSM would have fiscal years and
  empty quarters. A source for the quarters is Lue's choice (05).
- Checked: 205 tests, ruff clean. Not run against TSMC's real facts (no SEC API here).

## 2026-12-12: site renamed Zentrinsic (`v0.6`)

- Asked (Lue): change the name from "Research Terminal" to "Zentrinsic".
- Done: the browser tab title and the header in `site/static/index.html`, and the opening
  comment of `app.js`. The Python package, the `terminal` command and the repo name stay.
- Checked: no other "Research Terminal" in the site, the report generator or the publish
  step; 196 tests, ruff clean.

## 2026-12-12: `run` and `update` keep every company on the local site (`v0.6`)

- Asked (Lue): after `terminal run AAPL` the local site showed only AAPL; fix run to keep all.
- Cause: `run` and `update` called `site(ticker, ...)`, so data/site/manifest.js listed only
  that ticker.
- Done: `cli._refresh_local_site()` rewrites data/site with every company that has built
  data in terminal.db and names the configured ones not built yet (instead of failing on
  them); `run` and `update` call it. `site`, `dashboard` and `publish` are unchanged. Test
  added (an unbuilt company is skipped and named); 04 updated.
- Checked: 196 tests, ruff clean.

## 2026-12-12: AAPL Operations charts (`v0.6`, cloud)

- Asked (Lue): build all eight proposed charts.
- Done: `companies/AAPL/kpis.yaml`: Products vs Services revenue and gross margins; revenue
  by category with iPhone and Services growth; revenue by region with Greater China's share
  and growth; Products and company gross margin with the FY2026 tariff refunds as bars;
  buybacks, dividends and the change in diluted shares; free cash flow (and after stock pay)
  vs net income and owner net income; stock pay and its share of free cash flow; R&D and its
  share of revenue. `manual_kpis.yaml`: the two tariff-refund amounts (est, decision 108).
- Checked: concepts and members read from every 10-Q / 10-K, Q3 FY2017 to FY2026, in Lue's
  Chrome (categories and Products / Services cost from the Q1 FY2019 10-Q, with FY2018
  comparatives; segments in all). Q4 FY2026 from the 10-K less the Q3 10-Q nine months:
  Products margin 37.2%, Services 76.0%, iPhone $57,583M, Greater China $17,539M (the
  release's and Qualtrim's). Every trace resolves on an empty store; 195 tests, ruff clean.
- Not checked: no data built here; the charts as drawn.
- Left (05): confirm with survey and look at the tab after `terminal run AAPL`.

## 2026-12-12: AAPL added: one-offs, scenarios, Qualtrim readings (`v0.6`, cloud)

- Asked (Lue): AAPL next, the same way as GOOGL, from Lue's Nov 1 Phases 1-4 report (written
  before the Q4 FY2026 print), checking prices and numbers against current data.
- Done: `companies/AAPL/`: company.yaml from `terminal add`'s template with SEC's
  submissions data (CIK 0000320193, fiscal year end 0925), tier 2 from the report, the
  4-for-1 split (8-K 0001193125-20-213158, effective 2020-08-28), history from FY2016; blank
  judgment files. `adjustments.yaml`: the Q4 FY2024 State Aid tax charge ($10,246M, after tax
  only) and the Q3 / Q4 FY2026 tariff refunds (from the stated EPS effects, decision 108).
  `scenarios.yaml`: the report's bear / base / bull growth rates (5%, 8.5%, 12% a year)
  re-based to the filed FY2026 owner EPS $8.81, exit 25x, entry the Dec 11 close $338.65.
  `crosscheck/qualtrim-2026-12-11.yaml`: 9 series FY2016Q1-FY2026Q4 from the page's chart
  data in Lue's Chrome (Qualtrim's dates mapped to Apple's fiscal quarters); categories,
  segments and gross margins as comments until the charts exist.
- Checked: FY2026 figures from the 10-K (revenue $478,834M, net income $132,175M, EPS $8.98)
  and quarterly net income and diluted shares from the 10-Qs and the Q4 8-K; the tariff
  effects from the four FY2026 releases (only Q3 and Q4 name them); the State Aid amount from
  the FY2024 non-GAAP reconciliation; Revenues and the ASC 606 revenue concept agree in
  FY2017-FY2018; Qualtrim's categories and segments add to the 10-K's revenue; the engine
  reproduces the report's table at its own $344.63 (less dividends). 195 tests, ruff clean.
- Not checked: no data built here (no SEC access in the cloud).
- Left (05): run on Lue's Mac; the chart list waits for Lue's OK; the dead-anchor exit.

## 2026-12-11: GOOGL Operations charts, 20x exit (`v0.6`, cloud)

- Asked (Lue): build all ten proposed charts; use 20x.
- Done: `companies/GOOGL/kpis.yaml`: segments with margins, revenue by line with Search
  growth (Lue's 8% line), paid clicks vs cost per click (0 line), Network impressions and
  price, Cloud revenue and margin (30% line), backlog, capex vs depreciation, FCF and
  funding, shares and stock pay, GAAP vs owner net income. Member aliases for the 2021-2022
  "...SegmentMember" names, the 2021 Network rename and the 2023 "Google other" rename;
  pre-Q4 2020 lines under the old Google segment as fallbacks. company.yaml maps dividends to
  PaymentsOfOrdinaryDividends. `metrics/textkpis.py`: a captured "(14)" reads -14 and a dash
  0, as in a table (test added). Decision 107 (20x); scenarios header updated.
- Checked: member names read from the inline XBRL of every GOOGL 10-Q / 10-K 2019-2026 in
  Lue's Chrome; the rename taken as same-line because the FY2023 10-K's FY2021-22
  subscriptions figures equal the earlier "Google other" ones; the four text patterns run on
  every 10-Q since Q1 2021 (all matched; Q3 2026: clicks 8%, CPC 4%, impressions -14%, CPI
  14%); every trace resolves on an empty store; 195 tests, ruff clean.
- Not checked: no data built here; the charts as drawn.
- Left (05): confirm with survey / textscan and look at the tab after `terminal run GOOGL`.

## 2026-12-11: GOOGL added: one-offs, scenarios, Qualtrim readings (`v0.6`, cloud)

- Asked (Lue): GOOGL next, the same way as AMZN, from his Nov 22 Phases 1-4 report (pasted
  in the chat), checking prices and numbers against current data.
- Done: `companies/GOOGL/`: company.yaml from `terminal add`'s template with SEC's
  submissions data (CIK 0001652044), tier 2 and the AI-capex group from the report, the
  20-for-1 split (8-K 0001193125-22-167375, effective 2022-07-15); blank judgment files.
  `adjustments.yaml`: the gain (loss) on equity securities every quarter 2018Q1-2026Q3 (35
  items, XBRL EquitySecuritiesFvNiGainLoss, Q4 = year minus nine months, 21%; decision 106).
  `scenarios.yaml`: the report's base, bear, bull, consensus path and video-risk cases
  (2031 owner EPS), exit 20x as the report, entry re-based to the Dec 11 close $268.85.
  `crosscheck/qualtrim-2026-12-11.yaml`: 10 series 2016Q1-2026Q3 from the page's chart data
  in Lue's Chrome; segments, Cloud margin and backlog as comments until the charts exist.
- Checked: the SEC equity-mark facts read twice (WebFetch and the JSON in Lue's Chrome);
  each year's three 10-Q quarters add to the nine months; Q4 2025 to Q3 2026 match the
  report (2,302 / 36,915 / 99,031 / -8,664); TTM owner EPS $10.85 from net income, the marks
  and diluted shares (report $10.83). Dec 10 close $271.98 from a published session summary;
  Qualtrim's quote $268.85 = $271.98 - $3.13. Engine IRRs at $268.85, 20x: base 9.2%, bear
  -2.7%, bull 14.8%, consensus path 13.7%, video risk 4.1% (report at $265.29: 9.2 / -2.2 /
  14.6 / 13.6 / 4.3). Files load through the models; 195 tests, ruff clean.
- Not checked: nothing built (no SEC access in the cloud); the report's other figures were
  used only where named above.
- Left (05): the Mac run, the exit-multiple reading, the chart list, repo visibility.

## 2026-12-11: AMZN net sales by country and Qualtrim readings (`v0.6`)

- Asked (Lue): "Add both": a geography chart and AMZN's Qualtrim readings for `verify`.
- Done: chart 8, net sales by country (US, Germany, UK, Japan, rest of world, stacked;
  US share of net sales on the right), five metrics on `srt:StatementGeographicalAxis`.
  `companies/AMZN/crosscheck/qualtrim-2026-12-11.yaml`: 19 series read from the page's
  chart-flex and kpi-charts-flexible data in Lue's Chrome (read only, no sign-in asked):
  revenue, net income, FCF, SBC, FCF − SBC, diluted EPS, buybacks, tech and
  infrastructure, marketing + G&A, AWS, North America, International, the six other
  business lines, and "AWS customer commitments" against our RPO; the summary panel and
  AWS margin as comments.
- Checked: Qualtrim's business lines and segments each add up to its revenue (2023Q1,
  2025Q3, 2026Q3); its FCF − SBC equals FCF minus SBC every quarter; the file loads
  through `load_crosschecks`. Qualtrim's "Revenue by Geography" is the two store segments,
  not countries (corrected in 05). 195 tests, ruff clean.
- Left (05): `terminal verify AMZN` and the member names, on Lue's Mac.

## 2026-12-11: AMZN operating charts (`v0.6`)

- Asked (Lue): the seven AMZN charts proposed in the chat ("looks good"); also which KPIs
  Qualtrim shows for AMZN and whether the terminal cross-checks against it.
- Done: `companies/AMZN/kpis.yaml` with 14 XBRL metrics and seven charts: segments (sales
  and margins), AWS revenue and growth, net sales by business line, advertising vs online
  stores growth (gap shaded), capex ÷ net sales vs AWS margin, backlog (remaining
  performance obligations), net income vs owner net income with other income as bars. No
  code change; the marks chart uses `core:owner_net_income` (decision 105) rather than a
  new tax step. No tripwire lines (none set by Lue).
- Checked (cloud): the file loads through `KpiConfig`; every reference names a metric in
  the file or a core series; colours are the site's. Not checked: the member names against
  Amazon's XBRL (no archive in the cloud). 195 tests, ruff clean.
- Qualtrim (Lue's Chrome, read only, no sign-in asked): company charts are revenue by
  segment, AWS operating margin, revenue by geography, AWS customer commitments; plus the
  standard ones. Cross-checks: `terminal verify` compares stored Qualtrim readings
  (`companies/<T>/crosscheck/`) for NFLX, MSFT, CDNS and SNPS; none for AMZN yet.
- Left (05): confirm the members locally and look at the tab; geography chart if Lue wants
  it; the AMZN Qualtrim readings.

## 2026-12-11: AMZN one-offs and the audit's eight scenarios (`claude/amzn-adjustments-scenarios`, off `v0.6`)

- Asked (Lue): build AMZN from his AMZN research (Oct 29 valuation audit, pasted into a
  local session), checking its numbers against the filings; the local session stopped on a
  usage limit and the work was finished in a cloud session from what Lue pushed to `v0.6`
  (`e982c81`).
- Done (local session, in `e982c81`): AMZN on the standard tabs; checks 754 pass, 0 fail,
  96 flags (rounding tolerances for whole-million filing, 2015-2020); the 2022 20-for-1 split;
  `tech_dev` from Amazon's own concepts; the headcount parser reads "full-time and part-time
  employees". `adjustments.yaml`: other income (expense), net taken out of owner EPS every
  quarter 2015Q1-2026Q3 (Rivian, Anthropic and other marks; XBRL
  OtherNonoperatingIncomeExpense, Q4 = year minus nine months), the 2026 energy-contract
  fair value gains (Q1 $48M, Q2 $551M, Q3 $91M, in "Technology and infrastructure") and the
  Q2 2026 tariff refunds ($640M, cost of sales); tax per item, decision 105. Owner EPS TTM to
  2026Q3 $7.23 ($1.865 + $1.640 + $1.793 + $1.934). `scenarios.yaml`: the audit's eight
  section-3 cases (FY2031 owner EPS, 25x exit, no probabilities).
- Done (this session): reviewed both files; docs (05, decision 105, this entry).
- Checked (cloud): all 50 adjustments and the scenario file load through the models (no
  duplicate ids; three exclude switches by label: investment marks, energy-contract marks,
  tariff refunds). The IRR at 25x from $227.80 reproduces the audit's return for every case
  (base 14.7%, MS path 17.2%, AWS leverage 17.1%, street capex 15.4%, Leo 15.0%, ads slower
  13.8%, AWS slows 8.4%, AI-lab stress 3.6%). 195 tests, ruff clean. Not re-run in the cloud:
  `terminal run / check AMZN` (data.sec.gov is blocked there and the Tiingo key is not
  visible); the 0-fail check is the local run of Dec 11.
- Then (Lue, Dec 11): entry re-based from the audit's $227.80 to the Dec 11 close $252.39
  (`as_of` 2026-12-11; same FY2031 owner EPS). Returns at 25x: base 12.4% (audit 14.7%), MS
  path 14.8%, AWS leverage 14.7%, street capex 13.0%, Leo 12.6%, ads slower 11.5%, AWS slows
  6.2%, AI-lab stress 1.5%.
- Left (05): the 5% cost of new debt after the Dec 4
  convertible, the tax rates, tier, operating KPIs and charts (step 2 of 09 waits on Lue's OK),
  thesis and tripwires, a Qualtrim cross-check, a site tour of the AMZN tabs.

## 2026-12-11: Company tab: SNPS headcount, SNPS / CDNS website (`v0.6`)

- Asked (Lue): after a tour of the hosted site, fix two blanks on the Company tab: the SNPS
  headcount ("— run terminal filings") and the CDNS / SNPS website ("— company.yaml profile").
- Done: the headcount parser (`sec/filings.py` HEADCOUNT) also reads Synopsys's wording, "As
  of fiscal 2025 year-end, Synopsys had approximately 28,000 employees" (a fiscal year-end
  instead of a date, the company's name instead of "we"); app.js shows "fiscal 2025
  year-end" as the date. Website in `profile` of companies/SNPS and CDNS company.yaml, each
  from the company's FY2025 10-K, Item 1 (Synopsys: its investor page; Cadence names only
  www.cadence.com).
- Checked: `terminal filings SNPS` stores 28,000 (10-K 0000883241-25-000028); NFLX / MSFT /
  CDNS headcounts unchanged; Company tab for all four in light and dark; console clean on all
  36 tabs; `terminal check SNPS` 0 fail; 195 tests, ruff clean.
- Note: the Website row always says [L] (app.js), though these two URLs are from filings.
  The hosted site picks the fix up from the nightly run after `main` is released.

## 2026-12-08: release 0.5 (`v0.5` -> `main`)

- Asked (Lue): release v0.5 (the SNPS rounding fix, so the nightly run is green).
- Done: `main` fast-forwarded to `cc3d23a`; `v0.6` branched for new work.

## 2026-12-08: first nightly run with four companies; SNPS rounding tolerances (`v0.5`)

- Seen (Lue): the first run after release 0.4 took ~8 minutes and ended red. Site published
  with CDNS, MSFT, NFLX, SNPS (08:29 UTC). Downloads: CDNS 458 and SNPS 476 archive
  documents; MSFT's archive hit one SEC 504 in the archive step and was completed by
  `update` in the same run (80 filings, 445 documents). Red because of that error and the
  five known SNPS rounding fails, which would keep every night red.
- Done: SNPS `rounding_tolerances` for buyback shares and amortization, filed in thousands
  (all 189 / 219 + 26 facts are whole thousands); `terminal check SNPS` 0 fail.

## 2026-12-08: release 0.4 (`v0.4` -> `main`)

- Asked (Lue): release v0.4.
- Done: `main` fast-forwarded to `06b1b24` (= `v0.4`): MSFT, SNPS, CDNS on every tab, the
  adding-a-company method (09), decisions 86-104. Before it, the nightly job was fixed to
  archive before each build (company concepts such as `snps:` amortization come from the
  archive; otherwise a newly released company or a new 10-Q would be built a night late).
  `v0.5` branched for new work. Lue pushes `main`, `v0.4`, `v0.5`.
- Expect: the first nightly run after the push downloads the 10-year filing archives of
  MSFT, SNPS and CDNS (longer than usual, inside the 60-minute limit). SNPS scenarios are
  still provisional (Dec 8 print after the close).

## 2026-12-08: GAAP tax for owner EPS; quarter labels no longer run together (`v0.4`)

- Asked (Lue): use the GAAP tax charge (decision 103: recorded, no number changes); fix the
  quarter labels running together on 2Y charts.
- Done: app.js plot() thins category labels to one per 70px of plot (CAT() max 6); the RSI /
  MACD / ATR charts use "Jan '26" dates (decision 104).
- Checked: a script measured every x label on every tab and range of CDNS, SNPS, MSFT,
  NFLX: none touching (before: 2Y quarter charts, SNPS 3Y / 10Y, the indicator row);
  console clean.

## 2026-12-08: CDNS Operations tab (`v0.4`)

- Asked (Lue): "continue building" (the chart list proposed with the CDNS add).
- Done: companies/CDNS/kpis.yaml, 11 charts from the 10-Q / 10-K XBRL: product groups
  (current, FY2024 on; the five-group definition to Q3 2024 as its own chart), China with
  growth outside China, regions, backlog with the IP-access commitments, revenue timing,
  product vs services with gross margins, inventory (raw / finished), cash taxes vs the
  provision, SBC / buybacks / diluted shares, SBC % of revenue. Hexagon noted in the
  subtitles. Member alias: the FY2023 10-K's "Custom IC Design and Simulation".
- Left out on purpose: Core EDA growth (shares filed to 1 point move a quarter's growth by
  up to 2 points, a derived Q4's by up to 10; Q4 2025 computed +8.1%); organic growth (no
  filed Hexagon figure).
- Checked vs the Q3 2026 10-Q and Lue's report: China $189.4M / $236.2M / $255.1M (+36% /
  +96% / +4%), 9M cash taxes $448.7M ($448.6M), backlog $8.2B (+17%), finished goods
  $124.8M, raw materials $323.0M; growth outside China Q3 +26.0% incl. Hexagon (21.9% less
  the report's ~$45M estimate = the report's). 11 charts light and dark, console clean.

## 2026-12-08: Scenarios details open by default (`v0.4`)

- Asked (Lue): "Details: return breakdown, valuation gate, price lines, exit-multiple grids,
  stress cases" expanded by default.
- Done: app.js scenarioDetails, `<details open>`. Checked: open on CDNS, SNPS, MSFT, NFLX;
  its charts full width (964 px); console clean.

## 2026-12-08: CDNS added: standard tabs, one-offs, scenarios, Qualtrim (`v0.4`)

- Asked (Lue): a page for CDNS from his Phases 1-4 + 3.5 report (Dec 7). Lue: numbers only
  as SNPS, Hexagon not a basis break (noted), history from FY2017, in-page Qualtrim reads OK.
- Done: companies/CDNS (tier 2, EDA group); 52/53-week years ending in early January named
  for the year before (decision 101: FY2020 had been labeled 2021 and FY2021 lost); R&D
  across two tags and amortization as the sum of two lines (decision 102); debt tags
  (concept_overrides); buyback-share rounding tolerance (filed in thousands); exhibit
  pattern for Cadence's release names; non-GAAP tax 16.5% (FY2024-26, CFO commentary);
  adjustments.yaml: 51 one-offs FY2024 Q1-FY2026 Q3 from each release's reconciliation;
  scenarios.yaml from the report; Qualtrim cross-check (9 series).
- Checked: `terminal check CDNS` 569 pass, 0 fail; verify 0 fail (revenue, net income,
  EPS, R&D, FCF, SBC, FCF - SBC 39/39; SG&A and buybacks explained in the file). Spot-check
  vs the Q3 2026 release: revenue $1,633,311k, net income $289,747k, diluted shares
  275,278k, SBC $144,763k, amortization $79,870k. Returns -1.6% / 3.6% / 6.9% and 15% entry
  $171.90 = the report's. Owner EPS TTM $5.96 vs the report's $6.52: the GAAP tax charge
  (~27%) vs Cadence's 16.5% non-GAAP rate; Q3 explained to $0.003 (05, Lue's call).
  NFLX / MSFT 0 fail, SNPS the 5 known roundings; 194 tests; every CDNS tab light and dark,
  console clean.
- Left: Operations charts (proposal to Lue); the tax-basis question; pre-FY2024 one-offs
  (Q4 2019 tax benefit); revolver not in debt.

## 2026-12-07: SNPS scenarios from the Dec 7 report, provisional (`v0.4`)

- Asked (Lue): build the scenarios from what we have and the phase research; he updates
  them after the Dec 8 print.
- Done: companies/SNPS/scenarios.yaml: FY2031 owner EPS bear $23.83 / base $31.78 / bull
  $35.68 [L], weights 25 / 50 / 25, exit 25x each, entry $399.90 [L], 10-year from FRED;
  no guide-miss case (Lue). Base owner EPS = TTM owner EPS (Nov 14) $9.82 [derived].
- Checked: returns 8.3% / 14.7% / 17.4% = the report's (3.1); 15% entry $395.01 (report
  ~$395). Not the report's: owner P/E and the gate use the TTM base (40.7x, fails the 30x
  cap) where the report uses FY2027 owner EPS $14.92 (26.8x); the engine has one FY0 for
  both the 5-year IRR and the gate (05). Treasury 5.08% (FRED, Dec 3) vs the report's 5.05%.

## 2026-12-07: SNPS cross-checked against Qualtrim (`v0.4`)

- Asked (Lue): continue (the Qualtrim cross-check after the build).
- Done: companies/SNPS/crosscheck/qualtrim-2026-12-07.yaml, read only in Lue's session (the
  chart data the page loads), 17 series FY2017 Q1 to FY2026 Q3; `terminal verify SNPS` 10
  pass, 22 flag, 0 fail.
- Result: net income 39/39, SBC 12/12, EDA, Design IP, time-based, up-front, maintenance,
  China and backlog 11/11 each. Explained differences: Qualtrim joins the two accounting
  bases in FY2023 (Q1 first filed $1,361.3M vs our restated $1,233.5M; Q4 $1,599.1M vs
  $1,467.4M; same for R&D, SG&A, EPS); FY2019 Q1 EPS is Qualtrim's error (filed $1.01 twice,
  theirs $0.82); FY2024 Q4 FCF uses the FY2024 10-K capex ($123.2M) where the FY2025 10-K
  says $139.5M (ours, latest); Ansys FY2025 Q4 within share rounding; buybacks blank where
  nothing was bought.

## 2026-12-07: SNPS one-offs, owner EPS without a second SBC deduction, Operations (`v0.4`)

- Asked (Lue): SNPS has nothing to exclude like MSFT / NFLX? Then: use Synopsys's own tax
  rate; continue building SNPS; fix the SBC double count for every company.
- Done (decision 100): adjustments.yaml (acquisition/divestiture costs, restructuring,
  divestiture and building gains, discontinued operations), all [filed] with accessions;
  company.yaml `non_gaap_tax_rates` (15% / 16% / 18.0%), `concept_overrides` with the
  snps: total-amortization concept (sec/facts.py `store_archive_facts`), one fact
  exclusion; `owner_eps_full` = owner EPS + after-tax amortization (build.py `_owner_full`),
  the after-SBC line off the site (Financials owner-EPS card, Framework tile, bridge and
  quarter table); kpis.yaml with 7 Operations charts (EDA, product groups, segments, revenue
  by type, backlog, SBC %, China; no tripwire lines, Lue); kpis `times`, trace
  `unaffected_by`; archive EX99 pattern for print-house names (41 SNPS releases fetched).
- Checked against Lue's Dec 7 report: EDA $979.4 / 1,073.3 / 1,183.0 / 1,138.9 (FY2025) and
  1,098.4 / 1,160.8 / 1,283.0M (FY2026; his Q1 $1,102M is H1 - Q2, within his +-2-4M);
  EDA growth Q2 / Q3 FY2026 8.2% / 8.5%; time-based growth 14.9 / 14.2 / 12.4%; Q3 mix
  40.5 / 26.9 / 32.7%; segment margins 45.2% / 26.5%; China $240.4M / $255.5M; backlog
  $10.9B; owner EPS (Nov 14) Q1-Q3 FY2026 $2.653 / $2.408 / $2.849 vs his $2.658 / $2.401 /
  $2.922, TTM $9.815 vs $9.87 (gap: GAAP tax vs 18%). MSFT owner EPS (Nov 14) FY2027 Q1
  $4.999 (was $4.66). Checks: NFLX and MSFT 0 fail; SNPS 5 (the $1k roundings). 192 tests,
  ruff clean; browser: SNPS Operations, Framework, Financials switches, console clean.
- Left (05): MSFT scenario base on the old line; SNPS scenarios after the Dec 8 print;
  Qualtrim cross-check; time-based composition; the ASR distorts Q3 FY2026 buyback price.

## 2026-12-07: accounting-basis breaks, applied to SNPS (`v0.4`)

- Asked (Lue): a general way to handle a company whose filings change basis (SNPS sold
  Software Integrity in 2024 and bought Ansys in 2025): do not compare first-filed 2022-23
  with restated later years, or pre- and post-acquisition years, and show why on the site.
- Done (decision 99): company.yaml `bases:` (`restatements` with `first_filing` /
  `annual_from` / `quarterly_from` / `reason` / `bridge`, `acquisitions` with `closed`);
  `periods.basis` and `periods.acquisitions`; as-first-filed periods use the original value
  and filing date, restated periods only facts filed after the restatement; restated Q1 =
  restated H1 - restated Q2; FY and TTM NULL "basis break" instead of a mixed sum;
  `metrics/basis.py` keys propagated through growth, TTM, valuation, framework, thesis,
  estimates, operations and the site export; `app.js` breaks lines, suppresses YoY/CAGR
  and medians across a key change, and marks the break; `restatement_bridge` check;
  `onboard` prints the bases and bridge. SNPS: 39 quarters, 4,608 values, 71 distinct
  restated facts (73 rows: one NULL-start instant fact is duplicated).
- Checked: bridge revenue 2022FY 5,081.542 - 4,615.714 = 465.828M and 2023FY 5,842.619 -
  5,318.014 = 524.605M, both pass; check 525 pass, 5 fail (the known decumulation $1k
  roundings: buyback_shares 2017Q2/Q3/2018Q2, intangible_amortization 2017Q3/2020Q3),
  128 flag; quarter_sum 152 pass, 0 fail, 46 flag. NFLX 1047 pass / 0 fail / 99 flag and
  MSFT 695 / 0 / 195, with every non-restatement line identical to the Dec 7 reports (the
  16 extra MSFT restatement flags are duplicate NULL-start rows the insert-only table
  accumulates on each build, not a value change). 190 tests, ruff clean. Browser: SNPS
  Financials and Valuation at 2Y and 10Y, light and dark, every tab console clean; the
  10Y marker labels first overlapped ("restated: contAnsys acquired"), fixed by putting
  the restatement label left of its line and the acquisition label right of it.
- Review (lead): level lines and the "(mixed basis)" median now compare the restatement
  basis only (they broke at the Ansys footprint change; the P/E break also read the key by
  window index instead of the global index); date axes pinned to the data when a marker is
  drawn (Plotly stretched them to fit the label, to Aug 2027); `filing_for` takes the
  earliest original filing among OCF, revenue and net income, so SNPS 2017Q1 is filed
  2017-02-17 and its P/E history starts Dec 2017 (was Aug 2019). Spot-checked: revenue
  2023Q1 $1,233,497k (restated H1 2,496,241 - Q2 1,262,744), 2022Q4 $1,284,292k (first-filed
  FY 5,081,542 - 9M 3,797,250), 2022FY $4,615,714k; y/y blank FY2023 quarters and Q3 FY25 to
  Q3 FY26; FY2023 annual +15.2% (both continuing ops; the 10-K says 15%).
- Left: SNPS has no kpis.yaml / scenarios.yaml yet (Operations and Scenarios say so);
  `restatements` needs an IFNULL(start,'') key like `facts` (pre-existing, not fixed here);
  the TTM line has a three-quarter gap at 2023Q1-Q3 because those windows mix bases.

## 2026-12-07: the method for adding a company (`v0.4`)

- Asked (Lue): MSFT looks fine; update the docs and the framework: what general
  information would make the next stock easier?
- Done (decision 98): `terminal survey TICKER [--match]` (onboard.py `survey_facts`: every
  dimensioned or company-specific XBRL fact in the archive, periods / quarters covered,
  latest value) and `terminal textscan TICKER PATTERN` (`text_scan`: the sentence each
  archived document matches); docs/project/09-adding-a-company.md (inputs from Lue, source
  order, MSFT's traps, chart patterns, checks, a session prompt); docs/examples/kpis.yaml
  (commented template, validates as KpiConfig); 04, 02, 03, README, root README updated.
- Checked: `survey MSFT --match openai` lists revenue ($10.0B, 1 quarter) and receivable
  ($7.2B, 2 periods) from OpenAI; `textscan` on the Azure pattern; two tests added. 182
  tests, ruff clean. No site change.

## 2026-12-07: what the OpenAI marks are; FY2026 Q1 added (`v0.4`)

- Asked (Lue): only FY2026 Q2 shows meaningful net income from OpenAI; is OpenAI not making
  much money?
- Answer (from the 10-Qs): the bars are not OpenAI's profit but the accounting result of
  Microsoft's equity-method stake (~27% Dec 2025, ~24% Sep 2026), measured by HLBV
  (hypothetical liquidation at book value), netted with gains when OpenAI raises or
  restructures; FY2026 Q2 +$7.6B is the dilution gain on OpenAI's October 2025
  recapitalization. OpenAI itself loses money (the report: ~$45B 2026 burn); what it pays
  Microsoft is the $10.0B a quarter of revenue.
- Done: the chart lacked FY2026 Q1 (-$3,086M after tax, stated only in the FY2027 Q1 10-Q
  reconciliation): added to manual_kpis.yaml (filed); subtitle and explanation box say what
  the bars are.
- Checked: ex-marks net income FY2026 Q1 $30.83B = Microsoft's non-GAAP $30,833M; bars -3.09,
  +7.60, -0.58, +0.48, +0.21 ($B); console clean.

## 2026-12-07: OpenAI tiles: plain label and the trend (`v0.4`)

- Asked (Lue): what does "billing owed" / 66 days mean; rename it; this is a developing
  theme: how is new information added, can we see the trend?
- Answer: $7.2B unpaid at Sep 30 / $10.0B billed over the 92-day quarter ($109M a day) = 66
  days: OpenAI pays about two months after it is billed (days sales outstanding). New
  quarters come from 10-Q XBRL through the nightly archive; earnings-call figures need entry
  after each call; news belongs to the thesis.
- Done (decision 97): tile renamed "Unpaid by OpenAI: 66 days of billing"; every tile shows
  the last four quarters underneath (`trend`), replacing `show_previous`; test updated.
- Checked: receivable trend "Jun '26 $6.0B -> Sep '26 $7.2B"; revenue and days show one
  quarter (no trend line yet); console clean; 180 tests, ruff clean.

## 2026-12-07: MSFT OpenAI exposure as tiles (`v0.4`)

- Asked (Lue): explain the OpenAI exposure chart (left $0-10B, right 0-1.9x, orange and blue
  bars, red dot and dotted line): hard to understand. Then chose tiles until there is history.
- Explained: blue = revenue from OpenAI ($10.0B, FY2027 Q1), orange = receivable ($6.0B Jun
  30, $7.2B Sep 30), red dot = receivable / revenue (0.72x), dotted line = T9 at 1.0x.
- Done (decision 96): kpis.yaml `tiles` + `tiles_until` (metrics/operations.py `_tile`,
  app.js `opTiles`); the export skips traces for a tile card; test added.
- Checked: tiles $10.0B / 11% of revenue (10,000 / 92,279), $7.2B / Jun 30, 2026: $6.0B, 66
  days / 92-day tripwire ✓; the chart returns at four quarters (test); other 11 charts
  unchanged; console clean; 180 tests, ruff clean.

## 2026-12-07: docs audit for v0.4 (`v0.4`)

- Asked (Lue): are the docs updated for everything done in v0.4?
- Found stale and fixed: the development branch still `v0.3` (project README, 04 checkout,
  git workflow, release example; root README status); 04 test count (now 179); 01 and 04
  still placed the work on the Windows PC (now the Mac, `~/code/...`, zsh; the PC kept as
  history); 02 nightly.ps1 "to be disabled" (disabled Dec 4); 02 site table (owner-EPS
  "+ amortization" mode, the quarterly bridge, one Exclude switch per label); 03 "Adding
  companies" (Qualtrim cross-check, EBITDA, not on `main` yet); 05 header date; root README
  commands (`add`, `onboard`). Added to 04: the first nightly run after a release that adds
  a company downloads its archive (MSFT ~560 MB).
- Already current: decisions 86-95, worklog entries per step, 02 modules and tables, 04
  "Adding a company" guide and commands, 05 MSFT items.

## 2026-12-06: MSFT EBITDA from filed depreciation + amortization (`v0.4`)

- Asked (Lue): why does the Financials EBITDA card have no chart (MSFT)?
- Answer: Microsoft files no total D&A tag, only its own "depreciation, amortization, and
  other" line, so EBITDA was left blank (decision 88).
- Done (decision 95): it does file us-gaap Depreciation (yearly from FY2008, quarterly from
  FY2025; 10-Q: "Depreciation expense was $11.1 billion") and amortization; D&A now falls back
  to depreciation + amortization when a company has no D&A tag (new filed metric
  `depreciation`). Rounding tolerances for depreciation, D&A and EBITDA (4 fails -> 0). The
  growth charts' YoY axis shows one decimal when the values span under 5 points (the ticks
  all read "24%").
- Checked: FY2027 Q1 EBITDA $58,015M = $45,915M + $11.1B + $1.0B (Qualtrim $58,567M, "and
  other" basis); annual FY2017-FY2026 (FY2026 $194.2B); TTM from FY2025 Q4; EV/EBITDA 16.3x on
  Overview; MSFT 695 pass, 0 fail; NFLX 1047 pass, 0 fail; console clean; 178 tests, ruff clean.

## 2026-12-06: MSFT cross-checked against Qualtrim (`v0.4`)

- Asked (Lue): go to qualtrim.com/app/insights/MSFT and verify our numbers against it.
- Done: read in Lue's logged-in browser session, read only. The summary panels as text; the
  quarterly chart data from the endpoints the page itself loads (exact values, not tooltips).
  Compared 41 quarters by period end date. Stored as
  companies/MSFT/crosscheck/qualtrim-2026-12-06.yaml (12 series, FY2024 on, keyed by fiscal
  quarter, with the summary panel and every definition difference in its header);
  `terminal verify` reads it: 12 of 12 series pass. verify.py series may now be `a|b` (first
  with a value) and `manual_inputs.<metric>` (test added).
- Results: revenue, net income, FCF, SBC, FCF - SBC, dividends, buybacks, R&D, SG&A: every
  quarter matches (40-41 each); segments 9/9 including the eight recast quarters from the
  8-K; commercial RPO 17/17; diluted EPS 40/41: FY2026 Q4 Qualtrim 4.80, Microsoft's release
  $4.81, ours 4.8066 (Qualtrim's error). Summary panel within rounding (market cap, P/S, P/B,
  FCF yields, SBC share, margins, YoY growth, dividend yield). Definition differences: cash
  (theirs incl. short-term investments), debt (theirs = long-term non-current from FY2024;
  lower than the filed tag before, unexplained), FCF per share (basic vs our diluted shares),
  EV/EBITDA (theirs adds "depreciation, amortization, and other"; ours blank), P/E TTM 23.44
  vs 23.49 (TTM EPS basis).

## 2026-12-06: MSFT complete on every tab (`v0.4`)

- Asked (Lue): build MSFT completely (his report lists 5 operating, 3 one-off and 4
  management-only charts).
- Done (decisions 89-94): MSFT kpis.yaml (28 XBRL metrics: new and old segments, Azure, M365,
  Microsoft Cloud, OpenAI revenue / receivable / marks / funding, RPO, amortization), 9 text
  metrics (filing sentences, quoted), the Sept 2 recast 8-K transcribed by script (183
  values: FY2025-26 segments, products, restated growth rates), 34 management figures from 6
  earnings calls (`stated`, [mgmt]), 12 Operations charts; OpenAI marks as adjustments
  (after-tax amount as filed, one Exclude switch per label); owner EPS Nov 14 definition
  (`owner_eps_full`); company rounding tolerances; MSFT scenarios (base). Operations charts
  gained merged series, a next-quarter slot for guidance, disclosure-gap markers, fixed share
  axes, percent tick formats; bar source tags only in hovers.
- Checked: recast transcription 36 identities to the dollar (segments and products add to
  revenue, quarters to years) and FY2026 Q1 = 10-Q XBRL on all 7 figures; old segments add to
  revenue 40 / 40 quarters; FY2027 Q1 against the 10-Q and Lue's report: Agents and Infra
  $76,795M (52.8% margin), Azure $33,165M (+48%), OpenAI revenue $10.0B, receivable $7.2B
  (0.72x), clean EPS $4.89 = non-GAAP, owner EPS $4.66 (report $4.66), M365 gap 13 points;
  Cloud gross margin series against every 10-Q sentence (FY2024 Q2 year-to-date trap found
  and fixed); MSFT checks 673 pass, 0 fail; NFLX 1047 pass, 0 fail (unchanged); both
  companies every tab, console clean, NFLX views unchanged; 177 tests, ruff clean.
- Left: 05 (bear / bull, server-life chart, peers; data notes).

## 2026-12-06: v0.4 started; framework to add companies, MSFT first (`v0.4`)

- Asked (Lue): branch v0.4; goal a framework to add new companies; start with Microsoft,
  complete on every tab, from Lue's MSFT Phases 1-4 report (Dec 6).
- Done (decisions 86-88): `v0.4` from `v0.3` (`79055bc`). `terminal add` / `terminal onboard`
  (`onboard.py`). Operating KPIs and the Operations tab from companies/<T>/kpis.yaml
  (`metrics/kpis.py` refactor, new `metrics/operations.py`, generic `renderOperations()`;
  Netflix's six charts and their term boxes in companies/NFLX/kpis.yaml). MSFT added: CIK
  0000789019, fiscal year ends 06-30, 33,017 facts, 80 filings archived (563 MB), 2,747
  daily bars; history from FY2017 (decision 88). Fixed: `pipeline.filings` left a delete
  uncommitted when no headcount sentence matched, which locked the database for the archive
  step of `terminal run` (MSFT); the headcount parser now reads Microsoft's "we employed
  approximately 223,000 people on a full-time basis" (test added).
- Checked: NFLX filing_kpis 650 rows byte-identical before / after the refactor; NFLX
  Operations six charts, region total hover ("LATAM + APAC", back to "Total"); MSFT checks
  638 pass, 0 fail, 131 flag; MSFT close $450.00 on 2026-12-04 (= Lue's report); every tab
  of both companies renders, console clean; 171 tests, ruff clean.
- Left: MSFT's own charts and figures (03 "Adding companies", 05).

## 2026-12-05: `main` = `v0.3` (`1f35b05`), both pushed

- Asked (Lue): push `v0.3` and `main`.
- Done: `v0.3` pushed (`2186d40..1f35b05`); `main` fast-forwarded `b188c5f..1f35b05` (10
  commits, no force) and pushed. The nightly job (04:59 UTC) builds the hosted site from
  `main`, so tonight's run publishes decisions 81-85; Actions > Nightly site > Run workflow
  publishes it now.

## 2026-12-05: Clearer term explanations (`v0.3`)

- Asked (Lue): the Margins box ("Operating, net and FCF = each ÷ revenue") is not clear:
  what is "net"?
- Done: an entry's `how` can be a list of lines, one per part, each saying in words what the
  part is before its formula. Rewritten that way: Margins (gross, operating, net, FCF each
  explained), Free cash flow, Owner EPS, MACD (EMA defined). Diluted shares and region
  revenue now say why Q4 is worked out (filings give no Q4 figure); region growth spelled
  out. Checked: "for Netflix mostly content amortization" (cost of revenue 2026Q3 $6.08B,
  content amortization $4.24B, 70%; 2026Q2 71%); "termination fee received" as in
  adjustments.yaml. Margins box screenshot; console clean; 171 tests, ruff clean.

## 2026-12-05: Term explanations on click (`v0.3`)

- Asked (Lue, friend's item 2): click a term such as P/E or net margin for a pop-up saying
  what it means.
- Done (decision 85): `site/static/glossary.js` (60 entries: what it means, how the site
  computes it, written from the engine's formulas); `term()` / `showTerm()` in `app.js`; one
  native popover in `index.html`. 70 terms on the site: Overview 18, Financials 14,
  Operations 6, Valuation 5, Scenarios 4 (calculator fields), Framework 12 (tiles, gate
  rows, two chart titles), Technicals 7, Company 4.
- Checked: every term on every tab opens its box and none opens the expanded chart; Enter
  opens, Esc closes, a second term replaces the first; light and dark screenshots. Formula
  spot-checks: net margin 29.7% = TTM net income 14,766,653,000 / TTM revenue
  49,734,633,000 (2026Q3); SBC-adj. FCF yield − 10Y −0.53% = 4.55% − 5.08%. 171 tests,
  ruff clean, console clean.
- Edge cases with real mouse clicks (Lue asked, same day; see 04 for how the click tool has
  to be used): click opens, again closes, a third reopens; a term under the open box (P/S
  under P/E's box) opened nothing, so a click on the box now closes it and opens the term
  under that point; click outside, the theme button and a tab click close it (and still
  act); a chart-title term opens its box, not the expanded chart; near the bottom the box
  opens above the term, near the right edge it stops 8 px inside the window. Keyboard:
  Enter opens and now also closes (it left the box open), Space opens, Esc closes.
  Found and fixed: on the Scenarios calculator the term button sat inside the field's
  `<label>`, which then named the button instead of the input (the input had no name); a
  field with a term is now a `div` and its input has `aria-label`. Also with real clicks:
  Quarters opens and closes its table without the dialog; Reset after a zoom returns to
  autorange. Not testable here: tapping on a phone, and real clicks on Plotly legends (no
  ref; checked by events on 2026-12-04).

## 2026-12-04: Charts open on 2Y (`v0.3`)

- Asked (Lue): everything defaults to 5Y; make the default 2Y.
- Done (decision 84): one `DEFAULT_RANGE = "2Y"` in `app.js` used by `rangeOf()`, `series()`
  and `kpiRows()`; the Overview price and Framework buybacks cards no longer set 5Y.
  Insider chart (1Y), Technicals (1Y) and the owner EPS bridge (fiscal year) keep theirs.
  Also: under 720 px the header quote takes its own line, so the theme button no longer
  drops to a third row.
- Checked: range menus on 2Y on Overview (1), Financials (14), Operations (6), Valuation (5),
  Framework buybacks; Company insider stays 1Y. Revenue TTM shows 2024Q4-2026Q3, last bar
  $49,734.633M = NFLX.js `revenue reported.ttm` 2026Q3 49,734,633,000; price 2024-12-04 to
  2026-12-04; P/E "median 43.1x over 2Y". Header at 602 px: theme on row 1, quote row 2.
  Console clean; 171 tests, ruff clean.

## 2026-12-04: Site: price timestamp, Reset zoom in the title row, instant legend clicks (`v0.3`)

- Asked (Lue, from a friend's feedback): (1) say when the price is from; (2) click a term
  for an explanation; (3) space between Reset zoom and the range control; (4) smoother,
  faster interaction; (5) Framework buybacks: opening "Quarters" also opened the big chart.
- Done (decisions 81-83):
  - Header "$57.98 close Fri, Dec 4" and "Updated Dec 4, 11:53 PM PST" (build time; the
    hosted copy adds "· rebuilt nightly" and the schedule on hover); footer timestamp
    dropped. The quote wraps inside its own space so the theme button stays on the row.
  - Reset zoom is "⤢ Reset" in each card's title row left of the range dropdown, and in the
    dialog left of the range buttons.
  - (4) turned out to be legend clicks: Plotly waits 500 ms per click for a possible
    double-click (measured 0.54 s, 1.45 s, 1.45 s hiding APAC, LATAM, EMEA). `plot()` now
    toggles on `plotly_legendclick` at once (about 30 ms); double-click on one entry isolates
    it. Tab switches, range changes and the dialog measured 30-95 ms, so no redraw rework.
  - (5) chartCard's click filter now skips `details` (and inputs): both Framework
    "Quarters" toggles open their table only.
  - Found while testing: a window resize clamped Plotly's padded autorange on every bar
    chart, which turned autorange off, cut the end bars in half and lit Reset. The clamp now
    applies only to a range the user set (`autorange === false`).
- Checked: header against NFLX.js (last price `2026-12-04` 57.98) and manifest.generated
  (07:51:56Z = 11:51 PM PST); region legend: APAC, LATAM, EMEA hidden leaves "UCAN" with
  2023Q4 $3.93B (kpis revenue_ucan 3,930,557,000), all shown "Total" $8.83B; double-click UCAN
  isolates, again shows all; Reset on the four Valuation charts (y kept), in the dialog, one
  button per card after a range change; zoom past an end / out past the data / Reset; resize
  leaves charts unzoomed; Quarters toggles; hosted build (`--no-private`) header and hover;
  console clean on all 9 tabs in light and dark; screenshots light, dark, dialog and ~390 px.
  171 tests pass, ruff clean.
- Left: (2) term pop-ups (click/tap glossary, Lue chose the layout) is the next piece.

## 2026-12-04: Mac setup: iCloud breaks the editable install (`v0.3`)

- Seen (Lue's Mac): `uv run terminal` -> `ModuleNotFoundError: No module named 'terminal'`
  with the repo in `~/Documents`. `ls -lO` showed `terminal.pth` flagged `hidden` and an
  iCloud conflict copy `terminal 2.pth` (`hidden,compressed,dataless`): Python 3.13 on
  macOS skips hidden `.pth` files, so `src/` was never on the path.
- Fix given: fresh clone into `~/code` (outside iCloud), `uv sync`, check the flag,
  `chflags nohidden` if needed. 08-mac-setup.md now clones into `~/code` and explains why.

## 2026-12-04: Mac migration guide (`v0.3`)

- Asked (Lue): a complete guide to move to a Mac: setup commands, OpenCode settings, and a
  prompt to continue in a fresh session.
- Done: `docs/project/08-mac-setup.md` (what the clone carries and what it does not, tool
  install, clone, `uv sync`, environment variables, local data, OpenCode providers, the
  fresh-session prompt); listed in docs/project/README. OpenCode project settings
  (`.opencode/`) were already committed; provider logins and sessions are per machine.

## 2026-12-04: investment framework committed (`v0.3`)

- Asked (Lue): commit the investment framework to the private repo, renamed (the file
  was `intevestment_framework.md`, a typo), so it is available on the Mac.
- Done: renamed to `investment_framework.md`, removed from `.gitignore`, committed on
  `v0.3`. 01 and docs/project/README updated. The site export reads only the database
  and `site/static/`, so the file never reaches the hosted copy.

## 2026-12-04: docs audit (`v0.3`)

- Asked (Lue): are all docs up to date?
- Found and fixed: README status line (still said `main` = `v0.2`); 03 had no entry for
  the hosting / nightly job or the site redesign (two sections added); 05 header date
  note. Grepped docs for removed features (spread rule, organic revenue, consensus, data
  notes, gaps, price path, old share and cost charts, the Overview Treasury chart): the
  remaining mentions are about the engine and CLI, which keep them, or dated history
  (07's "Seen" example, 03's Phase 3 entry).

## 2026-12-04: `main` = `v0.3` (`b188c5f`)

- Asked (Lue): push `v0.3`, move `main` to it, and publish by hand.
- Done: `main` fast-forwarded `41b2e2b..b188c5f` (5 commits, no force). Lue starts the
  publish: Actions > Nightly site > Run workflow (the workflow pushes `publisher`;
  Cloudflare deploys from it).

## 2026-12-04: Operations hovers readable; region total (`v0.3`)

- Asked (Lue): the region hover is unreadable (what is 0001065...?); show the total when
  all regions are on, only the selected ones otherwise.
- Answer: 0001065280-26-000034 is the SEC accession number of the source filing (the 2025
  10-K); "year-to-date difference" means Q4 = fiscal year minus nine months.
- Done (decision 80): Operations hovers are "name $value" (memberships "%{y}M"); Revenue by
  region has no per-bar hover, one hidden "total" trace carries the sum of the visible
  regions, renamed and recomputed on each legend click by `syncStackTotal()`; `plot()` takes
  an optional `onDraw(el)` callback (needed for `el.on`).
- Checked: 2023Q4 hover "Total $8.83B" (3.931 + 2.784 + 1.156 + 0.963), only APAC "APAC
  $0.96B", LATAM + APAC "$2.12B", back to "Total" with all on; console clean.

## 2026-12-04: Operations tab moved after Financials (`v0.3`)

- Asked (Lue): Operations is about business quality, so read it right after Financials.
- Done: `TABS` order Overview, Financials, Operations, Valuation, ...; the sections in
  `index.html` and the tab table in 02 follow. (A hover change for the Operations charts was
  started and reverted: Lue's screenshot was of the live site, built before today's hover
  work reached it.)
- Checked: tab bar order in the browser; Operations draws its 6 charts; console clean.

## 2026-12-04: Operations: source note removed; the content charts explained (`v0.3`)

- Asked (Lue): remove the "Read from each 10-Q and 10-K's own XBRL ..." note; what do the
  content charts (spend vs amortization, cash spend / amortization, obligations) show?
- Done: the note is gone from `renderOperations()` (hovers still name each filing).
- Explained with the data: cash paid for content vs amortization (expense) per year,
  2019 1.59x ($14.6B vs $9.2B) ... 2023 0.93x (strikes) ... 2025 1.08x ($17.7B vs
  $16.4B), the reason FCF trails net income (the failing FCF / net income gate); content
  obligations $25.2B at 2026Q3 ($3.9B current + $1.7B non-current on the balance sheet,
  $19.6B not yet on it), up from $20.9B a year earlier.

## 2026-12-04: Company: website set, consensus estimates removed (`v0.3`)

- Asked (Lue): website = https://ir.netflix.net/ir-overview/profile/default.aspx; drop the
  Consensus estimates section; the rest is fine.
- Done (decision 79): `profile.website` in `companies/NFLX/company.yaml`; the estimates
  card removed from `renderCompany()`; the export drops `company.estimates` (position view
  still gets it). README and 02 updated.
- Checked: Company shows Profile (website link, new tab, noopener), Piotroski, Insider
  trades, News; no "Consensus"; export company keys profile, insiders, news; console clean.
  171 tests, ruff and format clean.

## 2026-12-04: `main` = `v0.3` (`41b2e2b`)

- Asked (Lue): push `v0.3` and make `main` the same.
- Done: `v0.3` was already on GitHub; `main` fast-forwarded `33fd0df..41b2e2b` (18 commits,
  no force, nothing on `main` of its own). The nightly job publishes it at 04:59 UTC, or
  now via Actions > Nightly site > Run workflow. 03 branch table updated.

## 2026-12-04: Technicals consolidated (`v0.3`)

- Asked (Lue): trend/momentum, buy zone and the price chart are most useful; RSI, MACD, ATR
  useful (how to use ATR?); levels, earnings reactions, drawdowns less so; gaps doubtful.
  Lue approved the proposed layout and dropping gaps.
- Done (`app.js`, `export.py`, decision 78): `renderTechnicals()` rewritten: four tiles with
  hover detail, the price chart (shorter subtitle), RSI / MACD / ATR in one row, closed
  Reference (levels, earnings reactions, drawdowns); gaps table and timing note gone. The
  export drops technicals `gaps` and `statement`; `test_site` now asserts the report-only
  keys (technicals and framework) stay out of the site.
- Checked: tiles "Down on all 3" (death cross 2025-12-05), "RSI 36.4 · MACD above signal",
  "Inside · top $70.90 · reached 58 of 251 days", "ATR $1.93 · 3.3% of price", the same
  values the old cards showed; indicators 370px each in one row; Reference holds 8 levels,
  13 earnings reactions, 5 drawdowns; `terminal technicals NFLX` still writes the map with
  gaps; console clean. 171 tests, ruff and format clean.

## 2026-12-04: Technicals: two intro notes removed (`v0.3`)

- Asked (Lue): delete the "Technicals are a supplement only (framework 7.3) ..." statement
  and the "Daily bars to ..., split-adjusted ... Settings in config/framework.yaml" note.
- Done (`app.js`): both gone from `renderTechnicals()`; the Range control stays at the top.
  The statement is still in the engine and the technical-map report (`terminal technicals`).
- Checked: neither text on the tab; Range 1M-5Y and the four charts draw; console clean.

## 2026-12-04: data-audit lists off the site (`v0.3`)

- Asked (Lue): are the "Data notes" (6 not verified, 5 manual KPIs) needed?
- Answer: no; they are bookkeeping about the data (restated cost lines, a 2017Q4 tax fact
  left out, the WBD fee's estimated 19% tax rate; letter-reported FCF used as a cross-check
  that matches to the million), and verification is internal since decision 58.
- Done (decision 77): the section is gone from Framework; the export drops
  `not_verified` and `manual_kpis` with `spread` (`SITE_FRAMEWORK_DROP`). The CLI, report,
  DATA_NOTES and 05 keep them; the fee tax rate stays an open input (05 §A).
- Checked: export framework keys price, price_date, owner_years, gates, buybacks, trend,
  tripwires, premises, decisions; Framework shows the gates, owner EPS and buybacks cards
  only; 171 tests, ruff clean; console clean.

## 2026-12-04: Framework buybacks: price paid vs share price (`v0.3`)

- Asked (Lue): the purple bars and blue line of the buybacks chart are hard to read.
- Done (decision 76): one-axis chart: daily share price (grey) and per-quarter average price
  paid (violet dots at the quarter's middle, size by dollars spent, details in the hover);
  range control, 5Y default; quarter table closed below.
- Checked: 2026Q3 $4.80B / 63.9M shares = $75.05 (dot and hover); 2026Q2 $89.06 for $4.71B;
  2025Q4 $110.13 for $2.08B; dots sit on that quarter's price range; console clean.

## 2026-12-04: "Organic revenue" gate removed (`v0.3`)

- Asked (Lue): what is "n/a Organic revenue"; doesn't Netflix grow organically?
- Answer: it was a placeholder gate in `metrics/framework.py` with no formula, limit or
  data, n/a for every company; Netflix's growth is organic. The only useful "organic"
  refinement for NFLX is F/X-neutral growth, which is shareholder-letter text.
- Done (decision 75): the placeholder is deleted; six gates remain (4 pass, 2 fail).
- Checked: export and Framework show the six gates, tile "4 / 6 pass"; `terminal check
  NFLX` 1047 pass, 0 fail, 99 flags; 171 tests, ruff and format clean; console clean.

## 2026-12-04: Framework owner EPS as a bridge chart (`v0.3`)

- Asked (Lue): why owner EPS shows only FY2025 and FY2026; how would people know what it
  is, without much text.
- Answer: `framework_view` builds `owner_years` only for the Scenarios base years; the full
  annual history is in the series the Financials owner-EPS chart uses.
- Done (decision 74): the table is replaced by a waterfall chart card ("Owner EPS FYxxxx",
  year selector through the card's range control, so the dialog has it too): reported EPS
  -> one-offs -> owner EPS -> stock pay after tax -> owner EPS after SBC; subtitle "What a
  shareholder actually earns per share"; quarters closed below.
- Checked against the data file: FY2025 $2.53 / +$0.00 / $2.53 / -$0.07 / $2.46; FY2022
  $1.00 (0.995) / +$0.00 / $1.00 / -$0.13 / $0.87; FY2017 $0.13 (0.125) / +$0.00 / $0.13 /
  -$0.08 / $0.04. The lead's earlier remark that FY2022 had a one-off ($0.99 -> $1.00) was
  wrong (a rounding artefact in the check); the one-offs step is <= $0.003 in every full
  year. Console clean.

## 2026-12-04: quality-gate limits set; where each gate comes from (`v0.3`)

- Asked (Lue): where the seven quality gates come from and whether they are valuable.
- Answered: rules and limits in `config/framework.yaml` quality_gates (from the brief and
  the framework: Phase 1 liquidity, Phase 3 quality and moat evidence); values from the SEC
  filings TTM to 2026Q3 (clean = WBD fee excluded) and Tiingo for liquidity. Valuable: SBC %
  of FCF, FCF / net income (its fail is structural: content cash ahead of amortization),
  return on capital, net debt / operating income, buybacks % of FCF; low value for NFLX:
  liquidity ($2.63B a day vs $20M); organic revenue never computed. Display changes
  (liquidity only when failing, hide organic revenue, plain names) offered, not chosen.
- Done (decision 73): Lue chose the lead's suggested limits: return on capital >= 15%, net
  debt / operating income <= 2.5x, buybacks <= 100% of clean FCF. 05 §A item closed.
  `test_gates_report_values` now asserts the verdicts and keeps a null-limit "report" case.
- Checked: gates now 4 pass (SBC 6.3%, return on capital 35.8%, liquidity, net debt
  0.45x), 2 fail (FCF / NI 0.69, buybacks 150%: $12,861.3M / ($11,375.1M - $2,800M fee)),
  1 n/a; `terminal check NFLX` 1047 pass, 0 fail, 99 flags. 171 tests, ruff and format clean.

## 2026-12-04: Framework as a scorecard; spread rule off the site (`v0.3`)

- Asked (Lue): Framework has the old Scenarios problem (too much text); how to make owner
  EPS, gates, buybacks and tripwires clear; delete the spread rule (Valuation has the
  Treasury comparison). Lue approved the proposed layout.
- Done (`app.js`, `export.py`, decision 72): `renderFramework()` rewritten: scorecard tiles,
  gate rows with the basis as the row's hover (`GATE_TEXT`), owner EPS by year plus closed
  quarters, buyback chart (violet bars) with a closed table, decision-layer cards only when
  filled, closed "Data notes". The export drops `framework.spread` (CLI and report keep it).
- Checked: tiles "2 / 7 pass" (1 fail · 3 no limit · 1 n/a), "Slowing" revenue YoY 17.6% ->
  11.8% (tripwire A met, 5.8 points vs 5), owner EPS FY2025 $2.53 / $2.46 after SBC,
  buybacks last 4 quarters $12.86B (= the Financials TTM buybacks $12,861.3M) and diluted
  shares -3.3% (= the diluted-shares chart); FY2026 row shows "—" and "2026Q4 pending";
  closed sections hold 7 quarters, 12 buyback rows, 6 + 5 data notes; all tabs draw;
  console clean. 171 tests, ruff and format clean.

## 2026-12-04: Scenarios: price-path chart removed; "Your scenario" tile (`v0.3`)

- Asked (Lue): delete the price-path chart (only estimates), though the chart showed your
  scenario next to the cases; Lue chose the lead's proposal: no chart, a fourth tile.
- Done: chart and its code removed; `renderScenarios()` computes your scenario first and
  shows it as a fourth tile (`.tile.mine`, dashed violet border) with the same three lines,
  plus "Bought at $X, N years" when those differ from the heading; the calculator keeps EPS
  in N years, price then, max price (its Return moved into the tile). Decision 71 amended.
- Checked: default tile = Base (+19.7%, 18.4%, 20x); exit 15x gives +13.0% and outputs
  $7.13 / $106.95 / $53.17; buy $50 at 15x gives +16.4% with the "Bought at $50.00, 5
  years" line; Reset restores; no chart left outside Details; console clean.

## 2026-12-04: Scenarios tiles trimmed (`v0.3`)

- Asked (Lue): drop the year-5 price from the tiles, keep each case's exit P/E and EPS
  growth; delete the needed-growth line and the "your estimates" note.
- Done: tiles show return a year, "EPS growth x% / yr" ((FY2031 / FY2026 owner EPS)^(1/5)
  - 1) and "Exit P/E"; the two lines are gone. Checked: Bear 12.7%, Base 18.4%, Bull 22.2%,
  equal to the engine's breakdown in Details; console clean.

## 2026-12-04: Scenarios rebuilt around "what return if I buy today?" (`v0.3`)

- Asked (Lue): the tab has too much text to use; its purpose is the possible return if
  buying now, so bear/base/bull plus a place for one's own numbers. Lue approved the layout
  and a collapsed Details section for the rest.
- Done (`app.js`, `styles.css`, decision 71): `renderScenarios()` rewritten: answer card
  with three tiles and the needed-growth line; "Price path to FY2031" chart; "Your
  scenario" calculator (`myCase`, session only, Reset); `scenarioDetails()` (collapsed;
  charts resized on open with `Plotly.Plots.resize`). The what-if inputs and `state.sens`
  removed (old URLs with `sens=` are ignored). New CSS: `.tiles`, `.tile`, `.fields`,
  `.field`, `details.details`.
- Checked at $57.98 (2026-12-04): tiles Bear +11.6% ($5.57 × 18x = $100.26), Base +19.7%
  ($7.13 × 20x = $142.60), Bull +23.6% ($8.35 × 20x = $167.00), equal to the engine's
  decomposed totals in Details; needed growth 13.7%/yr from FY2026 $3.07 at 20x; max price
  for 15% $70.90; calculator at exit 15x gives $106.95, +13.0%/yr, max $53.17 (all checked
  by hand); Details charts full width when opened; console clean. 171 tests, ruff clean.

## 2026-12-04: Financials: costs note removed; one diluted-shares chart (`v0.3`)

- Asked (Lue): delete the Costs card's small text; two share counts are confusing, which
  one matters for an investor?
- Done: the note is gone (the gap stays documented in DATA_NOTES). `sharesCard()` removed;
  `diluted_shares` is a `FIN` entry again ("Diluted shares (weighted average)", teal, YoY +
  CAGR), because it is the per-share denominator and includes dilution; the cover-page count
  stays in market cap only. Decision 69 amended; README and 02 updated.
- Checked: 14 charts; diluted shares latest 4,195.1M, CAGR 1Y -3.3% ... 10Y -0.4%; Costs
  card has no note; console clean. 171 tests, ruff clean.

## 2026-12-04: YoY lines: axis fits normal years, off-scale points marked (`v0.3`)

- Asked (Lue): the YoY line on FCF (all views) and buybacks looks broken, likely because
  Netflix was not FCF-positive before 2022; log scale, hide, or what?
- Found (data file): TTM FCF is zero or negative in 21 of 44 periods, so YoY is blank there
  (correct); from a tiny positive base YoY reaches +2,559% (TTM FCF 2023Q2), +10,419%
  (quarterly 2023Q2), buybacks +1,811% (TTM 2024Q1), which set the axis.
- Done (`app.js`, decision 70): `yoyScale()` (two-sided quartile fence) fits the YoY axis
  to the normal values; off-scale points run to the edge with a triangle marker
  (`cliponaxis: false`) and the hover shows the real value "(off scale)"; a one-line note
  under the band where the line has gaps; the expand dialog clears it like the band.
- Checked at 10Y: FCF YoY axis -155% to 422% (was up to 2,559%), triangles at 2023Q2 and
  2023Q3, hover "YoY +2,559.0% (off scale)"; buybacks axis -49% to 135%, three triangles;
  Revenue and SBC unchanged (no outlier, no note); dialog shows one band and one note, none
  for Revenue; console clean. 171 tests, ruff clean.

## 2026-12-04: Financials: distinct bar colours; share and cost charts merged (`v0.3`)

- Asked (Lue): SBC and buybacks bars share the YoY line's colour; grey bars are hard to
  read; what is the difference between the two share counts; combine total costs with
  costs by type.
- Done (`app.js`, `styles.css`, decision 69): `--violet` and `--teal` in both themes; SBC,
  buybacks, dividends violet; "& SBC" toggle views green and violet. `sharesCard()`: both
  share counts as lines, a note explaining them, CAGR on diluted shares. `costsCard()`: the
  four cost lines stacked, the derived total as a tick with YoY in the hover, CAGR on the
  total, a note on the 2015-2019 gap. The unused "stack" option of `multiCard()` removed;
  its palette's grey is violet. DATA_NOTES: the gap's 11 quarters and range.
- Checked: 14 Financials charts; 2026Q3 TTM parts $24,526.8M + $3,616.5M + $3,890.8M +
  $2,135.6M = $34,169.8M = the total (hover "Total 34,170 · YoY +11.2%"); 2015-2019 gaps
  from the data file (-$127.9M 2019Q4 to +$80.8M 2015Q4, total derived as revenue -
  operating income); diluted 4,195.1M vs cover page 4,106.3M shares (TTM view, latest);
  light and dark screenshots; console clean. 171 tests, ruff clean.

## 2026-12-04: chart hover: crosshair, exact day, solid labels; date shift fixed (`v0.3`)

- Asked (Lue): hovering a date is hard to read and the vertical line is not smooth or
  elegant; Qualtrim (looked at in Lue's logged-in session: canvas charts, a solid black
  tooltip with the full date, a dot, no line) feels smoother. Lue chose step 1 (retune
  Plotly) over a canvas library for now.
- Done (`app.js`, decision 68): `layout()` defaults to `hovermode: "x"` with solid labels
  (panel colour, muted border) and an opaque plot area in the panel colour; `plot()` adds
  `DATE_CROSSHAIR` to date x axes (1px solid muted spike, snapped to the hovered point,
  `hoverformat` "%a, %b %-d, %Y"); charts' own xaxis settings still win. Date fix: `plot()`
  passes Date x values (traces, shapes, annotations) as UTC wall-clock text (`plotDate`);
  `parseAxisDate` reads zone-free text as UTC and `clampRange` writes it back the same way.
- Checked: the 2024-03-04 close $61.58 / open $62.16 (data file) showed as "Sun, Mar 3,
  2024" before the fix and "Mon, Mar 4, 2024" after; P/E, the yield-vs-Treasury chart and
  Technicals hover with the exact day; Financials (category axis) unchanged apart from the
  label style; panning past the end clamps to 2025-12-04..2026-12-04; light and dark
  screenshots; console clean. 171 tests, ruff clean.
- Left: Lue tries it; step 2 (Lightweight Charts for daily charts) only if still not smooth.

## 2026-12-04: Overview price chart: CAGR band instead of the range line (`v0.3`)

- Asked (Lue): drop the price card's line ("-3.71% from 2021-12-03 · CAGR -0.8% · daily
  closes, split-adjusted") and show the 1Y/2Y/3Y/5Y/10Y CAGR band like the other charts.
- Done (`app.js`): the band is split into `cagrBand(spans)` (the markup, unchanged) and two
  span sources: `metricCagrSpans(metric)` (the Financials rule, unchanged) and
  `priceCagrSpans(px)`: the latest close against the last close on or before the same date
  N years back (`minusMonths`), on the full history, so the card's range does not move it.
  Tooltips name both dates and closes. The price card has no sub line now; `rangeChange()`,
  used only by it, is removed.
- Checked against the data (close $57.98 on 2026-12-04): 1Y vs $103.22 (2025-12-04)
  -43.83%; 2Y vs $91.106 -20.23%; 3Y vs $45.39 +8.50%; 5Y vs $60.213 (2021-12-03, the 4th
  was a Saturday) -0.75%; 10Y vs $12.081 (2016-12-02) +16.98%. Same in the card and the
  dialog; Financials bands unchanged (12 cards); console clean.

## 2026-12-04: Overview: 10-year Treasury chart removed (`v0.3`)

- Asked (Lue): the Overview's separate 10-year Treasury chart is not needed; Valuation's
  "SBC-adjusted FCF yield vs 10-year Treasury" is enough. (Lue also thought that chart
  showed a 5-year yield: it is DGS10, every one of 2,927 points equals FRED DGS10 on the
  same day, e.g. 0.52% on 2020-08-04; it opens on the 5Y range.)
- Done: the `ov:treasury` card is gone from `renderOverview()`; the Metrics panel keeps the
  10-year Treasury and yield-minus-Treasury rows. The export's raw `treasury` series, read
  only by that card, is no longer written (`export.py`; site 2.0 MB to 1.9 MB). Valuation,
  Framework and Scenarios use their own Treasury fields, unchanged. 02 and README updated.
- Verified: site build; 171 tests; ruff and format clean; in the browser Overview has the
  price chart and Metrics only, Valuation's spread chart still draws both lines (5Y: 1,255
  points, last Treasury 5.08%), every tab draws and the console is clean.

## 2026-12-04: nightly hosted-site job on GitHub Actions, from `main` (`v0.3`)

- Asked (Lue): the site must update every night from `main` with the PC off.
- Inventory (by the lead; both free agents hit their usage limits): secrets are only
  `TIINGO_API_KEY` and `SEC_USER_AGENT` (environment, `config.py:69`, `tiingo.py:28`); all
  inputs that shape the site are committed (`companies/NFLX/*.yaml`, `config/framework.yaml`);
  git-ignored and rebuildable: `data/terminal.db` (18 MB), `data/cache/` (170 MB, SEC
  archives 159 MB); not needed: `portfolio/` (no Position on the hosted copy) and
  `data/technical/` (the MarketWatch check returns nothing without the CSVs). `update` never
  ran `fetch`/`build`: new quarters needed a manual `fetch --refresh` on the PC.
- Done: `.github/workflows/nightly.yml` (decision 67): 04:59 UTC and by hand; checks out
  `main` and `publisher` alone into `data/publish`; Actions cache for the database and
  downloads (rolling key, a miss rebuilds); per company `fetch --refresh` + `build`, then
  `update`, `publish`; `TZ=America/Los_Angeles` so dates are Pacific; a failing check still
  publishes and marks the run failed. New test
  `test_ci_checkout_of_publisher_passes_the_guard` (a depth-1 single-branch clone passes
  `ensure_clone` and publishes). Docs: 02, 04 (GitHub job and Lue's setup), 05, decision 67.
- Verified: 171 tests, ruff clean, workflow YAML parses. Not verified: any run on GitHub
  (Linux runner, network access to SEC / Tiingo / FRED, cache round trip); the first manual
  run is the test.
- Then: Lue added the two secrets; `main` fast-forwarded to `af9bf2f`; Lue ran it by hand:
  run #1 green in 3m 38s (a full rebuild with no cache). Live site checked by the lead:
  manifest generated 2026-12-05 03:58 UTC, 2,999 prices to 2026-12-04 (close $57.98),
  P/FCF 20.93x on 2026Q3 (same as the PC build), `position` null, `robots.txt` and
  `X-Robots-Tag: noindex, nofollow` served. Its one warning (Node 20 actions) fixed on
  `v0.3`: `actions/checkout@v7`, `actions/cache/*@v6`, `astral-sh/setup-uv@v10.4.2` (no
  floating major tag), all node24, same inputs.
- Lue disabled the Windows task `ResearchTerminalNightly` (state Disabled); GitHub is now the
  only publisher.
- Left: confirm tonight's scheduled run restores the cache.

## 2026-12-04: release 0.2: `main` = `v0.2`, development moves to `v0.3`

- Asked (Lue): push everything on `v0.2`, make `main` the same as `v0.2`, keep `v0.1` and
  `v0.2`, new work on `v0.3`; version branches are development branches and the hosted site
  should follow `main`.
- Done: pushed `v0.2` (23 commits); `main` fast-forwarded on GitHub `d1eb3c0..a7dbf46` (no
  force, no merge commit; `main` had nothing of its own); `v0.3` branched from `main` and
  pushed. Docs: 01 (version scheme: older version branches are kept), 03 (branch table,
  release step), 04 (git workflow), README, docs/project/README, 05 (cloud nightly from
  `main`).
- Left: the nightly job off the PC, from `main` (05 §B). Until it exists the Windows task
  publishes whatever is checked out locally (`v0.3` now).

## 2026-12-04: published copy carries no personal identity (`v0.2`)

- Asked (Lue): anyone may open the hosted site, but nothing may reveal Lue's name, email or
  other private information; the framework and views on stocks are fine. Repo is private.
- Audit of the 8 served files in `data/publish/` (by explore): no name, email, local path,
  API key or SEC contact string; `position` null; no lots, holdings, cash or wash sales.
  Only the `publisher` commit carried Lue's name and email.
- Done: `publish.py` commits as `IDENTITY` (`terminal-publish`,
  `terminal-publish@users.noreply.invalid`), author and committer, set through the commit's
  environment (it outranks git config and any `GIT_AUTHOR_*`). A head commit under another
  identity is re-made even with no file change, so the next `terminal publish` replaces the
  old commit. New test `test_published_commit_carries_no_personal_identity`. Decision 66
  amended; 04 Publishing notes it. Written by the lead (the coder hit its usage limit).
- Verified: 170 tests, ruff and format clean. Not run against GitHub: the next nightly (or a
  manual `uv run terminal publish`) does the real replacement.
- Not changed (Lue did not choose them): `framework.decisions` would be published once
  `terminal decide` is used; `price_source` says "Tiingo (personal use only; do not
  publish)" on the hosted copy.

## 2026-12-04: Hosted copy for Lue: `--no-private`, `terminal publish`, nightly task (`v0.2`)

- Asked: open the site from anywhere through a link, no login, updated daily at 11:59 PM
  Eastern; not shared with others. Leave the Position tab out; deploy through a private
  GitHub repo and Cloudflare Pages (Lue's choices). Decision 66, replaces 55.
- Done: `export_site(..., private=False)` / `terminal site --no-private` keeps prices and
  Technicals and drops `position`; any build that leaves the PC writes `robots.txt` and a
  Cloudflare `_headers` noindex file (a private build into the same folder removes them);
  the manifest gains `private`. New `site/publish.py` and `terminal publish`: build into
  `data/publish/` (must be a git clone, checked before building), commit as the single
  commit (amend), force-push. Direct `site(...)` calls in `update`, `dashboard` and `run`
  now pass the new option (Typer options called directly are truthy `OptionInfo` objects).
  `scripts/nightly.ps1` runs update then publish into `data/logs/nightly.log`; Windows task
  `ResearchTerminalNightly` registered: daily 8:59 PM Pacific, wake to run, start when
  available. Position tab message names both flags. Docs: 01 (Tiingo rule), 02, 03, 04
  (commands, nightly task, Publishing setup), 05.
- Verified: 168 tests (new `test_no_private_mode_keeps_prices_drops_position`,
  `tests/test_publish.py` against a local bare repo: one commit after two runs, no-change
  run only pushes), ruff and format. Real build with `--no-private`: 2,999 prices,
  technicals present, position null, robots/_headers present; the normal `data/site` build
  still has position and no robots/_headers. Hosted build in the browser: all nine tabs
  render, console clean, Position shows the message. `terminal publish` on a non-clone
  exits 1 and writes nothing. Task shows Ready, next run 2026-12-04 8:59 PM.
- Changed the same day (Lue): no second repo. The site goes to an orphan branch
  `publisher` of this private repo. `publish.py` pushes only `HEAD:refs/heads/publisher`
  and `ensure_clone` refuses a clone that is not on `publisher` or whose `publisher` shares
  history with any other branch (a first version only checked for a root commit; the new
  test showed a branch cut from a one-commit `main` passes that). `data\publish` set up:
  local clone, origin = the GitHub remote, orphan `publisher`, `core.autocrlf false`. A
  build into it stages exactly 8 files: index.html, app.js, styles.css, plotly.min.js,
  data/NFLX.js, data/manifest.js, robots.txt, _headers. Nothing pushed yet. 169 tests.
- Left (Lue, see 05): `uv run terminal publish` once (first push), connect Cloudflare Pages
  to the repo with production branch `publisher`, Preview branches: None. Not tested: a
  real push to GitHub, Cloudflare serving `_headers`, wake from sleep.

## 2026-12-04: Spiky valuation charts use a log axis (`v0.2`)

- Asked: the P/FCF (TTM) card's early ~2,000x points squash the 10Y/All chart (05 §B);
  replace the quartile-fence clip with a log y-axis when a window is spiky, so nothing is
  hidden.
- Done (`app.js`): `isSpiky(vals)` replaces `clipRange`. Needs 8+ sorted values, all
  positive; fence q3 + 3 IQR (q1/q3 at `floor(n*0.25)` / `floor(n*0.75)`); spiky when the
  peak is more than `SPIKE_RATIO` 1.2x the largest value inside the fence (otherwise
  linear as before; P/E 10Y's peak is 1.10x, so it stays linear). A quartile-fence clip
  was built first and replaced the same day when Lue chose log. Spiky cards set `yaxis.type = "log"` and autorange; ticks are 1-2-5
  multiples with thousands separators (`20x`, `100x`, `1,000x`), no minor labels. The sub
  line appends ` · log scale`; the expanded dialog shows it too. No fixed range, margin
  override or clip annotation. Median shape and real-value hover text stay the same.
  Decision 65.
- Before/after (rendered y ranges): linear P/FCF 5Y `[-80.6, 1940.5]` and 10Y/All
  `[-90.9, 2137.1]`; now log autorange with every point visible (data spans
  20.5x-1,839x and 20.5x-2,025.7x). P/E 10Y stayed linear `[-5.1, 398.9]`; P/S and
  EV/EBITDA stayed linear on every range (max 14.3x / 78.1x). P/FCF 1Y/3Y stayed linear
  (max 48.8x / 76.6x).
- Spike data (export): 136 trading days above the 10Y fence, 131 above the old 407x range
  top, from 2021-01-20 to 2022-10-19; max 2,025.7x on 2021-11-17, basis 2021Q3 with TTM FCF
  $151.25M. First date basis 2020Q3, TTM FCF $645.47M; last date basis 2022Q2, TTM FCF
  $160.21M. The spike is real: tiny positive TTM FCF, not a bad multiple. Lead spot-check:
  quarterly FCF (operating cash flow - capex) 2020Q4 -286.0M + 2021Q1 696.3M + 2021Q2
  -174.0M + 2021Q3 -84.9M = 151.25M; market cap $306.39B / 151.25M = 2,025.7x.
- Verified: site build; 169 tests; ruff; all nine tabs console clean. Four cards ×
  1Y/3Y/5Y/10Y/All: P/FCF is log at 5Y/10Y/All and linear at 1Y/3Y; P/E, P/S and EV/EBITDA
  are linear everywhere. P/FCF 10Y card and dialog both show ` · log scale`; log ticks are
  20x, 50x, 100x, 200x, 500x, 1,000x, 2,000x; hover 2021-11-17 `2025.7x`/2021Q3 and
  2026-12-04 `20.9x`/2026Q3. Median 57.9x renders at y=532.5 in the card (between 50x
  y=538.4 and 100x y=508.5) and y=498.8 in the dialog (between y=511.7 and y=448.7),
  matching the log interpolation. A real Reset zoom click restores the full x range and
  keeps log y; near-start and near-end zooms keep y; a theme re-render resets zoom cleanly.
  Light/dark card/dialog screenshots: `data/screens/pfcf_10y_*.png`.
- Left: double-click could not be exercised with the browser tool (no chart ref; a
  synthetic dblclick did not reset Plotly); Reset zoom is verified. No other follow-up:
  05 §B's log option is done.

## 2026-12-04: OpenCode agents rebalanced: less on Opus (`v0.2`)

- Asked: Opus was doing too much; keep it on what needs judgment, move the rest to
  DeepSeek, and give Hy4 Flash a job.
- Done: `lead.md` (Opus medium) now keeps only intent, design decisions, the no-invented-
  numbers line, the accept gate (diff, spot-check, checklist, commit) and escalations. It
  reads coder's report instead of redoing the checks, and re-checks itself only when a
  report looks off or a commit changes a number on the site. `coder.md` (DeepSeek high) now
  runs the full loop (site build, pytest, ruff, browser checks), drafts the docs and must
  paste real output rather than "all pass". `.opencode/opencode.jsonc` overrides the
  built-in `explore` to `opencode/hy4-flash-free#high`; without it explore inherited Opus.
- Left: confirm DeepSeek can read screenshots in OpenCode; if DeepSeek is rate-limited,
  switch `coder.md` to hy4 by hand for the duration.

## 2026-12-04: every chart opens the expand dialog (`v0.2`)

- Asked: make the Technicals, Framework, Scenarios and Position charts open the large dialog
  like the other tabs (05 §B). First real task run with the lead / coder agents: the coder
  wrote it, the lead reviewed the diff and checked it in the browser.
- Done (`app.js`): `chartCard` / `expandChart` gained `specRange()` (a spec's range is its
  own per-chart range, a shared `range: {get, set}`, or none with `ranges: []`), a title
  that may be a function of the range, and an optional card chart `height`. Migrated:
  Technicals price (560px), RSI, MACD, ATR; Framework spread and buybacks (table as
  `after`); Scenarios sensitivity heatmap (IRR / entry toggle kept), IRR by exit multiple,
  projected owner EPS; Position look-through. Technicals windowing moved into
  `techWindow()` and the price chart into `techPriceTraces` / `techPriceShapes` /
  `drawTechPrice`, all computed from the draw's range, because the dialog keeps the old spec
  across a re-render. `plot()` sizes the legend by `el.closest("#expand")` instead of
  height. `styles.css`: an empty dialog range group is hidden (it showed as a dot by ✕).
  Decision 64.
- Verified in the browser: every chart card on all nine tabs opens the dialog and draws
  (no chart left outside a card that expands); Technicals dialog 6M moves the tab Range, card
  title, levels table and URL, 3Y switches candles to a line, the tab Range moves the dialog
  title; zoom and Reset zoom in the dialog; legend 15px in the dialog, 12px in the 560px
  card; the sensitivity dialog follows the entry-price toggle; screenshots light and dark;
  console clean. 165 tests, ruff clean.
- Not checked on real data: the Position look-through and the projected-EPS chart (this
  export has no `portfolio/` files and no driver paths); the coder checked both with
  injected data in the page only.

## 2026-12-04: OpenCode agents: Opus lead, DeepSeek coder, Opus reviewer (`v0.2`)

- Asked: stop switching models by hand in OpenCode; Opus should plan, pick tasks and manage,
  DeepSeek should do the coding, and Claude reviews or steps in when DeepSeek is stuck.
- Done: `.opencode/opencode.jsonc` sets `default_agent: lead`. `.opencode/agents/lead.md`
  (primary, `claude-agent/opus#medium`) plans, briefs and checks the coder, runs tests,
  updates docs and commits. `coder.md` (subagent, `opencode/deepseek-v4.1-flash-free#high`)
  implements one task and reports, no commit. `reviewer.md` (subagent, Opus medium, edits
  denied) reviews the diff against 07-code-guidelines. AGENTS.md still loads for every agent.
- Left: try it on a real task; switch to the cheaper layout (DeepSeek primary, Opus only as
  reviewer) if Opus usage is still high.

## 2026-12-04: 1Y/2Y/3Y/5Y/10Y CAGR under each Financials chart (`v0.2`)

- Asked: in Financials, under each chart's legend ("blue bar, yellow line"), show the growth
  rate as a CAGR — 3-year, 1-year and so on — green when it goes up, red when down. Follow-up:
  add the 2-year value too.
- Done: `cagrRow()` in `app.js` builds one line, `1Y CAGR +14.7%  2Y CAGR +15.0%  3Y CAGR
  +15.0%  5Y CAGR +11.7%  10Y CAGR +19.8%`, placed right under the legend and above the
  card's note.
  `addCagrRow()` is called from `barWithGrowth()` and from the two-metric toggle cards, so
  every single-metric statement chart has it: Revenue, EBITDA, operating income, net income,
  diluted EPS, owner EPS, FCF, SBC, buybacks, diluted and cover-page shares, total costs.
  The comparison is the latest period against the same period N years back (Q3 vs Q3, TTM vs
  TTM, FY vs FY), always on the full series, so the card's range does not move it. The
  formula is the site's existing `cagr()` — `(end/start)^(1/N) − 1`, only with both ends
  positive, else "—" with the reason on hover; an N the series does not reach is left out
  (buybacks shows only 1Y/2Y/3Y because the earlier periods have no value). Every value's
  tooltip names the two periods and the unrounded rate, needed because Revenue 2Y (+15.03%)
  and 3Y (+14.95%) both read +15.0%. Colors use the existing `.up`/`.down`; `.cagr` is a new
  rule in `styles.css`. Multi-metric cards (cash vs debt, costs, margins) and Dividends (no
  period value) have no row; the FCF and owner-EPS toggle cards use their primary metric.
  Exclude switches are applied first, so the row matches the bars. `expandChart()` now
  clears the previous row before redrawing, because the dialog reuses one plot area and a
  chart with no row would otherwise inherit the last one's.
- Follow-up asked: in the expanded chart the figures sat small at the bottom left and the
  grey "1Y CAGR" text was hard to read in either theme. The row is now a growth band: one
  cell per span, label above value, equal columns, a hairline above; the same markup in the
  card and the dialog, with the type scale growing there (labels 11.5 → 13px, values 16 →
  20px). Labels use a new `--soft` ink (#3d4653 light, #b7c1cf dark) instead of `--muted`.
  The Plotly legend above the band is sized from the chart's own height (12px in a card,
  15px in the dialog), so the key and the band read as one block in both places.
- Checked against the data: revenue TTM 2026Q3 $49,734.6M vs 2025Q3 = +14.65%, vs 2024Q3 =
  +15.03%, vs 2023Q3 = +14.95%, vs 2021Q3 = +11.68%, vs 2016Q3 = +19.79%; annual FY2026 1Y
  +15.9%, 2Y +15.8%; quarterly view 1Y +11.8%, 2Y +14.5%; diluted shares −3.3% / −2.1% at
  1Y/2Y and red; FCF 10Y shows "—" because 2016Q3 FCF was −$1.22B; with the WBD fee excluded,
  net income 1Y falls 41.6% → 19.8% and EPS 44.4% → 22.4% while revenue does not move.
- Verified in the browser: all 16 Financials cards (a full band where the history reaches, no
  clipped labels down to the 460px card), the TTM/annual/quarterly views, the FCF and
  owner-EPS modes, the expanded dialog (band present and larger, one band after a range
  change, no stale band when opening Dividends or Margins next), dark and light theme,
  console clean on all nine tabs. 165 tests, ruff clean.
- Left: CAGR is not on the Valuation, Overview or Operations charts (not asked).

## 2026-12-04: zoom changes dates only, clamped to the data (`v0.2`)

- Asked: on the Overview price chart, a drag selects any 2D box, so a zoom can land on a
  y band with no data. Zoom should select a start and end date; dragging stays, but a zoom
  must not show an empty window.
- Done: `plot()` locks every y axis (`fixedrange`), so drag, wheel and pan only set x.
  `xExtent()` reads the data's own x extent (dates as ms, categories as index positions,
  numbers as values) and `constrainZoom()` clamps to it on `plotly_relayout`: a window
  panned past an edge keeps its width and stops at the end, and zooming out past both ends
  shows the full extent. Date ranges written back by Plotly are local wall-clock text, so
  `parseAxisDate` reads them with `new Date()`. The y axis stays at the range the chart
  opened with; `autorange: true` is set on every plot so a chart reused in the expanded
  dialog refits when its range buttons change.
- Verified in the browser: drag in an empty upper band zooms 2023-06 → 2024-09 with y
  unchanged; shift-drag pans to 2021-12 → 2026-12 (width kept, clamped at the data end);
  a hard wheel-out from the full view stays at the full extent; reset and double-click
  restore the opening view; a category-axis Revenue drag stays inside the 21 quarters; the
  expanded Treasury chart refits y when switched 5Y → 1Y; the clipped P/E axis keeps its
  range. No console errors. 165 tests, ruff clean.

## 2026-12-04: per-chart ranges, click to expand, header trimmed (`v0.2`)

- Asked (Financials first, then Overview): delete the growth sentence under the revenue
  chart; drop "click for values and provenance"; make the blue bar / yellow line legible;
  remove the global range bar; move Quarterly/TTM/Annual onto the tab row; give every chart
  its own range; clicking a chart should open it large. Header: drop change and CAGR.
- Done: `chartCard` in `app.js` owns a compact range dropdown (1D…All, 1Y minimum for
  insiders) and remembers the choice in `chartRanges`; clicking it opens `#expand`, a
  near-full-screen dialog with the same chart and range buttons. `rangeGrowth` and the
  provenance dialog/table are gone. Financial bars are named (e.g. "Revenue") with a
  "YoY %" line in the legend; hover is closest-series only; the card `title` tooltip is
  gone. The view toggle sits at the right of the tab row; `#range` is removed. Header is
  name + last close. Migrated: Overview, Financials, Valuation, Company, Operations.
  Technicals keeps its own range; its charts and Framework/Scenarios/Position do not
  expand yet (05 B). Every re-render from a control goes through `refresh()`, so a failed
  render is logged instead of becoming an unhandled rejection.
- Verified in the browser: 16 Financials cards, 5 Valuation, 6 Operations, 1 Company;
  Revenue 1Y shows 4 quarters; the modal opens, changes range and updates the card; no
  console errors on any tab. 165 tests, ruff clean.

## 2026-12-04: header date dropped; footer format simplified (`v0.2`)

- Asked: remove "updated on 2026-12-04" from the header (the footer already dates the
  export), and change the footer to "Data exported <ts>.  Filings: SEC XBRL. Treasury:
  FRED DGS10. Prices: Tiingo".
- Done: header keeps only name, price, range change and CAGR; footer drops "by terminal
  site" and the Tiingo licence note, keeping the provider name (derived from
  `price_source`; "Prices: none" when there are no prices).

## 2026-12-04: header: no check badge, company name without the ticker (`v0.2`)

- Asked: move "✓ Checks pass · 99 flags" to internal data (not shown); show "Netflix, Inc."
  without "(NFLX)" because the company picker already shows NFLX.
- Done: badge element and render code removed; `checks` (run id, status, fails, flags,
  held) removed from the site export — the checks still run and still blank a failing
  value on the charts, and the held reason stays on the value; theme button keeps its
  right edge via `margin-left: auto`. Header name is `D.name` only. Decision 59.

## 2026-12-04: header says "updated on <date>" (`v0.2`)

- Asked: replace "close 2026-12-04" in the header with "updated on 2026-12-04". Done in
  `renderHeader`; the date is still the latest close's date.

## 2026-12-04: Financials tab: Exclude switch aligned with the other tabs (`v0.2`)

- Asked: the WBD switch sits lower on Financials than on Overview. Cause: `.adj` had
  `margin-top: 12px`, Overview overrode it inline, Financials did not (and added 12 px on
  the grid). Done: `.adj` now owns `margin: 0 0 16px`, the Overview inline override and
  the Financials grid margin are gone. Measured: Overview, Financials and Valuation all
  put the switch at top 173.3 px, height 51.5 px, with a 16 px gap below.

## 2026-12-04: Financials tab: explanatory paragraph removed (`v0.2`)

- Asked (first of a list of Financials fixes): the note "TTM, as reported. Per-share TTM =
  sum of … Click a chart for its values and provenance" is too much text; delete it.
  Done: `renderFinancials` no longer renders the paragraph (the view and exclusion state
  are still visible in the global controls and the Exclude switch). No other change.

## 2026-12-04: Reset zoom code cleaned up to the guidelines; rules for every model (`v0.2`)

- Asked: clean up the Reset zoom code, and make every model follow the code guidelines.
- Code (`app.js` `plot()`, `styles.css`): the opening view now comes from the layout we
  pass (fixed range or autorange), not Plotly's private `_fullLayout`; per-chart state
  lives in a `WeakMap`, not on the chart div; "zoomed" is computed from the current
  `el.layout` after every relayout, not set and cleared by event order;
  `doubleClick: "reset"` makes double-click match the button; the button sits in its own
  24 px strip above the plot (no longer covers line peaks or the Valuation clip note);
  promise errors are logged; the double wrap call is gone (one stated precondition, warns
  if broken).
- Verified in the browser: an idle click does nothing; zoom then reset and zoom then
  double-click both restore the range; the RSI chart (fixed 0-100) keeps 0-100 under both;
  chart click still opens provenance, button click does not; re-rendering while zoomed
  starts unzoomed; 38 charts, 38 buttons across the tabs; no console errors or warnings;
  screenshots in dark and light themes.
- Rules: `AGENTS.md` and `CLAUDE.md` were out of sync (CLAUDE.md, read by Claude Code,
  lacked rule 5). Both now say the rules apply to every model and tool, and rule 5 requires
  the ticked 07 checklist in the final message. New `tests/test_agent_rules.py` fails if
  the two files differ or stop pointing to 07.

## 2026-12-04: code review of the Reset zoom feature; code guidelines added (`v0.2`)

- Asked: review the Reset zoom code (bd016f8, 67c53fd) and add guidelines if quality is
  lacking. Verdict: works and sits in the right place (one change in `plot()`), but it
  reads Plotly private state (`_fullLayout`), hangs expando properties on chart divs,
  sets its "zoomed" flag by event order, draws the pill over the plot area (covers line
  peaks; would cover the Valuation "axis clipped" note), double-click and the button
  reset to different views on a clipped axis, and the first version guessed at the
  Plotly 3 event API. No code changed yet.
- Done: `docs/project/07-code-guidelines.md` (rules, each with the case that prompted
  it, and a review checklist); linked from the README table and AGENTS.md rule 5.
- Left: refactor the Reset zoom code to the guidelines if Lue wants (see 05).

## 2026-12-04: a Reset zoom button on every chart (`v0.2`)

- Asked: Plotly's "Double-click to zoom back out" tip is easy to miss. Done: the tip is off
  (`showTips: false`); every chart shows a small "⤢ Reset zoom" button in its top-right
  corner at all times (it is a no-op until the chart is zoomed, then it restores the view
  the chart opened with, keeping a clipped axis's clip) and stops the click reaching the
  card (the provenance dialog). All 38 charts across the tabs are wrapped the same way;
  old charts keep working after a redraw.
- Tests: 164 pass, ruff clean; browser: zoom shows the button, reset restores the range,
  chart click still opens provenance, no console errors on any tab.

## 2026-12-04: checks, verification and reconciliation made internal (`v0.2`)

- Asked: do not display the Qualtrim reconciliation, nor the Checks and Verify tabs; they
  stay local and are still run. Done: card and both tabs removed; the export drops check
  rows, verification data and the reconciliation (keeps the verdict and held values; site
  data 2.3 -> 2.0 MB); header badge kept, not clickable (tooltip points to `terminal
  check`); an old link to a removed tab opens Overview. Engine, `terminal check` /
  `verify` and reports unchanged. Root README updated (also its stale 1:05 PM schedule).
  Decision 58.
- Tests: 164 pass (test_site now asserts the internal data is not exported).

## 2026-12-04: WBD fee excluded from net income and EPS too (`v0.2`)

- Asked: P/E did not move with the switch. Cause: the item's `exclude_from` did not list
  net income or EPS. Lue approved adding them (adjustments.yaml).
- Done: `net_income`, `eps_diluted` in `exclude_from`; engine adjusts filed EPS by the
  after-tax amount per diluted share (`_apply_eps`); owner EPS now starts from the as-filed
  net income / EPS so the fee is not removed twice. Decision 57.
- Results at $57.98, TTM to 2026Q3, fee excluded: EPS $3.46 -> $2.93 (= owner EPS), P/E
  16.8x -> 19.8x, net margin 29.7% -> 25.1%, net income $14.77B -> $12.50B; P/S 4.8x and
  owner EPS unchanged. `terminal check NFLX`: 1047 pass, 0 fail, 99 flags, the report
  identical to the run before the change except the run id. Framework / Scenarios use
  clean FCF and owner EPS only, so they do not change.
- Tests: 164 pass; `test_adjustments` updated for the new setting (it pinned "net income
  not excluded"), new assertions in `test_adjustment_switches` (no double removal).

## 2026-12-04: Exclude switch on the Overview tab too (`v0.2`)

- Asked: show the switch on Overview (the first tab), not only from Financials on. Done:
  the same panel tops Overview; one shared setting, so the Metrics card, Financials and
  Valuation all follow it. Checked in the browser (FCF yield 4.78% -> 3.60% at $57.98).

## 2026-12-04: Exclude switches replace As reported / Clean (`v0.2`)

- Asked: "clean" differs per company, so the global toggle is confusing. Mockups of a
  panel in the tabs (A) and a top-bar dropdown (B) shown; Lue chose A, simplified to
  "WBD termination fee [ ] exclude", all off by default.
- Done: build stores a view per adjustment (`x:<id>`); export ships as-reported series and
  multiples plus each item's effect (series and valuation bases); `clean.*` series and
  the clean history/snapshot are no longer exported (site data 3.2 -> 2.3 MB). Site: the
  As reported / Clean toggle is gone; switches on Financials and Valuation; Overview
  metrics follow the switches; YoY and multiples recomputed in the browser. adjustments.yaml
  gained a `label` (display name only). Decision 56.
- Verified: with nothing excluded the browser's multiples reproduce the engine's daily
  history (30,221 values; largest gap is the export's 6-decimal rounding of a near-zero
  FCF yield) and the snapshot exactly. With the fee excluded: TTM FCF $11.38B -> $8.58B,
  P/FCF 20.9x -> 27.8x at $57.98, 2026Q1 FCF $2.29B; net income unchanged (the item does
  not list net income in `exclude_from`).
- Caught on the way: owner EPS lost its one-off removal in the reported view after the
  first build change; two Phase 3 tests failed; fixed (every view gets every adjustment;
  the view decides which apply to excluded lines).
- Tests: 164 pass (new tests/test_adjustment_switches.py), ruff clean. `terminal check
  NFLX`: 1047 pass, 0 fail, 99 flags.

## 2026-12-04: site cleanup, per-share switch removed (`v0.2`)

- Explained the toggles to Lue: As reported / Clean (one-time items in adjustments.yaml;
  only the $2.8B WBD fee, which today changes FCF and the FCF yields only) and per-share a / b.
- Asked: keep As reported / Clean, remove the per-share box. Done: switch removed from
  `index.html` / `app.js`; the export no longer writes the `ttm_b` series (the Qualtrim
  reconciliation card still shows both conventions; CLI `--convention b` unchanged).
  Financials note states the convention. Decision 54.
- Price freshness: the daily task was never installed, so prices were a day old; Lue ran
  `terminal update` (close 2026-12-04 $57.98). Lue: no Windows task, the job goes on the
  host later (decision 55; 04 "Daily update" now says by hand, about 3:00 PM Pacific).
- Tests: 161 pass, ruff clean.

## 2026-12-04: 2Y and 3Y ranges (`v0.2`)

- Asked: add 2Y and 3Y to the Technicals ranges and to the global range bar.
- Done: global bar is now 1D 1W 1M 6M YTD 1Y 2Y 3Y 5Y 10Y All (`metrics/growth.py`,
  `app.js`); Technicals 1M 6M 1Y 2Y 3Y 5Y (`metrics/technicals.py`). Swing-point width
  (`pivot_bars`, config/framework.yaml) 2Y 7 and 3Y 8 sessions each side, chosen between
  1Y's 5 and 5Y's 10; change in config if wanted. 3Y draws a close line like 5Y (about
  750 candles is too dense). A config `pivot_bars` that omits a range now keeps the
  default for it. Checked both tabs in the browser, no console errors.
- Tests: 161 pass, ruff clean.

## 2026-12-04: source filings audit; decision layer deferred (`v0.2`)

- Lue pushed the branch layout and deleted the leftover `claude/framework-gaps` on GitHub.
- Asked: are the original SEC filings kept, or only Claude-made .md files? Found: the
  originals are kept. `data/cache/sec/archives/1065280/` holds 42 10-K / 10-K/A / 10-Q
  filings (2017-01 to 2026-10) and 42 8-Ks, each with SEC's primary .htm (inline XBRL),
  the XBRL instance .xml, FilingSummary and R pages, byte for byte as SEC served them
  (`sec/client.py` writes the response body; each file has a `.meta.json` with URL, fetch
  time and size; all 1,185 sizes match). SEC filings are HTML, not PDF. The only .md files
  in `data/` are our own check reports and exports. No filing is rewritten by an AI.
- The debt ladder is not blocked: the archived 10-K tags per-note principal and rate
  (05 C item 9).
- Lue: the focus is the data visualization site; the decision inputs move to 05 A
  "Deferred: the decision layer".

## 2026-12-04: framework file git-ignored (`v0.2`)

- Asked: add `intevestment_framework.md` to `.gitignore` (personal framework).
- Done: `/intevestment_framework.md` in `.gitignore`; it was never committed on any branch,
  so no history to clean. Docs 01 and README say "git-ignored". Committed on `v0.2` only
  (`main` / `v0.1` get it at the next release).

## 2026-12-04: branch cleanup to versions (`main`, `v0.1`, `v0.2`)

- Asked: keep only `main` and `v0.1`, both holding everything; then branch `v0.2` from
  `main` for development; repeat later for v0.3, v0.4...
- Done locally: checked every local and remote branch is an ancestor of
  `claude/framework-gaps` (all were: the phases were stacked in one line); fast-forwarded
  `main` to it (no merge commit); created `v0.1` at the same commit; deleted the local
  `claude/*` branches; created `v0.2` from `main`. Rules updated: AGENTS.md, CLAUDE.md,
  01 (working rules), 03 (branches), 04 (git workflow, release steps).
- For Lue to run (pushing is Lue's):
  `git push origin main v0.1 v0.2`, then
  `git push origin --delete claude/phase-0-1-nflx claude/phase-2-dashboard claude/phase-3-judgment claude/static-site claude/phase-4-valuation claude/phase-5-breadth claude/phase-6-verification`
  (the docs, technicals and framework-gaps branches were never pushed).

## 2026-12-04: framework gaps (branch `claude/framework-gaps`, local)

- Asked: exit multiples by hand (bear 18 / base 20 / bull 22); where the 8% comes from;
  adopt the Nov 14 gate; owner EPS with and without SBC side by side using the filed tax
  rate; sensitivity grid; quick wins.
- Done: see 03 "Framework gaps". Along the way the new tax concepts exposed a mis-tag in
  Netflix's 2017 10-K (Q4 income tax tagged as the $79.1M Tax Act charge); two checks
  failed, raw facts and the 10-K text were shown to Lue, who chose a company.yaml
  exclusion (decision 52). The test fixture gained four tax concepts, copied unchanged
  from the same SEC response (fixture README).
- Tests: 161 pass, ruff clean. `terminal check NFLX`: 1047 pass, 0 fail, 99 flags.
- Left: Lue's review and the inputs in 05 A (after-SBC scenario basis, fixed vs floating
  lines, NFLX tripwires); debt maturity ladder.

## 2026-12-04: auto-build site and map; Qualtrim browser test (branch `claude/technicals`)

- Asked: open Qualtrim NFLX Insights in the in-app browser (Lue logged in) and expand the
  Revenue chart; then build the site and the technical map automatically.
- Done: Qualtrim reachable on Lue's subscription; Revenue chart expanded (click tool fails
  on this display; in-page `el.click()` works). Method written in 04-operations.
  `terminal run` now ends with the technical map and the site (even when a check fails;
  failing values are held back); `terminal update` writes the map for each company before
  its site export.
- Note: `run NFLX` writes the site for NFLX only (as `update NFLX` already did); with more
  companies, run `terminal site` for all of them.

## 2026-12-04: Technicals tab and framework gap review (branch `claude/technicals`, local)

- Asked: (1) a Technicals tab with 1M / 6M / 1Y / 5Y charts per framework 7.3, from the
  MarketWatch CSVs in `data/technical/`, and whether new daily bars can be pulled from
  MarketWatch agentically; (2) what else the site is missing against the framework.
- Done:
  - `prices` stores high / low / volume (rebuilt from the Tiingo cache, 0 network calls).
  - `metrics/technicals.py`: moving averages 20/50/100/200, Wilder RSI 14 and ATR 14, MACD
    12/26/9, trend state, 50/200 cross, gaps and fills, swing-point support/resistance with
    evidence, volume by price, buy zone from the Phase 4 engine (+ tranche gates) with
    expiry at the next earnings release, zone reach over a year, largest drawdowns,
    earnings reactions. Settings in `config/framework.yaml` `technicals`.
  - Technicals tab (own range control) and `terminal technicals NFLX`, which writes
    `data/reports/NFLX-Technical-Map-Dec04-2026.md`.
  - `prices/marketwatch.py` + check `verify_prices_marketwatch`: Tiingo vs MarketWatch over
    1992 sessions: prices agree except 5 sub-cent rounding cases and 3 real 2019
    disagreements; one holiday placeholder row; volume within 0.5% on 1934 sessions.
  - Daily data: Tiingo stays the source. MarketWatch is not fetched automatically (terms;
    brief rule 5), not by the terminal and not by an agent in the browser.
  - Gap review: 25 items in 05 section C, each marked "buildable now" or "needs Lue".
  - Two existing tests read files without `encoding="utf-8"` and failed on this PC (GBK
    locale) before any change; fixed.
- Tests: 143 pass, ruff clean. `terminal check NFLX`: 930 pass, 0 fail, 99 flags (94 before
  + 5 new MarketWatch flags).
- Left: Lue's review; timing rules inside the zone; which gap items to build next.

## 2026-12-04: handoff docs (branch `claude/project-handoff-docs`, local)

- Asked: a complete, detailed document set so a fresh model can pick up the work from it
  alone; update it after every piece of work; work locally first, Lue pushes.
- Done: `docs/project/` (this folder: README plus 01 to 06); `CLAUDE.md` and `AGENTS.md`
  at the repo root pointing any assistant here; README status line refreshed. Committed in Lue's local repo
  on `claude/project-handoff-docs`, stacked on `claude/phase-6-verification`. Not pushed.
- Also asked the same day, then paused by Lue: the Technicals tab and the framework gap
  review (notes kept in 05, section C).

## 2026-12-04: Phase 6 verification (PR #7, `claude/phase-6-verification`)

- Asked: a verification phase (agentic Qualtrim check in Lue's Chrome, other sources);
  a local archive of 10 years of filings and earnings reports; Qualtrim's operating
  numbers built from the filings.
- Done: Qualtrim Insights read in Lue's browser (values stored in
  `companies/NFLX/crosscheck/qualtrim-2026-12-04.yaml`); filing archive; operating KPIs
  from XBRL; `terminal verify`; Operations and Verify tabs. 0 fails (details in 03).
- Left: Lue's review; price and Treasury cross-checks on the PC; parsing the letters.

## 2026-12-04: Phase 5 breadth (PR #6)

- Insiders, profile, news, estimates, position card, tax lots, wash sales, portfolio view,
  report generator. Left: Lue's private inputs (05, A).

## 2026-12-04: Phase 4 valuation (PR #5)

- Scenarios, IRR grid, entry / trim / sell lines, reverse DCF, stress, Scenarios tab.
  Left: Nov 10 driver paths and probabilities, two spec rounding questions (05, A).

## 2026-12-04: static site (PR #4)

- Streamlit replaced by a static HTML/CSS/JS + Plotly site; Lue signed off; Streamlit
  removed.

## 2026-12-04: Phase 3 judgment (PR #3)

- Owner EPS, quality gates, spread rule, buybacks, tripwires, decisions, not-verified
  list. Left: Lue's inputs (05, A).

## 2026-12-04: Phase 2 dashboard (PR #2)

- Tiingo prices, DGS10, ranges, growth, valuation multiples, daily update. Approved by
  Lue after a live run.

## 2026-12-04: Phases 0 and 1 (PR #1)

- Fact store, SEC client, normalization, checks, golden tests, CLI. 431 checks pass; 20
  golden quarters match.
