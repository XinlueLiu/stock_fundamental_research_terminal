# Decisions

Each entry: the decision, why, and what would change it.

1. **Python 3.13, not 3.12.** Lue chose 3.13 (2026-12-04). Stack otherwise as the brief:
   uv, httpx, pydantic, SQLite, Typer, pytest, ruff. PyYAML added to read the YAML files
   the brief calls for.
2. **companyfacts, not companyconcept.** One request returns every concept for the
   company (3.6 MB), so a full fetch is one network call instead of ~15. companyconcept
   stays available if a concept is ever missing from companyfacts.
3. **Cache = the raw response on disk** (`data/cache/sec/`). `fetch` serves it without a
   network call; `--refresh` re-downloads and keeps the previous copy under `history/`.
   Facts are insert-only, so a refresh adds new filings and never changes stored ones.
4. **Latest value is used; original is kept.** Per the brief. Restatements are logged and
   flagged, not held, so a restated quarter still shows (with the flag in the report).
5. **Split basis is decided by filing date** against the split's legal effective date
   (company.yaml). Simple, testable, and verified by the split-continuity check on every
   fact restated across the split.
6. **Prefer a tagged 3-month value over a YTD difference**, for every additive metric; keep
   the YTD difference beside it and check they agree.
7. **Clean view rule.** `adjustments.yaml` amounts are the item's effect on its line items
   (positive = raised them); clean = reported - effect. An adjustment applies to each
   metric named in `exclude_from` whose inputs include an `in_line_items` entry, and flows
   to everything computed from it. It is never applied twice: with `exclude_from: [fcf]`,
   FCF ex-SBC and the per-share series inherit it from FCF. Operating cash flow keeps the
   fee because it is not excluded. Cash-flow items use the pre-tax amount, net income the
   after-tax one.
8. **Per-share conventions.** (a), the default, sums quarterly per-share values on each
   quarter's weighted diluted shares. (b) divides the TTM total by the latest cover-page
   shares, which is Qualtrim's method. Every per-share output names its convention. Annual
   per-share figures use (a).
9. **Provenance.** `status` is filed / derived / est / cf. `source_class` is M for numbers
   from the company's filings and L once my own adjustment is applied. Derived values keep
   their formula and the fact references they came from (concept, period, accession).
   Shareholder-letter values in manual_kpis are `filed` / M: the letter is furnished to the
   SEC as Exhibit 99.1 of the earnings 8-K.
10. **Golden tests run on a frozen fixture**, a trimmed copy of the 2026-12-04 SEC response
    in `tests/fixtures/sec/`, so they never depend on the network or on what SEC serves
    later. `terminal check` runs the same golden comparison against the live store.
11. **Coverage starts at 2021Q4** (company.yaml). The build includes all of FY2021 (Q4 needs
    the 9M value) and checks it. `show` starts at the coverage window; `export` writes
    everything built.
12. **Quarter labels** are `<fiscal year>Q<n>`, where the fiscal year is the calendar year
    the fiscal year ends in (MSFT's July 2025 to June 2026 year is 2026).
13. **Prices: Tiingo free plan** (Lue chose it, 2026-12-04): 30+ years of raw daily closes
    with split and dividend events, 1,000 calls a day, personal use only. Alpha Vantage's
    free tier caps history at 100 days; Stooq needs a key since March 2026. Lue invests on
    fundamentals, so the tool takes one close a day: `terminal update` at 1:05 PM Pacific.
14. **Split adjustment is ours**, from the raw closes and the feed's split factors, and is
    checked against company.yaml. Dividends are not adjusted for.
15. **Point-in-time multiples.** A day's multiple uses the latest quarter whose filing was
    public that day (`periods.filed`), with the latest cover-page share count from that
    filing. Market cap = split-adjusted close x shares on the current basis.
16. **Definitions on the panel.** EV = market cap + total debt - cash and equivalents.
    EBITDA = operating income + D&A. TTM P/E uses reported diluted EPS (sum of quarters) in
    both views until owner EPS arrives in Phase 3. A multiple with a zero or negative
    denominator is blank, and so is growth from a zero or negative base.
17. **Ranges.** 1D compares the last two closes; YTD starts from the prior year's last
    close; CAGR is shown for ranges of a year or more. Fundamentals charts show at least
    the last year of filings for short ranges, since statements are quarterly.
18. **History starts in FY2015** (`history_start` in company.yaml) so 10-year views work.
    The golden window still starts at 2021Q4 (`coverage_start`).
19. **Schema changes** drop and rebuild only derived tables (quarters, periods, prices,
    treasury). Facts, restatements and the check log are never dropped.
20. **Dashboard stays local** (Streamlit). The Tiingo terms forbid showing the data to
    anyone else, so it is not published anywhere.
21. **Prices are split-adjusted from company.yaml**, not from the feed's split events. A
    close on or before a split's effective date is on the old basis. The feed's events are
    only cross-checked (`price_splits`): the split must appear on the first session after
    the effective date with the same ratio (pass). Extra events near it are flagged, since
    they change no value. A split missing from the feed, or a feed split not in
    company.yaml, fails.
