# 03. Phases

Status as of 2026-12-04. All work so far is for NFLX.

## Branches (version scheme from 2026-12-04)

Repo: `github.com/XinlueLiu/stock_fundamental_research_terminal` (private).

| Branch | Role | State |
|---|---|---|
| `main` | latest release; source for the nightly build (decision 67) | `v0.9` at `383e3c8` |
| `v0.1` | release 0.1, kept | everything through the framework gaps (`d1eb3c0`) |
| `v0.2` | release 0.2, kept | = `main`: site work, log axis, hosted copy (`a7dbf46`) |
| `v0.3` | release 0.3, kept | = `main` plus one docs commit (`79055bc`) |
| `v0.4` | release 0.4, kept | = `main` plus one docs commit: MSFT, SNPS, CDNS and the framework for adding companies |
| `v0.5` | release 0.5, kept | = `main` plus one docs commit |
| `v0.6` | release 0.6, kept | branched from `v0.5` on 2026-12-08; `db11470` |
| `v0.7` | release 0.7, kept | `0f7efd5` |
| `v0.8` | release 0.8, kept | `a9911b4` |
| `v0.9` | release 0.9, kept | `383e3c8` |
| `v0.10` | development: **all new work goes here** | branched from `main` at `383e3c8` |
| `publisher` | built site only (orphan, one commit), served by Cloudflare Pages | force-pushed nightly by `terminal publish` (decision 66); never merge or branch from it |

Release step (Lue decides when): fast-forward `main` to the development branch (e.g.
`v0.3`), then branch the next one (`v0.4`) from `main`. Older version branches are kept.

### History: the phase branches (merged into `main` / `v0.1` on 2026-12-04, then deleted)

All were stacked in one line, so `main` was fast-forwarded to the newest (no merge
commits). PRs #1 to #7 on GitHub belonged to these branches.

| # | Branch | Base | PR | Status |
|---|---|---|---|---|
| 0-1 | `claude/phase-0-1-nflx` | `main` | #1 | open; 431 checks pass, 20 golden quarters match |
| 2 | `claude/phase-2-dashboard` | phase-0-1 | #2 | open; approved by Lue after a live run (0 fails) |
| 3 | `claude/phase-3-judgment` | phase-2 | #3 | open; gate partly pending Lue's inputs |
| site | `claude/static-site` | phase-3 | #4 | open; Lue signed off (static site only) |
| 4 | `claude/phase-4-valuation` | static-site | #5 | open; some golden rows pending Lue's inputs |
| 5 | `claude/phase-5-breadth` | phase-4 | #6 | open; Lue's private inputs pending |
| 6 | `claude/phase-6-verification` | phase-5 | #7 | open; 0 fails, waiting for Lue's review |
| docs | `claude/project-handoff-docs` | phase-6 | none yet | this handoff folder; committed locally, Lue pushes |
| tech | `claude/technicals` | project-handoff-docs | none yet | Technicals tab + MarketWatch price cross-check; committed locally, waiting for Lue's review |
| gaps | `claude/framework-gaps` | technicals | none yet | framework gap items Lue approved (Dec 4); committed locally, waiting for Lue's review |

To start new work: check out the development branch (`v0.10` now) and commit there.

## Phase 0 and 1: SEC fact store, normalization, checks (PR #1)

- **What**: uv project; SQLite fact store; SEC client (User-Agent, 10 req/s, disk cache);
  companyfacts loader (original and latest value per fact, restatement log); fiscal
  calendar by dates, de-cumulation of YTD values, Q4 diluted shares = 4×FY − 3×9M; split
  basis by filing date (NFLX 7:1 in 2015, 10:1 effective 2025-11-14); metric → ordered
  concept candidates (company overrides); clean view from `adjustments.yaml`; per-share
  conventions (a) and (b); CLI `fetch`, `build`, `check`, `show`, `export`.
- **Checks**: quarter sum = FY ($1M), derived quarter = tagged 3-month value, FCF =
  company-reported FCF ($1M), NI / diluted shares = EPS ($0.01), split continuity,
  restatement log, golden tests; a check report every run.
- **Gate**: all golden values in `tests/golden/nflx.yaml` (seven quarters from the brief,
  FY FCF 2023-2025, TTM FCF ex-SBC per share 2.538 reported / 1.886 clean). Met: 431
  checks pass, 20 golden quarters match. History later extended to FY2015.

## Phase 2: prices, Treasury, dashboard (PR #2)

- **What**: Tiingo daily prices (Lue chose the free plan; personal use only), our own
  split adjustment from company.yaml with the feed's split events cross-checked; FRED
  DGS10; ranges 1D…10Y with change and CAGR; Quarterly/TTM/Annual with growth;
  point-in-time valuation multiples (each day uses the latest filing public that day);
  `terminal update` as the daily job at 1:05 PM Pacific.
- **Gate**: met; Lue ran it live on the PC (0 fails after a split-ratio tolerance fix,
  relative 1e-4). The original Streamlit dashboard was replaced in the static-site
  branch.

## Phase 3: judgment layer (PR #3)

- **What**: owner EPS (diluted EPS minus after-tax one-offs; open years use consensus
  snapshots), quality gates, spread rule with history and tier lines, buyback analytics
  (dollars, average price, % of FCF, share count change), trend tripwire A (3
  decelerating quarters totalling 5+ points; met for NFLX: 17.6 → 16.2 → 13.4 → 11.8),
  company tripwires and premises from thesis.yaml, the decision log
  (`terminal decide`), the not-verified list. Rules in `config/framework.yaml`.
- **Gate**: buybacks and trend tripwire rows match the spec (Lue's Nov 10 / Nov 22 NFLX
  reports). Pending: FY2026 owner EPS 3.07 (needs the Q4 2026 consensus snapshot and the
  layoff tax rate) and the FCF / net income 0.75-0.79x basis. See 05.

## Static site (PR #4)

- **What**: Lue decided (Dec 4) to replace Streamlit with a static HTML/CSS/JS site using
  Plotly, for full design control and richer interaction. `terminal site` exports
  check-gated data as `.js` files (so `file://` works). Lue signed off; Streamlit removed.
  Public hosting only with `--no-prices`. Lue's own hosted copy (prices kept, Position tab
  out, unlisted link, no login) is `terminal publish` to Cloudflare Pages, nightly
  (decision 66, 2026-12-04).

## Phase 4: valuation engine (PR #5)

- **What**: `scenarios.yaml` with bear / base / bull / structural-stress scenarios (driver
  paths or a direct FY+5 owner EPS), 5-year IRR grid by exit multiple, history cap and
  dead-anchor cap applied, re-rating test (one tier lower), probability-weighted IRR (only
  when probabilities sum to 1), 15% entry price, trim line (Treasury + 3) and sell-most
  line (Treasury), reverse DCF, stress cases; `terminal value`; Scenarios tab with
  in-browser what-ifs.
- **Gate**: matches the spec on base IRR at 20x (17.4%), re-rating IRR at 18x (14.9%), 15%
  entry ($64 / $71), trim line ($87 / $97), reverse DCF (11%). Pending (flags, not
  tuned): sell-most line ($100.65 / $111.84 vs spec $100 / $111), EPS-flat stress
  (-2.88% vs -2.8%), base FY31 owner EPS 7.13 from drivers (entered directly for now).

## Phase 5: breadth (PR #6)

- **What**: EDGAR filing index; Form 4 insider trades (filed XML); 10-K headcount; profile
  (CEO, SIC), beta vs SPY, Piotroski; 8-K news by item plus `news.yaml`; consensus
  snapshots in `estimates.yaml` with revisions, cut-chain and staleness warnings; position
  card (mode caps, tranches, 48-hour rule), debates, checkpoint calendar; private
  `portfolio/` with tax lots and wash-sale windows; portfolio view by tier, correlation
  group and fund look-through; `terminal report` (Markdown report); Company and Position
  tabs.
- **Gate**: next print date (about 2027-01-19) and correlation group match. Pending Lue's
  private inputs: thesis position (doubt mode, 4% cap), lots, estimates snapshots,
  debates. See 05.

## Phase 6: verification and the local filing archive (PR #7)

- **Asked by Lue**: a phase purely for verification (agentically check Qualtrim Insights,
  and other sources); then "what's filed is filed": keep 10 years of 10-K/10-Q/earnings
  reports locally; then build Qualtrim's operating numbers ourselves from the filings.
- **What**:
  - `terminal archive`: every 10-K, 10-Q (+ amendments) and earnings 8-K (Item 2.02) of
    the last 10 years, downloaded once (primary document, XBRL instance, FilingSummary,
    statement R files; Ex.99 shareholder letter/press release for 8-Ks), SHA-256 in the
    `archive` table, never re-fetched; `verify` re-hashes. NFLX: 84 filings, 462
    documents, ~160 MB, about 7 minutes the first time.
  - Operating KPIs from each filing's own XBRL (`metrics/kpis.py`): revenue by region
    (UCAN, EMEA, LATAM, APAC) + DVD, content additions, cash paid for content [derived],
    content amortization, content obligations (current, non-current, off-balance-sheet),
    content assets, paid memberships by region (2017Q4-2024Q4).
  - `terminal verify`: tie-out of companyfacts quarters to the filings, identities, and
    dated third-party cross-checks; writes `data/reports/<T>-verification-<date>.md`.
  - Operations and Verify tabs.
- **Results (2026-12-04)**: tie-out 369 values (348 match the first filing, 21 match a
  later restatement, 0 fail); regions + DVD = revenue in 31/31 quarters (4 within DVD
  rounding); content obligations add up 41/41; Qualtrim cross-check 182/205 match, the
  rest are definition differences (EBITDA adds back content amortization; cash includes
  short-term investments, 2025Q3 still ~0.05B off; Q4 shares are the FY average; 2025
  memberships carried forward / rounded 325M).
- **Not done**: second price source and Treasury.gov DGS10 check (both blocked from the
  cloud environment; run them on Lue's PC); Ex.99 letters archived but not parsed.

## Technicals (branch `claude/technicals`)

- **Asked by Lue (Dec 4)**: a Technicals tab with 1M / 6M / 1Y / 5Y charts, per framework
  7.3; use the MarketWatch CSVs in `data/technical/`; can new daily data come from
  MarketWatch agentically.
- **What**: `prices` table now stores high, low and volume (from the existing Tiingo cache,
  no new download); `metrics/technicals.py` (decisions 44-46); `terminal technicals NFLX`
  writes `data/reports/NFLX-Technical-Map-MonDD-YYYY.md` (framework 11.3 naming);
  Technicals tab; MarketWatch CSV cross-check in `terminal check` (decision 47).
- **Daily data**: Tiingo stays the daily OHLCV source (already in the 1:05 PM update).
  MarketWatch is not fetched automatically, by the terminal or by an agent in the browser:
  its terms do not allow automated downloads (brief rule 5). Lue's by-hand CSVs remain the
  second source; drop a new year file into `data/technical/nflx/` whenever you like.
- **Results (2026-12-04)**: 143 tests pass; `terminal check NFLX` 930 pass, 0 fail, 99 flags
  (94 before + 5 new MarketWatch flags; details in DATA_NOTES). Map: all three trends down,
  RSI 41, death cross 2025-12-05, last close $59.78 inside the zone (top $70.90 = 15% at
  20x; $63.81 at 18x).
- **Not done**: timing rules inside the zone (Lue's to write); the earnings-reaction table
  covers only releases in the stored filing index (13, back to 2024-01).

## Framework gaps (branch `claude/framework-gaps`)

- **Asked by Lue (Dec 4)**, from the gap list: (1) exit multiples set by hand, bear 18x /
  base 20x / bull 22x; (2) where 8% comes from (answer: it is the trim line, Treasury + 3;
  the 12 / 18 / 22 are the scenario returns); (3) adopt the Nov 14 gate; (4) owner EPS
  with and without SBC side by side, tax rate from the filings; (5) sensitivity grid;
  (6) quick wins.
- **What**: scenarios.yaml multiples; income tax and pre-tax income as filed metrics, the
  effective tax rate [derived] tied to the filed rate (check `tax_rate_tieout`); after-tax
  SBC, owner EPS after SBC (quarters, FY = sum); Financials toggle cards (FCF & SBC, owner
  EPS & SBC); owner EPS table with tax rate and after-SBC column; expected return at
  today's price decomposed, vs floating trim / sell-most lines; Nov 14 gate (config
  `valuation_gate`; old gate removed); sensitivity grid; return on capital and liquidity
  rows; passed-ideas log via `terminal decide --decision pass`; `terminal tripwires`
  newsletter export; company.yaml `fact_exclusions` (first use: NFLX 2017 Q4 income tax
  mis-tag, Lue's decision).
- **Results (2026-12-04)**: 161 tests pass; `terminal check NFLX` 1047 pass, 0 fail, 99
  flags. NFLX at $59.78: expected return bear 10.9% / base 19.0% / bull 22.8% (bull capped
  to 20x by the dead-anchor rule); base "hold" (trim below 8.07%, sell most below 5.07%);
  gate pass (owner P/E 19.5x, PEG 1.06); return on capital 35.8%; liquidity $2.6B/day;
  FY2025 owner EPS 2.530, after SBC 2.457.
- **Not done**: debt maturity ladder (companyfacts has maturities only to 2020; needs the
  10-K debt note from the archive); scenarios on the after-SBC basis (Lue's numbers).

## Hosting and the nightly job (`v0.2` / `v0.3`, on `main`)

- **What**: Lue's hosted copy at the `pages.dev` link: `terminal site --no-private` (no
  Position tab), `terminal publish` to the orphan `publisher` branch with a neutral commit
  identity, Cloudflare Pages deploys it (decision 66). The nightly build runs on GitHub
  Actions from `main` at 04:59 UTC, so the PC can be off (decision 67); the Windows task is
  disabled and kept as a fallback.
- **Status**: live; first manual run green 2026-12-04; Lue can re-run it from Actions >
  Nightly site.

## Site redesign (`v0.2` / `v0.3`, on `main`)

- **Asked by Lue (Dec 4)**: less text, one clear question per tab, readable charts.
- **What** (decisions 65, 68-80): spiky valuation charts on a log axis; crosshair hover with
  the exact day and the one-day date shift fixed; Financials colours (orange = YoY only),
  one diluted-shares chart, one costs chart, YoY outliers marked off scale; Overview CAGR
  band on the price chart, Treasury chart removed; Operations moved after Financials, with
  value-only hovers and a region total; Scenarios as "the return if you buy today" (case
  tiles, your-scenario calculator, details closed); Framework as a scorecard (gate limits
  set, organic-revenue placeholder and spread rule removed, owner EPS bridge, buybacks as
  price paid vs share price); Technicals as tiles, price chart, one indicator row,
  reference closed; Company website and no consensus. Report-only data (spread rule,
  not-verified list, manual KPIs, consensus, gaps, the technicals statement) stays out of
  the site export.
- **Status**: on `main` (`b188c5f`), published by the nightly job. 171 tests, ruff clean,
  `terminal check NFLX` 1047 pass, 0 fail, 99 flags.

## Handoff docs (this folder)

- Asked by Lue (Dec 4): a complete document set so any model can pick up the work from
  it alone, updated after every piece of work; done locally first.

## Adding companies (`v0.4`, in progress)

- **Asked by Lue (Dec 6)**: a framework to add new companies; Microsoft first, complete on
  every tab, from Lue's MSFT Phases 1-4 report (Dec 6) which lists the operating charts,
  the one-offs and the management-only numbers to show.
- **Done so far**: `terminal add` and `terminal onboard` (decision 86); operating metrics
  and the Operations tab from per-company YAML (decision 87); MSFT on the standard tabs
  (history from FY2017, decision 88); two bugs only a second company showed (an uncommitted
  delete locked the database during `terminal run`; the headcount sentence parser).
- **MSFT complete on every tab (Dec 6, decisions 89-94)**: 12 Operations charts from XBRL,
  filing text, the recast 8-K and the earnings calls; the OpenAI marks as one-offs (clean EPS
  = Microsoft's non-GAAP); owner EPS on the Nov 14 definition; the base scenario. MSFT checks
  673 pass, 0 fail. Guide: 04 "Adding a company".
- **Then (Dec 6)**: MSFT cross-checked against Qualtrim (12 series stored in
  companies/MSFT/crosscheck, `terminal verify` 12/12; every same-definition quarter matches;
  one Qualtrim EPS error found); EBITDA from filed depreciation + amortization (decision 95).
  MSFT checks 695 pass, 0 fail; 179 tests.
- **Then (Dec 7)**: OpenAI exposure as tiles with their trend (decisions 96-97); the OpenAI
  marks chart completed (FY2026 Q1). The method written down for the next company:
  09-adding-a-company.md, `terminal survey` / `textscan`, the kpis.yaml template
  (decision 98). 182 tests.
- **Open**: bear / bull scenario inputs, the server-life margin chart (method), peers for
  the Azure chart (05). Released to `main` on 2026-12-08 (the hosted site adds MSFT, SNPS
  and CDNS from the next nightly run).
- **AMZN (Dec 11, `v0.6`)**: standard tabs, checks 754 pass / 0 fail (local run); one-offs
  (decision 105) and the audit's eight scenarios. Open: tier, thesis, cross-check (05);
  entry re-based to the Dec 11 close $252.39. Eight operating charts in `kpis.yaml`, member
  names to confirm locally; Qualtrim readings stored (verify to run locally).
- **GOOGL (Dec 11, `v0.6`, cloud)**: company.yaml (tier 2, AI-capex group, the 2022
  split), one-offs (decision 106), the report's five scenarios re-based to the Dec 11 close
  $268.85, Qualtrim readings. Not yet run (no SEC access in the cloud): `terminal add / run /
  onboard GOOGL` on Lue's Mac. Ten Operations charts (kpis.yaml) and the 20x exit (decision
  107), Dec 11; text metrics now read table cells, "(14)" and a dash.
- **AAPL (Dec 12, `v0.6`, cloud)**: company.yaml (tier 2, the 2020 split, from FY2016),
  one-offs (State Aid charge, tariff refunds; decision 108), the report's three growth cases
  re-based to the filed FY2026 owner EPS $8.81 and the Dec 11 close $338.65, Qualtrim
  readings. Not yet run: `terminal add / run / onboard AAPL` on Lue's Mac. Eight Operations
  charts (kpis.yaml), Dec 12.
- **TSM (Dec 12, `v0.6`, cloud)**: the terminal reads an IFRS 20-F filer and shows it in US$
  per ADR at the Fed's daily NT$ rate (decision 109); quarters typed from TSMC's filed
  quarterly statements from 2021 (decision 110); company files, the Q2 2026 VIS disposal
  gain out of owner EPS (NT$ millions), the report's three cases at the Dec 11 close $330.97
  with a 20x exit (Lue's choice), and seven Operations charts (kpis.yaml; revenue mix in
  manual_kpis.yaml). Not yet run: `terminal fetch / run / onboard TSM` on Lue's Mac (05).
- **BAM (Dec 12, `v0.6`, cloud)**: a US GAAP 10-K / 10-Q filer since 2025 (no new code);
  company.yaml from 2024 (the predecessor's quarters), the Oaktree remeasurement gain out of
  owner EPS (decision 114), the report's base and ex-carry cases at 22x from the Dec 11
  close $51.21, Qualtrim readings. Not yet run: `terminal add / run / onboard BAM` on Lue's
  Mac; Operations charts wait for Lue's OK (05).
- **META (Dec 12, `v0.6`, cloud)**: company.yaml (tier 2, AI-capex group, no splits), four
  one-offs out of owner EPS (Q3 2025 tax charge, Q1 2026 tax benefit, Q2 2026 legal and
  severance, Q3 2026 attorneys general charge), the report's two scenarios at 22x from the
  Dec 11 close $687.34 (base TTM owner EPS $30.95), Qualtrim readings. First run on Lue's
  Mac (Dec 12): 70 check fails, all rounding (Meta files in whole millions, depreciation in
  tens of millions), now inside a filed-precision tolerance (decision 119). Twelve Operations
  charts built after Lue's OK (Dec 12), with the segment series in the Qualtrim crosscheck;
  to rerun on the Mac (05).
- **MA (Dec 12, `v0.6`, cloud)**: a US GAAP filer, no new code; company.yaml (tier 1, from
  2016), MA's own adjusted-EPS items as one-offs for every quarter 2016-2026 (litigation,
  equity-investment marks, restructuring, tax; decision 115), the report's three cases at
  25x from the Dec 11 close $661.33, Qualtrim readings. Run on Lue's Mac (0 fails). Eight
  Operations charts (kpis.yaml: two XBRL revenue categories, release and 10-Q text figures),
  Dec 12, not yet run.
- **BN (Dec 12, `v0.6`, cloud)**: the terminal reads a 40-F filer like a 20-F filer
  (decision 116); BN is valued on distributable earnings typed from its releases
  (manual_kpis.yaml, 2025Q1-2026Q3), base owner EPS $2.67 TTM, the report's base and
  ex-carry cases at the rule's 15.6x from the Dec 11 close $41.62, Qualtrim readings. Run on
  Lue's Mac Dec 12 (16 pass, 3 fail, 2 flag; verify 6 pass); the three Q1 EPS fails fixed by
  decision 118; five Operations charts on with Lue's OK (`companies/BN/kpis.yaml`).
- **V (Dec 12, `v0.6`, cloud)**: concept_overrides may name one dimension member, read from
  the archived instances, and market cap may use as-converted diluted shares (decision 117:
  Visa tags EPS and shares only for class A). company.yaml (tier 1, from FY2016, Visa
  Europe acquisition), Visa's own non-GAAP items as one-offs for every quarter FY2016-FY2026
  (108 items), the report's three cases at 25x from the Dec 11 close $429.40, base owner EPS
  $13.19. Run clean on Lue's Mac (0 fails). Six Operations charts (Dec 12, Lue's OK), members
  to confirm with `terminal survey V`; Qualtrim readings wait (05).
- **ROAD (Dec 12, `v0.6`, cloud)**: a US GAAP filer with two share classes, no new code;
  company.yaml (tier 3, from FY2018, fiscal years end Sep 30, Lone Star declared as an
  acquisition break, market cap from diluted shares), the Lone Star financing fees as
  one-offs (four quarters), the write-up's three cases at 20x from the Dec 11 close $76.14
  (base FY2026 owner EPS $2.65), eight Operations charts (backlog, organic vs acquired growth,
  margins, acquisitions vs cash flow, debt, stock pay, EPS). Not run yet (05).
- **AVGO (Dec 12, `v0.6`, cloud)**: a US GAAP filer, no new code; company.yaml (tier 2,
  from FY2017, fiscal years end near Nov 1, ten-for-one split July 2024, Brocade, CA,
  Symantec enterprise and VMware declared as acquisition breaks, non-GAAP tax rates per
  year), the GAAP-to-non-GAAP one-offs for all 40 quarters (183 items, each quarter
  reconciles to the release), the write-up's cases at 22x from the Dec 11 close $350.80
  (base FY2026 owner EPS $10.75 on decision 100, the write-up's $10.30 is non-GAAP less SBC),
  eight Operations charts (segments, segment profit, AI revenue, RPO, revenue type, working
  capital, stock pay vs FCF, capital return). Not run yet (05).
- **ISRG (Dec 12, `v0.6`, cloud)**: a US GAAP filer, no new code; company.yaml (tier 1, from
  2017 after the Mac run, decision 153; two 3-for-1 splits), Intuitive's own non-GAAP items as one-offs for every quarter
  2016Q1-2026Q3 (145 items, after tax at the year's implied rate, decision 120), the report's
  three cases at 25x from the Dec 10 close $395.64 (base FY2026 owner EPS $9.26), eight
  Operations charts (revenue mix, US vs OUS, procedures, placements, installed base, cash
  conversion, buybacks, EPS). Not run yet (05).
- **KKR (Dec 12, `v0.6`, cloud)**: a US GAAP filer, no new code; company.yaml (tier 2, from
  2019, Global Atlantic and Arctos as acquisition breaks), KKR's release measures typed for
  2024Q4-2026Q3 (manual_kpis.yaml), the write-up's base case at 18x from the Dec 10 close
  $87.98 (base FY2026 owner EPS $5.69, ANI less after-tax equity pay), eight Operations
  charts (segments, FRE, management fees, per share, AUM, capital raised and invested,
  uncalled commitments, adjusted shares). Removed Dec 12 at Lue's ask (decision 191).
- **CNSWF (Dec 12, `v0.6`, cloud)**: the terminal takes a company with nothing on EDGAR
  (decision 121: `cik: null`, every figure typed from the company's own releases) and a debt
  line that moves between layouts (decision 122). Constellation Software: company.yaml
  (tier 1, from 2024), 2024Q1-2026Q3 typed from eight results releases, revenue by type,
  FCFA2S, the membership-liability charge, acquisitions and organic growth in
  manual_kpis.yaml. No scenarios: Lue's research so far is the management score only, with no
  valuation inputs (05). Six Operations charts built with Lue's OK (revenue by type with
  the recurring share, organic growth, FCFA2S and per share, acquisitions vs FCFA2S, the
  membership-liability charge vs net income, net debt). Run on Lue's Mac Dec 12; the EPS
  fails fixed (decision 160), rerun to come (05).
- **WM (Dec 12, `v0.6`, cloud)**: a US GAAP filer, no new code; company.yaml (tier 1, from
  2016, Stericycle acquisition as a basis break), WM's own non-GAAP items as one-offs for
  every quarter 2016Q1-2026Q3 (92 items, each quarter ties to adjusted net income; decision
  115 precedent), the report's three cases at 25x from the Dec 11 close $240.53, base owner
  EPS $8.82 [est]. Four Operations charts drafted (segments, East vs West, revenue by line,
  free cash flow), members to confirm with `terminal survey WM`. Not run yet (05).
- **SPGI (Dec 12, `v0.6`, cloud)**: no new code. company.yaml (tier 2, from FY2016, IHS Markit
  merger as an acquisition break, Mobility spin-off as a restatement from 2026Q3), each
  quarter's net non-GAAP adjustments from the releases as one-offs (S&P Global's adjusted EPS
  is owner EPS, as for MA), the write-up's base case at 22x from the Dec 11 close $459.89 (base
  FY2026 owner EPS $17.83), six Operations charts; revenue by type read gross through a member
  alias across the ASU 2023-07 change of member. Not run yet (05).
- **BRK-B (Dec 12, `v0.6`, cloud)**: Berkshire Hathaway class B, a scaffold with no new
  code: company.yaml (tier 2, from 2016, class B EPS and shares read for the class B member,
  market cap from class B equivalent shares), thesis premises, debates and checkpoints, the
  write-up's consolidated case at 22x from the Dec 11 close $560.72. No filing read (SEC not
  reachable there); one-offs, Operations KPIs and the run wait (05).
- **MLM (Dec 12, `v0.6`, cloud)**: a US GAAP filer, no new code: company.yaml (tier 3, from
  2016, continuing-operations restatement for the Quikrete exchange from Q3 2024, the Quikrete
  exchange and Lhoist North America as acquisition breaks), 31 one-offs 2022-2026 from the
  releases and filings (2024 cement gain, 2025-2026 deal, inventory step-up and
  rationalization charges, the 2026 deferred-tax revaluation, discontinued operations), the
  write-up's three cases at 20x from the Dec 11 close $561.00 (base FY2026 owner EPS $15.68
  [L]), nine Operations charts (shipments, price and profit per ton, mix-adjusted price,
  segments, adjusted EBITDA, debt, shares, EPS). Not run yet (05).
- **CP (Dec 24, `v0.10`)**: Canadian Pacific Kansas City, the 32nd company, with the
  infrastructure names on Home; cases published the same day (decision 305). A US GAAP filer in C$, translated as GFL is. Quarters
  from 2017 and the year 2016 (2018 restated operating income; the 2016 quarters never were). KCS is an
  acquisition break on Apr 14, 2023 and a share step on Dec 14, 2021. 107 one-offs, CP's own list, put
  owner EPS within a cent of its core adjusted EPS in all 39 quarters. Ten Operations charts.
  590 pass, 0 fail, 59 flag (05).
- **GE (Dec 24, `v0.10`)**: GE Aerospace, the 31st company, beside SAFRY on Home; cases
  published the same day (decision 304). From 2023, the first year whose quarters are
  all restated without GE HealthCare and GE Vernova; no multiple before Jul 23, 2024. One-offs from
  GE's own adjusted EPS table (owner EPS within a cent or so of it in every quarter), eleven Operations charts.
  178 pass, 0 fail, 389 flag, nearly all restatements of the old GE (05).
- **VMC (Dec 24, `v0.10`)**: Vulcan Materials, the 30th company, beside MLM on Home; cases
  published the same day (decision 298). company.yaml (from 2016; U.S. Concrete and three later sales as breaks), 95
  one-offs from every release reconciliation 2016Q1-2026Q3 (clean EPS within a cent of the
  reported adjusted EPS in all 43 quarters), seven Operations charts. Run and checked on the
  Mac: 669 pass, 0 fail, 63 flag (05).
- **INTC (Dec 12, `v0.6`, cloud)**: a US GAAP filer, no new code; company.yaml (tier 3,
  from 2016, 52/53-week years, Intel's non-GAAP tax rates per year), Intel's own non-GAAP
  items as one-offs for every quarter 2016Q1-2026Q3 (181 items with a per-quarter tax
  true-up, decision 126; each quarter ties to the release), the report's three cases at
  13x from the Dec 11 close $54.65 (base FY2026 owner EPS $1.06), six Operations charts
  (Intel Products segments, Intel Foundry loss, segment profit, gross margin, capex, share
  count). Not run yet (05).
- **TCEHY (Dec 12, `v0.6`, cloud)**: Tencent through the no-EDGAR path (decision 121, the
  Constellation patch), extended for three-month-only quarters, stock pay and current notes
  (decision 124) and for stakes held flat beside the multiple (decision 125). Quarters typed
  from Tencent's own releases, 2023Q1-2026Q3, in RMB at the Fed's daily yuan rate; Tencent's
  non-IFRS items other than stock pay as one-offs every quarter (owner EPS = non-IFRS profit
  less stock pay, both attributable). The report's five cases converted to US$ per ADR at the
  Dec 11 close HK$347.20 ($44.63), core owner EPS $3.28, stakes $9.47, exit 10.7x (the rule
  at today's price; the report used 13.6x at HK$418.40). Tripwire T4 (net cash) has fired:
  3Q 2026 net debt RMB13.7B. First Mac run Dec 12: 9 FCF fails, fixed by decision 162;
  five Operations charts built on Lue's OK (decision 163). Rerun on the Mac (05).

- **GFL (Dec 12, `v0.6`, cloud)**: a 40-F filer in C$, read like BN with no new code
  (decision 144): the Environmental Services sale as a restatement, SECURE (Sep 1, 2026)
  as an acquisition break; 205 release values and six Operations charts; owner FCF by
  quarter from the releases (decision 145); the write-up's three cases at 22x with stakes
  held flat at C$3.5B from the Dec 8 close $41.05 (decision 145). Not run yet (05).
- **CEG (Dec 12, `v0.6`, cloud)**: a US GAAP filer, no new code: company.yaml (tier 2, from
  2023, Calpine as an acquisition break), 118 one-offs 2023Q1-2026Q3, every line of
  Constellation's adjusted operating earnings reconciliation (decision 146; each quarter
  ties to the dollar), the write-up's five paths at 22x from the Dec 11 close $225.93 (base
  FY2026 owner EPS $11.77 on the raised guide), seven Operations charts (adjusted EPS,
  nuclear generation and capacity factor, margin by region, capex, free cash flow, shares).
  Not run yet (05).
- **QCOM (Dec 12, `v0.6`, cloud)**: a US GAAP filer, no new code: company.yaml (tier 2,
  FY ends late September, from FY2016), 182 one-offs FY2016Q1-FY2026Q4 from all 44 release
  reconciliations (decision 142; each quarter ties to the dollar), the write-up's three
  FY2031 cases at 18x from the Dec 11 close $155.65 (base FY2026 owner EPS $7.73, weights
  left for Lue, decision 143), five Operations charts (QCT end markets, segment margins,
  licensing, buybacks and dividends, stock pay per share). First Mac run Dec 12: 594
  pass, 2 fail, 91 flag; the two fails (tax rate tie-out Q2 and Q3 FY2018) are rates that
  describe figures Qualcomm revised in January 2019, now flagged when they tie to their
  own filing (decision 174, checks/framework_checks.py) (05).
- **AXON (Dec 12, `v0.6`, cloud)**: a US GAAP filer, no new code: company.yaml (tier 3,
  from 2016, non-GAAP tax rates by year), 130 one-offs 2017Q4-2026Q3 from every release
  reconciliation (decision 148; each quarter ties to the thousand), the write-up's three
  FY2031 paths at 22x from the Dec 11 close $394.08 (base FY2026 owner EPS $1.60, decision
  149), ten Operations charts (product lines, growth, adjusted gross margin by segment,
  ARR and net revenue retention, RPO and future contracted bookings, contract assets
  against revenue, stock pay, shares, cash flow, EPS). Not run yet (05).

## Phase research foundation (v0.6, Dec 15, 2026)

The first cases described above are history: NFLX, CNSWF, AAPL, ISRG, AXON and MA were rebuilt on
Dec 23 (decision 293). WM and GFL were rebuilt under decision 294, with a shared waste
slump and exits of 18/25/25×. GFL uses owner cash a share and case-specific stakes. On Dec 24 MLM,
VMC and ROAD were rebuilt too, and all five got ordinary-recession Bears (decision 298).
Also on Dec 24 the seven chip companies got new December 24 reports with ordinary-downturn
Bears sharing one AI-spending path (decision 299); their Base and Bull are unchanged, and
`scripts/chips_survival_dec2026.py` holds the survival sums. The same day MSFT, GOOGL, AMZN, META
and TCEHY (decision 300) and MA, V, CNSWF, ISRG and AXON (decision 301) got ordinary-downturn Bears
and December 24 reports; SPGI's Bear follows the new spending path, and AAPL's and NFLX's reports
gained a survival answer. Last, BAM, BN, CEG, BRK-B and SAFRY got ordinary-downturn Bears with lower
exits, and BAM a yearly dividend path (decision 302). **All 30 companies now have a Bear built under
295 and 296.** GE and SAFRY then got one shared set of all three cases (decision 304), and
CP its first cases under the shared rules (decision 305). BRK-B followed with three new cases valued in
two parts, the operating businesses and the investments (decision 306).
CEG (decision 307), then BAM and BN on one BAM path (decision 308), got their three cases last. **All 32
companies now have a Bear, Base and Bull under the same rules.** Decision 309 makes official sources and
call transcripts the only inputs; the company-by-company data check waits for Lue (05). 04 lists
every model script.

The `phase-research` skill uses the Dec 15 local framework (04). Reports are
committed without personal position data (Dec 20) and stay outside ticker discovery. Foundation only; see 10 for company progress.
