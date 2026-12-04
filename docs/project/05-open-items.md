# 05. Open items

What is left, as of 2026-12-04. Move an item to `06-worklog.md` when it is done.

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
- The Nov 10 base / bear / bull driver paths (so FY31 owner EPS 7.13 comes from drivers,
  not a direct input), scenario probabilities (currently null, so no weighted IRR), and
  the exit-multiple rules to use.
- Which Treasury yield and rounding the spec's sell-most line ($100 / $111) used (the engine
  gives $100.65 / $111.84 with DGS10 4.98% on 2026-11-10), and which FY26 EPS the EPS-flat
  stress case used (-2.8% vs engine -2.88%).

Phase 5 (breadth, private):
- `thesis.yaml`: position (doubt mode, 4% cap, deadline Q1 2027 print), tranches,
  debates (4, all resolvable by Q1 2027), checkpoints.
- `portfolio/lots.yaml` (NFLX lots) and `portfolio/portfolio.yaml`.
- `estimates.yaml` consensus snapshots (FY27 revenue $57.0B then $56.6B in the spec).
- Tier caps in `config/framework.yaml` (`position.tier_caps`, all null; the framework says
  Tier 1 10-12%, Tier 2 6-8%, Tier 3 sleeve 10-15%: Lue to confirm before they are set).
- Quality-gate limits left null: net debt / operating income, buybacks % of FCF.

Phase 6 (verification):
- Review PR #7 and the Operations / Verify tabs; run `terminal archive NFLX` and
  `terminal verify NFLX` on the PC.

Overall:
- Confirm everything for NFLX, then merge PRs #1 to #7 in order.

## B. Next work, not started

- **Price and Treasury cross-checks on Lue's PC**: prices against a second source, DGS10
  against Treasury.gov (both blocked in the cloud). The MarketWatch CSVs in
  `data/technical/nflx/` (2019-2026) can be the second price source.
- **Shareholder letters**: Ex.99 documents are archived but not parsed (e.g. the 2025Q4
  "325M members" figure is letter text only).
- **More companies** after the NFLX merge, plus the manual path for non-SEC names
  (TCEHY, CNSWF).
- **Hosting** for a `--no-prices` public site: not chosen.

## C. Paused by Lue (2026-12-04: "just focus on handoff documents for now")

- **Technicals tab** (Lue's idea): ranges 1M / 6M / 1Y / 5Y, built per framework 7.3
  (technical map): moving averages 20/50/100/200, RSI, MACD, ATR, gaps and whether they
  filled, volume profile, support/resistance levels with evidence and whether each sits
  in a buy zone, how often price reached the zones in the last year, largest drawdowns,
  earnings reactions, and the standing statement (technicals time adds inside the zone,
  never trigger a sale or move the zone). Notes gathered so far:
  - The `prices` table stores raw open and close only; high, low and volume need new
    columns (Tiingo's cached JSON already has them, so no new download).
  - Tiingo is the daily OHLCV source (already in the 1:05 PM update). MarketWatch CSVs
    (Date m/d/Y; quoted numbers with thousands separators; split-adjusted prices and
    volume) are a one-time backfill / cross-check. Automated daily downloads from
    MarketWatch are out (brief rule 5: no scraping where terms forbid it).
- **Gap review of the site against the framework** (Lue's question 2). Initial notes, not
  a finished list: ROIC / return on capital, price-gouging screen, liquidity screen
  ($20M average daily value traded), peer row and competitor comparison, owner EPS bridge
  from non-GAAP with after-tax SBC (Nov 14 definition), 10-year median owner multiple for
  the exit-multiple rule, the Nov 14 gate (owner P/E 25x, PEG 2.0, 30x cap) vs the
  brief's gate in `config/framework.yaml`, expected-return test at 8% / 4.5%, sensitivity
  grid, sources-and-uses schedule, debt maturities / fixed vs floating, management-target
  haircuts, look-through and correlation-group caps in sizing, Gate Zero and admiration
  flag, passed-ideas log, post-earnings scorecard, watchlist compile, tripwire export for
  the daily newsletter prompt, file naming per framework 11.3.
