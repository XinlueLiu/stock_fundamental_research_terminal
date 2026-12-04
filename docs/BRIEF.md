# Brief: personal equity research terminal

You are building a personal equity research terminal for me (Lue). It tracks about 20 companies I own or watch, not thousands. I am a hardware design-verification engineer: run this like a verification project. Golden reference values, checkers, regression tests, nothing fails silently.

## What it is
A local tool that (1) pulls financial data straight from SEC filings, (2) normalizes it into clean quarterly series, (3) applies my judgment from per-company YAML files (one-time items, custom KPIs, tripwires), (4) computes the metrics of my investment framework, and (5) shows them in a dashboard. It replaces paid tools like Qualtrim for the companies I follow.

## Non-negotiable rules
1. Filings first. Reported financials come from 10-K / 10-Q XBRL on data.sec.gov. Latest-quarter figures from a company's earnings release are allowed only as manual inputs tagged [M] until the 10-Q is filed. Aggregator websites are never inputs; they may appear only in cross-check tests.
2. Provenance on every stored value: [filed], [derived], [est] or [cf] (carried forward), plus a source class: [M] management, [C] consensus or third party, [L] mine. Filed values keep concept, unit, period start and end, form, accession number and filed date. Derived values keep their formula and the ids of their inputs.
3. Never invent, interpolate or silently fill a number. A missing value is null with a reason. Any approximation is tagged [derived] with its formula.
4. SEC fair access: User-Agent from the env var SEC_USER_AGENT ("Name email"), at most 10 requests a second, every raw response cached on disk. Closed periods are never re-fetched unless --refresh is passed.
5. Use only official APIs or downloads whose terms allow personal use. No scraping of sites that forbid it.
6. Company-specific judgment lives in YAML files I edit. Never hard-code it.
7. Checks gate output. A value that fails a check is excluded from reports and the dashboard and appears in a review queue.

## Domain notes (learned from a verified manual pull of NFLX; handle all of these)
- The companyconcept / companyfacts APIs return a value once for every filing that reports it; later filings repeat earlier periods. Key facts by (concept, unit, period start, period end). Keep the as-originally-filed value and the latest value. A difference is a restatement: log it.
- Identify periods by their start and end dates, not by the fy / fp fields, which describe the filing. Support fiscal years that do not end in December (INTU ends in July, MSFT in June).
- Separate duration facts (income statement, cash flow) from instant facts (balance sheet, shares outstanding).
- 10-Q cash-flow values are year-to-date. Quarters are: Q1; H1 minus Q1; 9M minus H1; FY minus 9M. Income-statement items usually also have a tagged 3-month value: prefer it, and check it against the derived one.
- Diluted weighted-average shares have no tagged Q4 value. Derive Q4 as 4 x FY minus 3 x 9M and tag it [derived].
- Stock splits: filings after a split restate earlier share counts. NFLX split 10-for-1 in late 2025, so its 2026 filings report 2025 share counts 10x higher than the 2025 filings did. Store split events in company.yaml (confirm the date from the 8-K) and express every per-share series on the current share basis.
- Tags vary by company and year. Map each metric to an ordered list of candidate concepts, overridable per company (NFLX capex = PaymentsToAcquirePropertyPlantAndEquipment).
- FCF = operating cash flow minus capex. A company's own FCF definition may differ: store the company-reported FCF separately as [M] and check against it.
- SBC = the cash-flow statement add-back (ShareBasedCompensation).
- Segment and regional values and company extension tags may be missing from the companyfacts API. Design an interface for reading the filing's XBRL instance (dimensions) later; for now support manual KPI entry with source and date.
- Two per-share conventions; always label which one is shown. (a) Default: the sum of quarterly per-share values on weighted diluted shares. (b) The TTM total divided by current shares outstanding from the cover page, which is what Qualtrim uses.
- One-time items come from adjustments.yaml and drive a "clean" view of every metric. NFLX example: a $2.8B Warner Bros. termination fee received in Q1 2026, inside both operating cash flow and net income.

## Stack (ask before changing it)
Python 3.12 with uv, httpx, pydantic, SQLite (one file), Typer CLI, pytest, ruff. Phase 2 dashboard: Streamlit with Plotly, local only. Config and judgment in YAML. Private git repo.

## Proposed layout
- companies/NFLX/: company.yaml, adjustments.yaml, thesis.yaml, manual_kpis.yaml
- data/: cache/sec/ and terminal.db (both git-ignored)
- src/terminal/sec/: client (rate limit, cache), facts (fetch and store)
- src/terminal/normalize/: periods (date-based, de-cumulation), shares (splits, Q4 derivation), concepts (metric to candidate tags)
- src/terminal/judgment/: adjustments, kpis
- src/terminal/metrics/: core (margins, growth, FCF, yields), ttm
- src/terminal/checks/: rules, report
- src/terminal/prices/: provider interface, treasury (FRED DGS10); stubs until Phase 2
- src/terminal/cli.py
- tests/golden/nflx.yaml and tests/test_*.py
- docs/DECISIONS.md, docs/DATA_NOTES.md, docs/CHECKS.md

## Data model
- facts: ticker, concept, unit, start, end, value, form, accession, filed, is_original, is_latest
- quarters: ticker, metric, fiscal_period, start, end, value, provenance, formula, input_refs
- splits, prices, treasury, manual_inputs (with source and source_date), restatements, checks_log (run_id, ticker, check, period, expected, actual, status)

## Phase 1 metrics for NFLX, Q4 2021 to Q3 2026
Revenue, operating income, net income, diluted EPS, operating cash flow, capex, FCF, SBC, FCF ex-SBC, diluted weighted-average shares, cover-page shares outstanding, cash, total debt, buybacks. Views: quarterly, TTM, annual; as reported and clean.

## NFLX files to create
- company.yaml: ticker NFLX, CIK 0001065280, fiscal year ends Dec 31, USD, split 10-for-1 (date to confirm), tier 2, correlation group standalone, concept overrides.
- adjustments.yaml with this entry: id nflx-2026q1-wbd-fee; period 2026Q1; item "Warner Bros. termination fee received"; amount_pretax_musd 2800; tax_rate 0.19 tagged [C, est]; in_line_items [net_income, operating_cash_flow]; exclude_from [owner_eps, fcf, fcf_yield, sbc_adj_fcf_yield, ttm]; provenance "[filed] Q1 2026 10-Q; tax rate [C, est]".
- manual_kpis.yaml with Netflix-reported FCF ($M, [M], Q1 2026 shareholder letter): Q1 2025 2,661; Q2 2025 2,267; Q3 2025 2,660; Q4 2025 1,872; Q1 2026 5,094.
- thesis.yaml: empty schema only.

## Golden values (tests/golden/nflx.yaml), $ millions; shares in millions, post-split basis
| Quarter | OCF | Capex | FCF | SBC | FCF ex-SBC | Diluted shares |
| Q3 2026 | 3,162.279 | 278.766 | 2,883.513 | 133.723 | 2,749.790 | 4,195 |
| Q1 2026 | 5,290.205 | 196.130 | 5,094.075 | 140.405 | 4,953.670 | 4,298 |
| Q4 2025 | 2,111.642 | 239.335 | 1,872.307 | 134.624 | 1,737.683 | 4,317 (derived) |
| Q4 2024 | 1,536.894 | 158.674 | 1,378.220 | 61.827 | 1,316.393 | 4,378 (derived) |
| Q1 2023 | 2,178.740 | 62.019 | 2,116.721 | 99.099 | 2,017.622 | 4,524 |
| Q2 2022 | 102.750 | 90.018 | 12.732 | 150.392 | -137.660 | 4,502 |
| Q4 2021 | -403.274 | 165.979 | -569.253 | 99.329 | -668.582 | 4,558 (derived) |
Annual FCF: FY2023 6,925.749; FY2024 6,921.826; FY2025 9,461.053.
TTM FCF ex-SBC per share at Q3 2026, convention (a): 2.538 as reported; 1.886 clean (fee removed from Q1 2026).

## Checks to build in Phase 1
Quarter sum equals FY ($1M). Derived quarter equals any tagged 3-month value. Computed FCF equals the company-reported FCF in manual_kpis ($1M). Net income divided by diluted shares equals reported diluted EPS ($0.01). Split continuity (no 10x step in per-share series). Restatement log. Golden tests. Write a check report for every run.

## Later phases (design interfaces now, do not build)
- Phase 2: dashboard with metrics panel and charts (prices, valuation multiples, margins, growth, cash vs debt, buybacks, shares), Quarterly / TTM / Annual and As reported / Clean toggles; price provider and FRED Treasury.
- Phase 3: judgment layer: owner EPS (GAAP EPS minus after-tax one-offs), quality gates (SBC under 15% of FCF; FCF at or above net income; P/E at most 2.5x forward growth; net debt / operating income; buybacks as % of FCF), spread rule (real FCF yield minus 10-year Treasury, with history), trend tripwire (3 decelerating quarters totalling 5+ points), company tripwires, decision log, not-verified list built from [est] and [cf] tags.
- Phase 4: valuation engine: bear / base / bull / structural-stress scenarios to FY+5 owner EPS, 5-year IRR grid at 16 to 25x exits, 15% entry price, reverse DCF, trim line (Treasury + 3) and sell-most line (Treasury), stress cases.
- Phase 5: estimates snapshots, insider trades (Form 4), profile, news, position card, tax lots and wash-sale windows, portfolio view, more companies, manual path for non-SEC companies (TCEHY, CNSWF).

## This session
1. Plan first, in plan mode: layout, schema, module boundaries, test list. Wait for my OK before writing code.
2. Build Phases 0 and 1 for NFLX.
3. CLI: terminal fetch NFLX; terminal build NFLX; terminal check NFLX; terminal show NFLX --metric fcf_ex_sbc --view quarterly|ttm|annual [--clean]; terminal export NFLX --csv.
4. Finish with all golden tests passing, the check report, and the NFLX quarterly table printed.
5. Record every data quirk in docs/DATA_NOTES.md and every choice in docs/DECISIONS.md.

## How to work with me
- Ask before adding a dependency outside the stack.
- Small commits with clear messages; run tests before each commit.
- If a golden value does not match, stop and show me the raw facts behind both numbers. Never tune code to hit a number.
- Say plainly what is stubbed or unfinished.
