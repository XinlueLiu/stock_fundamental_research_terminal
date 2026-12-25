# 05. Open items

What is left, as of 2026-12-20 (v0.10). Move an item to `06-worklog.md` when it is done.

**Company review, 2026-12-20 (all 29 companies).** Every company's Operations and Financials
tabs were reviewed and the fixes committed on `v0.9` (per-company entries in `06-worklog.md`).
The questions the review raised for Lue and the shared site issues it left open are together
in section E.

**Mac rerun, 2026-12-20 (all 29 companies, on `46ec02e`).** `terminal run <T> --refresh`
(fresh companyfacts, filings, archive), `verify`, prices refreshed, `check`, site and gap
report. Every company: **0 check fails, 0 verify fails**. So every "rerun on the Mac" /
"run / check / verify" instruction below is done and confirmed clean, including AVGO's
owner EPS (decision 208: no `differs` line), the Dec 14 Qualtrim reruns (AMZN, MLM, SNPS,
QCOM, AXON, AVGO, META), TCEHY's FCF fails (decision 162), QCOM's two tax-rate fails, and
the first runs of INTC, GFL, CEG and AXON. TSM's market cap, EV and multiples fill at
2026Q3. ROAD 2023Q4 and 2024Q4 D&A stay blank by decision 216 (round ten is closed).
CNSWF's flags are 9 restatements (later reports revise earlier typed figures; the latest
is used) and 15 Qualtrim cross-check lines (no history before 2024, FCF definition), no
action. The per-company bullets below still carry their old rerun wording; prune them as
each company is reviewed. Still blank by design or waiting on input: CNSWF stock pay
(not typed) and scenarios.

**FRED refuses GitHub's runners (403) since 2026-12-19.** The Mac still gets 200. Lue added
the `FRED_API_KEY` repository secret (2026-12-20); with it set, `treasury` and the exchange
rates use FRED's API instead of the keyless CSV (06, 2026-12-20). Both fixes reach the
nightly when they reach `main`; then confirm one run fetches DGS10 and the five exchange
rates. If the API is refused too, the fallback is Treasury.gov for the yield and the
Federal Reserve's H.10 download for the rates.

## A. Waiting on Lue (inputs; never back-solved, reported as flags until they arrive)

Phase 3 (judgment):
- Q4 2026 consensus EPS snapshot (with source and date) → FY2026 owner EPS golden 3.07.
- Tax rate for the $161M layoff charge; the Brazil charge (period and amount); how to
  treat the real-estate item; which period/basis the spec's FCF / net income 0.75-0.79x
  uses.
- NFLX tripwires and premises for `thesis.yaml`; the Nov 10 / Nov 22 decision prices for
  `decisions.yaml` if they should be logged.
- The WBD fee tax rate is [C, est] 0.19: settle from the 10-K income-tax note.

Phase 4 (valuation):
- NFLX's cases come from `scripts/nflx_dec2026.py` (decision 293) and are entered as 2031 EPS,
  so the terminal's own driver projection stays unchecked (one pending golden value).

Phase 5 (breadth, private):
- `thesis.yaml`: position (doubt mode, 4% cap, deadline Q1 2027 print), tranches,
  debates (4, all resolvable by Q1 2027), checkpoints.
- `portfolio/lots.yaml` (NFLX lots) and `portfolio/portfolio.yaml`.
- `estimates.yaml` consensus snapshots (FY27 revenue $57.0B then $56.6B in the spec).
- Tier caps in `config/framework.yaml` (`position.tier_caps`, all null; the framework says
  Tier 1 10-12%, Tier 2 6-8%, Tier 3 sleeve 10-15%: Lue to confirm before they are set).

Phase 6 (verification):
- Run `terminal archive NFLX` and `terminal verify NFLX` on the PC (verification is
  internal since decision 58: results in the terminal and `data/reports/`, not on the site).

Dashboard gaps (decisions 200-204 and 209-215, Dec 14). Round ten (decision 215, waiting
on a Mac run): ROAD's FY2023 and FY2024 annual D&A now left out whole (round nine's
first-filed figure was the same wrong one); the Mac block finds which concept carries the
release's $79.1M and $92.9M. Round eight (Mac run, Dec 14, on
01613ca): all 29 companies 0 fails (BAM 2024Q1 EPS passes on the half-year less Q2, decision
213; ROAD's first-quarter D&A filled). Blank because the filings do not give the quarter:
D&A for GOOGL (through 2024 and 2025Q4; the FY2025 10-K tags no intangible amortization and
the 2026 10-Qs give 2025Q1-Q3 only, decision 246; the EBITDA card names 2025Q4 intangible
amortization not filed and offers a Build view, decision 247), MSFT (to FY2025), AVGO (FY2020-FY2024),
ISRG (from 2022); BRK-B debt (by segment only). Qualtrim's GOOGL EBITDA is a different
definition (includes other income, depreciation only; decision 246). Left as they are:
CDNS short-term debt where only the revolver is tagged (DATA_NOTES keeps it out); ISRG 2024
dividends (a declared dividend and a noncontrolling-interest payment are tagged). BAM
debt at 2025Q4 and 2026Q3 and common equity from 2025Q4 now typed from the balance sheets
(decision 232); CEG SBC annual from the expense note, 2023+ quarters not filed (decision
231); CNSWF operating income typed as revenue less total expenses (233); TCEHY D&A from
EBITDA (234). Operating
income is blank by design for BAM and BRK-B. BAM net income is NetIncomeLoss ($2,999M Q3
2026) where Qualtrim shows income to common ($2,645M): a definition, not a blank.
Lue's choices, settled Dec 14 (decision 215): SPGI's TTMs across 2026Q3 shown on a mixed
basis, labelled; SAFRY in half years; SAFRY's eight charts built; CNSWF scenarios blank until
Lue pastes research. Typed from reports where stated (never estimated): TCEHY D&A and
operating cash flow, CNSWF operating income and SBC, BN quarters (40-F filer, no
quarterly XBRL; GFL's quarters are typed, decision 235; TSM has no cover shares; ASML's market cap uses diluted shares from
decision 216). Round eleven (decision 216): SAFRY SBC stays blank (net of tax only), ROAD
2023Q4/2024Q4 D&A stays blank (release figure, untagged); SPGI 2026Q3 FCF/SBC stays blank until the
Q2 2027 10-Q restates H1 2026 on continuing operations (decision 217).

Framework gaps / technicals: review the Scenarios, Financials, Framework and Technicals tab
changes. Three 2019 price disagreements between Tiingo and MarketWatch (DATA_NOTES):
settle with a third source if they matter.

### Deferred: the decision layer (Lue, 2026-12-04)

Lue's direction: **the current focus is the data visualization site**; investment decisions
get added later, as their own layer. Do not ask for these inputs or build on them until
Lue reopens them:
- After-SBC scenario numbers. Partly derivable: FY0 owner EPS after SBC comes straight from
  the filings (FY2025 2.457); the FY+5 targets are forecasts, so they need an SBC
  assumption from Lue.
- Fixed vs floating trim / sell-most lines (framework 14.2).
- NFLX tripwires from framework Part 10 into thesis.yaml.
- Timing rules inside the buy zone (framework 7.3).
- The Phase 3 to 5 decision inputs above (thesis, positions, tier caps, probabilities) also
  belong to this layer.


## B. Next work, not started

- **History from 2016, the hard cases (decisions 262, 270; 06)**: SNPS, CDNS, ASML, TSM,
  MSFT, ISRG (FY2016 annual only), AVGO (quarters from Broadcom Limited) and BN (40-F
  years, H1 from half-year 6-Ks) now start in 2016. Left: BRK-B (decision 159: re-presented
  2016 revenue, no 2016 one-offs); CEG (keeps 2023, decision 146, Lue Dec 21); ROAD (IPO
  2018; FY2017 annual only); GFL (IPO 2020, FY2021 restated); BAM (listed Dec 2022); CNSWF,
  SAFRY, TCEHY (typed, not SEC). Follow-ups from the backfill: AVGO 2016 non-GAAP tax rate
  not set (after-tax amortization blank for 2016); MSFT FY2016 one-offs not entered ($1,110M
  impairment and restructuring), so clean = reported that year; MSFT's June 30, 2016 balance
  sheet mixes restated equity with unrestated assets; BN equity before 2023 and 2016 diluted
  shares untagged. Site: an annual-only year has no Quarterly/TTM values.

- **Fresh Qualtrim review (Dec 14, decisions 223-229; DATA_NOTES)**: rerun AMZN, MLM, SNPS,
  QCOM, AXON, AVGO and META on the Mac (build, check, verify) and the gap report. Lue's three
  choices are applied: AMZN 2017Q2 capex filled (228), MLM and SNPS cash and debt as first
  filed (229), META 2015Q4 debt kept at $201M.
- **Foreign listings deep check (Dec 14, decision 218; DATA_NOTES)**: TSM, TCEHY, SAFRY and CNSWF
  match their own filings; (1) GFL's quarterly ledger is typed (decision 235); (2) still
  open: BN's FY2026 (the new parent files under CIK 0002161815 from Dec 2026; its
  quarters through 2026Q3 are typed, decision 249); (3) TSM SBC from the
  cash flow statements (NT$0.1-0.2B a quarter); (4) TCEHY's printed diluted counts (above).
- **Qualtrim review of the Dec 12 additions (Dec 13), on Lue's Mac**: (1) verify ran Dec 13
  (0 fails); its 77 `differs` lines are sorted (DATA_NOTES "Verify on Lue's Mac", decisions
  205-207): AXON reran clean; AVGO's one owner EPS fail (2021Q4) is fixed by decision 208:
  rerun `terminal run AVGO` and verify, expecting 0 fails and no `differs` line; AVGO 2022Q4 diluted EPS is blank by design; open choice for Lue: whether buybacks
  should count shares withheld for employees' taxes, as Qualtrim does (AVGO, MLM);
  (2) unsettled small FCF differences: ISRG 2021Q4-2022Q1, BRK-B 2022Q4, INTC 2020Q4-2021Q4,
  ROAD SBC in three quarters; (3) terminal blanks seen beside Qualtrim, for the gap-report
  work: SPGI 2026Q3 and MLM 2024Q3 cash flow, CEG 2026Q3 and SBC, GFL quarters, TCEHY
  operating cash flow; (4) no reading file for ASML, GFL, TCEHY or SAFRY (Qualtrim's native
  series carry conversion artifacts; DATA_NOTES has the comparison).

- **CNSWF, waiting on Lue and the Mac (Dec 12)**: (1) done Dec 12: six Operations charts
  built in `companies/CNSWF/kpis.yaml` with Lue's OK (tests/test_cnswf_charts.py); no
  tripwire lines, since the research gives no thresholds for these measures; (2) done:
  cases rebuilt Dec 23 (decision 293); (3) owner earnings: whether the
  membership-liability revaluation and the Q3 2025 US$260M Asseco charge come out (the
  releases state no tax on either; adjustments.yaml); (4) run on the Mac Dec 12 (107 pass,
  4 fail, 10 flag; Tiingo has CNSWF in US$): the four EPS fails were net income rounding,
  fixed by decision 160; rerun `run / check CNSWF` and look at the 10 flags; (5) Qualtrim readings stored Dec 13 (`crosscheck/qualtrim-2026-12-13.yaml`; FCF differs by definition, DATA_NOTES); (6) thesis,
  `correlation_group`, decisions; (7) 2023 and earlier are not typed (the history starts in
  2024; older releases can be added the same way if 10-year charts are wanted).
- **TCEHY, on Lue's Mac (Dec 12)**: rerun `terminal run / check TCEHY` (FX from FRED
  DEXCHUS, blocked in the cloud; the tests used a flat rate). Diluted shares are derived
  (attributable profit / diluted EPS), 0.7% above
  Tencent's own weighted diluted count where one is printed (FY2025 9,309.1M vs 9,244M, FY2024
  9,473.4M vs 9,408M, annual results note 6; decision 218), so market cap runs ~0.7% high;
  Lue's call whether to type the printed counts for the years and halves (EPS then no longer
  rebuilds exactly, since Tencent's diluted numerator is lower). The 2024 releases recast
  only the income statement, so 2023 balance-sheet figures are missing. Five Operations
  charts were built Dec 12 (`kpis.yaml`, decision 163). The Dec 13 Qualtrim reading was
  in RMB and has no reading file, as for TSM (DATA_NOTES). T1, T2, T6, T7 are comments
  only (no series for them yet). Decision 162 fixed nine FCF fails; two `quarter_sum`
  flags for 2023 stay: 2023 quarterly
  capex and the FY2023 operating-profit stock pay are not printed in the releases typed.
  - Reviewed Dec 20: operating cash flow and parent cash dividends now fill all 15 quarters,
    and annual buyback payments fill FY2023-25. Quarterly and TTM buybacks stay blank because
    Tencent prints only annual and interim totals, and the Q3 2026 HK$7.032B trade
    consideration is not cash paid. The terminal FCF (operating cash flow less reported
    capex) differs from Tencent's own figure, which also deducts media content and lease
    payments; both are named. (3) stays open: the Q3 2026 filing prints 9,125M weighted
    diluted shares against the derived 9,156.8M, and switching needs the filed numerator.

- **TSM, on Lue's Mac (Dec 12)**: (0) Dec 14, decision 218: market cap from the diluted count
  (the typed 2026Q3 had no cover shares); rerun `run / check TSM` and the gap report, expecting
  market cap, EV and the multiples filled at 2026Q3; (1) companyfacts has no 2025 figures from the 2025 20-F,
  so FY2025 is typed (decision 110); when SEC adds them, the typed year can go (they should
  match); rerun `run / check TSM` and confirm 2025Q4 fills; (1b) SBC is done (Dec 20): typed from the cash-flow adjustment in
  each 6-K, 23 quarters plus FY2025 from the audited 6-K, so FCF less SBC fills as well; (2) the VIS gain's tax (12%) is an estimate until the
  2026 20-F; (3) Q4 revenue mix is the management report's rounded percentages: replace with
  the 20-F note; (4) charts not built: wafer shipments, guidance vs actual, monthly revenue,
  top customers (each needs a source chosen with Lue); (5) no crosscheck file (Qualtrim
  needs Lue's browser); (6) `correlation_group` not set; (7) reviewed Dec 20: SBC now fills
  every quarter and fiscal year; node mix and R&D focus the combined 7nm-and-below share and
  the intensity ratio; the two geography labels read in full. The 13 flags after that run are
  harmless: 3 `quarter_sum` buybacks for FY2021, FY2023 and FY2025 (no quarter-by-quarter
  buybacks tagged in every period) and 10 restatements of typed 2021 prior-year figures.

- **MSFT charts**: isolate server depreciation for a counterfactual FY2023
  four- vs six-year life. The FY27 change concerns buildings, not servers
  (July 29 call, linked in the Dec 22 proposal). Google Cloud / AWS growth
  lines would need explicit scope differences.
- **MSFT data notes**: FY26 OpenAI marks now reconcile to +$4,963M after tax
  ([quarterly evidence](research-audit/MSFT.md)). EBITDA
  quarterly only from FY2025 (Microsoft tags depreciation quarterly from then, decision 95); shares
  repurchased are tagged yearly only (the buyback price chart is sparse); the FY26 Q4
  release identifies a $3.2B Anthropic gain but not its standalone after-tax effect;
  the earnings releases in the archive start mid-2023 (release-based
  series start there); Microsoft Cloud gross margin for FY2024 Q2 is blank (the 10-Q says
  "increased 1 point" with no level).
- **MSFT scenarios**: terminal uses the Dec 24 shared cases (decisions 284, 300: $18.51 trailing
  owner EPS, $30.72 calendar-2031 Base, 25×). Recheck after FY27 Q2 results.
  Open: actual lease migration, capacity economics, gain treatment, PEG basis,
  management scores and the historical report's unresolved $17.06 bridge.
- **Same caution across the portfolio** (Lue, Dec 22: a dollar of return is the same
  everywhere, so be cautious once and equally). Progress:
  (1) Exit multiples: 25× is the ceiling for the steady-record exception in 294.
  SPGI and MSFT moved to 25× (decisions 281, 282); GOOGL and META stay at 22×.
  Exits follow growth, moat and a proven steady record (293–294). Rebuilt so far: TCEHY
  (286), the four hyperscalers (287), the seven chip companies (289–291; Bears republished
  Dec 24, 299), V and SPGI (292), NFLX, CNSWF, AAPL, ISRG, AXON and MA (293), and WM, GFL, MLM,
  VMC and ROAD (298). The Bears of the four, TCEHY, MA, V, CNSWF, ISRG and AXON were republished
  on Dec 24 (300, 301), and BAM, BN, CEG, BRK-B and SAFRY got theirs last (302). GE and SAFRY
  then got all three cases together (304), and CP its first (305). BRK-B got all three again, in two parts (306). CEG (307), BAM and BN (308)
  came last. All 32 companies now have a Bear, Base and Bull under the same rules.
  (2) AI spending: all seven chip companies are done (289 to 291; Bear 299) and compared. AVGO's 2028
  jump ($125B to $226B) is mostly not in TSM's sales, which is left alone because some of those
  chips replace Nvidia's; adding it would lift TSM's Base 1 to 2 points.
  (3) Stakes count only when their profits are outside the earnings valued (294).
  TCEHY credits them after haircuts; GFL has a separate value for each case.
  The four US hyperscalers leave them out.
- **GE and SAFRY** (decision 304), weak points: neither files the split of engine services between
  CFM56 and LEAP (10 points moves Base by about 1.5 points a year); the level of GE's credit-line
  debt limit; what Safran's hedge deposits legally are; whether France's surtax ends after 2027.
  Score the reports' signals after GE's results (about Jan 20, 2027) and Safran's (Feb 9).
- **BRK-B** (decision 306), weak points: 19x equals today's price, but buyers paid 7.6x, 16.7x and 13.4x
  at the three earlier dates checked; cash is counted in full although customers' insurance money helps
  fund it (70 cents a dollar takes Base from 6.4 to 4.6%); OxyChem earns about 2%, not the 6% used for
  new deals. Not worked out: 2026's tariff refunds, the utilities' wind tax credits, Taylor Morrison's
  own filings. Score the report's signals after the Q4 results and the letter (late February 2027), and
  then replace the estimated fourth quarter and today's investments ($313.78 a share).
- **Data check against Qualtrim, company by company** (Lue, Dec 24; decision 309). Lue said go on Dec 24.
  - For each company: explain or fill every blank, on every tab; compare figures; decide on each KPI
    Qualtrim has and we lack. The filing decides, never Qualtrim. Commit after each company.
  - Qualtrim's page data can be read without opening each chart: `/api/insights/<T>/chart-flex/<metric>/quarter`
    and `/api/insights/<T>/kpi-charts-flexible?range=quarter`, fetched from its signed-in page.
  - Trial on GE: its gaps are filled (decision 310): stock pay by year, SG&A, and operating income worked out
    from the filed costs. Its KPIs matched.
    Qualtrim's errors: 2025Q3 revenue ($12,221M against $12,181M filed), two 2023 quarters with GE Vernova.
  - **Progress** (started Dec 24): **done: GE.** Lue asked to pause here; next is BAM or another empty-card company.
    ISRG's notes say its $450M settlement sits in SG&A, but the 10-Q prints it as its own line: fix at its turn. Readings: `companies/<T>/crosscheck/`.
  - Start with the companies that have an empty Financials card: BAM, BN, BRK-B, CEG, CNSWF, GE, GFL,
    GOOGL, ISRG, SAFRY, SNPS, TCEHY.
  - Confirm one transcript site covers all 32, and check Brookfield's figures behind the cases.
- **CEG** (decision 307), weak points: 2029 EPS of $10.26 against the company's $11.40 to $11.90; contract
  prices are not filed; power prices after 2027; whether the loan limit of 3.5 times from 2022 still
  holds. thesis.yaml still has the older price bands. Rescore after the results of about Feb 23, 2027.
- **BAM and BN** (decision 308), weak points: BAM's capital outside the insurer grew 5.7% last year and
  Base needs about 10% a year; the $8.8B of promises has no dates; BN's leftover cash and the prices of
  its parts; loan limits named without numbers. Rescore after BAM's results (about Feb 2, 2027) and BN's
  (mid-February).
- **Home and Scenarios can differ for payout companies:**
  Home shows the framework total (growth, multiple and trailing yield), Scenarios the cash-flow
  return. Companies with a yearly dividend path (now BN and CEG too) match. Offered to Lue, no answer.
- **Hyperscaler cases** (decisions 283, 284): after each earnings report, score the signals
  in the four reports and add a log row: META and MSFT about Jan 27, 2027, GOOGL and AMZN
  about Feb 3. Copy the section, with its log, into any newer report. Weakest inputs: Amazon
  ads at 50%, TPU sales, and META's $50B of AI sales in Bull.
- **Hyperscaler and TCEHY Bears** (decision 300). Survival: MSFT and AMZN yes; GOOGL probably, if no
  more than about $278B of its $711B of later purchases falls due by 2028; TCEHY probably, if its
  bank loans stay in place; META unverified. META's FY2026 10-K (about late January 2027) should date
  $287B of commitments: above about $100B in 2028 its cash runs out. META's Bear rests on the ad
  rebound (-19.7% a year, or -8.0% at the filed 2023-24 pace) and its profit slips 5% in 2031. Its
  Base assumes Reality Labs' loss falls to $15B; at $18.5B Base returns -2.2% instead of -1.3%.
  TCEHY's spending guide comes from a third-party transcript, and about 30 of the 37 points of its
  fall are an assumed equipment build.
- **AVGO scenarios** (decisions 290, 299): score the signals after Q1 FY27 results (about Mar 11,
  2027): AI sales against the $26.0B guide, and whether the $230B for FY28 is repeated (it was not
  repeated in December). Weakest inputs: AI sales after 2028, Bear's 54% chip margin and the
  assumption that half the lease guarantees are paid. At 15% of the four's spending by 2031, Base
  returns 4.4%. Bear exit is now 15×; customers designing their own chips is a separate stress
  test that keeps 12×. Survival: probably, but it is short if profit halves and every guarantee
  is paid (about $16B after its credit line).
- **ASML, SNPS, CDNS, QCOM and INTC scenarios** (decisions 291, 299): score the signals and add a log
  row after results: INTC late January 2027, ASML Jan 27, QCOM about Feb 2–3, CDNS about Feb 16,
  SNPS late February. If the China export bill (S. 6088) is signed, decide whether it enters the
  cases: ASML's Base falls to 5.5% if €7B a year is lost; the bill is unsigned and in no case.
  Weakest inputs: what AI does to design software, ASML's memory sales after 2028, QCOM's
  data-centre margin, INTC's 2027 spending. SNPS's 2026 EPS of $10.46 still has Q4 one-offs
  (about $11.17 without); returns do not use it. Bear exits keep ASML 20×, QCOM 12× and INTC $20
  a share; SNPS and CDNS move to 18×, with AI taking engineers' work or licences as separate
  stress tests at 15×. China falls are their own tests. Approved exceptions: QCOM's Bear falls
  62% against a worst of 50%, because the lost customer worth 22% of sales leaves first; INTC
  falls 32% before depreciation against an ordinary 37%, but its Bear is valued on book (0.9×
  book). Survival: ASML, QCOM and SNPS yes; INTC and CDNS probably. ASML was tested on 2008-09,
  not on 2000-01, its worst, and its short-term customer deposits are not in the sum; INTC needs
  factory spending near $14B a year; CDNS breaks its 3.5× debt-to-EBITDA limit if sales fall 47%.
  Outstanding evidence: Bear does not charge more for QCOM's or CDNS's debt that falls due; loan
  limits are not disclosed for QCOM or SNPS; ASML's prepayment refund terms; INTC's net factory
  spending, 3.6% old-note rate and fitted depreciation delay; SNPS's AI judgment and 2027 mix;
  QCOM's lost-customer size and data-centre margin; CDNS's agent effect. The Dec 24 reports list
  each company's signals and weak points.
- **NFLX, CNSWF, AAPL, ISRG and AXON scenarios** (decisions 293, 301): score the signals in each
  Dec 24 report and add a log row after results. Next dates are carried from the Dec 23 reports, not
  rechecked. Survival: CNSWF, ISRG and AAPL yes; NFLX probably (short if profit fell 87%, as in
  2011-12); AXON doubtful, about $0.5B short in March 2031 unless it borrows again. CNSWF's 15× Bear
  exit is a judgment (12× gives 1.6% a year, 18× gives 10.0%, Dec 22 close), and why its free cash
  flow fell 14% in 2020-22 was not traced. AXON's Bear is sized on Motorola and Tyler.
- **Narrow screens:** long case names squeeze the "Return / yr by exit P/E" chart at 500 px and some
  are cut off (GOOGL Base, CNSWF Bull, NFLX Bear). It reads fine at 1400 px.
- **Visa's filings checked** (Dec 23) for what turned up at Mastercard: no grants; the Singapore tax
  deal ends in September 2028 (about 0.8% of 2031 EPS); separate US merchant suits are class B's
  cost. Cases unchanged; recheck if the deal is renewed or a European claim is sized.
- **MA, V and SPGI scenarios** (decisions 292, 293, 300, 301): score the signals and add a log row after results:
  V about Jan 28, 2027, MA late January, SPGI Feb 9. Weakest input: AI's 5% part of
  SPGI's ratings sales. The routing law, rebates and AI agents are stress tests now, not Bear.
  Survival: all three yes, but SPGI is $0.3B short before its credit line if CME sells its 27%. MA's cash was 81%
  of adjusted profit in nine months; if the full year stays below 88%, recheck Base's 95%. If the
  routing law passes either chamber, decide whether it enters the cases. If terms for Capital IQ are filed, model them.
- **TSM scenarios** (decisions 289, 299): score the signals after Q4 results (about Jan 14, 2027).
  Raise Base if 2027 growth is guided to 30% or more and the long-term target goes up; look
  again at Bear's margin if the 56% gross margin floor is repeated. Weakest inputs: AI as
  three quarters of high performance computing, and asset lives fitted to history. Bear exit
  stays 18×; the old Bear (the four halve spending and never recover) is a separate stress test.
  Survival is yes on a repeat of 2000-01 (profit down 79%). The 9% fall in other sales copies
  2023, and cash builds up unused in every case (about two thirds counted through interest).
- **TCEHY scenarios** (decisions 285, 286, 300): after full-year results (mid to late March 2027),
  score the signals in the Dec 24 report and add a log row. Check the 2027 spending guide,
  the AI loss, contracted computing at Dec 31 and any split of AI depreciation.
- **GOOGL scenarios**: terminal uses the Dec 24 shared cases (decisions 284, 300: $10.82
  trailing owner EPS, $17.02 2031 Base, 22×). Recheck after Q4 results (expected Feb 3, 2027).
  Open: the Q3 call's 2027 spending comments and TPU sales, which rest on one broker.
- **META scenarios, revise after Q4 results** (expected Jan 27, 2027; comparison with the
  original Dec 12 report): (1) the $25B New Mexico penalty (Q3 10-Q, under
  appeal) is a separate stress test, in no case (300). (2) Bull's AI sales, $50B by 2031, are a judgment; replace them
  once Meta gives a figure, and only then add any to Base. (3) The server share is
  undisclosed: 66.2% needs about 57% of the construction in progress added since
  December 2024 to be servers; 45% needs almost none. (4) An FY27 capex guide above
  $210B with no quantified non-ad revenue trips the original report's T3.
- **CDNS** (added Dec 8):
  - One-offs before FY2024 are as reported (as SNPS); Q4 2019 includes a one-time tax
    benefit (net income $659.7M), so owner EPS that quarter is $2.64.
  - Debt excludes the revolver ($150M drawn at Sept 30, 2026, LinesOfCreditCurrent).
  - Amortization blank 2017 Q1-2018 Q2 (the cost-of-revenue line is not tagged then), so
    owner EPS is blank for those quarters.
  - The gate / owner P/E use the TTM base (as SNPS); the report uses FY2027 owner EPS $7.87.
- **SNPS Operations review**: Earlier EDA, product mix and revenue-by-type history would
  need consistent filing vintages or a separate historical series; the current charts
  start at FY2023 Q2. Open: disposition-specific basis markers; FY2026 Q4 owner-EPS
  adjustments under the existing policy; whether the buybacks chart should reflect cash
  paid for the ASR or the delivered-share amount.
- **SNPS**: `scenarios.yaml` FY0 is the filed FY2026 owner EPS $10.464 (10-K filed Dec 17)
  at the Dec 17 close $474.32 (45.3x); the Dec 7 report's FY2031 cases are unchanged (Lue,
  Dec 20; decision 248). The gate and owner P/E use that FY2026 base where the report uses
  FY2027 owner EPS $14.92 (31.8x at $474.32): the engine has one FY0 for both the IRR and
  the gate; a forward base for the gate would be a new field (Lue's call). FY2026 Q4 owner
  EPS has no one-offs entered yet, so FY0 may move. Whether time-based revenue holds any Ansys (its growth stays blocked across
  the acquisition until the 10-K says); Q3 FY2026 buyback price (~$735) reflects the $1B
  ASR's partial delivery until it settles Jan 5, 2027; the `restatements` table's NULL-start
  duplicates are fixed (Dec 12, `restatements_uniq`).
- **AMZN** (added Dec 11, from Lue's Oct 29 valuation audit):
  - Entry price re-based to the Dec 11 close, $252.39 (Lue, Dec 11: the audit's numbers are
    often stale; prices are checked). The audit's $227.80 was not a traded price near its
    date (Oct 29 closed $243.79). Base at 25x is now 12.4% (audit 14.7%). The FY2031 owner
    EPS paths are the audit's, not yet re-checked against the newest guide.
  - The audit's "5% cost of new debt": Amazon issued $13B of 0.75% convertible notes due
    2030 on Dec 4 (8-K; conversion $341.23, capped call to $524.96). Inputs left as written.
  - Tax on one-offs (decision 105): 21% from 2018 is the audit's rate; 35% for 2015-2017 is
    the statutory rate then, chosen by the session. Lue may change either.
  - Owner EPS keeps Amazon's GAAP tax on the rest (decision 103), so Q3 2026 is $1.93 here
    against the audit's $1.99 ((operating income + net interest) x 79%); the TTM base is
    $7.23 against the audit's FY26 $7.82 (Q4 at the guide midpoint).
  - Scenarios: no probabilities (null, no weighted IRR); the audit names no bear / bull.
  - Operating charts (Lue OK'd seven on Dec 11): `companies/AMZN/kpis.yaml`, written in
    the cloud without the filing archive. To confirm locally: the member names
    (`terminal survey AMZN --match Segment`, `--match Member`), that the backlog is tagged
    as plain `RevenueRemainingPerformanceObligation` (no text fallback written: no archive
    to test a pattern on), then `terminal run AMZN` and a look at the Operations tab.
  - Net sales by country (Lue, Dec 11: "Add both"): dropped Dec 14 (decision 230). Amazon
    tags the countries in the 10-K only, full years, and has no rest-of-world member, so the
    quarterly chart was empty. A yearly version would need annual-only KPI series.
  - Qualtrim readings stored (`crosscheck/qualtrim-2026-12-11.yaml`, 19 series, 2020Q3 to
    2026Q3, read from the page's chart data in Lue's Chrome). Run `terminal verify AMZN`
    locally; explain any difference by a definition (DATA_NOTES), never tune. Qualtrim's
    "Revenue by Geography" turned out to be the North America / International segments.
  - Not done yet: tier (null), thesis and tripwires, the local verify run, site tour of the
    AMZN tabs.
- **GOOGL** (from Lue's Nov 22 Phases 1-4 report):
  - Data refresh 2026-12-16: latest filed quarter 2026Q3 (10-Q 0001652044-26-000084,
    2026-10-29); check 661 pass / 0 fail / 38 flag; verify 9 pass / 6 flag / 0 fail.
    Prices to 2026-12-16 ($266.00); DGS10 4.84% (2026-12-15). Audits:
    [business](research-audit/GOOGL.md), [earnings](research-audit/GOOGL-earnings.md).
  - Tax: 21% on equity-securities marks is the report's assumption [L] (decision 106);
    the releases' own after-tax disclosures imply about 22% (TTM owner EPS $10.94 vs
    $10.82; earnings audit).
  - Q4 2026 comes from the FY2026 10-K (about Feb 2027; no filed fourth-quarter
    to-common figure). `owner_eps_full` is blank for 2025Q4 (amortization not tagged), so
    FY2025 and TTM are blank.
  - Verification: 308 values match the first filing, 6 a later filing, 70 predate the
    archive; Qualtrim 2026-12-11 flags buybacks 40/43 (2016Q4, 2025Q2, 2025Q4) and sga
    42/43 (2017Q4); dividends 10/10.
  - Insider data: Form 4 0001193125-26-025268 has a transactionDate 2027-01-25 (XML);
    Porat Form 4 0001193125-26-499945 (filed 2026-12-16) carries transactions back to
    2026-05-01; insider price flag: Arnold 2025-06-30.
  - Forecast basis: closed by decision 280 (Dec 22 cases at 22×; consensus path dropped).
  - Cash + marketable includes restricted SpaceX per the 10-Q (resolved). Pending:
    the Qualtrim segment lines and Cloud margin / backlog in the crosscheck file are
    still comments, to turn into `filing_kpis.<id>` series for verify.
  - Not done: thesis and tripwires (decision layer) and the research's 2025 10-K notes.
- **AAPL** (added Dec 12, cloud, from Lue's Nov 1 Phases 1-4 report; nothing run yet):
  - Run on Lue's Mac: `terminal add AAPL` (keeps the files here), `run`, `onboard`, then fix
    company.yaml until `terminal check AAPL` has 0 fails; `terminal verify AAPL` against
    `crosscheck/qualtrim-2026-12-11.yaml` (9 series, FY2016Q1-FY2026Q4).
  - Operations charts: the eight Lue approved on Dec 12 are in kpis.yaml (members read from
    every 10-Q / 10-K since Q3 FY2017). Confirm locally: `terminal survey AAPL --match
    Product` and `--match Segment`, then `terminal run AAPL` and look at the Operations tab.
    Categories and the Products / Services split start at FY2018Q1 (the Q1 FY2019
    reclassification); earlier figures are on the old basis and are not joined.
  - Exits are settled (decision 293). The cases start from $8.82 (filed FY2026 EPS less the
    disclosed tariff-refund effects); historical owner EPS is still $8.81 from the quarterly
    reconstruction.
  - correlation_group: the report names none (null).
  - Tariff refunds: amounts derived from the cent-rounded EPS effects (decision 108); replace
    if a filing states dollars.
  - Not entered: the TCJA rate-reconciliation lines (FY2018 +$1,515M, FY2020 -$582M, FY2022
    +$542M; no quarter split) and the FY2025 State Aid escrow payout in operating cash flow
    (no quarterly amount stated). Lue to decide whether either is an adjustment.
  - short_term_debt reads term debt only, without commercial paper ($1,997M).
- **BAM** (added Dec 12, cloud, from Lue's Nov 9 Phases 1-4 report; nothing run yet):
  - Run on Lue's Mac: `terminal add BAM`, `run`, `onboard`, then fix company.yaml until
    `terminal check BAM` has 0 fails; `terminal verify BAM` against
    `crosscheck/qualtrim-2026-12-12.yaml` (7 series, 2024Q1-2026Q3; four Qualtrim quarters
    differ from the 10-Qs, listed in the file). Check that revenue reads total revenues
    (Q3 2026 $2,149M) and net income reads the amount to common ($2,645M, not $2,999M), and
    that no facts of the old BAM Ltd (the 25% holder) load for 2024.
  - Operations charts: seven built Dec 12 from the quarterly releases (manual_kpis.yaml).
    Not charted: realized carry (only Q3 2026 states it; 2025 releases give accrued carry
    net of BN), capital deployed (Q1 2026 says "deployed or committed", Q2-Q3 "invested"),
    fee-bearing capital by strategy (supplemental package only), FRE margin (2026 releases
    restate 2025 fee revenues, and their Q3 and nine-month columns disagree). Lue to say if
    any is worth typing from the supplemental packages. No tripwire lines yet (Lue's).
  - 2025 operating cash flow: BAM's filings differ by $7M (9M less Q3 $650M vs H1 $643M);
    excused for 2025Q3 and 2025FY only. Revisit if the FY2026 10-K restates 2025.
  - Scenarios: only the report's base case ($3.39 FY2031) and an ex-carry case ($3.14) are
    entered, at 22x. Bear, history-anchored and management-like FY2031 EPS: Lue to give.
    Probabilities null. Base owner EPS $1.79 is the report's DE-based figure (9M DE per
    share $1.34 + Q4 $0.48 - SBC), not the GAAP owner EPS the engine builds.
  - Returns: the engine adds pre-tax dividends on the owner EPS path (decision 111), so at
    $51.21 and 22x it gives 12.8% and a 15% entry of $46.77; the report's own method
    (after-tax dividends growing 9%) gives 11.0% and $43.26. Lue to say which to show.
  - 22x is the report's exit (the rule gives 25x: no 10-year median, current 28.6x). Lue to
    confirm it as the recorded exception.
  - Oaktree remeasurement gain (Q3 2026): $2.0B after tax is the release's round figure;
    replace with the gain and its tax from the 2026 10-K note. Unrealized carry ($604M in
    Q3 2026) is not entered as a one-off: Lue to decide.
  - Entry $51.21 is the Dec 11 close as Qualtrim showed it; check against Tiingo after
    `terminal run BAM`. Tier 2 and correlation_group `brookfield` (with BN) to confirm.
  - Not done: thesis and the report's tripwires (they read release figures; after the
    charts).
- **META** (added Dec 12, cloud, from Lue's Nov 2 Phases 1-4 report; first run on Lue's Mac
  Dec 12: check 534 pass / 70 fail / 103 flag, verify 6 pass / 25 flag / 0 fail):
  - Rerun on Lue's Mac after the rounding fix and the charts: `terminal run META`, `check`
    (the 70 rounding fails should pass under decision 119; any fail left is not rounding and
    needs a look), `verify` against `crosscheck/qualtrim-2026-12-11.yaml` (now 15 series:
    the 10 from 2016Q1 plus the four segment lines from 2020Q4 and FoA other revenue from
    2022Q1), `survey META --match Segment` and `textscan META 'DAP was'` to confirm the
    members and the text patterns, then the dashboard. Qualtrim's FCF leaves
    finance-lease principal in (Meta's own FCF takes it out); 2025Q4 dividends read $1,338M
    on Qualtrim and $1,328M in companyfacts.
  - Capex vintage (Qualtrim check Dec 12, from Lue's run output): the terminal's 2022Q4 capex
    $8,798M is the FY2022 total as restated in the FY2024 10-K ($31,186M) less the nine months
    as first filed ($22,388M), mixing two vintages (first-filed throughout would be $9,043M);
    2023Q2 is the restated half less the restated Q1. Check after the rerun whether the
    decumulation should take the year and the nine months from the same filing; 2020Q4 and
    2023Q4 look the same.
  - Operations charts (built Dec 12 after Lue's OK; loaded and tested on an empty store):
    segments with the Family of Apps margin; Reality Labs loss; advertising revenue and
    growth with Lue's 15% line; ad impressions vs price per ad (release text from Q1 2022,
    10-Q text before, no fourth quarters 2016-2021); daily active people; capex incl.
    finance leases vs D&A; cash costs / revenue with the 50% A/B line; FCF (Meta's
    definition), SBC and dividends; diluted shares and buybacks; SBC vs headcount; revenue by
    user geography; GAAP vs owner net income. Members read in the FY2021 / FY2023 10-K and
    Q3 2022 / Q3 2026 10-Q XBRL; text patterns tried on ten releases and two 10-Qs. A chart
    whose series find no facts is left off the tab: check on the Mac that all twelve show.
   - The Dec 12 rerun replaces the old A/B cases. The terminal applies Lue's approved 22x;
     the report's 20x dead-anchor exit stays in the comparison grid. The $30.34 FY26E base
     includes Q4 consensus; the report's separate $29.77 adjusted TTM is not the scenario base.
   - The report's gate and sensitivity use FY27. The terminal uses the FY26E base for
     both. Its FY26 EPS shocks are distinct from the report's FY27-flat and FY31 haircut stresses.
  - One-offs: Q2 2026 after-tax at the quarter's 15.5% rate [est]; Q3 2026 after-tax from the
    rounded $3.57 EPS effect. Older one-offs entered Dec 14 at Lue's word: 2017Q4 Tax Act
    $2.27B, 2019 FTC accruals ($3.0B Q1, $2.0B Q2, not deductible), 2022-2023 restructuring
    ($4,611M and $3,452M; after tax from Meta's EPS effects, Q3/Q4 2023 at the quarter's rate
    [est]; Q1 2023's stated $0.44 implies almost no tax benefit). The Q2 2019 Altera tax
    charge ($1.11B) entered Dec 14 at Lue's word (decision 222). The Q3 2026 youth-litigation
    charge stays a one-off (Lue, Dec 14, "Keep it out"). The report's 24.5x own-history median was on owner
    EPS without these; with them the older P/Es are lower: recheck on the Mac.
   - Tiingo confirms the research-date Dec 9 close of $651.17. The 24.5x own-history cap is
     the report's approximate ten-year median, not rechecked.
  - Not done: thesis and the report's three thesis-breakers (ad growth under 15% constant
    currency two quarters running while capex rises; equity issuance over $25B in 12 months
    beyond what is announced; a 2027 capex guide over $210B with no new revenue line
    quantified); the capital-structure items (Class C from Jan 19, 2027, the $25B forward
    sale, the 6.50% mandatory convertible preferred) are not modelled in the share count.
- **MA** (added Dec 12, cloud, from Lue's Nov 2026 Phases 1-4 report; nothing run yet):
  - Run on Lue's Mac (Dec 12): run 398 pass / 0 fail / 106 flags, verify against Qualtrim
    2 pass / 79 flags / 0 fail; the Qualtrim file now has 8 series (revenue and net
    income added Dec 12) and definitions for FCF and EBITDA, so rerun `terminal verify MA`.
    Check that owner EPS matches MA's adjusted EPS each quarter (e.g. 2026Q3 $5.31, TTM
    $19.71).
  - FCF and capitalized software (Lue to decide, Qualtrim check Dec 12): MA's capex in the
    terminal is property and equipment only, but MA also spends about $150-240M a quarter on
    capitalized software (PaymentsToAcquireSoftware: 2023Q1-2026Q3 $242M, 153, 130, 192, 221,
    181, 163, 155, 198, 169, 181, 178, 181, 187, 106), so MA's FCF may be about $0.7B a year
    higher than a capex-including-software FCF. Qualtrim takes software out in 2018-2022 and
    2026Q3 only. If Lue wants it out, it is a company.yaml change (a capex sum), then rerun.
  - The report's double stock-pay charge and the yearly legal costs are settled for the cases
    (decision 292). The terminal's own owner EPS still leaves legal costs out (decision 115).
  - intangible_amortization is blank (MA's tag includes capitalized software: $760M in
    2025), so owner_eps_full is blank. The report's ~$300M acquired part is unverified;
    Lue to give an amount or keep it blank.
  - Operations charts (built Dec 12 on Lue's OK, not yet run): eight charts in kpis.yaml.
    After `terminal archive MA` and `run MA`, confirm: `terminal survey MA --match
    PaymentNetwork` (first quarter of the two revenue categories); each text pattern with
    `terminal textscan MA` on every release (GDV, cross-border, switched, rebates; worded
    four ways since 2016). Payment network assessments are in the 10-Q only, so fourth
    quarters are blank: type them from the 10-K (year − nine months) in manual_kpis if
    wanted. Releases before 2020 give no rebate rate.
  - Base FY2026 owner EPS $20.06 includes Q4 consensus $5.11; replace with the filed figure
    after the Jan 28, 2027 print. Payout 0.20 from the $1.00 quarterly dividend declared
    Dec 1, 2026.
  - Entry $661.33 is the Dec 11 close as Qualtrim showed it; check against Tiingo after
    `terminal run MA`. own_history_cap 35 is the report's ten-year median, not rechecked.
    Tier 1; correlation_group: the report names none (null).
  - Not done: thesis and the report's thesis-breakers (they read release figures; after
    the charts); probabilities (null).
- **BN** (added Dec 12, cloud, from Lue's Nov 9 Phases 1-4 report; first run on Lue's Mac
  Dec 12: 16 pass, 3 fail, 2 flag; verify 6 pass, 0 fail):
  - Rerun on Lue's Mac after decision 118: `terminal run BN`, `verify`, `check`. The three
    fails were Q1 2023-2025 `eps_rebuild` (a half year read as Q1, divided by profit before
    preferred dividends). Expect each year's Q2 and FY to be checked now; Q1, Q3, Q4 empty.
  - Operations charts on (Lue's OK, Dec 12; `companies/BN/kpis.yaml`): DE before
    realizations per share with growth and the 8% line (N1); DE by business with corporate
    costs; Wealth Solutions DE with growth and the 10% line (N9); realized carry, quarter
    and LTM, with the $400M line (N6); corporate borrowings and borrowings / LTM DE. Not
    drawn: BWS gross spread (N2), buybacks (N8), real-estate marks (N7), debt coverage
    (N4); corporate borrowings before Dec 2025.
  - Exit multiple: the rule gives 15.6x (no ten-year median; $41.62 on $2.67). The report's
    17x ("Lue's choice; evidence thin") predates the rule: Lue to record it as an exception
    or keep 15.6x. At $41.62 the base returns about 9.5% a year with dividends at 15.6x and
    11.4% at 17x (pre-tax; checked by hand, not by the engine).
  - Scenarios: only base ($4.07 FY2031) and ex-legacy-carry ($3.75) are entered. Bear (3.4%
    a year), history-anchored (7.0%) and management-like (13.2%) have no FY2031 owner EPS in
    the report: Lue to give them. Probabilities null.
  - Owner EPS: BN is valued on DE (decision 116); the engine's owner EPS from the 40-F is
    IFRS net income and is not comparable. Lue to decide whether the Framework tab should
    show DE for BN.
  - Share count after the reorganization: 2,483.4M (Dec 3 F-3: 1,759.6M Class A + 723.8M
    issuable on exchange) vs 2,346.9M shares and equivalents in Q3 (+5.8%; the report's
    scorecard allowed +2.4%). Settle against the Q4 2026 release (Feb 2027): a real
    dilution or a different count.
  - CIK and accounting basis: fiscal 2026 on is filed by the new parent (CIK 0002161815) on
    10-K / 10-Q, US GAAP from Q1 2027. The terminal reads one CIK per company: decide how to
    join the two histories when the first 10-K arrives, and treat 2027 as a new basis.
  - Quarters: typed from the 6-K interim reports, 2023Q1-2026Q3 (decision 249). Buybacks are
    blank in Q4 (no full-year figure in the 40-F) and 2023Q2. The derived 2024Q4 diluted
    shares (2,577M: restated year less nine months) look high; check against the 2024 40-F.
  - Entry $41.62 is the Dec 11 close from market coverage; check against Tiingo after
    `terminal run BN`. history_start 2023 (the 2021 and 2022 spin-offs) for Lue to confirm.
  - Not done: thesis and the report's other scorecard items (N3-N5, N7, N8).
- **V** (added Dec 12, cloud, from Lue's Nov 2 Phases 1-4 run; nothing run yet):
  - Run on Lue's Mac: `terminal add V` (keeps the files here), `run`, `onboard`, then fix
    company.yaml until `terminal check V` has 0 fails. First check that the class A EPS and
    diluted shares load from the archive (decision 117): FY2026 EPS $12.32, 1,907M shares,
    and that owner EPS is $13.19 for FY2026 ($23,504M + $1,647M items / 1,907M).
  - The report's double stock-pay charge, uncovered legal costs and severance are settled for the
    cases (decision 292). The terminal's own owner EPS still leaves them out.
  - Amortization (checked Dec 12): the AmortizationOfIntangibleAssets tag is the
    intangible note's finite-lived amortization ($105M FY2026); Visa's non-GAAP adds back
    $229M, which also counts acquired technology (in property, equipment and technology).
    owner_eps_full therefore adds back about $0.04 of Visa's $0.09 a share: kept as the
    understated figure. Lue to decide whether to type Visa's own amount instead. Non-GAAP
    tax rates FY2021-FY2025 not collected.
  - The FY2018 recast's equity-investment gains ($98M pre-tax, $73M after tax) have no
    quarterly split and stay in owner EPS. TCJA items are placed in Q1 FY2018.
  - Reviewed Dec 20: incentive growth, class A buybacks and marketing now fill every
    quarter. Incentives are filed as contra-revenue, so growth uses the positive magnitude
    before the year-on-year transform; FY2016-17 quarters come from annual less nine months.
    Geography keeps its FY2018 comparatives, which are prior-guidance figures under ASC 606.
  - Still blank by design: gross profit (Visa files no cost-of-revenue line), and the
    `+ amortization` switch, because the tagged $105M is annual-only. Card double-click
    opening the dialog without resetting the zoom is a shared defect, not a Visa one.
  - ASC 606 (Oct 1, 2018): modified retrospective, earlier years not restated (the FY2019
    filings' "previous guidance" figures); no basis change declared, as for MA.
  - Correlation group: the report reads V alongside MA; Lue to set the group (e.g.
    `payments` for both).
  - Operations charts: the six Lue approved on Dec 12 are in kpis.yaml (revenue by line
    against net revenue; client incentives growth against gross revenue growth; value-added
    services with the 15% line; U.S. against international; operating cash flow against net
    income; buybacks and dividends against operating cash flow). The revenue lines reach back
    to FY2016 through the older names (Lue's survey, Dec 12, and the Q1 FY2017 10-Q);
    geography is quarterly from FY2019 only, value-added services from FY2024. Value-added
    services growth is in US$; the thesis-breaker is in constant currency (release only).
    Payments volume is not in XBRL.
  - Entry $429.40 is the Dec 11 close (stockanalysis.com); check against Tiingo after
    `terminal run V`. own_history_cap 31 is the report's ten-year median, not rechecked.
  - Qualtrim readings stored Dec 12 (`crosscheck/qualtrim-2026-12-12.yaml`, 8 series,
    FY2016Q1-FY2026Q4, EPS in cents): `terminal verify V` after the run. Expected flags: FCF
    and FCF ex-SBC 2017Q4-2018Q4 (the FY2019 recast of operating cash flow, a definition),
    SBC 2023Q2-Q3 (Qualtrim slip). Any other flag needs a look.
  - Not done: thesis-breakers (they read release figures; after the charts); probabilities (null).
- **AVGO** (added Dec 12, cloud, from Lue's Dec 11 Phases 1-4 + 3.5 write-up):
  - Mac run Dec 12: 511 pass, 27 fail, 42 flag. All 27 traced to the filings and fixed in the
    cloud (decisions 150, 151; DATA_NOTES AVGO); re-run `terminal run AVGO && terminal check
    AVGO` to confirm 0 fails, then `onboard`, `survey`, `verify` (crosscheck file `qualtrim-2026-12-13.yaml`). The
    42 flags are not read yet.
  - Owner EPS: compare 2026FY owner_eps_full with the scenarios base $10.75 [derived] and put
    the engine's figure in. The write-up's $10.30 (non-GAAP EPS less after-tax SBC) is a
    different basis (scenarios.yaml header). Lue's choice: keep the write-up's FY2027-FY2031
    cases as written (now) or re-run them from $10.75.
  - Price: entry $350.80 is the Dec 11 close (Nasdaq.com recap), up 8.7% from the write-up's
    $322.66. Check against Tiingo after `run`; the write-up's returns are all lower now.
  - Lue's choices from the write-up: F1 trailing vs forward owner P/E for the gate; F2
    whether the pre-AI median caps the exit (high teens) or stays null as now; F3 whether the
    PEG ceiling (~$400) caps the buy line; whether AVGO fits the Nov 24 stance on chip
    designers; correlation group ai-capex-megacaps (now) and whether the AI-capex group
    exception extends to a supplier.
  - Operations: confirm members with `terminal survey AVGO --match Segment` and `--match
    Member`, then `terminal textscan AVGO` for the AI revenue sentence on every release from
    Q1 FY2025. Segment series may start in FY2019.
  - FY2026 10-K (due about late Dec 2026): recheck FY2026 segment figures and the Q4 tax items.
  - Not done: thesis tripwires (in comments only); Lue's position and
    sizing stay out of the public repository.
- **ROAD** (added Dec 12, cloud, from Lue's Nov 7 Phases 1-4 + 3.5 write-up; Lue's Dec 12
  Mac run: 416 pass, 4 fail, 52 flag; the fails fixed by decisions 119, 138, 139):
  - Re-run on the Mac: `terminal run ROAD` (refills the release exhibits), then
    `terminal textscan ROAD 'Project backlog'`; expect far more than the 9 documents of Dec 12. Check that
    the tax-rate fails are gone and whether Jul-Sep 2023 pretax is blank (decision 138).
  - Run on Lue's Mac: `terminal run ROAD`, `onboard`, `check`, `verify` (crosscheck file
    `qualtrim-2026-12-13.yaml`, Dec 13). Early quarters: FY2018 Q1-Q2 come only from the
    FY2019 10-Q comparatives; if the onboarding report shows gaps, move history_start to 2019.
  - Owner EPS: the terminal's owner_eps_full is the write-up's measure (GAAP + after-tax
    amortization + after-tax Lone Star financing fees). Amortization is tagged for fiscal
    years only, so quarters carry no add-back. Compare 2026FY owner_eps_full with the
    scenarios base $2.64, which leaves the financing fees in as a cost (298).
  - Q4 FY2025 financing fee $0.893M is the year less Q1 and Q3: the Q2 FY2025 release gives no
    adjusted net income for the quarter, so any Q2 fee sits in Q4.
  - Lue's choices: correlation group settled (`us-construction`, 297);
    transformative acquisition expenses ($21.8M FY2025, $15.4M FY2026) kept as a cost as in
     the write-up (ROAD's own adjusted figures add them back); Lone Star as a basis break
     (FY2025 growth blank in the filed series; organic growth from the releases stands in).
  - Operations charts (built Dec 12 with the company, not yet run): after `terminal archive
    ROAD` and `run ROAD`, test each text pattern with `terminal textscan ROAD` on every
    release (backlog, growth mix, acquired revenue, existing markets, adjusted EBITDA); the
    wording was read only in FY2025-FY2026 releases, and the adjusted EBITDA sentence not at
    all. `terminal survey ROAD --match Revenue` for revenue by customer type or product line
    (not charted yet). RPO has no fact for Mar and Jun 2023.
  - Not done: thesis tripwires (T1-T4 read the Operations charts; T5-T8 are events);
    Lue's position and sizing stay out of the public repository.
- **MLM** (added Dec 12, cloud, from Lue's Nov 29 Phases 1-4 + 3.5 write-up):
  - Lue's Mac runs Dec 12: 399 pass, 44 fail, 271 flag; after decision 168, 437 pass, 14
    fail, 263 flag. The 14 fails are covered by decisions 169 (two-class EPS 2016-2020), 180
    and the diluted-share unit (2024FY, owner EPS 2024Q1-Q3 and 2026Q1) and the 2017Q1 tax
    mis-tag exclusion. Decision 181 passes restatements that are only a coarser printing.
    Rerun `terminal run MLM && terminal check MLM` and read what flags are left (quarter_sum
    40, restatement up to 222, treasury_staleness 1).
  - `onboard` and `verify` (crosscheck file `qualtrim-2026-12-13.yaml`). Read in the onboarding report what each metric used; NetIncomeLoss includes
    discontinued operations, which adjustments.yaml takes out.
  - Restatement: annual_from 2024, not 2023 (decision 134); add the bridge (divested revenue
    for FY2024 from the 2025 10-K discontinued operations note) so `restatement_bridge` runs.
  - One-offs: 2022-2026 entered; years before 2022 not read (discontinued operations of
    2016-2021, deal costs around Bluegrass 2018 and Lehigh West 2021). Items under $10M with no
    per-share figure left in (decision 135). The Q3 2026 inventory step-up: the release's
    footnotes give $43M ($116M nine months) against $38M ($105M) in the reconciliation; the
    10-Q note settles it.
  - Settled Dec 24: cases and 2026 owner EPS $16.05 (298), group `us-construction` (297). The
    terminal's owner_eps_full adds back all amortization; the cases keep permits and quarry
    rights as a cost, so the two will differ once FY2026 is filed.
  - Lue's choice: whether Lehigh West (2021) is also a break.
  - Operations charts (not yet run): `terminal survey MLM --match Group` to confirm the
    segment axis, concepts and the old Magnesia Specialties member; `terminal textscan MLM`
    for the shipments, price and mix-adjusted price patterns on every release (wording read
    only for Q4 2025-Q3 2026). Release tables before 2023 are not transcribed
    (manual_kpis.yaml). Cash gross profit per ton is printed only from Q3 2026.
  - Not done: thesis tripwires (listed in thesis.yaml); Lue's position and
    sizing stay out of the public repository.
- **CP** (added Dec 24, from CP's filings and Lue's Phases 1-4 report; 590 pass, 0 fail, 59 flag;
  `verify` 1 pass):
  - **Lue's choices**: (1) settled Dec 24: Bear, Base and Bull are published (305); (2) settled Dec 24: the correlation
    group is `trade-sensitive`; (3) settled Dec 24: UP-NS advocacy (C$44M in nine months of 2026,
    about C$0.04 a share) stays out of owner EPS, as CP does;
    (4) stock pay moves with the share price and is mostly settled in cash, so free cash flow already
    bears the cash part. FCF after stock pay takes the whole expense off again, as for every
    company; (5) whether the report's tripwires (comments in thesis.yaml) go live.
  - The 2021 termination fee (C$845M) is out of clean free cash flow. The deal costs paid in cash are
    not (C$43M that quarter), so 2021 is slightly understated against CP's own free cash.
  - Blank: owner EPS of the year 2016 (it is a sum of quarters); full owner EPS (KCS purchase
    accounting, already a one-off, holds the amortization, which is filed by year only: C$87M in
    2025); the yearly buyback totals of 2021-2024 (CP bought none; a year of zeros has no exchange
    rate, so it shows blank beside quarters of 0).
  - The Q2 2017 and Q1 2018 releases are not in the archive: the Operations figures of those two
    quarters are the next year's prior-year columns.
  - One 6-K (0001193125-15-348360, Oct 20, 2015) answers 504 on every try; each run names it. It is
    outside the built history.
  - CP states adjusted net debt of 3.2x EBITDA at Q3 2026, already above the older report's 3x line
    (W4), whose 2.9x was an estimate. The cases hold 3.1x. Where the line belongs is Lue's.
  - **Weak points of the cases (305):** revenue per ton-mile before fuel and currency rose only 0.6%
    in 2025 and 0.3% in nine months of 2026, while Base uses 2% (both prices and costs at their recent
    pace: 7.6% a year instead of 9.9%); Base's 25x is an exception (22x gives 7.2%); Bull ends at an
    operating ratio of 53.1, against a best quarter of 55.3 since 2021; the sizes of the merger and
    trade stress tests are guesses. Not read: the credit line's own debt limit, the KCS savings booked
    so far and the 2023 investor day targets.
  - **Score at the Q4 2026 results (about Jan 27, 2027):** 2026 core EPS against C$5.06; Q4 core
    operating ratio below 60 (the model has 59.0); Q4 ton-miles up about 6.4%; net debt near 3.1x
    EBITDA; the 2027 outlook against 3% more ton-miles, C$2.7B of capital spending and C$5.70 of EPS;
    revenue per ton-mile before fuel and currency against 1.5%. The UP-NS ruling is due about August 2027.
  - Next print (about Jan 27, 2027): the quarter's one-offs come from the 10-K text, a few weeks after
    the release; then its rows in manual_kpis.yaml.
  - No Qualtrim crosscheck file yet (needs Lue's account).
- **GE** (added Dec 24, from GE's filings; 178 pass, 0 fail, 389 flag; `verify` 1 pass, 1 flag):
  - **Lue's choices**: (1) cases: published (304); (2)
    amortization: the filed line mixes deal intangibles with software, so none is added back, as
    for VMC; (3) stock pay: the expense is tagged by year only ($325M in 2025). The 10-Qs' equity
    statement has a quarterly line, but it does not match it ($371M in 2025), so stock pay, free
    cash flow after stock pay, the spread rule and that gate are blank. Use that line, or leave blank?
    (4) whether the report's tripwires (comments in thesis.yaml) go live.
  - Tier 2, the group `aerospace aftermarket` and the research folder come from the Dec 13 report.
  - Blank because GE does not file it: operating income (so EBITDA, operating margin and return
    on capital; GE's own adjusted operating profit is a chart on Operations); balance sheets of 2023Q1-Q3 and 2024Q1 without GE Vernova; cash flows of 2023Q1 and
    Q2 apart; diluted shares, so owner EPS, of 2023Q1 and the year 2023 (GE's own figures are on
    the Operations tab); shop visit revenue growth of 2023 and 2024Q4.
  - Prices are not adjusted for the two spin-offs (`price_distributions`), so the price chart
    falls in January 2023 and April 2024 by what holders received.
  - Cash on the Financials tab leaves out time deposits ($1.5B at Q3 2026), whose balance is not
    tagged; the Operations debt chart adds them.
  - Next print (January 2027): 2025Q4 segment sales, profit, orders and commercial deliveries on
    the recast segments, blank now; then the quarter's rows in adjustments.yaml and manual_kpis.yaml.
  - No Qualtrim crosscheck file yet (needs Lue's account).
- **SPGI**: 19 earnings releases, named like GE's, were never archived. The next `terminal archive
  SPGI` downloads them. SPGI reads nothing from release text, so no figure should move.
- **VMC** (added Dec 24, from Vulcan's filings and Lue's Phases 1-4 write-up; 669 pass, 0 fail,
  63 flag; `verify` 1 pass):
  - **Lue's choices**: (1) the three `fact_exclusions` in company.yaml; (2) whether the write-up's
    tripwires (comments in thesis.yaml) go live.
  - Settled Dec 24: no amortization added back, group `us-construction`, tier 2 (297); cases
    (298). Their $8.54 includes an estimated $0.06 for customer lists; 297 adds back none in the
    terminal's own figures.
  - No Qualtrim crosscheck file yet (needs Lue's account).
  - Blank because Vulcan did not print it: freight-adjusted price 2016Q1; cash gross profit per
    ton before 2017Q4; mix-adjusted price 2016Q1-Q3, 2017Q1-Q2, 2018Q1, 2023Q2-2024Q1, 2024Q3
    and 2024Q4. Quarterly depreciation alone is not tagged, only by year.
  - `buyback_shares` is blank: the counts under `TreasuryStockSharesRetired` are rounded to 0.1M
    since late 2020 and three annual ones (2016-2018) are tagged in the wrong unit. The exact
    counts are in the Item 2 tables, not transcribed.
  - Derived, not printed: adjusted EPS of 2016Q1 and 2017Q1 (six months less Q2, within a cent).
    FY2016 follows the later $3.03, not the first $2.86.
  - The Texas concrete sale date is not filed (marked at Dec 31, 2023); California's is "early
    June" 2026 (marked at June 30).
  - Next print: the Q3 2026 10-Q tagged segment gross profit without the operating-segments
    axis. If the FY2026 10-K puts it back, 2026Q4 gross profit will be blank until handled.
- **ISRG** (added Dec 12, cloud, from Lue's Nov 20 Phases 1-4 + 3.5 write-up; Mac runs Dec 12:
  596 pass, 15 fail, then after decisions 152-153 550 pass, 2 fail (verify_filing cost of
  revenue 2017Q3 and its summary), fixed by decision 182, not yet rerun):
  - Rerun on Lue's Mac: `terminal run ISRG && terminal check ISRG && terminal verify ISRG`
    (crosscheck file `qualtrim-2026-12-13.yaml`). History starts in 2017 (decision 153).
  - `terminal survey ISRG --match InstrumentsandAccessories` to confirm which revenue
    concept carries the I&A / systems / services split and from which quarter (the members
    are in the 2020 schema, not the 2017 one: expect 2018 onward).
  - Owner EPS: compare 2026 9M owner EPS with ~$6.83 (engine method) and the report's ~$6.78;
    the gap is the tax rate on SBC (ISRG's reconciliation vs the report's flat 22%).
    non_gaap_tax_rates 2026 is nine months; replace with the year after the Q4 release.
  - Lue's choices (each with a suggestion):
    - IEEPA tariff refunds: excluded as one-time, as the write-up does (ISRG keeps them).
      Suggest keeping them excluded.
    - Litigation (22 of 43 quarters): excluded, as ISRG does. Suggest keeping that, and
      watching the settlement-sized ones in the thesis instead.
    - Thesis tripwires (procedure growth, placements, margins): not entered, since ISRG is a
      pass. Suggest adding them only if Lue buys.
    - The passed-ideas entry (pass at $407.06, Nov 20): decisions.yaml is empty; suggest
      logging it there.
  - Operations charts (built Dec 12, not yet run): test each text pattern with `terminal
    textscan ISRG` on every release (procedure growth, placements, leases, installed base,
    Ion, da Vinci 5); Ion procedure growth is read only from 2025 releases. Q4 releases
    should state the quarter before the year; check that the first match is the quarter.
  - Not done: Lue's position and sizing stay out of the public repository.
- **SAFRY** (added Dec 12, cloud, from Lue's Nov 9 Safran Phases 1-4 report; nothing run
  yet; decisions 120, 121):
  1. **Half-year support (engine): done Dec 14** (decision 215, Lue: half years). H1 and H2
     are periods of their own; TTM is the last two halves; the one-offs in adjustments.yaml
     apply to the half of their quarter. Check on the Mac: `run / check SAFRY`, Overview
     and Financials show half years. H1 2024 IFRS figures are not typed (item 5), so 2024's
     halves are blank in the core figures.
  2. ~~Dead-anchor exit~~ Decided (Lue, Dec 14): "safry give owner earnings 25x". All four
     cases exit at 25x; the 20x dead-anchor cap and the 22.9x own-history cap are null in
     scenarios.yaml as Lue's exception (values kept in the comments).
  3. **Price and rate.** entry_price $88.26 is SAF EUR325.40 (unconfirmed last close shown
     Dec 11) / 4 x 1.085; check against the Tiingo SAFRY close, and whether Tiingo carries
     SAFRY at all (OTC).
  4. **ADR ratio** 0.25 is from the report; check against the depositary's notice.
  5. **Missing figures.** H1 2024 and Q1 2026 IFRS revenue (Safran's Q1 release is
     adjusted only); 2025 quarterly IFRS revenue; Jun 30, 2025 balances; stock pay (the
     statements give it net of tax only). 2024 diluted shares are the basic count (loss year).
  6. **Since the report (Nov 9):** THEON, Dec 3 (70.1% at EUR47 a share, equity EUR3.65B,
     about 18.3x 2027E EBITDA, cash, closing H2 2027): tripwire S7's size leg is met, its
     multiple leg (above 20x) is not. Dec 7 cancellation of 4,011,445 shares (414,333,181
     outstanding). Leadership change announced Dec 2. Tripwires S1-S9 and premises are for
     Lue to enter in thesis.yaml.
  7. **Operations charts: built Dec 14** with Lue's OK (kpis.yaml, manual_kpis.yaml,
     tests/test_safry_charts.py; decision 215). Blank where Safran states nothing: Q2 2026
     organic and aftermarket growth, Q3 2026 segment revenue (a picture in the release),
     2024 buybacks, LEAP quarters before 2025. Look at them in the browser.
  8. **Qualtrim**: read Dec 13 (half years, native EUR); no reading file, as for TSM (DATA_NOTES).
- **WM** (added Dec 12, cloud, from Lue's Nov 13 Phases 1-4 + 3.5 report, session two;
  nothing run yet):
  - Run on Lue's Mac: `add / run / onboard / check / verify WM`. Owner EPS should equal WM's
    adjusted EPS plus after-tax intangible amortization each quarter (2026Q3 adjusted $2.15;
    nine months $5.98). All 43 quarters of one-offs tie to WM's adjusted net income
    (adjustments.yaml); if `check` flags a quarter, compare it with that release first.
  - Operations tab reviewed Dec 20: segments now run from 2023Q1 with Corporate and Other in
    the stack; the East and West tiers use the subsegment tags before 2024Q4 and the renamed
    `EastTierMember` after; revenue by line reaches 2026Q3 on the net basis and omits the
    older gross figures. Collection and disposal yield and volume (the report's T1 and T2)
    are not built: they are in the MD&A text, so `terminal textscan WM` first.
  - Open from the Dec 20 review: the CAGR band stars the Stericycle acquisition on the
    Collection and Disposal lines and the East and West tiers, which hold none of it;
    `unaffected_by` currently clears only the growth-line marker, not the band. Decide
    whether to extend it (it would also clear the SNPS EDA band).
  - FY2026 base owner EPS is the Dec 23 model's $8.45 (decision 294), including estimated Q4
    and a normal write-down charge. Recheck after the Feb 3 release and the 10-K.
  - Lue's choices: Advanced Disposal (Oct 2020) not declared as a basis break (Stericycle is);
    scenario probabilities null; `non_gaap_tax_rates` empty (WM
    states none, so the build default applies to amortization; the report uses 21.4%);
    Stericycle integration costs excluded every quarter, as WM does; `correlation_group`
    `physical-moat-waste` should match GFL's spelling.
  - First run on Lue's Mac (Dec 12): 525 pass, 21 fail, 36 flag, plus one SEC 504 on a
    2024 10-Q page (a rerun fetches it). The fails were capex/FCF FY2016-2022 (a second,
    annual-only capex tag) and D&A/EBITDA FY2025 (accretion moved into D&A in 2026): fixed by
    decision 136; rerun `run / check / verify WM`. The 36 flags are not reviewed yet.
  - When the FY2026 10-K is filed (Feb 2027): take out the three `first_filed` D&A entries
    and the five `first_filed` operating-cost entries in company.yaml, and leave out the 2025
    Q2 and Q3 three-month values instead (the company.yaml comment says how), so 2025 carries
    accretion like 2026. Until then 2025 operating costs stay first filed ($15,012M with
    Q4 $3,693M, matching the Q4 release), the same basis as the FY2025 10-K.
  - Qualtrim readings stored Dec 13 (`crosscheck/qualtrim-2026-12-13.yaml`); four Qualtrim SBC quarters left out (DATA_NOTES).
- **SPGI** (added Dec 12, cloud, from Lue's Nov 2 Phases 1-4 write-up; first Mac run Dec 12:
  613 pass, 11 fail, 88 flag; the 11 fixed at the source, decisions 154-155; second run
  625 pass, 2 fail: verify on the Q2 2019 cost-of-revenue quarter, fixed in decision 184):
  - Re-run on Lue's Mac: `terminal run SPGI`, `check SPGI`; expected 0 fails (2022Q1 share
    count now a flag). Then `onboard`, `verify` (crosscheck file `qualtrim-2026-12-13.yaml`), `survey SPGI
    --match Revenue` to confirm the members. The 88 flags are not reviewed yet.
    Expected: 2026Q3 TTM on a mixed basis, labelled (Lue, Dec 14; decision 215), growth
    blank (Mobility restatement; restated Q1-Q2 2026 are not filed), both on one basis again
     with the FY2026 10-K. 2025Q4 Ratings and Indices operating profit and margins stay
     blank: the fiscal year and recast nine months use different bases (decision 244).
   - Owner EPS: use Financials → Owner EPS → + amortization for the terminal
     `owner_eps_full` series, distinct from company-adjusted EPS. 2026Q3 is blank because the
     calculation requires missing SBC even though the amortization add-back does not.
     The release's $4.58 is adjusted EPS from continuing operations, not a target.
   - Consider using the Q3 2026 10-Q's $2.6B cash-paid ASR disclosure where the
     quarter's cash-flow buybacks are blank; do not add it to the nine-month total.
  - Lue's choices ((1) to (3), the EPS base, the cases and the 20x cap, are settled by decision
    292): (4) correlation
    group (null); (5) whether to split each quarter's net one-off figure into its itemized
    lines (restructuring, legal, merger costs, disposal gains), as for MA.
  - Entry $459.89 is the Dec 11 close from Yahoo Finance's price history; check against Tiingo
    after `terminal run SPGI`.
  - Not done: thesis tripwires (Ratings non-transaction two quarters down reads the Operations
    chart; fee cuts, Capital IQ proceeds and leverage are events or release figures);
    Market Intelligence and Energy charts (recast and renamed, see
    DATA_NOTES); Lue's position and sizing stay out of the public repository.
- **BRK-B** (added Dec 12, cloud, from Lue's Oct 2 / Oct 8 BRK.B Phases 1-4 write-up;
  filings read from Lue's Mac dump in companies/BRK-B/sources, decisions 158-159, 178-179):
  1. **Rerun on Lue's Mac** (after decision 186): `terminal archive BRK-B --offline` (rebuilds
     the XBRL KPIs; prints "KPI rows"), then `run`, `check` and `verify` (expect 0 fails as at
     1:55 PM PT). Check the new KPI lines with `sqlite3 data/terminal.db "select metric,
     count(*), min(fiscal_period), max(fiscal_period) from filing_kpis where ticker='BRK-B'
     group by metric"`: tbills and equities should run to 2026Q3, and one of each eq_ pair
     from 2018Q4. If a line is missing, its member or axis prefix is wrong (the survey prints
     none).
  2. **Owner EPS steps** (decisions 187-190, 219): done. FX on non-USD debt placed 2018Q1-2026Q3
     (2026Q3 is the filed $(343)M since Dec 24; it was an estimate of $(354)M), acquisition
     amortization 2022Q1-2024Q4; base $21.81 = operating $21.95 + amortization $0.25 (Lue:
     filings) - trailing FX gains $0.39. This is the filed measure of the Financials tab; the cases
     no longer use it (306). When Q4 2026 is filed, roll the four quarters. Left: the annual-only goodwill impairments (2018 $3.0B, 2019
     $435M, 2021 $259M, 2022 $157M), FY2017 FX ($(655)M) and FY2021 amortization ($(690)M):
     no quarter is stated, so they are not placed; Lue's call whether to place them in Q4.
  3. **Operations charts**: built (decisions 186-187) Treasury Bills, stocks and float, and
     stocks by industry.
  4. **Lue's choices, decided Dec 12**: look-through valuation stays in the write-up, the
     engine's consolidated case is the cross-check; correlation group `brookfield` with BN
     and BAM; ticker BRK-B.
  5. scenarios.yaml: replaced by the two-part cases of decision 306 (see the BRK-B weak points above).
     Tripwires R1-R4 read the Operations charts.
- **ASML** ([Q3 2026 business audit](research-audit/ASML.md), Dec 16; decision 128):
  - **Business:** High-NA EUV production throughput and cost per good wafer remain open.
    Check MATCH Act status and any new China restrictions on equipment sales or servicing.
  - **[Earnings audit](research-audit/ASML-earnings.md):** The EUR statements charge
    stock pay once. Check the equity gain's assumed zero tax, acquired-only amortization
    and restructuring costs against Q4 and the FY2026 20-F. Q3 current debt is not
    separately disclosed; the engine's zero default cannot establish net cash.
  - **FCF:** The terminal deducts PP&E only. ASML also deducts intangible purchases
    (€33.9m Q3, €162.9m TTM). Keep the definitions distinct when comparing USD and EUR.
  - **Coverage:** Resolve the incomplete FY2023–25 sums. Done Dec 21 (decision 262
    proposed): fiscal years from FY2016 (20-F only, FY2016-17 as restated for ASC 606) and
    dividends from FY2019 (`PaymentsOfOrdinaryDividends`). Still open: pre-2023 quarters
    (typing 28 quarters from the 6-Ks would fill the blank Quarterly/TTM view 2016-2022),
    FY2016 R&D (not tagged in companyfacts). Other gaps: sales by technology, end use and
    region, and SG&A.
  - **Forecasts frozen; 25x cap retained.** Tier 1 vs 2 and a shared correlation group
    with TSM remain open. Thesis premises and tripwire questions stay deferred (A).
- **INTC** (added Dec 12, cloud, from Lue's Nov 24 Phases 1-4 + 3.5 report; nothing run yet;
  decision 126):
  1. **Run on Lue's Mac**: `terminal run INTC`, `onboard`, `check`, `verify` (crosscheck
     file `qualtrim-2026-12-13.yaml`). `terminal survey INTC --match Client` and `--match Foundry` to confirm the
     segment members from 2024 and the CCG to CCPG rename (kpis.yaml aliases them).
     Check tagged intangible_amortization against the releases' line (DATA_NOTES).
  2. **Owner EPS check**: FY2026 owner EPS should come out near $1.06 after the Q4 release
     (Jan 2027); the year is nine months plus the Q4 guide until then. non_gaap_tax_rates
     2026 is Intel's fixed 11%.
  3. **Lue's choices** (each with a suggestion):
     - Restructuring and other charges (38 of 43 quarters, the 2024Q3 $5.6B and 2026Q1
       $4.07B impairments inside): excluded, as Intel does, so owner EPS matches the
       report's $1.06; the report says to treat restructuring "as recurring for judgment".
       Suggest keeping them excluded and judging the size in the thesis.
     - NAND (2021): Intel's non-GAAP took out the whole business's operating income ahead
       of the sale; kept. Suggest keeping it.
     - The report's margin-flat case (gross margin held at 41.3%, 2031 owner EPS ~$2.54),
       "proposed, not adopted": not entered. Suggest adding it as a stress case if Lue
       wants it on the Scenarios tab.
     - Thesis (premises T1-T6, debates D1-D5): not entered, since INTC is a pass. Suggest
       adding them only if Lue buys.
     - The passed-ideas entry (pass at $59.66, Nov 24): decisions.yaml is empty; suggest
       `terminal decide INTC --decision pass --price 59.66`.
  4. **Price**: entry $54.65 is the Dec 11 close from a quote widget (Motley Fool); check
     against Tiingo after `terminal run INTC`. The report's own run used $59.66 (Nov 23).
  4a. **Mac run Dec 12** (542 pass, 4 fail, 41 flag): the D&A/EBITDA 2016FY quarter_sum
     fails and the 2026Q3 eps_rebuild and owner_eps_rebuild fails are fixed at the source
     (decisions 156-157); rerun `terminal run INTC && terminal check INTC` to confirm.
  5. **Not done**: Lue's position and sizing stay out of the public
     repository.
- **CEG** (added Dec 12, cloud, from Lue's Nov 4 Phases 1-4 fresh pass, written before the
  Q3 print; decision 146; first Mac run Dec 12: 155 pass, 7 fail, 3 flag, the fails fixed
  by decisions 172-173):
  1. **Re-run on Lue's Mac**: `terminal run CEG`, `check`, `onboard`, `verify` (crosscheck file `qualtrim-2026-12-13.yaml`). `terminal survey CEG --match Constellation` to confirm the
     segment axis, the line item (revenue net of purchased power and fuel) and the members
     before 2026. Read the 3 flags in the report (not in the pasted output).
     The first run built 14 quarters, to 2026Q2: the Q3 2026 10-Q (0001868275-26-000119,
     filed Nov 9) did not come through; check why. SBC shows blank in every quarter
     (Constellation's cash flow statement may have no stock pay line; check the tag).
  2. **Owner EPS check**: owner net income should equal adjusted operating earnings in every
     quarter (it does in the files). owner_eps_full adds tagged intangible amortization on
     top, which Constellation's adjusted EPS does not; from 2026 it may also include the
     Calpine commodity-contract amortization already excluded as an item. Compare the tag
     with the release line after the run.
  3. **Lue's choices** (each with a suggestion):
     - History from 2023 (2022 has no after-tax reconciliation). Suggest keeping 2023; 2022
       would need the tax effects estimated.
     - The write-up deducts stock pay again (owner EPS $0.88 lower in 2026); the base here
       follows it ($11.77, or $12.65 without). Suggest dropping the second deduction, as for
       the other companies (decision 100).
     - Decommissioning trust and pension non-service lines are excluded, as Constellation
       does. Suggest keeping that.
     - Correlation group `ai-capex-megacaps` is a name made up for the write-up's ~20%
       AI-capex bucket (AMZN, META, MSFT, GOOGL, BN, BAM). Suggest one name for all of them.
     - Base FY2026 owner EPS moved from the write-up's $11.31 to $11.77 for the raised
       guide ($12.50-12.80); the FY2031 paths are as written. Suggest re-running Phase 3
       after the 2027-28 guidance (Feb 2027), as the write-up says.
     - Entry bands and T11 (2027 midpoint below ~$13.00) wait for February; the Dec 11 close
       $225.93 is inside the Start band (<= ~$238).
  4. **Price**: $225.93 is the Dec 11 close from a GuruFocus article; check against Tiingo
     after `terminal run CEG`.
  5. **Not done**: text patterns for the release (generation and capacity
     factor are typed from the tables); thesis tripwires T1-T10 (in Lue's earlier phase
     documents). Lue's position and sizing stay out of the public repository.
- **QCOM** (added Dec 12, cloud, from Lue's Nov 4 Phases 1-4 fresh pass, written after the
  FY2026 print; first Mac run Dec 12: 594 pass, 2 fail, 91 flag; decisions 142-143, 174):
  0. **Re-run after decision 174**: `terminal run QCOM && terminal check QCOM`; expected 0
     fails (the Q2 and Q3 FY2018 tax rates become flags). The 91 flags are not reviewed yet.
  1. **Run on Lue's Mac**: `terminal run QCOM`, `onboard`, `check`, `verify`. `terminal
     survey QCOM --match Qct`, `--match Handsets` and `--match DataCenter` to confirm the
     segment EBT concept (assumed to be the consolidated pretax concept), the end-market
     members before FY2026, and whether the new data center segment is worth a chart.
  2. **Owner EPS check**: owner net income should equal non-GAAP net income less the
     printed after-tax stock pay each year (it does in the files: FY2024 $8.46, FY2025
     $10.07, FY2026 $7.73).
  3. **Lue's choices** (each with a suggestion):
     - Acquisition-related charges are one-offs, as Qualcomm reports them, though they recur
       every quarter (mostly amortization). Suggest keeping that; amortization is blank so
       nothing is counted twice.
     - Restructuring is excluded although Qualcomm has had some most years ($427M in Q4
       FY2023). Suggest keeping it excluded and watching the yearly total.
     - The write-up's FY2025 owner EPS is $9.83 (stock pay taxed at about 13%); the printed
       after-tax figure gives $10.07. Suggest the printed one, which the files use.
     - Scenario weights are empty (the write-up gives none). Suggest 25/50/25 if Lue wants
       one expected value.
     - Exit multiple 18x is the write-up's own-history cap [cf]. Suggest checking the
       median against the terminal's price history after the run.
     - The write-up's tripwires (Q1 FY2027 QCT EBT margin at least 20%; FY2027 after-tax
       stock pay above $4.20 a share) are in thesis.yaml as comments; suggest entering them
       as tripwires after the February print.
  4. **Price**: $155.65 is the Dec 11 close from MarketBeat and StatMuse; check against
     Tiingo after `terminal run QCOM`. The write-up used $173.19 (Nov 4).
  5. **Not done**: text patterns for the releases. Lue's position and
     sizing stay out of the public repository.
- **AXON** (added Dec 12, cloud, from Lue's Nov 9 Phases 1-4 + 3.5 full redo; decisions
  148-149; first Mac run Dec 12: 13 fails, fixed in decisions 176-177, rerun to confirm):
  1. **Run on Lue's Mac**: `terminal run AXON`, `onboard`, `check`, `verify`. `terminal
     survey AXON --match TASER` and `--match AdjustedGrossMargins` to confirm the product
     members before 2024 (Axon renamed its lines) and the Software & Services segment
     member; check which concept intangible_amortization picks, and whether the restated
     2023 and Q1 2024 quarters need a basis.
  2. **Owner EPS check**: owner net income should equal non-GAAP net income less stock pay
     after tax at the year's rate, with the 2026 tariff refund out.
  3. **Lue's choices** (each with a suggestion):
     - Stock pay tax: the write-up uses a flat 21%; the files use Axon's own rate (28.5% for
       9M 2026), ~$1.51 against $1.12 for 9M 2026. Suggest Axon's rate, which ties to the
       releases, and keeping 21% as the write-up's stress view.
     - The $18.1M tariff refund for 2025 costs: taken out as a one-off. Suggest keeping it
       out.
     - Litigation, deal costs and payroll tax on stock pay recur most years but are treated
       as one-offs, as Axon reports them. Suggest keeping that and watching the yearly
       total; payroll tax on stock pay is the one most like a running cost.
     - Tier 3: suggest keeping it, as the write-up says.
     - Tripwires: the write-up's operational tripwires are listed in thesis.yaml as
       comments; suggest entering revenue growth, net revenue retention and RPO after the
       Feb 23 print.
  4. **Not done**: ARR, net revenue retention and future contracted bookings before 2024
     (manual_kpis.yaml starts 2024Q1); text patterns. Lue's position and
     sizing stay out of the public repository.
- **Qualtrim check of all 13 (Dec 12, cloud)**: reading files for 12 companies (V added; MA
  and META notes; TSM none by design). Open from the comparison: GOOGL buybacks 2025Q2 and
  2025Q4 are off by $400M in opposite directions (Qualtrim 13,638 / 5,499; terminal 13,238 /
  5,899, in the published Dec 11 data) and 2016Q4 (Qualtrim 3,693, terminal 0): check which
  quarter the filings put the $400M in. AAPL FCF 2016Q3-Q4 and 2017Q3-Q4 and dividends
  FY2016-2017Q2 differ (re-filed facts, decision 112); look on the next AAPL run. Run
  `terminal verify` for every ticker on the Mac (the cloud cannot build the data).
- **Repo visibility**: GitHub shows the repo as public (checked Dec 11), while 01 and the
  README say it is private and `investment_framework.md` is committed on that basis. Lue to
  decide: make the repo private, or take the framework file out. The GOOGL report text was
  kept out of the repo for this reason (only its scenario numbers and labels are in
  scenarios.yaml, as for AMZN).
- **One summary box for the chart legend and the CAGR band** (idea, not decided): try on one
  Financials chart first and show Lue light and dark screenshots.
- **Treasury cross-check on Lue's PC**: DGS10 against Treasury.gov (blocked in the cloud).
  (The price cross-check against MarketWatch is done; see 06.)
- **Shareholder letters**: Ex.99 documents are archived but not parsed (e.g. the 2025Q4
  "325M members" figure is letter text only).
- **More companies** after the NFLX merge (the non-SEC path is decision 120; TCEHY added
  Dec 12).
- **Hosted copy** (decision 66): live at the `pages.dev` link, Cloudflare connected to
  `publisher`. The PC task runs until the GitHub job takes over (next item).
- **Nightly job on GitHub** (decision 67): secrets added, workflow on `main`, first manual
  run green (run #1, 3m 38s; see 06); the PC task `ResearchTerminalNightly` is disabled
  (2026-12-04; `Enable-ScheduledTask` brings it back as a fallback). Left: the first scheduled run and
  the cache round trip (a restored database) are confirmed after tonight. Tiingo's terms:
  their data is now processed on GitHub's servers (Lue to re-read). Dec 13: the retry and
  skip fix (06) is on `v0.6`; the job runs `main`'s code, so it takes effect when `v0.6`
  reaches `main`.
- **Public site for other people** (`--no-prices`, or a price licence): not chosen.

- **GFL** (added Dec 12, cloud, from Lue's Nov 11 Phases 1-4 + 3.5 write-up; nothing run yet):
  1. **Run on Lue's Mac**: `terminal run GFL`, `onboard`, `check`, `verify`. In `onboard`,
     check that revenue is continuing operations (FY2024 C$6,138.8M, FY2025 C$6,615.9M)
     and net income is continuing operations attributable to GFL; add concept_overrides if
     not. Replace entry_price with the Tiingo close.
  2. **Restatement bridge**: the ES revenue the FY2025 40-F states for 2024 (first filed
     C$7,862.0M less restated C$6,138.8M = C$1,723.2M if nothing else moved) was not read.
  3. **Tier**: the write-up says "Tier 2 assets, Tier 3 sizing"; entered as 2. Suggestion:
     keep 2 and let sizing sit outside the repo.
  4. **Stakes value per case**: settled by 294; the C$3.5B common value is retired.
  5. **Margin premise**: as reported, the USA margin fell in Q3 2026 (33.8% vs 36.1%); the
     "+115 bp underlying" is management's. Lue to set the status.
  6. **Tripwires T1-T7** and a typed quarterly ledger (decision 144) are open.
  7. **Run fixes (Dec 12)**: re-run `terminal run GFL` for decision 170 (expect 9 pass, 0
     fail). Typing the quarters (decision 171) would add the quarter checks.

## C. Gaps against the framework (review of 2026-12-04, Nov 14 framework vs the code)

**Status after `claude/framework-gaps` (2026-12-04)**: done: 1 (exit multiples set by
hand per scenario instead, Lue's choice), 2, 3, 4, 7 (SBC part only; no acquired-intangible
amortization line yet, NFLX has none material), 12, 13, 20, 21. Not done from Lue's
approved list: 9 (debt maturity ladder). Not blocked: companyfacts tags maturities only to
2020 because it drops dimensional facts, but the archived 10-K itself (inline XBRL, in
`data/cache/sec/archives/`) tags each note's principal and rate (`DebtInstrumentFaceAmount`,
`DebtInstrumentInterestRateStatedPercentage` per note), and the maturity month sits in the
same table row. Items 5, 6, 8, 10, 11, 14-19, 22-25 remain.

Checked by searching the code: none of these exist yet. "Now" = buildable from data the
terminal already has; "Lue" = needs a decision or input first. Ordered by value within
each group.

Valuation (Phase 3), the core of the method:
1. **Exit-multiple rule from history** (4.2.4) [now]: 10-year median owner P/E from the
   point-in-time history, then lowest of median / 25x / current, 20x while decelerating.
   Today `own_history_cap: 25` is typed into scenarios.yaml.
2. **Expected-return test** (4.4.2) [now]: the 5-year return at today's price, decomposed
   (owner-EPS growth + dividend yield + multiple change to the exit multiple), against 8%
   and 4.5%. Today only the trim / sell-most price lines exist.
3. **Nov 14 gate** (4.2.5) [Lue]: owner P/E at most 25x, PEG at most 2.0 (growth capped at
   20), 30x absolute; `config/framework.yaml` still has the brief's gate (P/E at most 2.5x
   forward growth). Also confirm the 25x/30x interaction (framework 14.2).
4. **Sensitivity grid** (4.2.9) [now]: owner-EPS growth x exit multiple, showing IRR and the
   15% entry price.
5. **Stress cases, finish to the framework's shape** [now]: scenarios.yaml already has EPS
   flat and EPS -15% at 18x / 20x (IRR only). Missing: the three named cases (EPS flat +
   multiple a step down; EPS down, multiple flat; both) each with its implied year-5 price.
6. **"Where it trades" row** [now]: owner-earnings yield, owner P/E base and next year,
   plus a one-line "do the methods agree" (IRR band vs gate vs spread).

Earnings reconstruction (Phase 2):
7. **Owner EPS bridge, Nov 14 definition** (4.2.2) [Lue]: GAAP EPS -> non-GAAP -> minus
   after-tax SBC -> plus after-tax acquired-intangible amortization, line by line. The
   code uses the brief's simpler definition (DECISIONS 22). Needs: switch or show both,
   and the tax rate for SBC.
8. **Owner earnings vs cash cross-check** (4.2.2) [now]: owner earnings vs FCF minus SBC for
   each full year; flag a gap over ~10%.
9. **Financing and dilution line** [now, from 10-K XBRL]: debt by instrument, rate,
   maturity ladder, fixed vs floating, interest burden; share count trend already exists.
10. **Sources-and-uses schedule in scenarios** (4.2.8) [Lue: driver paths]: yearly FCF and
    where each dollar goes (buybacks, debt, dividends); share count path with SBC issuance.
11. **Management targets with the haircut** (4.2.8) [Lue: targets]: two-thirds of promised
    margin expansion, 90% of promised revenue CAGR.

Business (Phase 1):
12. **Liquidity screen** [now, cheap]: average daily dollar volume vs $20M, now that volume
    is stored.
13. **Return on capital with the formula shown** [now]: e.g. after-tax operating income /
    (debt + equity - cash), yearly.
14. **Price-gouging screen** [partly Lue]: price vs volume (for NFLX: revenue per member vs
    members). Members stopped being reported in 2025, so the screen must say "not
    observable" from then; Lue decides what replaces it.
15. **Geographic concentration** [now]: region shares of revenue (regions already in
    Operations).
16. **Admiration flag and Gate Zero** [Lue]: fields in thesis.yaml (NFLX is an
    admiration-lesson name per framework Part 10), shown on the position card and capping
    the size at half the tier cap.

Sizing and portfolio (Layer 3, Phase 3.5):
17. **Size = minimum of tier cap, look-through cap, correlation-group cap, drawdown
    tolerance** [Lue: caps]: the pieces exist; the minimum and the 50%-fall test do not.
18. **Cash range 5-10%, blended across accounts** [Lue: portfolio files].

Workflows (Part 7) and records:
19. **Post-earnings scorecard** (7.1) [now, once checkpoints exist]: each checkpoint with
    expected, actual, read; tripwires scored; "changed because of business or price".
20. **Passed-ideas log** (Phase 4) [now]: date, price, reason, buy zone, what would prove the
    caution wrong; graded later against price.
21. **Tripwire export for the daily newsletter prompt** (7.7) [now]: tripwires and baselines
    by fiscal period, no calendar dates, with the escalation wording.
22. **Owner labels** (Part 5) [now]: [mine] / [cons] / [mgmt] / [news] next to the existing
    [filed] / [derived] / [est].
23. **Report header and file naming** (Part 6 header, 11.3) [now]: days since the last
    earnings report, Treasury source, "supersedes" line; `TICKER-Phases-1-4-MonDD-YYYY.md`.
24. **Peer row / competitor comparison** (7.4) and **watchlist compile** (7.5): after a
    second company is in.
25. **Annual XIRR vs a shadow S&P 500 portfolio** (Part 6, annual) [Lue: all cash flows in
    lots, sells included].

Deliberately not built: Layer 7 (drafted, not adopted); consensus P/E bands; technical
stop-losses (framework "deliberately not adopted").

## D. Phase research (v0.6, Dec 15)

Track research questions in `10-phase-research-progress.md`. No name is research-only
now. The decision layer in A stays deferred.

## E. Company review, December 2026 (29 companies)

All 29 companies were reviewed company by company (worklog, 2026-12-20). What was fixed is
in the per-company commits; this section holds what the review left for Lue to decide and
the shared site follow-ups.

### Questions for Lue

Chart reading and shared definitions:
1. **Bad-news growth colour**: debt increases (BAM borrowings +133%, CNSWF net debt, GOOGL
   total debt) are green and falling share counts red; dilution (INTC +17%) is green. Should
   colour say good/bad or only up/down?
2. **Lumpy quarterly flows** get a quarter-versus-quarter CAGR (ASML cash from operations
   +1978%, BAM capital raised, CDNS cash taxes, CNSWF FCF After SBC): use trailing four
   quarters for flows?
3. **The same Total CAGR row** is repeated on several revenue charts (AAPL, AVGO, CDNS):
   focus a different series on the second and third chart?
4. **Owner EPS on Operations**: generic comparisons moved to Financials, which starts
   from filed diluted EPS plus per-share items ($5.47 as released for MLM, versus $5.46
   from owner net income ÷ diluted shares). CEG still charts its separately reported
   adjusted operating EPS alongside GAAP and owner EPS; its owner comparison uses the ratio.
5. ~~Combined SG&A is missing from the Costs stack~~: done, its own part (decision 310) at AAPL,
   ASML, AVGO, AXON, BN (years), GE, GFL, INTC, ISRG, MLM, QCOM, SPGI, VMC and WM. Still open:
   - Done too: "Other costs" fills the gap to the total (decision 310, rule 5).
   - Look at the largest "Other costs" at each company's turn: Visa's is 74% of the year's costs
     (pay, network and processing, and more), Amazon's 18%, Mastercard's 19%.
   - ASML's SG&A for 2023Q1-2024Q3 is not typed: those statements are not in the local archive.
6. **Double-click reset vs click-to-expand**: clicking a card opens the dialog, so a
   double-click does not reset zoom in the grid (inside the dialog it does); grid and card
   also differ. Decide the interaction, or turn double-click reset off in cards (07 says one
   or the other).
7. **`unaffected_by` and the CAGR band**: the flag clears the growth-line marker for an
   acquisition a series does not hold, but not the band's `*`. WM's Collection and Disposal
   lines and East/West tiers therefore star Stericycle although they hold none of it; SNPS's
   EDA chart stars Ansys for the same reason. Extend the flag to the band?
8. **Decision 244 blanks**: a fourth quarter minus nine months is left blank where the nine
   months were recast (GOOGL 2019Q4 Google Network, MLM 2025Q4 East/West, SPGI 2025Q4
   Ratings and Indices operating profit, MSFT 2017Q4 old segments). Keep blank, or show with
   a marker? The reverse case also exists at QCOM (only the year was recast, not the
   quarters): the end-market chart starts at FY2022 Q1.
9. **META cash**: the Cash bar is cash and equivalents only ($11.2B at 2026Q3) beside total
   debt $83.7B; Meta's own liquidity including marketable securities is $82.45B. Include
   securities, per company or in the shared definition?
10. **META Reality Labs**: the band focuses revenue; the segment's loss would show only
    "—" CAGRs. Leave as is?
11. ~~BN as a half-year filer~~: not needed; BN's quarters are typed (decision 249).
12. **MSFT basis changes**: there is no `bases` key, so Activision (closed 2023-10-13) gets
    no `*` break (Nuance was smaller). Add one? Also Azure "Actual" +9.0 pts compares FY27
    Azure with FY26 "Azure and other cloud", and nothing marks the definition change (the
    recast FY26 Q1 is also 39%, so the number holds); and the M365 chart opens on seat
    growth although the revenue-per-seat gap is the subject.
13. **BAM**: Oaktree is a break on every series, but some fee-related series may have
    included Oaktree at 100% before it; check the release definitions. BAM revenue also
    includes unrealized investment income.
14. **MLM**: the 2021-2023 mix-adjusted price increases are partly "or X percent on a
    mix-adjusted basis" (not all called organic) and are left off the mix-adjusted price
    chart; add them? Financials TTM equity and total assets are blank for 2024Q3 and
    2025Q1-Q2 (continuing-operations basis): `balance_first_filed` fills only cash and debt;
    should it cover all balances?
15. **SAFRY**: type the 2024H1 IFRS figures (prior-year column of the H1 2025 report) to
    fill TTM? Should the buybacks chart focus share count instead of buybacks growth?
16. **MA**: rebate growth is missing 2020Q1 and 2022Q4 (wording not found in the releases).
17. **GOOGL**: "Free cash flow and funding" opens on total debt rather than free cash flow.
    Its release archive has no Exhibit 99 at all because the file names are
    `googexhibit991q42025.htm` (a letter before "exhibit"); widen the EX99 pattern? Q4 paid
    clicks, cost per click, impressions and cost per impression are confirmed absent from
    the 10-K and the Q4 release, so their dashed Q4 bridges stay inferred (decision 245).
18. **AVGO**: FY2025 Q4 AI revenue has no dollar figure in the release (it states only the
    +74% growth), so the bar stays blank; nothing to back-solve. EBITDA is blank for FY2020
    to FY2024 quarters because the 10-Qs tag amortization only with right-of-use assets.
19. **CEG**: companyfacts has no Q3 2026 10-Q figures although the XBRL is in the archive;
    read core metrics from the archived instance when companyfacts lags (code change)?
20. **ROAD**: nine releases (Dec 2018 to Feb 2022) are not archived because their names do
    not match the Exhibit 99 pattern (`earningsrelease-q12019.htm`,
    `pressrelease_020422.htm`). Q3 and Q4 FY2024 buybacks are tagged only as an extension
    concept (`road:`), so those quarters and their TTM are blank. The write-up's
    transformative acquisition expenses are kept as a cost; confirm.
21. **TSM**: Q4 revenue mix is the management report's rounded percentages (replace with
    the 20-F note); the VIS gain's tax (12%) is an estimate until the 2026 20-F; wafer
    shipments, guidance vs actual, monthly revenue and top customers are not charted
    (each needs a chosen source).
22. **TCEHY**: the Q3 2026 filing prints 9,125M weighted diluted shares against the
    derived 9,156.8M; switching needs the filed numerator.
23. **V**: correlation group still null (the write-up reads V alongside MA; e.g.
    `payments` for both); amortization is annual-only, so the "+ amortization" switch stays
    blank; ASC 606 was adopted without restating earlier years, so no basis break.
24. **QCOM**: the write-up's scenarios and choices are in the QCOM section; the review
    adds that the end-market chart cannot be extended back across the year-only recast
    (above), and extreme effective tax rates distort after-tax stock pay in some quarters.
25. **SPGI**: the Q3 2026 10-Q discloses $2.6B cash paid for ASR shares
    where the quarter's cash-flow buybacks are blank; do not add it to the nine-month total.
    The remaining choices (correlation group, itemized one-offs) are in the SPGI section.
26. **SNPS**: disposition-specific basis markers; whether the FY2026 Q4 owner-EPS
    adjustments follow the existing policy; whether the buybacks chart reflects cash paid
    for the ASR or the delivered-share amount; whether the gate uses a forward base
    (currently the engine uses one FY0 for both IRR and gate); whether time-based revenue
    holds any Ansys (growth stays blocked until the 10-K says). The Q3 FY2026 buyback price
    (~$735) reflects the $1B ASR's partial delivery until it settles Jan 5, 2027.

Per-company choices already listed in section B (AVGO, QCOM, MLM, PLTR-like write-up
conditions, ROAD, SPGI, SNPS, TCEHY, TSM, V, WM) remain there; they were not repeated above.

### Shared site follow-ups from the review

Fixed in the review wrap-up (worklog 2026-12-20):
- footer says "non-SEC company reports" for SAFRY, TCEHY and CNSWF instead of "SEC XBRL";
- `terminal show` names H2 = 2 x FY - H1 as the half-year derived share count;
- a margin line breaks at a restatement without dropping the first value on the new basis;
- a bar chart with no year-earlier values leaves out the YoY trace and its empty right axis;
- a Financials card blank in the selected view points to Annual when the annual view has
  figures (TCEHY buybacks).

Left open:
- **Empty Financials cards with no reason yet** (decision 310): BAM, BN, BRK-B, CNSWF, GFL and SAFRY,
  listed in `TO_REVIEW` in `tests/test_sga_and_blanks.py`. Give each a `blank_reasons` text or fill it.
- **Double-click reset vs click-to-expand** (question 6).
- **Half-year edge cases**: TTM at H1 could use the FY row; SAFRY's diluted-shares card
  starts at 2024H1 while other cards start 2024H2 (question 15).
- **`unaffected_by` in the CAGR band** (question 7).
- **Archive EX99 names**: Workiva "exx991x" and "xexhibit991x" and print-house/date names
  now match; GOOGL's `googexhibit...` and ROAD's older names do not (questions 17, 20).
- **AVGO 2025Q4 AI revenue** blank because the release gives only +74% yoy; no dollar value
  exists to show (question 18).
- **CEG archived 10-Q**: companyfacts lacks Q3 2026 figures though the XBRL is archived;
  reading core metrics from the archived instance when companyfacts lags is a code change
  (question 19).
- **Home page follow-ups** (decision 277): the hurdle is one 15% constant, while each
  scenarios.yaml has its own `target_return` (all 0.15 today); read it per company if one
  changes. New companies need a display group in `site/export.py` (`HOME_GROUPS`),
  separate from the research folder. A GOOGL Form 4 line is dated
  2027-01-25, after today (not yet looked into). AMZN
  has no tier and an EDGAR-capitals name; CNSWF, SAFRY and TCEHY have no next print. A
  search box (type a ticker or name) was discussed, not built. Not tried on a real phone.
- **6-K earnings markers, gaps** (decision 272): TSM 2015Q3 has none (no TSM filing on
  EDGAR between 2015-10-08 and 10-26); GFL has none before 2020Q1 (FY2019 was in the IPO
  prospectus). The subsidiary and renamed-entity rule has no real case yet.
- **BN's new parent** (CIK 0002161815, decision 270): its companyfacts hold no financials
  yet and its 6-K covers tick Form 20-F. A 20-F in IFRS (about Mar 2027) flows in through
  `fact_ciks`; a 10-K in US GAAP needs `taxonomy`, a restatement break and probably the
  `cik` switched. The archive and filings passes still read only the old CIK for filings
  other than Form 4s. Watch for the old CIK filing anything periodic for 2026.
- **Insider display names** (worklog 2026-12-21, names and dates): a new reporting owner
  whose Form 4 name is filed first-last or has a two-word surname reads wrong order until it
  gets a sourced `insider_names` entry in company.yaml (seven so far). Nothing flags one
  automatically; recheck the Company tab's names when a company's board or officers change.
  Joint filings with entities (ROAD's SunTx filing) show the entities as filed, in capitals.
- **Headcount left blank**: ROAD's 10-K states 2,013 salaried and 5,448 hourly employees
  with no total (not summed: the value must be the filing's); BAM's 10-K and BN's 40-F say
  "over 5,800 … professionals and employees" with no as-of date. The Company tab says why.
- **Manual profile facts** (decision 267) are point-in-time: recheck CEOs and headcounts at
  each annual report. CNSWF's headcount is at 2024-12-31 (2024 AIF); the 2025 AIF is on
  SEDAR+ only. Safran's 2025 URD gives two Dec 2025 headcounts (110,778 in the workforce
  table, used; 110,535 in section 1) without reconciling them. US OTC/ADR listings for
  CNSWF, SAFRY and TCEHY appear in no company document, so Exchange omits them.
- **Piotroski still blank**: ROAD, SNPS, WM (acquisition basis break; clears with the next
  10-K that has two full years: WM FY2026, ROAD and SNPS FY2027); BAM, CNSWF, SAFRY, TCEHY
  (no Dec 2023 balance sheet; Lue, Dec 21: don't type them; BAM computes from its FY2026
  10-K). CEG gross margin and BRK-B leverage stay n/a with no proxy (Lue, Dec 21).
- **KKR rows** remain in `data/terminal.db` (filings, prices, insider trades) after its
  removal (decision 191); only the stale `KKR.js` export was deleted. Harmless; left.

### Data and operations still to revisit after filings

- WM: when the FY2026 10-K is filed (Feb 2027), remove the `first_filed` operating-cost
  entries (and D&A entries) from company.yaml so 2025 carries accretion; until then 2025
  costs stay first filed, matching the FY2025 10-K and Q4 release.
- SPGI: 2026Q3 FCF and SBC stay blank until the Q2 2027 10-Q restates H1 2026 on
  continuing operations (decision 217).
- TSM: FY2025 typed from the audited 6-K stays until SEC companyfacts includes it; the
  13 flags (3 quarter_sum buybacks, 10 typed 2021 restatements) need no action.
- TCEHY: quarterly and TTM buybacks stay blank by design (Tencent prints annual and
  interim totals only); the Annual view still shows FY2023-25.
- AVGO, ROAD and others: FY2026 10-K checks where listed in section B.

### From the 11-year price history (decision 256, worklog 2026-12-21)

- **Spin-offs in price CAGRs**: prices are not adjusted for spin-offs (price only, as for
  dividends), so price CAGRs across one leave out the value handed to holders: BN (BAM Re
  2021, BAM 2022, now listed as `price_distributions`) and CNSWF (Topicus 2021, Lumine 2023;
  Tiingo books no event for the OTC line, so nothing flags them). Lue to say whether a
  total-return or spin-adjusted view is wanted; not built.
- **MSFT `buyback_price` flag, FY2017 Q1**: explained (DATA_NOTES MSFT): cash repurchases
  include tax-withholding shares that the 63M program count excludes. Kept as a flag.
  Optional: price the check from `StockRepurchasedDuringPeriodValue` where tagged.
- **MSFT valuation history** starts 2016-10-20 (the FY2017 Q1 10-Q) instead of 2017-01-03:
  50 points with price, market cap, EV, P/B and the Treasury yield; TTM multiples blank
  (no FY2016 quarters). Every other company's valuation history starts where it did.
- **Technicals drawdowns and open gaps** now span the 11 years for every company, so older
  drawdowns (AAPL 2015-16) enter the top list; the 3Y/5Y ranges of short-history names (CEG,
  CNSWF, SAFRY, TCEHY, BAM, ASML) now hold their whole window.

### Scenario case set (decision 259 proposed, worklog 2026-12-21)

Fill from the research; never invented. The Scenarios tab shows each missing case as a
"Not in research" placeholder until then.

- **December refresh done** (decision 274): BRK-B, SAFRY, GFL, BN, BAM, CEG, QCOM, MA, V,
  SPGI and SNPS now use the Dec 12-15 research; MSFT moved to Dec 22 (279). Left from it:
  - AMZN's bear and bull mapping comes from decision 248's weight order; the report never
    says "bear" or "bull".
  - WM's null probabilities are Lue's choice.
  - Dividend method: the engine pays a pre-tax payout of each year's EPS. Reports that tax
    dividends and grow them separately read lower: QCOM Bull 15.6% vs 14.8%, SAFRY
    (prior-year dividend paid in May) ~0.2 pt. BAM now states its yearly dividends (302), before tax.
    An after-tax dividend model would be an engine-wide decision.
  - Gate basis: the engine uses FY0 P/E and FY0-31 growth where MA, V, SPGI and SNPS
    reports use FY27 or consolidated figures.
  - Conditional caps to check by hand at the next print: BAM 20x (Feb 2: fee-related earnings
    growth below 14.6%).
    The engine's dead-anchor test reads the terminal tripwire, not these triggers.
  - MSFT: the calculator and buy zone label calendar years "FY"; the Anthropic gain in the
    base and the PEG growth basis are still open.
  - CEG: replace FY26 $11.77 with the filed figure after the Feb 23 print. BRK-B: roll after
    the Q4 10-K. SAFRY: recheck at the Feb 9 FY26 results.
- **TCEHY after the Dec 14 refresh**: the engine averages the four case IRRs (7.0458% at
  $44.77). The report's 7.2% is reproduced by taking one IRR on the mean exit cash flow
  (weighted FY31 EPS RMB31.3425). The engine's gate uses FY26 EPS and FY26–31 growth;
  the report uses FY27 EPS and FY27–31 growth. Both pass; the two forward gate inputs
  remain open. The FY31 haircut is now shown separately from the FY26 flat stress.
- **Seven chip cases** (291, 299): score the signals in their Dec 24 reports at the next prints
  (TSM about Jan 14, 2027, ASML Jan 27, INTC late January, QCOM about Feb 2–3, CDNS about Feb 16,
  SNPS late February, AVGO about Mar 11) and add a log row. Watch the shared Bear's AI-spending
  path (the four cut 20% in 2029, flat 2030, +10% 2031) and the separate stress tests: customers
  designing their own chips (AVGO), AI replacing engineers or licences (SNPS, CDNS), China
  (ASML, SNPS, CDNS), Samsung or AI orders (QCOM), Intel's next process and factory spending.
  Survival answers: TSM, ASML, QCOM and SNPS yes; AVGO, INTC and CDNS probably.
- **MLM, VMC, ROAD, WM and GFL cases** (294, 298): score the signals in their Dec 24 reports at the
  next releases. WM reports Feb 3, 2027; the other dates are unconfirmed. Weak points: VMC's Bear
  exit of 18× is 9.0× EBITDA, under its 2008 low of about 10×; VMC survives a full 2008-11 on MLM's
  tons but not on its own; GFL's Bear recovers only 0.6% from its low; ROAD's Bear size is borrowed
  from MLM's record. Watch WM cash conversion and collection volumes, and GFL
  cash tax, SECURE's margin and deal prices. GFL's stakes are now per case, and the
  Technicals buy zone uses the same Base stakes as the Scenarios entry line.
- **Price of record differs from the yaml `as_of` close** (report, not changed):
  SAFRY (report's derived ADR $86.28 vs the $84.42 Dec 10 close), SNPS ($435.00 Dec 11;
  yaml as of Dec 17, decision 248), AMZN ($249.72 Dec 10), GOOGL ($273.47 Dec 10),
  CDNS ($300.29 Dec 11; yaml Dec 7). None of the Tiingo closes on the yaml dates is more than
  5% from the old hand quote.
