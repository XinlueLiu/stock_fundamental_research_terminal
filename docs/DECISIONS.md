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
20. **Dashboard stays local** (superseded by 29: now a static site). The Tiingo terms forbid showing the data to
    anyone else, so it is not published anywhere.
21. **Prices are split-adjusted from company.yaml**, not from the feed's split events. A
    close on or before a split's effective date is on the old basis. The feed's events are
    only cross-checked (`price_splits`): the split must appear on the first session after
    the effective date with the same ratio (pass). Extra events near it are flagged, since
    they change no value. A split missing from the feed, or a feed split not in
    company.yaml, fails.
22. **Owner EPS** = diluted EPS minus the after-tax effect, per diluted share, of every
    adjustment that lists `owner_eps` in `exclude_from` and sits in net income. A charge
    (negative amount) is added back. An adjustment without a tax rate makes owner EPS null
    with a reason, never zero. Owner EPS is the same in both views. Fiscal-year owner EPS is
    the sum of quarters (convention a). For a year still open, quarters not yet filed use
    the latest `consensus_eps_diluted` snapshot in manual_kpis.yaml [C, est], minus that
    quarter's logged one-offs on the last filed diluted share count [cf]. Assumed: the
    consensus figure is GAAP EPS including the one-off (to confirm per snapshot).
23. **Framework rules** (gate thresholds, spread-rule tier lines, trend tripwire) live in
    `config/framework.yaml`, shared by all companies. A null threshold means "report the
    value, no verdict" rather than an invented limit. Only tier 2 spread lines are set.
24. **Quality-gate bases**: TTM to the latest quarter; FCF is clean FCF; "net income" in
    FCF / net income is owner net income (both sides ex one-offs), with the as-reported
    ratio shown beside it. P/E for the growth gate uses TTM owner EPS and the latest price;
    forward growth is the next-FY consensus snapshot over this FY's owner EPS.
25. **Spread rule** = clean TTM (FCF - SBC) / market cap minus the 10-year Treasury, in
    points, point in time (the Phase 2 valuation history, clean view). The average is over
    the whole loaded price history.
26. **Buyback analytics** use `buyback_shares` (TreasuryStockSharesAcquired, split-adjusted
    by filing date; YTD differences put both YTD values on the current basis first).
    Average price = cash paid / shares repurchased, so cash timing can move it.
27. **Decision log** is `companies/<TICKER>/decisions.yaml` (git-tracked; `terminal decide`
    appends), copied into the `decisions_log` table at build. The database is a cache that
    can be rebuilt; the decisions are a record, so they live in a file.
28. **Not-verified list** is built from adjustments tagged est/cf, manual KPIs with status
    est/cf (marked expired once their period is filed), and logged restatements grouped by
    concept. Each row says how to settle it (`settle:` in the YAML, or a default).
29. **Dashboard is a static site, not Streamlit** (Lue, 2026-12-04). The engine exports
    verified, check-gated data; plain HTML/CSS/JS renders it in the browser with Plotly.
    Reasons: full design control, richer interaction (click a chart for its provenance,
    deep links: the URL hash keeps company, tab, range, view, basis and convention), and it
    can be hosted anywhere static or opened from disk. Trade-off: data refreshes on export,
    not live, which suits one close a day. Data is written as `.js` files rather than JSON
    so `file://` works (browsers block fetch() there). plotly.min.js is copied from the
    plotly Python package, so no CDN and no new dependency. Range, change and CAGR logic
    is ported from metrics/growth.py; every other number comes from the export.
    Lue signed off on the site the same day: Streamlit, its app and the streamlit
    dependency are removed ("static site only from now on").
30. **Valuation engine inputs are your judgment, in `companies/<TICKER>/scenarios.yaml`**
    (Phase 4). Each scenario gives either a driver path (revenue growth, operating margin,
    NI/OI, FCF/NI, buyback % of FCF, buyback price drift, SBC dilution, a constant or one
    value per year) or a direct FY+5 owner EPS. Drivers move together: buybacks are paid
    from projected FCF at a price that follows the entry price, so shares and EPS stay
    consistent. IRR = (exit multiple x FY+5 owner EPS / entry)^(1/5) - 1; no dividends
    (dividends added by decision 111).
31. **Exit-multiple rules are applied, not suggested.** The multiple is capped at the
    company's own history cap, and at the dead-anchor cap while trend tripwire A is met;
    every scenario also shows the IRR one tier lower (the re-rating test). Probability-
    weighted IRR is shown only when the probabilities sum to 1, otherwise it is blank with a
    note. Trim and sell-most lines discount the base case at Treasury + 3 points and at the
    Treasury, using DGS10 on the as-of date (or the latest within 10 days before it); with
    no yield in that window the lines are blank, never filled from a stale yield.
32. **Nov 10 inputs are entered as stated, not reverse-engineered.** Until Lue supplies the
    driver paths, NFLX scenarios use the spec's FY31 owner EPS values directly (`[L]`), and
    the golden values that depend on the missing inputs are `pending` (flags). The engine's
    sell-most lines ($100.65 / $111.84 with DGS10 4.98% on 2026-11-10) and EPS-flat stress
    (-2.88% at 18x) differ slightly from the spec's $100 / $111 and -2.8%; they are left
    pending until Lue confirms the Treasury and rounding used, with no tolerance loosened.
    The site's Scenarios tab allows what-if edits that recompute in the browser and are
    never saved.
33. **Phase 5 data comes from EDGAR or from you, never from a feed.** Insider trades are read
    from each Form 4's filed XML; news is the company's own 8-Ks labelled by item number
    (headlines and links only) plus `news.yaml`; the next print is 52 weeks after the same
    quarter's 8-K Item 2.02 ([est]). Consensus is licensed, so `estimates.yaml` holds your
    dated snapshots, and EPS means there also feed owner EPS for open quarters (no need to
    repeat them in manual_kpis.yaml).
34. **Cut chain** = `cut_chain_min` (2) consecutive lower means for the same metric and
    period, ending at the latest snapshot; it raises the dead-anchor warning. A snapshot
    older than `max_age_days` (45) is flagged stale.
35. **Beta** is on monthly price returns (no dividends) against SPY over up to 60 months,
    with at least 24; the benchmark's closes come from the same price provider. **Piotroski**
    uses the reported basis, opening-year total assets as the denominator (as in the paper),
    long-term debt over average assets for leverage, and diluted weighted-average shares
    (split-adjusted) for dilution.
36. **Private data stays out of git and out of anything publishable.** Lots and the
    portfolio live in `portfolio/` (git-ignored; templates in docs/examples/portfolio/).
    `terminal site --no-prices` drops the whole Position tab. The repo stays private
    either way.
37. **Wash-sale window**: buys in every account count, Roth included; a loss sale is clean
    from 31 days after the last buy to 31 days before the next planned buy (a buy tranche's
    `not_before`), and harvesting for the year ends Dec 31. A past loss sale with a buy
    within 30 days is flagged; a Roth replacement makes the loss permanent (Rev. Rul.
    2008-5). Options and a spouse's accounts are not tracked.
38. **Position caps**: the cap in force is the lower of the tier cap (framework.yaml, not set
    yet) and the mode cap (thesis.yaml, e.g. doubt mode 4%). A buy tranche is ready when its
    price gate, your evidence call and its `not_before` date are all met; the 48-hour rule
    shows when a logged buy/add/trim/sell decision may execute.
39. **TERMINAL_TODAY** pins "today" for date windows, so a past run can be reproduced and
    tests stay deterministic.

## Phase 6: verification

40. **What's filed is filed.** `terminal archive` keeps a local copy of every 10-K, 10-Q
    (and amendments) and every earnings 8-K (Item 2.02) of the last `archive.years` (10)
    years: the primary document, the XBRL instance, FilingSummary.xml and the statement
    pages (R files); for an 8-K the Exhibit 99 documents (the shareholder letter). Each file
    is recorded with its SHA-256 in the `archive` table, never fetched again, and `verify`
    re-hashes them. Later runs (`run`, `update`) fetch only filings that are new. A filing is
    marked complete only once all of its documents are in, so an interrupted run resumes.
41. **Operating KPIs come from the filings' own XBRL**, not from companyfacts (which drops
    company concepts and dimensions) and never from an aggregator: revenue by region,
    content additions ("content budget"), cash paid for content ([derived]: additions minus
    the change in content liabilities), content amortization, content obligations and their
    split, content assets, and paid memberships by region (2019 to 2024, while Netflix
    reported them). The latest filing wins when a period is re-reported; the first value is
    kept. Concepts changed names over the years (e.g. `AdditionstoStreamingContentAssets`
    before 2020), so each metric lists its concepts in order (metrics/kpis.py).
42. **Three kinds of verification**, all ordinary checks: (1) every quarterly value we build
    from companyfacts is compared with the filing that first reported it (fail on mismatch);
    (2) identities: regions sum to revenue (fail), content obligations = current + non-current
    liabilities + off-balance-sheet (flag; the split is disclosed rounded to $0.1B);
    (3) third-party cross-checks from dated files in `companies/<T>/crosscheck/`. A
    cross-check mismatch is a flag that shows both numbers, never a failure: aggregators are
    not inputs. Known definition differences are written in the file and shown with the flag.
43. **Aggregator values are read by you (or Claude in your browser) and stored dated**, with
    the source and the reading date. They stay in your own exports; `terminal site
    --no-prices` leaves them out.
44. **Technicals are computed by the engine, not the browser** (`metrics/technicals.py`),
    from Tiingo's daily OHLCV, split-adjusted with company.yaml (prices divided, volume
    multiplied). Standard textbook definitions (simple moving averages 20/50/100/200,
    Wilder RSI 14 and ATR 14, MACD 12/26/9), all settings in `config/framework.yaml`
    `technicals`. Ranges are 1M / 6M / 1Y / 5Y only (Lue, Dec 4: shorter or longer stops
    mattering for timing adds).
45. **The buy zone on the Technicals tab comes only from fundamentals**: the base case's 15%
    entry prices at the line multiples (Phase 4 engine) and buy-tranche price gates in
    thesis.yaml. Levels are marked "in zone" against it; nothing technical moves it. The zone
    is shown as expired once an earnings 8-K is filed after the scenarios' as-of date
    (dead-anchor rule). Timing rules (confirmation, earnings gap into the zone) are Lue's to
    write; none are applied.
46. **Support and resistance are clustered swing points**, with evidence: a swing point is
    the extreme of k sessions each side (k = 2 / 3 / 5 / 10 for 1M / 6M / 1Y / 5Y); points
    within 0.5 x ATR form one level; touches = points in the cluster; the level notes when it
    sits in the range's volume point of control or 70% value area.
47. **MarketWatch is a hand-downloaded second price source, never fetched by the terminal**
    (its terms do not allow automated downloads; brief rule 5). Tiingo stays the daily
    source. The CSVs in `data/technical/<t>/` are compared with Tiingo in `terminal check`
    (flags only, as for any [news]-class source).
48. **Exit multiples are set by hand per scenario** (Lue, Dec 4: about 20 companies, so no
    automatic 10-year-median rule): NFLX bear 18x / base 20x / bull 22x in scenarios.yaml.
    The caps still apply on top (own-history 25x; dead-anchor 20x while trend tripwire A
    is met, so the bull applies 20x today).
49. **Owner EPS after SBC** (framework Nov 14 definition, SBC part) = owner EPS minus SBC x
    (1 - effective tax rate) / diluted shares, with the quarter's own effective rate as
    reported (income tax / pre-tax income), tied to the rate the filing states. Shown next
    to owner EPS (toggle cards like Qualtrim's); fiscal year = sum of quarters. The IRR band
    and the gate still use scenarios.yaml's FY0 / FY+5 owner EPS (Nov 10 report, pre-SBC
    basis) until Lue restates them on the after-SBC basis: one basis per calculation.
50. **The Nov 14 gate replaces the brief's P/E-to-growth gate** (Lue, Dec 4): owner P/E at
    most 25x, 25-30x only with owner-EPS growth of at least 20%, never above 30x, PEG at
    most 2.0 with growth capped at 20. On the IRR band's basis (FY0 owner EPS, base-case
    owner-EPS CAGR) at the latest close. Veto only.
51. **Expected-return test at today's price** (framework 4.4.2): per scenario, owner-EPS
    growth + dividend yield + the multiple moving from today's to the applied exit multiple,
    against trim (Treasury + 3) and sell-most (Treasury) lines that float with DGS10, like
    the existing price lines. Bear / base / bull returns (Lue's "12 / 18 / 22") are the
    expected returns; 8% / 4.5% are the lines.
52. **Fact exclusions** (company.yaml `fact_exclusions`, Lue's choice Dec 4): a filed fact
    proven mis-tagged, with the filing text quoted, is left out of the build so the next
    path applies (e.g. FY minus nine months). Matched on concept, period and exact value
    (covers a 10-K/A repeating its 10-K); each is a check row and a not-verified entry; an
    exclusion that matches nothing is flagged. First use: NFLX 2017 Q4 income tax.
53. **Passed-ideas log = the decision log** with `--decision pass --buy-zone --wrong-if`;
    every decision shows the move since (outcome only, process judged on the reason).
54. **The site shows one per-share convention, (a)** (Lue, Dec 4): the a / b switch is
    gone from the site. Convention (b) stays in the engine, the CLI (`show --convention b`)
    and the site's Qualtrim reconciliation card, which compares both on purpose. The As
    reported / Clean switch stays. Technicals ranges gain 2Y and 3Y (swing points 7 / 8
    sessions each side), and the global range bar gains 2Y and 3Y.
55. **No Windows scheduled task for the daily update** (Lue, Dec 4): `terminal update` is
    run by hand until the site is hosted; the daily job will be set up on the host then.
    Tiingo had the day's close at 2:36 PM Pacific on 2026-12-04, so the job should run
    about 3:00 PM Pacific, not 1:05 PM (the market closes at 1:00). (Replaced by 66.)
56. **Exclude switches replace the global As reported / Clean toggle** (Lue, Dec 4): what
    "clean" means differs per company (NFLX a one-time fee; GOOGL investment gains; CNSWF
    accounting noise), so each adjustments.yaml item is its own switch, "<label> [ ]
    exclude", at the top of the Overview, Financials and Valuation tabs (one shared
    setting). All start off (= as
    reported); the choice is in the URL and remembered by the browser (decision 251). The build stores one view per item,
    `x:<id>` (only that item applied); the export ships as-reported values plus each item's
    effect (reported - x:<id>) per metric and view and on the valuation bases; the browser
    subtracts the effects of the items that are on and recomputes YoY and the multiples
    with the engine's formulas (checked to reproduce the engine's history). The engine's
    `clean` view (all items) is unchanged and still feeds the checks, golden values and the
    Framework / Scenarios tabs (the decision layer). Owner EPS removes one-offs in every
    view by definition, so it does not move with the switch. A recurring-line kind (e.g.
    investment gains every quarter) comes with the first company that needs it.
57. **The WBD fee is also excluded from net income and diluted EPS** (Lue, Dec 4), so P/E,
    net margin and earnings growth move with the switch like P/FCF does (P/S never: the fee
    is not revenue). EPS loses the after-tax amount per diluted share of that quarter
    (`eps_diluted` in `exclude_from`; the engine adjusts the filed EPS, since it is not
    derived from net income). Owner EPS still starts from net income and EPS as filed, so
    the fee is removed once; with the fee excluded, TTM EPS equals TTM owner EPS (2.933).
    The fee sits in "Interest and other income (expense)", below operating income (Q1 2026
    10-Q, Note 6), so revenue, operating income, operating margin, EBITDA and EV/EBITDA do
    not move with the switch, and neither does P/S. The fee did raise cash and operating
    cash flow, so FCF and P/FCF do move. The switch adjusts flows only: cash and debt stay
    as filed, so enterprise value (and therefore EV/EBITDA) is not restated; removing the
    fee from cash too would be a separate pro-forma choice.
58. **Checks, verification and the Qualtrim reconciliation are internal, not on the site**
    (Lue, Dec 4): they keep running (`terminal check`, `terminal verify`, reports in
    `data/reports/`, the check gate still holds failing values back), but the Verify and
    Checks tabs and the Overview reconciliation card are removed, and the export no longer
    carries check rows, verification data or the reconciliation. The site keeps the
    held-back markers on charts. Supersedes the reconciliation-card part of decision 54.
59. **The check verdict is not shown either** (Lue, Dec 4): the "✓ Checks pass · 99 flags"
    badge is gone from the header, so the site shows no check information at all. The
    checks still run and still blank a failing value on the charts; run `terminal check`
    for the verdict and details. Supersedes the badge part of decision 58.
60. **Each chart owns its range; click expands it** (Lue, Dec 4): the global range bar is
    gone and Quarterly / TTM / Annual moved to the right of the tab row. Every chart card
    has a compact range dropdown (1D 1W 1M 6M YTD 1Y 2Y 3Y 5Y 10Y All; the insider chart
    starts at 1Y) and remembers its choice for the session; ranges are not in the URL.
    Clicking a chart (not its controls, a legend item or a zoom drag) opens a large dialog
    with the same chart and range buttons. Reset zoom and double-click still work there.
    The header shows the company name and last close only (no change or CAGR). The
    financial cards lose the "2021Q4 → 2026Q3: …" growth sentence; the bar/line legend
    names the metric and "YoY %", and the click-for-values-and-provenance dialog is gone.
    Fundamentals charts still show at least the last year of filings for ranges under a
    year. Technicals keeps its own range control; its charts, and the Framework, Scenarios
    and Position charts, do not expand yet.
61. **Zoom is a date window, not a free box** (Lue, Dec 4): dragging, the wheel and panning
    change only the x range. The y axes are locked (`fixedrange`), so a box drawn through
    empty space cannot select an empty value band; they stay at the range the chart opened
    with (a clipped valuation axis stays clipped). X is clamped to the data's own extent
    (dates, categories or numbers); panning keeps the window width and stops at the ends,
    and zooming out past both ends shows the full extent. Reset zoom and double-click
    restore the opening view. The same clamp applies to every chart that goes through
    `plot()`, including Technicals and the Framework and Scenario charts, not only the
    expandable cards.
62. **Each Financials bar chart shows its CAGR row** (Lue, Dec 4): under the legend, one
    line reads the 1Y, 2Y, 3Y, 5Y and 10Y compound annual growth rate of that chart's metric,
    green when up and red when down. It compares the latest period (quarter, TTM or year,
    following the view toggle) with the same period N years back, computed on the full
    series with the engine's `cagr()` rule: `(end/start)^(1/N) - 1`, only when both ends
    are positive, otherwise "—" with the reason on hover. Each value's tooltip names the two
    periods and the unrounded rate, because two neighbouring years can round to the same
    figure (Revenue 2Y +15.03% and 3Y +14.95% both read +15.0%). The card's own range does
    not change it, so 1Y CAGR means one year of growth, not the visible window. An N that
    the series does not reach is left out, not shown as "—". The FCF and owner-EPS toggle
    cards use their primary metric (the comparison bar is not a series of its own);
    multi-metric cards (cash vs debt, costs, margins) and Dividends, which has no period
    value, show no row. Exclude switches are applied first, so the row matches the chart
    above it.
63. **The growth band is a labelled strip, the same in card and dialog** (Lue, Dec 4): the
    CAGR values under a Financials chart are one band: a cell per span, "3Y CAGR" as a small
    label above a large value, equal columns, a hairline above the band. The card and the
    expanded dialog use the same markup and order; only the type scale grows in the dialog
    (labels 11.5px → 13px, values 16px → 20px), because the same 12.5px line under a 600px
    chart is hard to read. Labels use a new `--soft` ink instead of `--muted`, which is too
    faint at that size in both themes; the values stay green/red. The Plotly legend sits
    directly above the band and is sized from the chart's own height (12px in a card, 15px in
    the dialog) so the key is never smaller than the strip it explains. A span the history
    does not reach is absent, so a chart with three spans gets three wider cells, not gaps.
64. **Every chart expands; Technicals shares one range** (Lue, Dec 4): the Technicals,
    Framework, Scenarios and Position charts now open the large dialog too, through the same
    `chartCard` / `expandChart` helpers. Technicals charts get no range menu of their own,
    because the tab's Range also drives the levels table, gaps and titles; their dialog shows
    the same 1M to 5Y buttons and changing either changes both (`state.tr`, in the URL).
    Charts with no time axis (sensitivity and IRR heatmaps, projected owner EPS, Framework
    spread and buybacks, Position look-through) open with no range buttons. The legend size
    now follows where the chart is (15px in the dialog, 12px in a card), not its height,
    since the 560px Technicals card is still a card. Supersedes the "do not expand yet" part
    of decision 60.
65. **Spiky valuation charts switch to a log axis** (Lue, Dec 4): the four multiple cards
    (P/E, P/FCF, P/S, EV/EBITDA) use a log y-axis only when a value is far outside the
    window's distribution: at least 8 visible values, all positive (log cannot show zero
    or negative), fence = q3 + 3 IQR (Tukey "far out"; q1/q3 at `floor(n*0.25)` /
    `floor(n*0.75)`), and the peak more than 1.2x the largest value inside the fence.
    Otherwise the chart is linear as before. The 1.2x guard keeps a peak that barely
    stretches the axis linear (P/E 10Y: peak 1.10x the largest inside value). A spiky chart
    autoranges on a log axis with 1-2-5 labels (`20x`, `50x`, `100x`, `1,000x`), the sub
    line (card and expand dialog) ends in ` · log scale`, the median line stays at the
    median and hover shows real values. Zoom stays dates only (decision 61). On NFLX only
    P/FCF at 5Y, 10Y and All is log: 2020-22 TTM FCF was near zero (2021Q3 $151M, peak
    2,026x on 2021-11-17). Why: the old rule (clip when max > 1.5x the 98th percentile)
    never fired because the spike is a cluster, so the 98th percentile sat inside it; Lue
    chose log over clipping because it hides no data and long ranges read as ratios.
    Supersedes the clipped-axis part of decision 61.
66. **Lue's own hosted copy: unlisted, no login, nightly** (Lue, Dec 4). Lue wants to open
    the full site from anywhere through a plain link, with no login, updated every day at
    11:59 PM Eastern. It keeps prices and Technicals because it is for Lue alone (Tiingo
    personal use); the link is not shared, and the build asks search engines not to index
    it (`robots.txt`, `X-Robots-Tag` via Cloudflare Pages `_headers`). The Position tab
    (lots, holdings, weights) is left out (`site --no-private`): with no login, anyone who
    gets the link would see it. Hosting: Cloudflare Pages, deployed from the orphan branch
    `publisher` of this (private) repo, which holds only the built site (Node is broken on
    the PC, so no `wrangler` upload; git needs nothing new; no second repo). `terminal
    publish` keeps that branch at one commit, amended and force-pushed with an explicit
    `publisher` refspec, and refuses to run unless the clone is on `publisher` with no
    history shared with any other branch, so no code branch can be overwritten or
    published. Cloudflare preview branches must be off, or code pushes deploy too. The
    job runs on the PC (it holds the Tiingo key and the database): Windows task
    `ResearchTerminalNightly`, 8:59 PM Pacific, wake to run, catch up after a miss.
    Replaces decision 55. Trade-off: the link is the only protection; if it leaks, Tiingo
    data is being redistributed. Would change if the link is shared (then a login, or
    `--no-prices`) or if the PC is not on at night (then a small always-on host). The
    `publisher` commit uses a neutral identity, `terminal-publish`, not Lue's name and
    email (Lue, Dec 4: nothing on the published side may identify Lue).
67. **The nightly hosted-site job runs on GitHub Actions, from `main`** (Lue, Dec 4): the
    PC may be off, and the hosted site follows the release branch, not the development
    branch. `.github/workflows/nightly.yml` runs at 04:59 UTC (8:59 PM Pacific in winter,
    9:59 PM in summer; one cron, since GitHub schedules only in UTC) and by hand. It checks
    out `main` and only `publisher` into `data/publish` (so the publish guard of decision
    66 passes unchanged), keeps `data/terminal.db` and `data/cache/` in the Actions cache
    (a rolling key; a miss rebuilds everything from SEC, Tiingo and FRED), and adds
    `fetch --refresh` + `build` before `update`, so a new 10-Q / 10-K reaches the site with
    no manual step (one companyfacts call per company). The Tiingo key and SEC contact are
    repository secrets Lue adds; nothing secret is in the repo. Consequence: the job's
    database is its own, built only from what is committed on `main`; local-only edits
    never reach the site. The Windows task stays as a fallback and is disabled once the
    job runs green (two jobs would both force-push `publisher`). Would change if GitHub's
    runners are blocked by SEC or Tiingo, or the cache proves unreliable (then a small
    always-on host).
68. **Chart hover: a crosshair with the exact day; Plotly gets zone-free UTC dates** (Lue,
    Dec 4): the hover read "Mar 2024" (the tick format), its box let the line show through,
    and the vertical line was a 3px dashed bar with a white edge. Now every chart uses
    Plotly's "x" hover: a value label by each trace's point and the x value in its own label
    on the axis; labels are solid in the panel colour with a muted border. Date x axes add a
    1px solid muted crosshair snapped to the hovered point and the day as "Mon, Mar 4,
    2024"; the plot area is the panel colour, because Plotly outlines the crosshair in the
    plot background colour (white on a transparent plot). The exact day exposed a bug the
    coarse label hid: Plotly draws a JS Date in the browser's local time, so UTC-midnight
    trading days showed as the evening before (Monday as "Sun" in Pacific time). `plot()`
    now converts Date x values in traces, shapes and annotations to UTC wall-clock text,
    and the zoom clamp reads Plotly's zone-free ranges as UTC. Step 1 of two; step 2, a
    canvas library for the daily charts (TradingView Lightweight Charts, a new dependency),
    only if this is still not smooth enough for Lue.
69. **Financials: orange means YoY; two pairs of charts merged** (Lue, Dec 4): SBC, buybacks
    and dividends had orange bars under the orange YoY line, and the grey bars (share
    counts, total costs) were hard to read. Orange is now only the YoY line: those bars are
    violet (new `--violet`), shares teal (`--teal`), and the "& SBC" toggle views use green
    for the metric and violet for SBC. "Diluted weighted-average shares" and "Shares
    outstanding (cover page)" are one "Share count" chart (two lines; the gap is roughly
    option and RSU dilution; CAGR band on diluted shares, the EPS denominator). "Total
    costs and expenses" and "Costs by type" are one "Costs and expenses" chart: the four
    filed lines stacked, the total (revenue - operating income) as a tick over each bar
    with its YoY in the hover, and the CAGR band on the total. In 11 quarters of 2015-2019
    the parts and the total differ (later reclassifications, DATA_NOTES); shown as is with
    a note, not reconciled. Financials goes from 16 charts to 14.
70. **YoY lines: the axis fits normal years; off-scale points marked** (Lue, Dec 4): growth
    from a near-zero base (TTM FCF $167M to $4.26B, +2,559%; quarterly FCF +10,419%;
    buybacks +1,811%) set the YoY axis and flattened every normal year. A log axis cannot
    show the negative YoY values or the negative FCF bars. `yoyScale()` applies decision
    65's quartile fence on both sides: when a value lies beyond it and more than 20% of the
    inside span past the inside extremes, the YoY axis fits the inside values (and 0); the
    line runs to the edge for an off-scale point, a triangle marks it there, and the hover
    shows the real value with "(off scale)". No value is dropped or changed. Gaps stay:
    YoY is blank where the year-earlier value is zero, negative or missing (growth from a
    loss has no meaning), and the card says so in one line. Applies to every bar chart with
    a YoY line; charts with no outlier draw as before.
    Revised the same day (Lue): the Costs card's note is gone, and "Share count" is back
    to one chart, "Diluted shares (weighted average)", a teal bar chart with YoY and CAGR
    like the others: it is the per-share denominator (EPS, FCF per share) and includes
    dilution, which is what an investor tracks; the cover-page count stays only in market
    cap (Metrics panel). Financials stays at 14 charts.
71. **Scenarios answers one question: the return if you buy today** (Lue, Dec 4): the tab
    showed eight things with long notes (inputs, return decomposition, gate, trim/sell
    lines, two heatmaps, applied-multiple table, reverse DCF, stress) and was hard to use.
    Now: Bear / Base / Bull tiles at today's close (return a year = (exit P/E x FY+5 owner
    EPS / price)^(1/5) - 1, the engine's formula; it equals the engine's decomposed total),
    with the year-5 price and how it is built; one line with the owner-EPS growth a 15%
    return needs on the base exit P/E; a price-path chart (each case's rate, plus 15% a
    year); and "Your scenario" (buy price, years, EPS now, growth, exit P/E, target: year-5
    EPS and price, return a year, highest price for the target; browser only, never saved,
    drawn on the chart once edited). Everything else is kept, recomputed at today's price,
    in one collapsed Details section. The old what-if inputs (entry, Treasury, scenario
    EPS) are replaced by the calculator. Case EPS and exit P/E remain Lue's Nov 10 inputs
    in scenarios.yaml (driver paths still pending), labelled as such in one small line.
    Trimmed the same day (Lue): each tile shows the return a year, the owner-EPS growth a
    year (FY+0 to FY+5) and the exit P/E only; the year-5 price, the needed-growth line and
    the "your estimates" note are gone.
    And (Lue): the price-path chart is gone (it only redrew the tiles' rates as smooth
    curves, implying year-by-year estimates that do not exist); "Your scenario" is a fourth
    tile in the same format (dashed border), noting its own buy price and years when they
    differ from the heading. The calculator below keeps EPS in N years, price then and the
    highest price for the target.
72. **Framework reads as a scorecard; the spread rule leaves the site** (Lue, Dec 4): the
    tab was a wall of tables and notes. Now: four tiles (quality gates passed, with fails
    and gates without a limit; growth trend from trend tripwire A, the rule on hover; owner
    EPS for the latest complete fiscal year, before and after SBC; buybacks spent over the
    last four quarters with the diluted-share change), then the gates one line each (status,
    name, value, limit; the basis on hover; "report" shown as "no limit"), owner EPS by
    fiscal year with the quarters in a closed section, and the buyback chart with its table
    closed. Tripwires, premises and the decision log (the deferred decision layer) appear
    only when they have entries; not-verified items and manual KPIs move to a closed "Data
    notes" section; the intro note is gone. The spread rule (real FCF yield minus the
    Treasury against tier lines) is removed from the site, since Valuation already charts
    the SBC-adjusted FCF yield against the Treasury; the export drops `framework.spread`,
    and `terminal framework` and the report keep it.
73. **Limits for the three report-only quality gates** (Lue, Dec 4): return on capital at
    least 15% (moat evidence), net debt at most 2.5x operating income (debt load), buybacks
    at most 100% of clean FCF (paid from cash generated, not savings or debt), in
    `config/framework.yaml` quality_gates; a null limit still means "report, no verdict".
    NFLX on TTM to 2026Q3: return on capital 35.8% pass, net debt 0.45x pass, buybacks 150%
    of clean FCF fail ($12,861.3M vs $11,375.1M FCF less the $2,800M fee = $8,575.1M).
    Proposed by the lead as starting points; Lue chose them.
74. **Owner EPS on Framework is a bridge chart, any fiscal year** (Lue, Dec 4): the table
    showed only FY2025 and FY2026 (the Scenarios base years) and did not say what owner EPS
    is. Now a waterfall for one fiscal year (selector FY2015-FY2025, latest by default):
    reported EPS, one-offs, owner EPS, stock pay after tax, owner EPS after SBC, from the
    same annual series as the Financials owner-EPS chart; the picture is the definition,
    with one subtitle line ("What a shareholder actually earns per share"). For NFLX the
    one-offs step is at most $0.003 in every full year (rounding: filed annual EPS vs the
    sum of quarters); stock pay is the step that moves ($0.03-$0.13 a year). FY2026 (Q4
    pending) leaves this tab; the recent quarters stay in a closed section.
75. **The "Organic revenue" quality gate is removed** (Lue, Dec 4): it was a placeholder
    with no formula, no limit and no data (always "n/a: needs an organic growth KPI in
    manual_kpis.yaml"), and read as if Netflix did not grow organically. Netflix's growth is
    organic (no material acquisitions); plain revenue growth shows in the Growth trend tile
    and on Financials. The framework's checklist item on organic growth stays a judgment
    call; F/X-neutral growth (shareholder-letter text) could return as a real gate once the
    letters are parsed or entered by hand. Six quality gates remain.
76. **Framework buybacks chart: price paid vs share price** (Lue, Dec 4): bars of dollars
    spent on one axis and the average price paid on a second axis were hard to read, and
    the bars repeated the Financials buybacks chart. Now one axis in dollars per share: the
    daily share price as a grey line and each quarter's average price paid (cash paid /
    shares repurchased) as a dot at the quarter's middle, sized by the dollars spent, with
    quarter, price, amount and shares in the hover; the card has the usual range control
    (5Y default) and the quarter table stays closed below. It answers "did they buy cheap?".
77. **Data-audit lists leave the site** (Lue, Dec 4): Framework's closed "Data notes"
    (6 not-verified items, 5 manual KPIs: Netflix's letter-reported FCF, a cross-check that
    matches to the million) were bookkeeping about the data, not information about the
    stock, and verification is internal since decision 58. The export drops
    `framework.not_verified` and `framework.manual_kpis` (with `spread`, as
    `SITE_FRAMEWORK_DROP`); `terminal framework`, the report, DATA_NOTES and 05 keep them.
    The one item with an effect on numbers, the WBD fee's 19% tax rate, stays an open input
    for Lue (05 §A).
78. **Technicals: tiles, the price chart, one indicator row, reference closed** (Lue, Dec 4):
    the tab stacked two text-heavy cards, the chart, three indicator cards and four tables.
    Now four tiles (trend: the three moving-average states and the 50/200 cross; momentum:
    RSI and MACD vs signal; buy zone: inside / % away, its top and how often the low reached
    it, entries and expiry on hover; daily move: ATR in dollars and % of price, "under 1 ATR
    is noise, 2-3 ATR or more means news" on hover), the price chart full width, RSI / MACD
    / ATR side by side with one-line subtitles, and a closed Reference section (levels,
    earnings reactions, largest drawdowns). The gaps table is dropped (earnings reactions
    cover the large gaps); gaps and the framework statement leave the site export and stay
    in `terminal technicals` and its report. The "timing rules are yours to write" note is
    gone (decision layer, deferred).
79. **Company tab: website set, consensus estimates off the site** (Lue, Dec 4): the
    profile's website is Netflix's investor-relations profile page,
    https://ir.netflix.net/ir-overview/profile/default.aspx, in company.yaml `profile`
    (entered by hand, [L]). The Consensus estimates card is removed and the export drops
    `company.estimates` (consensus is licensed and entered by hand in estimates.yaml; the
    terminal, the position view and the report keep using it).
80. **Operations hovers: values only; region revenue hovers as one total** (Lue, Dec 4): the
    hovers showed, per bar, the value, "year-to-date difference" and the SEC accession number
    of the source filing, unreadable when four regions stacked. Now every Operations hover is
    "name $value"; the provenance stays in the terminal's kpis table. Revenue by region
    hovers as one line: the sum of the regions the legend shows, "Total" when all are on,
    else their names ("APAC", "LATAM + APAC"), recomputed on each legend click
    (`syncStackTotal`, hooked through a new optional `onDraw` callback of `plot()`).
    Superseded for the hover layout by decision 242 (one card with the total and each part).
81. **Header: when the price is from** (Lue, Dec 4, from a friend's feedback): the header
    showed only "$57.98". Now "$57.98 close Fri, Dec 4" (the date of the last close, shown in
    UTC because price dates are UTC midnight) and a muted "Updated Dec 4, 11:53 PM PST" (the
    export's `manifest.generated` in Pacific time). The hosted copy (`private` false) adds
    "· rebuilt nightly", with the schedule on hover (04:59 UTC = 8:59 PM PST, 9:59 PM PDT;
    GitHub may start late). The real build time is shown, not a promised one: a fixed
    "8:59 PM PT" is an hour off in daylight time and wrong when the job runs late. The
    footer's "Data exported <iso>" is gone (same fact).
82. **Reset zoom in the title row** (Lue, Dec 4): the button sat in a strip above the chart's
    top-right corner, right under the range dropdown, so the two read as one stack. Now it is
    "⤢ Reset" in the card's title row, left of the range dropdown (10 px apart, both 24 px
    high), and in the expanded dialog left of the range buttons. `plot()` still creates it,
    in the `.cardtools` slot of the chart's card or dialog; dim until zoomed, highlighted
    while zoomed, as before. Charts gain the 24 px strip back.
83. **Legend clicks act at once** (Lue, Dec 4: hiding regions on Revenue by region "feels
    very slow"): Plotly 3.8 waits `config.doubleClickDelay` (500 ms) after a legend click in
    case a second follows; measured 0.54 s, then 1.45 s for each further click. `plot()` now
    handles `plotly_legendclick` itself (toggle the trace, return false to cancel Plotly's
    handling; documented): about 30 ms. A double-click on one entry still shows only it (all
    again if it already is the only one), as Plotly's default; Plotly times double-clicks
    across the whole legend, so two quick clicks on different entries stay two toggles.
    Lowering `doubleClickDelay` was not chosen: it would also shorten the chart's
    double-click (reset zoom). Tab switches and range changes were measured too (30-95 ms
    on Lue's Mac), so the redraw model is unchanged.
84. **Charts open on 2Y** (Lue, Dec 4): chart cards opened on 5Y. Now every card opens on 2Y
    (`DEFAULT_RANGE` in `app.js`), still changeable per card for the session. Unchanged: the
    insider chart (1Y, its minimum), Technicals (its own Range, 1Y), the owner EPS bridge
    (a fiscal year), and the CAGR bands, which always use the full history. In the Annual
    view 2Y shows two bars.
85. **Term explanations on click** (Lue, Dec 4, from a friend's feedback; layout chosen by
    Lue): terms such as P/E or net margin have a faint dotted underline; a click or tap (or
    Enter) opens a small box under the term with one plain sentence on what the number means
    and one line on how this site computes it (e.g. "Net income ÷ revenue, last four
    quarters"). Click outside, Esc, a scroll or a second click (or Enter) on the term closes
    it; the box covers the rows under its term, so a click on it closes it and opens a term
    under that point. Text in
    one file, `site/static/glossary.js` (60 entries, no values: data and config numbers stay
    on screen), written from the engine's formulas (normalize/build.py, metrics/valuation.py,
    framework.py, technicals.py, profile.py). Terms on: the Overview metrics, chart titles
    on every tab, Framework tiles and gate rows, Technicals tiles, Company beta and
    Piotroski, the Scenarios calculator fields. One native popover (`popover="auto"`), no
    dependency; a term in a chart title is a button, so it never opens the expanded chart.
86. **Adding a company: `terminal add` and the onboarding report** (Lue, Dec 6; v0.4 goal: a
    framework to add companies). `terminal add TICKER` drafts companies/<T>/company.yaml from
    SEC data only (CIK from SEC's ticker list; name, fiscal year end, exchange, SIC from the
    submissions index; history from the fiscal year eleven years back) and blank judgment
    files; it never overwrites a file. Judgment fields (splits with their 8-K, concept
    overrides, tier) stay empty for a person. `terminal onboard TICKER` runs the checks and
    writes data/reports/<T>-onboarding-<date>.md: per filed metric the XBRL concept(s) used,
    the periods with no value and why, leads for an override (never applied), and the check
    results. No golden values are needed for a new company: the rules check every period.
87. **Operating metrics and the Operations tab per company, in YAML** (Lue, Dec 6). The
    XBRL tables that were Netflix code (`metrics/kpis.py` SPECS, DERIVED, member aliases,
    the ignored streaming member) moved to companies/NFLX/kpis.yaml; the code reads each
    company's file (none = no operating KPIs). The same file lists the Operations charts:
    series named `kpi:` (own XBRL), `manual:` (manual_kpis.yaml, with source) or `core:`
    (built series), combined with ratio / diff / sum and `transform: yoy`, resolved in Python
    (metrics/operations.py) so the site only draws; threshold lines (`refs`) and a title box
    (`explain`) per chart, and the company's own wording for a shared term (`glossary`, e.g.
    Netflix's margins). Proof for NFLX: the 650 KPI rows are byte-identical before and after,
    the six charts and the region total hover unchanged. Netflix wording left glossary.js.
88. **MSFT history from FY2017** (Dec 6): companyfacts holds Microsoft's FY2016 annual
    values as restated for ASC 606 (revenue $91,154M) but its quarters only as first filed
    (sum $85,320M); the year fails quarter_sum on five metrics. history_start 2017: 0 fails.
    10-year growth rates appear once FY2027 closes. MSFT's D&A is blank on purpose: Microsoft
    tags only its own `msft:DepreciationAmortizationAndOther` ("and other"), which is not in
    companyfacts and is not D&A alone, so EBITDA and EV/EBITDA show "—" rather than a
    substitute (05).
89. **Figures stated only in filing text, per company** (Dec 6): growth rates, seat growth,
    margin percentages are not tagged in XBRL. companies/<T>/kpis.yaml `text_metrics` lists
    patterns read from the archived earnings releases (Ex. 99) or 10-Q / 10-K text
    (metrics/textkpis.py, table text_kpis); each value keeps the quoted sentence and the
    accession. A 10-K speaks for the fiscal year, a 10-Q for its quarter, a release for the
    quarter that ended last before it. `anchor`: only the first sentence that mentions the
    metric is read, so a quarter whose sentence gives no level stays blank instead of taking
    the year-to-date sentence (MSFT FY2024 Q2 had taken 73%, a six-month figure). A metric whose
    definition changed is a separate series (`first` / `last`), never spliced.
90. **Management statements are `stated`, shown [mgmt]** (Dec 6): figures said on earnings
    calls (guidance, capex including finance leases, Copilot seats, OpenAI's share of RPO) are
    on the record but not filed; manual_kpis.yaml status `stated` (new) marks them, the site
    tags them [mgmt]. Read from microsoft.com investor pages (one-off, read-only, each with its
    URL and date), never scheduled. Guidance speaks for the next, unreported quarter: the
    Operations resolver gives that quarter a place on the axis.
91. **MSFT one-offs: the OpenAI investment marks** (Lue, Dec 6: "MSFT's equivalent of the WBD
    fee"). adjustments.yaml holds the five quarters Microsoft itself adjusts (FY2026 Q1 to
    FY2027 Q1), pre-tax from XBRL and after tax as the earnings release states it
    (`amount_after_tax_musd`, new: used for net income and EPS instead of an assumed tax rate;
    FY2026 Q3 does not reconcile, -$19M pre-tax vs -$583M after tax, 05). Clean EPS equals
    Microsoft's non-GAAP EPS ($4.89 FY2027 Q1, $4.13 FY2026 Q1). The site shows one Exclude
    switch per label, so a recurring item is excluded or kept as a whole.
92. **Owner EPS, Nov 14 definition, as its own line** (Dec 6): new filed metric
    `intangible_amortization` (us-gaap AmortizationOfIntangibleAssets) and `owner_eps_full` =
    owner EPS after SBC + amortization x (1 - the period's filed tax rate) / diluted shares;
    blank with a reason where no amortization is tagged (NFLX), never an assumed zero. The
    earlier lines are unchanged (NFLX goldens hold). MSFT FY2027 Q1: $4.66, as in Lue's bridge.
    Financials owner-EPS card "+ amortization" mode (shown only with data); the Framework bridge
    adds the step and offers the last eight quarters besides fiscal years.
93. **Rounding tolerances per company** (Dec 6): Microsoft files intangible amortization in
    tenths of a billion, so quarters cannot add to the year within $1M. company.yaml
    `rounding_tolerances` (metric -> usd, reason quoting the filing) widens quarter_sum and the
    de-cumulation check for that metric only (MSFT: $250M; 22 fails -> 0). Companyfacts carries
    no precision, so the tolerance is stated, not inferred.
94. **MSFT scenarios: the base case only** (Dec 6): Lue's report states the base exit (calendar
    2031 owner EPS $36.08 at 25x) but bear and bull only as rules and returns; they are left for
    Lue (05), not back-solved. Base owner EPS now = the terminal's TTM owner EPS (Nov 14
    definition) $17.23 (the report carries ~$17.06 [cf]). Engine at $450: 14.9% a year at 25x
    without dividends, expected return 15.7% with the trailing yield (report: 15.8%).
95. **D&A from depreciation + amortization when a company tags no total** (Lue, Dec 6: why is
    MSFT's EBITDA empty?). Supersedes the EBITDA part of decision 88. Microsoft files no total
    D&A tag, but does file us-gaap `Depreciation` (property and equipment; yearly from FY2008,
    quarterly from FY2025) and `AmortizationOfIntangibleAssets`. Rule for every company: the
    company's D&A tag; failing that, depreciation + intangible amortization, both filed
    [derived] (new filed metric `depreciation`). Finance-lease asset amortization is not added
    (Microsoft carries those assets in property and equipment, so it is in depreciation). MSFT:
    EBITDA FY2017-FY2026 annual, quarterly from FY2025, TTM from FY2025 Q4; FY2027 Q1 $58,015M
    (Qualtrim $58,567M from the "and other" line); EV/EBITDA 16.3x. Both inputs are filed in
    tenths of a billion: rounding tolerances added (decision 93). Netflix unchanged (it tags D&A).
96. **Tiles until a chart has history** (Lue, Dec 7: the OpenAI exposure chart was hard to
    read: two axes, $ and a ratio, one quarter of data). An Operations chart may list `tiles`
    and `tiles_until: {series, quarters}`: while that series has fewer quarters, the card shows
    the latest numbers as tiles, computed in Python (latest value; its share of another series;
    the value a quarter earlier; or a balance as days of the quarter's flow against a limit),
    and switches back to the chart by itself. MSFT OpenAI: "$10.0B, 11% of revenue"; "$7.2B,
    Jun 30: $6.0B"; "66 days, tripwire 1 quarter (92 days) ✓" (7.2 / 10.0 x 92 days; the
    report's "~65 days" was rounded). Until four quarters of OpenAI revenue are disclosed.
97. **Tiles carry their trend** (Lue, Dec 7: this is a developing theme; can we see the
    trend?). Each tile keeps the latest value large and adds the last four quarters on one line
    underneath ("Jun '26 $6.0B -> Sep '26 $7.2B"), so the direction shows before the chart
    returns. New quarters arrive on their own: the figures are 10-Q XBRL, archived by the
    nightly job. MSFT's third tile renamed "Unpaid by OpenAI: 66 days of billing" (days sales
    outstanding on Microsoft's OpenAI billing; tripwire T9 at one quarter).
98. **Adding a company is a written method plus two finding tools** (Lue, Dec 7: "what
    general information would you give, so it is easier for other stocks?"). MSFT's
    one-off scripts became commands: `terminal survey` (every dimensioned or
    company-specific XBRL fact in the archive, with coverage) and `terminal textscan` (a
    text pattern tried on every archived document before it enters kpis.yaml). The method
    is docs/project/09-adding-a-company.md (inputs from Lue, source order, the traps MSFT
    exposed, chart patterns, checks, a session prompt), with a commented template in
    docs/examples/kpis.yaml. Charts stay configuration, not code.
99. **Accounting-basis breaks: restatements and acquisitions** (Lue, Dec 7: SNPS sold
    Software Integrity and bought Ansys; its 2022-2023 growth is not like-for-like). A
    company.yaml `bases:` block now states what the filings changed. `restatements` (id,
    label, `first_filing`, `annual_from`, `quarterly_from`, reason, optional `bridge`
    metric/period/usd/source) say that a later filing restates earlier periods; a period
    before the break stays **as first filed** (`original_value`/`original_filed`), a
    period at/after it uses only facts filed on/after `first_filing`. A restated Q1 with
    no three-month fact is the restated H1 minus the restated Q2 (not for per-share
    values, where the vintages are not additive); a restated FY uses its own filed value,
    and sum-of-quarters metrics whose FY and quarters differ are NULL "basis break", never
    a mixed sum. `acquisitions` (id, label, `closed`, source) give every period a
    footprint: none before the close, partial in the period containing it, full after.
    The comparability key is (basis id, sorted footprint); growth, CAGR, estimate YoY and
    valuation medians do not cross a key change (on the site, growth and CAGR now cross it,
    marked: decision 243). TTM with four quarters on different keys
    is NULL "basis break". The site exports the key per point (`k`), draws dashed markers
    at each break, and says "(mixed basis)" on a median that spans one. Checks:
    `restatement_bridge` ties first-filed minus restated to the divested amount the filing
    states (SNPS revenue: 2022FY 5,081.542 - 4,615.714 = 465.828M; 2023FY 5,842.619 -
    5,318.014 = 524.605M, both pass); `quarter_sum` flags a FY basis break; decumulation,
    verify_filing and tax_rate_tieout skip a restated quarter whose only 3-month/rate fact
    predates the restatement (flag, not fail). SNPS (`continuing_ops`, first filing
    2024-05-24, annual_from 2022, quarterly_from 2023Q1; Ansys closed 2025-07-17) builds
    39 quarters / 4,608 values / 71 distinct restated facts (73 rows: one NULL-start
    instant fact is duplicated); check 525 pass, 5 fail (the known decumulation $1k
    roundings), 128 flag. With no `bases` block the build is exactly as before (NFLX/MSFT
    values unchanged). The `restatements` table's primary key allowed duplicate
    NULL-start rows on every build; since Dec 12 a unique index on `IFNULL(start, '')`
    stops that and connect folds the old duplicates (see DATA_NOTES).
    Why keep the first-filed years at all (Lue): the price at the time was paid for the
    whole company, so multiples as first reported are what the market paid, and guidance
    is graded against results as first reported (say-do); they are not used for growth,
    margins or tripwires. Levels (margins, multiples) break their line only at a
    restatement; an acquisition changes what a growth rate means, not a level, so level
    lines run across it and "(mixed basis)" counts restatement bases only. Ansys closed
    inside Q3 FY2025, so that quarter is blocked too (Lue listed Q4 FY25 to Q3 FY26); Q4
    FY2026 vs Q4 FY2025 is the first like-for-like quarter. Found on the way: a period's
    first filing was read from year-to-date operating cash flow only; SNPS's FY2017-18
    10-Qs lack that tag, so point-in-time multiples began in Aug 2019. It is now the
    earliest original filing among cash flow, revenue and net income (YTD and 3-month);
    NFLX and MSFT dates unchanged (golden tests pass).
100. **Owner EPS: SBC is not deducted twice; SNPS one-offs at the company's own tax rate**
    (Lue, Dec 7). Framework 4.2.2: owner EPS = non-GAAP EPS - after-tax SBC + after-tax
    amortization, and "subtracting [SBC] again is a double count" where adjusted EPS already
    expenses it. The terminal starts from GAAP EPS (SBC expensed), so `owner_eps_full` (the
    Nov 14 line) is now owner EPS (clean GAAP) + after-tax amortization, not the after-SBC
    line + amortization (decisions 49 and 92 superseded on this point; `owner_eps_sbc` stays
    in the store for reference, off the site). Effects: MSFT FY2027 Q1 $4.66 -> $5.00 (Lue's
    Dec 6 bridge took SBC off Microsoft's non-GAAP EPS, which already expenses it; the MSFT
    scenario base, $17.23 from the old line, is left for Lue to restate with its FY31 path);
    SNPS matches Lue's non-GAAP - SBC x 0.82 within the tax convention (Q1-Q3 FY2026 $2.653 /
    $2.408 / $2.849 vs $2.658 / $2.401 / $2.922; TTM $9.815 vs $9.87). Also:
    - company.yaml `non_gaap_tax_rates` (fiscal year -> rate, source): the rate a company
      applies to its non-GAAP items, used for after-tax amortization and (Lue: "use its own
      tax rate") the SNPS one-offs; SNPS FY2024 15%, FY2025 16%, FY2026 18.0%, quoted from
      its releases. Filed quarterly effective rates run -28% to +20% and cannot be applied
      item by item.
    - SNPS adjustments.yaml: acquisition and divestiture costs (FY2024-FY2026), restructuring
      (FY2026), divestiture and building gains (FY2025 Q2 and Q4, FY2026 Q3), discontinued
      operations net of tax (FY2024-FY2025, incl. the $868.8M pre-tax SIG gain); amortization
      is not an adjustment (added once by the Nov 14 line). Cash flow stays as reported.
    - concept_overrides may name a company-specific concept (`snps:...`): the build loads its
      undimensioned facts from the archived 10-Q / 10-K instances (companyfacts carries
      us-gaap and dei only). SNPS total amortization: from the FY2024 10-K the us-gaap tag is
      only the opex line ($155M of ~$403M in Q3 FY2026); one fact excluded where the tag's
      two meanings met (Q4 FY2023 -$31.0M -> blank with reason).
    - kpis.yaml `times` (a filed share x another metric before the quarter derivation; SNPS
      EDA, Design IP, Ansys dollars) and trace `unaffected_by` (an acquisition a series holds
      none of by definition does not block its growth; EDA: Ansys is its own product group;
      the restatement still blocks). Time-based revenue stays blocked across Ansys (its
      composition is not stated).
    - The archive matches print-house exhibit names ("d157153dex991.htm"), so SNPS's 41
      earnings releases are archived (source of the tax rates and guidance).

101. **Fiscal year of a 52/53-week year ending in early January** (lead, Dec 7 2026, adding
    CDNS). A fiscal year is named for the calendar year it ends in, except a year ending on
    the Saturday nearest Dec 31 that falls on Jan 1-7: it belongs to the year before, as the
    company names it (Cadence's fiscal 2020 ended Jan 2, 2021; fiscal 2021 Jan 1, 2022). With
    the end year, FY2020 was labeled 2021 and the real FY2021 collided with FY2022 and was
    lost. `normalize/periods.py fy_label`; NFLX, MSFT and SNPS are unchanged (no year ends in
    early January).

102. **One line, two tags; one metric, two lines** (lead, Dec 7 2026, adding CDNS). Two
    opt-in company.yaml blocks, each with a reason that cites the filing:
    - `same_line_concepts` (metric -> reason): the 10-K tags a line with one concept and the
      10-Qs with another (CDNS R&D: ResearchAndDevelopmentExpenseSoftwareExcluding... in the
      10-Ks, ResearchAndDevelopmentExpense in the 10-Qs from 2020; same caption "Research and
      development"). A quarter may then be the YTD difference across the two (Q4 = 10-K year
      - 10-Q nine months). Opt-in only: across a tag that changed meaning (SNPS amortization)
      the same subtraction is wrong.
    - `concept_sums` (metric -> concepts, reason): the metric is filed as separate lines and is
      their sum per period, blank when a part is missing (CDNS amortization of acquired
      intangibles = operating-expense line + cost-of-revenue line; equals the release's total
      in all 11 quarters FY2024-FY2026, e.g. Q3 2026 $33,779k + $46,091k = $79,870k).
    Also: the archive matches date-style exhibit names ("cdns10262026ex9901.htm"); Cadence's
    earnings releases and CFO commentaries (the source of its 16.5% non-GAAP tax rate) are
    archived.

103. **Owner EPS keeps the GAAP tax charge** (Lue, Dec 8 2026: "use gaap tax charge"). The
    terminal's owner EPS starts from clean GAAP net income, so the tax is what the company
    charged; only the one-offs and amortization are taxed at its non-GAAP rate (decision 100).
    It does not re-tax all income at the non-GAAP rate the way a company's non-GAAP EPS does.
    CDNS TTM to Q3 2026: $5.96, against $6.52 in Lue's report on Cadence's 16.5% (GAAP
    effective ~27%); the report's FY2031 inputs and the returns are unaffected.

104. **Quarter labels thin with the chart's width** (Lue, Dec 8 2026). Plotly shows every
    category label, so eight "2024Q4" labels ran together in a half-width card (2Y). plot()
    allows one quarter label per 70px of plot (CAT() still caps at 6); the small Technicals
    indicator charts use short dates ("Jan '26"). Checked: no touching labels on any tab,
    range or company at 457px cards (288px indicators).

105. **AMZN one-offs: all of other income, taxed per item** (lead, Dec 11 2026, adding AMZN;
    Lue may change the rates, 05). Lue's AMZN audit defines owner EPS as (operating income +
    net interest) x (1 - 21%) / diluted shares with operating one-offs stripped, so the whole
    "Other income (expense), net" line (equity marks: Rivian 2021-2022, Anthropic from 2025;
    warrants, FX) is an adjustment every quarter, generated from XBRL
    OtherNonoperatingIncomeExpense (Q4 = 10-K year minus the Q3 10-Q nine months); interest
    stays in. Operating one-offs only where a 10-Q states them (energy-contract fair value
    gains 2026; the Q2 2026 tariff refunds). Amazon files no non-GAAP tax rate, so each item
    carries `tax_rate`: 21% from 2018 (the audit's rate) and 35% for 2015-2017 (the federal
    statutory rate before the 2017 tax act), never Amazon's effective rate, which swings with
    the marks. The rest of the income keeps the GAAP tax (decision 103).

106. **GOOGL one-offs: the equity-security marks only, at 21%** (lead, Dec 11 2026, adding
    GOOGL; Lue may change the rate, 05). Lue's GOOGL report (Nov 22, 2.3): Alphabet reports
    GAAP only, GAAP already expenses SBC and acquired-intangible amortization is immaterial,
    so owner EPS = GAAP EPS less the gain (loss) on equity securities after tax. One
    adjustment a quarter from XBRL `EquitySecuritiesFvNiGainLoss` (Q4 = 10-K year minus the
    Q3 10-Q nine months), from 2018Q1, when ASU 2016-01 moved unrealized marks into net
    income (before it the line was tens of millions). Interest, FX, debt-security gains and
    fines stay in (the report treats fines as recurring legal cost). Correction Dec 16:
    `tax_rate` is a 21% modeling convention. Alphabet releases give rounded after-tax
    effects. See the [Q3 2026 earnings audit](project/research-audit/GOOGL-earnings.md)
    for the updated TTM clean EPS bridge.

107. **GOOGL exit multiple: 20x** (Lue, Dec 11 2026). The decelerating-business cap reads
    Google Services, the segment with most of the profit (growth 16.0% -> 14.5% -> 10.6%),
    not the whole company (accelerating on Cloud, which would exit at the current 24.5x-24.8x).
    All five scenarios exit at 20x; the grid keeps 24.5x to show the difference.

108. **AAPL one-offs: the State Aid tax charge and the tariff refunds, from Apple's own
    figures** (lead, Dec 12 2026, adding AAPL; Lue may change, 05). Apple's GAAP EPS is close
    to owner EPS, so only items Apple itself calls one-time are excluded. The Q4 FY2024
    State Aid charge is a tax line: `amount_after_tax_musd` -10,246 from Apple's non-GAAP
    reconciliation, no pre-tax amount. The FY2026 IEEPA tariff refunds (Q3, Q4) are filed
    only as an EPS effect ($0.11, $0.05) and gross-margin points: after tax = EPS effect x
    the quarter's diluted shares, pre-tax = that / (1 - FY2026's 17.0% effective rate),
    tagged [derived, est] with the rounding they carry. FY2026 owner EPS: $8.81 (GAAP $8.98).

109. **Foreign filers: IFRS 20-F facts, built in the filing currency, shown in US$ per ADR**
    (Lue, Dec 12 2026, adding TSM: "Full support", "Fed daily rate"). A company with
    `currency` other than USD sets `taxonomy: ifrs-full`, `fx_series` (a FRED daily series,
    units of the currency per US$; DEXTAUS for NT$) and `adr_ratio` (shares per ADR; 5 for
    TSM). `fetch` also loads the series into the `treasury` table. The build runs as for a
    10-K filer, in the filing currency: concepts from `IFRS_CANDIDATES`, units in that
    currency, 20-F and 6-K counted as periodic forms. A 20-F year with no quarterly facts
    gets its calendar quarters (empty) rather than one 12-month quarter. Then, before
    anything is written, every value is translated (normalize/fx.py): quarter flows at the
    quarter's average daily rate, balances at the rate on the period end (within 7 days),
    per-share figures x `adr_ratio` / rate, share counts / `adr_ratio`, ratios unchanged.
    A fiscal year's additive flows use the quarters' effective rate (translated quarters /
    filing-currency quarters), so the quarters still add up to the year and `quarter_sum`
    still catches a filing-currency mismatch; a year with a quarter missing uses the
    year's average rate; owner EPS and the other quarter-summed figures are the sum of the
    translated quarters. The year's filed diluted EPS uses net income's effective rate
    (Dec 12 2026, after Lue's first Mac run failed `eps_rebuild` 2022FY by 0.3%: the year's
    simple average rate does not match profit weighted to quarters at a different rate),
    so translated net income / ADR shares still rebuilds it. Each value says the rate in its formula ("-> US$ at 31.2034 ...")
    and cites `fx:SERIES:start..end`; its status becomes `derived`. TSMC's own US$ figures
    are a cross-check, not the source. `adjustments.yaml` amounts for such a company are
    in the filing currency (millions), because owner EPS is derived before translation.
    Form 4 prices (Dec 12 2026): only lines in the depositary shares are held against
    the ADR close. Insiders mostly report home-market ordinary shares (TSMC's employee
    stock purchase plan, Taiwan-listed common), and the ADR's premium to those moves by
    itself (19% on 2026-10-07), so those lines are counted, not compared.

110. **Quarters typed from the filed statements when the 6-Ks carry no XBRL**
    (Lue, Dec 12 2026, TSM: "Typed file from 2021"). `companies/<T>/filed_quarters.yaml`
    holds the reviewed quarterly consolidated statements as filed (TSMC's quarterly
    financial reports, NT$ thousands, `scale: 1000`): for each report the three-month and
    year-to-date columns of the income statement and cash flow, and the balance sheet.
    `sec/typed.py` loads it on every build as 6-K `ifrs-full` facts with
    `frame = 'typed'`, replacing the whole set each time, so the file is the record and the
    builder de-cumulates and checks it like any 10-Q filer. Q4 is the 20-F year less nine
    months, as for a 10-K filer; the 20-F years still come from SEC XBRL, so `quarter_sum`
    ties the typed quarters to the filed years. Filed dates are the report dates when known,
    else the 6-K month (estimated). A later report that restates a prior-year comparative is
    typed as its own entry (`comparative_of`, a later filed date, accession
    `typed:T:PERIOD:prior-year`), so the latest value wins and the original stays; TSMC's
    2022 reports restated H1 2021 cost of revenue by NT$26.9M, and without those entries
    2021Q3 failed the de-cumulation check. The revenue mix (platform, node, geography) is
    in `manual_kpis.yaml`: Q1 to Q3 derived from each report's revenue note (shares to two
    decimals, adding to the filed revenue), Q4 the management report's rounded percentages
    [stated]; no Q4 geography. 2021 shares come from the 2022 reports' prior-year columns.
    The calendar runs on past the last 20-F year in companyfacts: a year whose typed
    quarters are followed by typed quarters of the next year is complete (Q4 empty until
    its 20-F is loaded), so the quarters after it still build (Dec 12 2026: Lue's Mac run
    stopped at 2025Q3). 2024Q1 diluted shares are derived (2 x the six months - Q2, both
    91 days; rebuilds the filed NT$8.70) because that report's EPS note could not be read.
    SBC is not typed (TSMC's cash-flow line, about NT$0.1-0.2B a quarter). A report with
    `form: 20-F` is a fiscal year typed from the audited annual statements, loaded as 20-F
    facts, for a year companyfacts lacks: TSMC's 2025 20-F (Apr 16 2026) reached
    companyfacts with one fact and no 2025 figures, so 2025 is typed from the 2025
    statements (diluted shares from the unconsolidated statements' EPS note). Q4 2025 then
    comes out as TSMC released it (revenue NT$1,046,090,421K, EPS NT$19.50). The 2021-2024
    20-F years in companyfacts lack marketing, G&A, depreciation, amortization and treasury
    purchases; those lines alone are typed as partial 20-F years from TSMC's Q4
    consolidated statements, so their Q4s build.

111. **Dividends count in every return** (Lue, Dec 12 2026: "Add dividends", after asking
    why TSM's 15% price was $307 against the report's ~$350). Supersedes "no dividends" in
    decision 30. Each year's dividend a share = payout x that year's owner EPS (a driver
    scenario's own projected path; otherwise constant growth from FY0 owner EPS to the
    scenario's FY+N, a straight line through a loss); none in a loss year, none reinvested.
    The IRR is the rate at which years 1..N of dividends plus the exit price at year N are
    worth the entry price; the target-return entry price, the trim and sell-most lines, the
    exit-multiple grid, the re-rating test, the stress cases, the reverse DCF (owner-EPS
    growth solved with dividends) and the sensitivity grid all use it, and so do the site's
    tiles, calculator, heatmaps and price lines and the buy zone. The payout is
    `base.dividend_payout` in scenarios.yaml when set (judgment, with its source); otherwise
    the filings: TTM dividends paid / latest diluted shares / FY0 owner EPS [derived], 0 for
    a company that pays none. TSM sets it from TSMC's latest declared dividend (NT$9.0 a
    share for Q3 2026, 32.1% of owner EPS): paid dividends lag the declared rate by about
    three quarters and TSMC has been raising it. The expected-return test at today's price
    (decision 51) already added the trailing yield and is unchanged. Without dividends the
    formulas are exactly the old ones, so NFLX and AMZN do not move.

112. **A three-month value never re-filed on a later basis is left out** (Claude, Dec 12 2026,
    fixing the nightly deploy at Lue's ask; for Lue's review). Apple's FY2017 filings show
    larger dividend payments for FY2016 and the first half of FY2017 than first filed
    ($11,965M -> $12,150M for FY2016), but only as year-to-date and annual figures. The build
    takes a tagged three-month value before a YTD difference, so the old three-month values
    sat beside the new YTD and annual ones and `quarter_sum` failed (FY2016 off $185M, FY2017
    off $16M). `fact_exclusions` (until now only for mis-tags, decision 52's NFLX tax line)
    also takes such a superseded value, one line at a time, with the filings that superseded
    it; the quarter then comes from the re-filed YTD values. Where no re-filed figure exists
    for a quarter (AAPL FY2016 Q1-Q2) the next derived quarter carries the change. Not a
    company-wide `bases` restatement (decision 99), which would move every metric.

113. **Diluted EPS is rebuilt from net income to common stockholders where it is filed**
    (Lue, Dec 12 2026: "how to fix them?", on the deploy's failing GOOGL checks). Alphabet's
    convertible preferred (from Q2 2026) takes its dividends before common: Q3 2026 diluted
    EPS $2.12 is $26,170M (NetIncomeLossAvailableToCommonStockholdersDiluted) / 12,368M
    shares, not net income $26,468M / shares ($2.14). `eps_rebuild` and `owner_eps_rebuild`
    use the filed to-common figure for the exact period where there is one and net income
    otherwise; owner EPS subtracts the same claim. The figure is not additive (Alphabet's
    nine months use the if-converted method and equal net income), so it is read per period,
    not built as a quarterly metric. Limit: a fourth quarter has no filed figure, so if the
    preferred dividends continue, Q4 2026 rebuilds from net income and may fail after the
    FY2026 10-K. GOOGL base owner EPS moves from $10.85 to $10.82. A company.yaml
    `rounding_tolerances` entry may now name `periods`, to excuse a one-off gap in old
    filings without loosening the rest (GOOGL 2015 capex, $23M: the Q3 2016 10-Q restated
    nine months and the year but Q1-Q2 2015 were never refiled).

114. **BAM: GAAP owner EPS minus the Oaktree remeasurement gain; the report's DE-based base
    and 22x exit** (Claude, Dec 12 2026, adding BAM at Lue's ask; for Lue's review). BAM
    files US GAAP 10-K / 10-Q since 2025, so it uses the ordinary path. Its Q3 2026 net
    income to common ($2,645M, $1.64 diluted) includes a non-cash gain of about $2.0B on
    acquiring and consolidating Oaktree (8-K release); that gain is an adjustment out of
    owner EPS, EPS and TTM ([est] after tax until the 2026 10-K states it). Unrealized carry
    stays in. The scenario base ($1.79, FY2026) is the report's distributable-earnings
    figure, not the GAAP owner EPS, because BAM guides and pays on DE; the two are shown
    side by side once the charts exist. Exit 22x as the report has it, below the rule's 25x
    (fewer than four years of trading, no ten-year median).

115. **MA: owner EPS is Mastercard's adjusted EPS; acquired-intangible amortization left
    blank** (Claude, Dec 12 2026, adding MA at Lue's ask; for Lue's review). Every quarterly
    release 2016Q1-2026Q3 reconciles GAAP to adjusted net income; its items are entered as
    one-offs with the amounts as printed (pre-tax, and after-tax on net income): litigation
    provisions, gains and losses on equity investments, restructuring, the 2017 Tax Act and
    discrete tax items, the 2017 Venezuela charge, the 2021 indirect tax matter, the 2022
    Russia items. Each quarter ties within $1M, so the terminal's owner EPS equals MA's
    adjusted EPS. Litigation recurs (28 of 43 quarters); it is out because MA treats it so and the
    report's bridge starts there; Lue may put it back as a running cost. Stock pay stays in
    (not subtracted again, decision 100). `intangible_amortization` has no candidate concept:
    MA's AmortizationOfIntangibleAssets includes capitalized software and the filings do not
    state the acquired part, so `owner_eps_full` is blank rather than overstated.
116. **BN: a 40-F is read like a 20-F; BN is valued on distributable earnings, typed from its
    releases** (Claude, Dec 12 2026, adding BN at Lue's ask; for Lue's review). A Canadian
    issuer under the multijurisdictional system files a 40-F where others file a 20-F, so
    `40-F` and `40-F/A` join the periodic forms and the annual-only calendar (decision 109):
    its year gets its calendar quarters, empty until quarters are typed. BN reports in US$,
    so nothing is translated. BN's own measure, distributable earnings (DE), is not in XBRL
    and is what BN, the report and the market value it on; IFRS net income swings with
    fair-value changes across the consolidated businesses. So DE and its segment lines are
    typed from the quarterly releases (manual_kpis.yaml), on BN's 2026 basis only (2025 from
    the 2026 releases' prior-year columns; Q4 2025 derived from their LTM columns, which all
    agree), and scenarios.yaml takes owner EPS as total DE per share less stock pay ($2.67
    TTM to 2026Q3). No one-offs are stripped from IFRS EPS, and the Framework tab's owner EPS
    from the filings is not BN's (05). For the Operations tab, a quarter past the filed
    calendar exists when a reported manual figure covers it (filed, derived or stated; never
    an estimate), with the last filed quarter's basis, so a 40-F filer's release figures
    draw through the latest quarter. Exit multiple: the rule gives 15.6x (no ten-year
    median; current multiple at $41.62); the report's 17x is in the grid until Lue records
    it as an exception.

118. **A 40-F filer's half-year 6-K is its Q2, and EPS divides profit to ordinary holders**
    (Claude, Dec 12 2026, on Lue's first `terminal run BN`: three fails, Q1 2023-2025
    `eps_rebuild`). Two causes. First, BN furnishes its half year on a 6-K with XBRL (six
    months and three months to June 30). The six-month end filled the year's quarter ends,
    so the 20-F rule that gives an annual-only year its three calendar quarter ends (decision
    109) did not apply, and "Q1" ran January to June, with Q2 July to December and no fiscal
    year. Now a 20-F or 40-F year that runs whole months always takes the calendar quarter
    ends when every end it filed is one of them; the years after the last 20-F or 40-F
    count as the same filer's, an open year running to its last filed quarter. BN's June
    figures land in Q2; Q1, Q3 and Q4 stay empty. Second, the check rebuilt EPS from profit
    attributable to shareholders, which includes BN's preferred share dividends (about $70M a
    half year): H1 2023 $189M / shares gave $0.085 against $0.053 filed. `eps_numerators`
    (decision 113) now also reads the IFRS
    `ProfitLossAttributableToOrdinaryEquityHoldersOfParentEntity` (and its
    `IncludingDilutiveEffects` form first), US$ facts only, since a 20-F filer's net income
    is translated and its filing-currency figure would not divide against it.

117. **Class-tagged EPS and shares; market cap from as-converted diluted shares (Visa)**
    (Claude, Dec 12 2026, adding V at Lue's ask; for Lue's review). Visa tags diluted EPS and
    diluted weighted-average shares only with `StatementClassOfStockAxis = CommonClassAMember`
    in every 10-K and 10-Q from FY2016, so companyfacts holds no undimensioned figure. A
    `concept_overrides` entry may now name one dimension member,
    `us-gaap:X[axis=member, ...]`: the archive loader stores the filed instances' facts for
    that concept and member under the entry as written (units read as `USD/shares`), and
    the build reads them like any other candidate. Visa's class A diluted shares are stated
    as converted (all classes in class A equivalents) and class A diluted EPS x those shares
    = GAAP net income, so they stand for the company. The cover page counts each class
    apart, and the classes convert at different, changing rates, so company.yaml
    `market_cap_shares: {basis: diluted, reason}` makes `shares_outstanding` the period's
    diluted shares (the fiscal year's is Q4's). Market cap is then on weighted-average
    diluted shares, slightly above the period-end count while Visa buys back. Visa's own
    one-offs are taken from its non-GAAP reconciliations, as for MA (decision 115);
    acquired-intangible amortization is added back by `owner_eps_full`, not as an item.

119. **Rounding tolerance from the precision a company files at (META)** (Claude, Dec 12
    2026, adding META at Lue's ask; for Lue's review). Meta files every dollar figure in whole
    millions, and its PP&E depreciation in tens of millions, so a year-to-date difference or
    four quarters against the year can miss by a unit (Lue's run: 70 fails, all $1M, $2M or
    $10M). A `rounding_tolerances` entry may now give `unit_usd`, the unit the company rounds
    to, in place of a fixed `usd`: the tolerance is half a unit for each rounded figure the
    check compares (decumulation three: the year-to-date figure, the one before and the
    tagged quarter; quarter_sum five). A `default` entry covers every dollar metric with no
    entry of its own; share counts and per-share figures keep their own checks. A built
    metric (FCF, EBITDA, gross profit, total costs) without an entry adds its parts'
    tolerances. Companies without these entries are unchanged, and the tolerance never
    exceeds what the filed precision can explain.

120. **ISRG: owner EPS is Intuitive's non-GAAP EPS with stock pay kept; one-offs after tax at
    the year's implied non-GAAP rate** (Claude, Dec 12 2026, adding ISRG at Lue's ask; for
    Lue's review). Every Intuitive release 2016Q1-2026Q3 reconciles GAAP to non-GAAP net
    income; all 43 tie to $0.1M. Its items except share-based compensation, the joint venture's
    cash LTIP and intangible amortization are listed in `companies/ISRG/adjustments.yaml` (145
    entries), as for MA (decision 115): litigation (recurs; ISRG excludes it), strategic
    investment marks, acquisition, impairment, sale and facilities items, and tax-only lines
    (excess SBC tax benefits, intra-entity transfers, the 2017 Tax Act, Swiss and deferred tax
    re-measurements) at pre-tax 0 and after-tax as printed. The release gives pre-tax items
    and one tax line at ISRG's calculated rate, and a single quarter's implied rate swings
    13-48% with discrete effects, so each pre-tax item carries the fiscal year's implied rate
    (the year's tax lines ÷ its pre-tax adjustments, 23-32%; company.yaml
    `non_gaap_tax_rates`, which the amortization add-back uses too). The 2026Q3 $450M
    antitrust settlement carries the release's own after-tax $347M. For 2017-2021 the
    release's "intangible asset charges" exceed AmortizationOfIntangibleAssets as tagged; the
    excess (in-process R&D and similar charges, as the release defines them) is an item, and
    `owner_eps_full` adds back the tagged amortization once. Two differences from ISRG's
    non-GAAP: the IEEPA tariff refunds (2026Q2 +$35.9M, Q3 +$27.8M pre-tax), which ISRG keeps,
    are excluded as one-time, following Lue's write-up; the release's noncontrolling-interest
    line (±$4M a quarter, mostly the partner's share of the kept LTIP and SBC) is not taken.
    tests/test_isrg.py rebuilds each year's non-GAAP net income from the file. Filed to $0.1M,
    so `rounding_tolerances` default `unit_usd: 100000` (decision 119).
121. **A company with nothing on EDGAR: `cik: null`, every figure typed (Constellation)**
    (Claude, Dec 12 2026, adding CNSWF at Lue's ask; for Lue's review). Constellation
    Software files on SEDAR+ only (TSX: CSU; the US ticker CNSWF trades over the counter),
    so there is no companyfacts, filing index or archive. company.yaml `cik` may now be
    null. `fetch`, `filings` and `archive` then make no SEC call and return zeros with a
    note, `build` skips the archive loader, the filing tie-out is skipped (the typed file has
    its own cross-foot test, as TSMC's), and `survey` / `textscan` say the company is not an
    SEC filer. All figures come from filed_quarters.yaml (decision 110), typed from the
    company's own quarterly reports (`form: QR`) and annual reports (`form: AR`, read like a
    20-F year: it anchors the calendar). PERIODIC_FORMS and FOREIGN_ANNUAL_FORMS gained the
    two forms. A file sets `form` once (per report where it differs). Seven typed figures
    were added for lines that have no single ifrs-full total in such a report: capital
    stock, AOCI and retained earnings (concept_sums makes `stockholders_equity`, where no
    "attributable to owners" line is printed), and four debt lines (with and without
    recourse to the parent, current and non-current; concept_sums makes short- and
    long-term debt). The names of the debt lines are the company's own, not ifrs-full
    elements. Companies with a CIK are unchanged. Tencent (HKEX) and Safran (Euronext) can
    use the same path.

122. **A line that moves between layouts: `or_concepts` in concept_sums (Constellation's
    membership liability)** (Claude, Dec 12 2026, adding CNSWF at Lue's ask; for Lue's
    review). Constellation's 2026 releases print the IRGA/TSS membership liability (its
    obligation to buy out the minority holders of IRGA and Topicus/TSS, at fair value) on
    its own current and non-current lines; the 2025 and earlier releases count it inside
    "debt with recourse to Constellation" (the FY2025 release shows both for Dec 31, 2024:
    303 = 0 + 303 current, 1,855 = 1,466 + 389 non-current). Each layout is typed as printed
    (two more typed figures for the liability, two for the combined line), and a concept_sum
    may now give `or_concepts`: the same total in the earlier layout, used for a period where
    a part of `concepts` is missing and every part of `or_concepts` is filed. The liability is
    counted as debt in both, as Constellation itself did until 2026, so net debt and debt
    ratios mean the same thing across the change. Nothing is split or estimated for the
    quarters printed only in the old layout. Companies without `or_concepts` are unchanged.
123. **A currency series quoted the other way, and Safran's half years** (Claude, Dec 12
    2026, adding SAFRY at Lue's ask; for Lue's review). Safran (Euronext Paris SAF, ADR
    SAFRY, a quarter of a share) files nothing with the SEC and uses decision 121's path.
    Two additions. First, FRED's euro rate DEXUSEU is US$ per euro, the reverse of DEXTAUS,
    so company.yaml `fx_inverted: true` makes the translation use each day's reciprocal
    (it needs `fx_series`). Second, typed.py gained `intangible_purchases` (intangible
    assets, with capitalised development where it is printed apart; Safran's FCF subtracts
    both) and `depreciation_amortization` (one line in Safran's cash flow statement).
    Safran publishes full statements for half years only; a half is typed as six months
    to June 30 (`year_to_date`), so the calendar quarters exist but Q2 has no flows of its
    own and quarterly owner EPS is blank until half years are supported (05). The one-offs
    sit on each half's last quarter and already make the fiscal years' clean figures.
126. **INTC: owner EPS is Intel's non-GAAP EPS with stock pay kept; each year's rate on the
    items and a per-quarter tax true-up** (Claude, Dec 12 2026, adding INTC at Lue's ask; for
    Lue's review). Lue's Nov 24 report builds 2026 owner EPS as Intel's non-GAAP $1.48 less
    after-tax stock pay $0.42 = $1.06, the ISRG rule (decision 120). adjustments.yaml lists
    every line of the 43 release reconciliations (2016Q1-2026Q3) except acquired-intangible
    amortization (owner_eps_full adds it once) and stock pay (kept as a cost; Intel's
    non-GAAP excludes it from 2022 only). Each pre-tax item is taxed at the year's rate in
    company.yaml non_gaap_tax_rates: Intel's fixed non-GAAP rate from 2023 (13% 2023-2024,
    12% 2025, 11% 2026) and its printed full-year non-GAAP rate before (20.3% 2016 to 4.1%
    2022), not decision 120's year-implied rate, which is meaningless here (2017 -36%, 2022
    -181%, 2025 -112%, from the tax reform charge, the 2024 valuation allowance and loss
    years). Tax-only lines (Tax Cuts and Jobs Act and its true-ups, the 2024Q3 $9,925M
    deferred tax asset valuation allowance) and the non-controlling interest line (from 2023)
    are entered as printed. The release's tax-effect line is not the rate times the items
    (before 2023 each item at its own rate; from 2023 the gap between GAAP tax and the fixed
    rate, discrete items included), so one "non-GAAP tax true-up" item per quarter carries
    the difference (after tax = -(tax line + rate x all pre-tax items, amortization and
    stock pay included)). With it, owner_full net income = non-GAAP net income - stock pay x
    (1 - rate) to $1M in every year 2016-2026, and owner_eps = owner_full less after-tax
    amortization. Two Intel-specific choices are flagged for Lue (05): restructuring
    (38 of 43 quarters, the 2024Q3 and 2026Q1 impairments inside it) stays excluded to match
    the report, though the report says to treat it "as recurring for judgment"; and Intel's
    2021 removal of the NAND business's operating income (sold to SK hynix) is kept. The
    other companies are unchanged; no code changed.
128. **A 20-F filer under US GAAP, with quarters that end on a Sunday (ASML)** (Claude, Dec 12
    2026, adding ASML at Lue's ask; for Lue's review). ASML files a 20-F with us-gaap XBRL
    in euros (companyfacts: years only) and 6-Ks with no XBRL; its quarters are 13-week
    periods ending on a Sunday (Q3 2026: Jun 29 to Sep 27), Q4 ending Dec 31. Three
    additions, each with tests: (1) typed.py has a us-gaap figure map (`US_GAAP_CONCEPTS`,
    the concepts ASML's 20-F uses) and takes the taxonomy from company.yaml, so the typed
    quarters sit in the same candidate lists as the filed years; (2) a report in
    filed_quarters.yaml may give `start:`, the three-month start, for a quarter that does
    not end on a month end; (3) in a 20-F or 40-F year the calendar takes the end of every
    three-month duration inside the year as a quarter end, so a year whose quarters start
    mid-month has four quarters, not a Q1 and a nine-month Q2. ASML's Q4 is typed as a
    three-month quarter (ASML prints it), which the build uses directly. Month-end filers
    are unchanged (their three-month ends are the calendar quarter ends already used), and
    IFRS files keep the IFRS map.
134. **A restatement's annual_from can start after the first restated year (MLM)** (Claude,
    Dec 12 2026, adding MLM at Lue's ask; for Lue's review). Martin Marietta's 2025 10-K
    restates FY2023 and FY2024 for the Quikrete exchange (Texas cement and ready mixed
    concrete as discontinued operations), but its 10-Qs restate quarters only from Q3 2024.
    company.yaml sets `annual_from: 2024`, `quarterly_from: 2024Q3`: FY2023 stays as first
    filed, equal to the sum of its four quarters (each as first filed, with its own
    discontinued operations as one-offs), instead of a restated year with no quarters under
    it. FY2024 against FY2023 does not cross the break either way. No code changed.
135. **One-offs from releases with no per-item tax effect: per share x diluted shares, and a
    $10M floor (MLM)** (Claude, Dec 12 2026, adding MLM at Lue's ask; for Lue's review).
    Martin Marietta's releases print the pre-tax items in the adjusted EBITDA reconciliation
    and the per-share effect in the adjusted EPS reconciliation, never the tax. After tax is
    the per-share amount x that quarter's diluted shares [derived]; where one per-share figure
    covers several items (Q1 and Q2 2024, Q4 2025), they are one entry. Items under $10M
    pre-tax with no per-share figure of their own (2023 and late-2024 deal costs of $1-8M)
    are left in rather than taxed at a guessed rate. Discontinued operations are entered at
    any size: they are filed net of tax.

124. **Quarters typed from three-month columns only; stock pay and current notes as typed
    lines (Tencent)** (Claude, Dec 12 2026, adding TCEHY at Lue's ask; for Lue's review).
    Builds on decision 121. Tencent's quarterly releases print three-month columns only (no
    year-to-date column; the interim release included), so for a company whose years are
    annual-only (20-F, 40-F, AR) a three-month period inside a year now marks a quarter end
    of that year as a year-to-date one does, and an open year runs to its last typed quarter
    (without this, 2026Q2-Q3 were dropped). Q4 is typed from the annual release's
    fourth-quarter column and `quarter_sum` ties the four quarters to the typed year. Two typed
    keys: `sbc` (AdjustmentsForSharebasedPayments; for Tencent the share-based compensation
    column of its non-IFRS reconciliation, operating-profit row) and `notes_payable_current`
    (CurrentPortionOfNoncurrentBondsIssued), which company.yaml `concept_sums` adds to current
    borrowings. TSM, BN, CNSWF and SAFRY are unchanged (they type year-to-date columns).

125. **A per-share value held flat beside the multiple: `base.non_core_per_share` (Tencent)**
    (Claude, Dec 12 2026, adding TCEHY at Lue's ask; for Lue's review). Lue values Tencent as
    a core business on a multiple plus its listed and unlisted stakes, valued separately
    (listed at fair value less 25%, unlisted at book less 50%) and held flat over the
    horizon. scenarios.yaml `base.non_core_per_share` (US$ per share, optional, default 0)
    is added to every exit price: exit = multiple x owner EPS + the value. Today's multiple
    and the gate use price less the value; implied growth, the sensitivity grid, the price
    lines, stress, the re-rating test and the Scenarios tab use the same exit. The run's
    notes say so when it is set. With it unset every company is unchanged (tests pass as
    before). For Tencent the owner EPS used is Lue's core owner EPS (owner EPS less the
    non-IFRS share of associates' profit), so the stakes are not counted twice.
138. **Pretax income on the base the company states its tax rate on (ROAD)** (Claude, Dec
    12 2026, fixing Lue's Dec 12 ROAD run; for Lue's review). Three tax_rate_tieout fails
    (2019Q1 24.3% stated vs 25.4%, 2019Q2 26.1% vs 27.2%, 2020Q2 25.7% vs 26.6%) came from
    the base, not the filing: ROAD tags pretax only before its joint venture's earnings
    (the second default candidate) and computes the stated rate on pretax plus those
    earnings, which is the first candidate's definition (FASB: including equity-method
    income). company.yaml `concept_sums` adds the two tagged lines, with the inclusive
    concept as `or_concepts` where a part is missing; the three quarters then compute
    24.3%, 26.1% and 25.7%. Not an excuse: the tie-out keeps its 0.5-point tolerance. For
    another company that tags only the before-equity line, check the stated rate against
    both bases before adding a sum. No code changed.
139. **Exhibit 99 names spelled out, and archived 8-Ks refilled (ROAD)** (Claude, Dec 12
    2026, fixing Lue's Dec 12 ROAD run; for Lue's review). ROAD files its own releases as
    "exhibit991_earnings093021.htm" (2021 through 2026), which the Exhibit 99 name pattern
    missed, so only the 8-Ks a print house filed were kept and `textscan` saw 9
    documents. The pattern now takes "ex", "exhibit", "ex-", "ex_" before 99. Because
    what's filed is filed, `archive.update` never revisited a complete filing; it now
    also refills an archived earnings 8-K that has no exhibit99 row when its index
    (cached on disk, so no request) lists a document the pattern now selects. A filing
    whose exhibit is in is not looked at again; an 8-K with no Exhibit 99 at all reads
    its cached index on each run and stays as it is. `terminal archive` prints the
    refilled count.

136. **A re-filed year-to-date figure can be set back to its first-filed value (WM)** (Claude,
    Dec 12 2026, fixing Lue's first WM run; for Lue's review). Lue's run failed 21
    quarter_sum checks, none from rounding, so no tolerance was added. (1) Capex and FCF
    FY2016-2022: WM's cash flow line "Capital expenditures" is PaymentsToAcquireProductiveAssets
    in every 10-Q and 10-K, but the FY2016-2022 10-Ks also tag an annual-only figure as
    PaymentsToAcquirePropertyPlantAndEquipment (FY2022 $2,809M against $2,587M on the cash
    flow statement), the first default candidate, so the year came from one figure and the
    quarters from the other. company.yaml `concept_overrides` names the cash flow tag alone.
    (2) Depreciation and EBITDA FY2025: from 2026 WM moved landfill accretion into the line
    ("Depreciation, depletion, amortization and accretion") and the 2026 10-Qs re-file 2025's
    year-to-date figures on that basis (nine months $2,093M -> $2,199M), while the FY2025
    10-K ($2,863M) is on the old one; the build takes latest values, so Q4 2025 became FY old
    minus nine months new. A `fact_exclusions` entry may now say `first_filed: true`: it
    matches only the re-filed value and the build keeps the fact as first filed (value,
    accession, filing date) instead of dropping it, so 2025 stays wholly on the FY2025 10-K's
    basis. 2026 quarters carry accretion (about $35M a quarter), a stated break in D&A and
    EBITDA between 2025 and 2026. When the FY2026 10-K re-files FY2025 with accretion, the
    entries come out and the 2025 Q2 and Q3 three-month values are left out instead
    (decision 112), moving 2025 wholly to the new basis. Other companies are unchanged
    (`first_filed` defaults to false).
144. **GFL: a 40-F filer in C$ with release measures only, no typed quarters** (Claude, Dec
    12 2026, adding GFL at Lue's ask; for Lue's review). GFL files a 40-F (IFRS, C$) and
    furnishes quarters on 6-K with no XBRL, so it is read like BN (decision 116): fiscal
    years from the 40-F, calendar quarters empty, translated at FRED DEXCAUS (C$ per US$,
    not inverted). Quarters are not typed in filed_quarters.yaml (decision 124 would allow
    it): GFL is valued on owner FCF, a release measure, so the Operations tab reads
    manual_kpis.yaml (2024Q1-2026Q3, C$ as printed), and a typed ledger is left as an open
    item. history_start 2022 keeps the restated FY2021 revenue and the IPO year out. Breaks:
    the Environmental Services sale as a continuing-operations restatement (annual from
    2024, quarterly from 2024Q1, first filed in the Q1 2025 release) with no bridge line
    (the divested revenue the 40-F states was not read), and SECURE (closed Sep 1, 2026) as
    an acquisition. The Operations charts use no growth-vs-a-year-earlier lines, so the
    manual quarters past the 40-F (which carry the last filed quarter's basis) cannot run a
    comparison across SECURE. No code changed.
145. **GFL owner FCF by quarter from 2025, and the scenarios on 2027 owner FCF with Central
    stakes held flat** (Claude, Dec 12 2026; for Lue's review). Owner FCF each quarter =
    Adjusted FCF - share- based payments - lease repayments - the Founder/CEO remuneration
    GFL adds back - all transaction costs - all integration costs, each from the same
    release. The write-up's 2027 bridge deducts only C$60M of "recurring" deal costs;
    deducting all of them is the stricter reading of filed quarters (2025 C$388.1M vs
    Adjusted FCF C$755.9M). The series starts in 2025 because the restated 2024 quarters of
    Adjusted FCF do not add to the six-month, nine-month and full-year figures the same
    releases print. Scenarios: the write-up bases on 2027 (first full year of SECURE) and
    holds five years to FY2031; the engine's FY0 is 2026, so base.owner_eps is the 2027
    figure (US$1.43 [L, est]) standing in for 2026, which leaves exit values and IRRs as the
    write-up's and makes implied growth read one year short. The stakes in Environmental
    Services and Green Infrastructure Partners are added through `base.non_core_per_share`
    (decision 125) at the write-up's Central C$3.5B (US$5.34 a diluted share at C$1.40); the
    engine holds one value, so Bear (C$1.85B) and Bull (C$6.5B) differ from the write-up by
    that much. Entry is the Dec 8 close $41.05 (the Dec 11 close was not found here), to be
    replaced by the Tiingo close after the run.
146. **CEG: owner EPS = Constellation's adjusted operating earnings, from 2023** (Claude, Dec
    12 2026, adding CEG; for Lue's review). Every line Constellation takes from GAAP net
    income to adjusted operating earnings is a one-off in every quarter (hedge and fair
    value marks, decommissioning trust and obligation activity, pension and OPEB
    non-service costs, plant retirements, separation, ERP, environmental and legal, deal
    and Calpine integration costs, Calpine's acquired commodity contract amortization,
    impairments, tax-only lines, the minority share), as for ISRG and INTC (decisions 120
    and 126): each quarter's owner net income equals the release's adjusted figure to the
    dollar (tests/test_ceg.py). Entered after tax as printed; the pre-tax field is derived
    and unused. History starts in 2023: Constellation has printed adjusted operating EPS
    only since 2024 (2023 from the prior-year columns), and its 2022 releases reconcile
    only to adjusted EBITDA, pre-tax, with no tax effects. Stock pay is not deducted again
    (decision 100), so the terminal's owner EPS is the write-up's plus its stock-pay line.
142. **QCOM: owner EPS = Qualcomm's non-GAAP earnings with stock pay kept, amortization left
    blank** (Claude, Dec 12 2026, adding QCOM at Lue's ask; for Lue's review). Every column
    Qualcomm takes from GAAP to non-GAAP net income except stock pay is a one-off in every
    quarter from FY2016: QSI investment results, acquisition-related charges, restructuring,
    legal, regulatory and the other items, discontinued operations (FY2022-FY2024) and the
    tax items. Pre-FY2026 items carry the tax effects the releases print; FY2026 items use
    Qualcomm's stated fixed non-GAAP rate (13.5% in Q1, 12.5% after); a tax-items entry
    holds the rest, so each quarter's after-tax total equals the release's QSI plus other
    items columns to the dollar (tests/test_qcom.py). Owner net income is non-GAAP net
    income less the release's after-tax stock pay (FY2026 $8,298M, $7.73 a share, as Lue's
    write-up). intangible_amortization is blanked (concept_overrides, as decision 115):
    Qualcomm tags amortization only for full years, and the tag (FY2025 $321M) is larger
    than the acquisition-related line already excluded ($270M), so adding it back would
    count it twice. What would change it: Qualcomm splitting amortization out of the
    acquisition-related line.
143. **QCOM: stock pay per share from the releases' printed after-tax figure; scenario weights
    left empty** (Claude, Dec 12 2026, adding QCOM; for Lue's review). The terminal's own
    after-tax stock pay uses the GAAP effective rate, which Qualcomm's tax items swing (the
    $5.7B valuation-allowance charge in Q4 FY2025 and its release in Q2 FY2026), so the
    Operations chart uses the after-tax figure each release prints (manual_kpis.yaml,
    44 quarters). The write-up gives bear, base and bull values with no weights, so the
    scenario probabilities are null rather than invented; Lue sets them.

148. **AXON: owner EPS = Axon's non-GAAP earnings with stock pay kept, taxed at each year's
    own rate** (Claude, Dec 12 2026, adding AXON at Lue's ask; for Lue's review). Every
    column Axon takes from GAAP to non-GAAP net income except stock pay and acquired
    intangible amortization is a one-off in every quarter from Q4 2017 (the first release
    with non-GAAP net income): investment gains and losses, minority-stake results,
    disposals, deal and integration costs, litigation, payroll tax on stock pay, insurance,
    inventory step-up, debt items, severance, and the tax-only lines (the 2017 tax law, the
    CEO option award). Each item is taxed at the year's implied non-GAAP rate (the year's
    tax-effect lines over its pre-tax items, stock pay included, as decision 120), stored
    in company.yaml non_gaap_tax_rates (2017 37.6% ... 2025 24.4%, nine months of 2026
    28.5%), so each quarter's after-tax total equals the release's reconciliation to the
    thousand (tests/test_axon.py). The releases recast earlier quarters' tax lines and
    Axon restated 2023 and Q1 2024; the files follow the latest release that prints each
    quarter. The $18.1M of 2026 tariff refunds for costs booked in 2025 (Q2 2026 release:
    "$47 million, including $18 million in expenses realized in 2025") is a one-off, taxed
    at 28.5% [derived]; Axon keeps it in non-GAAP. Stock pay is not deducted again
    (decision 100). The write-up's owner EPS taxes stock pay at a flat 21% (its 10-K
    reading), which gives $1.12 for 9M 2026 against the engine's ~$1.51; not corrected
    (decision 94), Lue to choose (05).
149. **AXON: scenarios as written, at the Dec 11 close** (Claude, Dec 12 2026). The
    write-up's FY2031 owner EPS (bear $7.41, base $14.50, bull $19.27; 20/55/25) and base
    FY2026 owner EPS $1.60 (9M filed non-GAAP plus Q4 guidance, less stock pay at 21%) are
    entered as written [L], at 22x (its short-history rule; no own owner-multiple history,
    as owner EPS has been near zero). The $23 a share for strategic investments at book is
    entered as non_core_per_share (decision 125). The entry price is the Dec 11 close
    $394.08 [cf], 33% above the write-up's $297.21, so the write-up's returns do not carry
    over. Tier 3 (the write-up: the stricter of Tier 2 franchise and Tier 3 financials).
152. **A later filing that repeats a first-filed number unchanged keeps its first filing's
    share basis** (Claude, Dec 12 2026, for ISRG after Lue's Mac run). Intuitive's FY2021
    10-K (filed Feb 3, 2022, after the Oct 4, 2021 3-for-1 split) repeats 2020's quarterly
    diluted EPS as first filed ($2.62, $0.57, $2.60, $3.02) beside a split-adjusted FY2020
    ($2.94); the Q3 2021 10-Q had already restated Q3 2020 to $0.87. The build took the
    10-K's filing date as the basis, so it applied no split and eps_rebuild failed 2020Q1-Q4
    by 3x. `basis_date` in normalize/shares.py: when the latest value equals the original
    value, the basis is the earlier of the two filing dates. A restated number (any change)
    keeps its own filing date, so nothing that was restated is affected. Test:
    tests/test_normalize.py::test_unrestated_repeat_after_split_keeps_first_basis.
153. **ISRG: history from 2017, cost of revenue from CostOfGoodsAndServicesSold first, and a
    2017Q3 buyback-shares tolerance** (Claude, Dec 12 2026, after Lue's Mac run). ASC 606 was
    adopted on the full retrospective method (not modified, as first written): the 2018 10-K
    restates FY2016 (revenue $2,706.5M, net income $738.3M) but no 2016 quarter is restated
    (first filed: $594.5M + $670.1M + $682.9M + $756.9M = $2,704.4M), so history_start and
    coverage_start move to 2017, as MSFT did (decision 88). Cost of revenue: the Q3 2018 10-Q
    switched to CostOfGoodsAndServicesSold and restates 2017's Q3 and nine months only under
    it (FY2017 $936.2M vs $934.8M under CostOfRevenue), so the new tag goes first. Buyback
    shares 2017Q3: the six-month figure (2.4M) is pre-split and filed to 0.1M, so x3 its
    rounding is 0.3M; the 10-Q says no shares were repurchased in Q3, so the tolerance is
    0.3M for that one quarter. Fixes all 15 of the run's fails (four 2016 quarter sums, two
    2017 quarter sums, one decumulation, eight EPS rebuilds with decision 152); to confirm
    with a rerun on the Mac.
156. **A one-off can say how much of it the company already took out of diluted EPS**
    (Claude, Dec 12 2026, for INTC after Lue's Mac run). Intel's Q3 2026 diluted EPS
    ($0.60) is $3,200M / 5,307M shares: net income attributable to Intel ($3,320M) less the
    $120M gain on the 5M contingent Escrowed Shares counted as dilutive, stated only in
    the income statement's footnote 1 (10-Q 0000050863-26-000191; Q3 2025: a $2M loss
    added back). No numerator is tagged, so `eps_rebuild` ($3,320M / 5,307M = $0.626)
    failed, and owner EPS took the whole $1,005M escrow mark off a figure that had
    already lost $120M of it ($0.383 against owner net income per share $0.409). New
    optional field `in_diluted_eps_musd` on an adjustment (USD millions at the net income
    level, same sign as the item): `eps_rebuild` takes it off net income where no
    numerator is filed (pipeline `in_diluted_eps`), and owner EPS and the clean EPS view
    remove only the rest of the item. Owner net income is unchanged. Set on
    intc-2025q3-escrowed-shares (-2) and intc-2026q3-escrowed-shares (120). The
    consensus-based owner quarters (no filing yet) do not use it, since the field comes
    from a filing.
157. **INTC D&A = depreciation + intangible amortization** (Claude, Dec 12 2026). Intel
    tags DepreciationAndAmortization only for a narrow note item (FY2016 $294M, about $50M
    a quarter in 2017-2019), not total D&A, so quarter_sum failed for D&A and EBITDA in
    FY2016 (the year $294M against its quarters' $4,047M). company.yaml overrides depreciation_amortization to no candidate, so every
    period uses the decision-95 fallback: cash-flow Depreciation (FY2016 $6,266M, 10-K
    0000050863-17-000012) plus AmortizationOfIntangibleAssets (FY2016 $1,524M). Intel
    tags both every year 2016-2025 and in each 2026 10-Q.
158. **`terminal textscan --full` prints the whole match with its filing** (Claude, Dec 12
    2026, for BRK-B; for Lue's review). Berkshire's after-tax earnings by segment, the
    investment and derivative gains, and FX on its non-USD notes are only in the MD&A table
    ("after deducting income taxes"), not in XBRL, and the cloud session cannot reach SEC.
    `--full` prints, for every archived filing that matches, the filed date, form,
    accession, period end and the whole match (the old output cuts it to 160 characters and
    gives no accession), so Lue's Mac can write the table text from all 43 quarters to
    companies/BRK-B/sources/ and the one-offs and Operations KPIs are transcribed from the
    filings themselves, each row citing its accession. Nothing is parsed automatically: the
    table's columns change across 2016-2026, and a reader that guessed them could tune
    itself to the figures. The two BRK-B quarter_sum revenue fails (FY2016 quarters
    $223,604M vs FY $215,114M; FY2020 $245,510M vs $245,579M) stay as fails, with no
    tolerance or restatement entry, until the raw revenue facts of every vintage are seen
    (CLAUDE.md rule 8: show the raw facts, never tune).
150. **Diluted EPS numerator: the basic figure to common stockholders where only basic is
    filed** (Claude, Dec 12 2026, from Lue's Mac run of AVGO: 19 eps_rebuild and
    owner_eps_rebuild fails, FY2020-FY2022). While Broadcom's 8.00% mandatory convertible preferred was
    outstanding (Sept 2019 to Sept 2022) it tagged NetIncomeLossAvailableToCommonStockholdersBasic
    for every quarter and year but the diluted line only where the preferred was dilutive
    (Q3 FY2021, Q3 FY2022). The preferred was anti-dilutive in the others, so basic is the
    diluted numerator: Q1 FY2020 $311M = net income $385M - preferred dividends $74M, and
    $311M / 420M diluted shares = the filed $0.74 (before the split). The basic line is the
    last candidate in EPS_NUMERATORS (decision 113); a filed diluted line still wins, so a
    company whose diluted numerator differs (convertible interest added back) is read as
    before. tests/test_avgo_filings.py.
151. **AVGO FY2017: the restated year's operating lines kept as first filed** (Claude, Dec 12
    2026, from Lue's Mac run of AVGO). Broadcom's FY2019 10-K restated FY2017 for ASU 2017-07
    (pension cost presentation: operating income $2,383M -> $2,371M, operating expenses
    +$12M, R&D +$10M, SG&A +$2M, other income +$12M); no filing re-files FY2017's quarters,
    so the year no longer equals its quarters (quarter_sum failed by $12M). The five restated
    year figures are fact_exclusions with `first_filed: true` (decision 136's mechanism), so
    FY2017 stays on its quarters' basis. Chosen over a bases restatement, which would cut
    every FY2018 fact filed before the FY2019 10-Qs (the FY2018 quarter-end balance sheets
    have no later filing), and over leaving FY2017 operating income blank. The same run's
    other causes needed no new rule: the Q2 FY2018 amortization line that covered operating
    expenses only is excluded as in decision 112; the nine-month FY2017 diluted share count
    (with the exchangeable partnership units) is excluded so no Q4 is derived against the
    year's count (without them); FY2023 buyback shares get a 10M tolerance for the two
    pre-split quarters filed in whole millions.

154. **A share-count step at a declared acquisition is flagged, not failed** (Claude, Dec 12
    2026, fixing SPGI's Mac run at Lue's ask; for Lue's review). S&P Global's cover-page
    count went from 241.1M (2021Q4) to 339.9M (2022Q1) with the all-stock IHS Markit merger
    (closed Feb 28, 2022), and `split_continuity` failed it as a missed split. A step
    outside 0.8x-1.25x between two periods whose footprint (company.yaml `bases`
    acquisitions, decision 99) differs is now a flag naming the acquisition, so it goes to
    the review list without holding the share counts. A step with no declared acquisition
    still fails. Restated split facts are checked as before.

155. **Mis-tagged facts, proven by the filing's own text, are left out, and the tax tie-out
    honors it** (Claude, Dec 12 2026, fixing SPGI's Mac run at Lue's ask; for Lue's
    review). S&P Global tagged shares bought in one quarter and paid for in the next as
    that quarter's buyback cash (Q3 2018 $6M, Q4 2019 $3M), the same "$3 million" as 3.0
    million shares (Q4 2019), and in its Q2 and Q3 2021 10-Qs the 2021 year-to-date tax
    rate on the 2020 quarter (24.3% and 22.8% against the 21.7% the text gives for each).
    Each is a `fact_exclusions` line quoting the sentence (decision 52's mechanism); the
    quarter then comes from the year-to-date figures. `tax_rate_tieout` read the stated
    rate straight from the latest fact, so it now passes over an excluded value for the
    latest other filing's rate for that period. The Q2 2019 cost-of-revenue three-month
    value is left out under decision 112 (a $7M reclassification into Q1 in the six-month
    figures, never re-filed for Q1). Share counts filed in tenths of a million get a
    100,000-share rounding tolerance per figure (the CDNS precedent).

160. **eps_rebuild allows for net income printed in whole units** (Claude, Dec 12 2026, after
    Lue's first Mac run of CNSWF: 4 fails of $0.01-$0.02; for Lue's review). Constellation
    prints net income in whole US$ millions over 21,191,530 shares, so half a million moves
    EPS by $0.024: FY2024 731 / 21.19 = 34.495 against 34.48 printed (net income about
    730.7), 2025Q2 56 / 21.19 = 2.643 against 2.66. The share count is exact (notes 12 and
    14 of the Q3 2021 statements), and EPS is to owners with no preferred claim, so the gap is
    the rounding of the numerator, not a wrong figure. Where company.yaml gives net income a
    rounding tolerance (decision 119, directly or through `default`), eps_rebuild now allows
    $0.01 plus that tolerance divided by diluted shares, and the check's text shows the
    amount. For a large company this adds a fraction of a cent (Meta: $0.5M / 2.6B shares);
    companies with no rounding entry are unchanged.
164. **The filings pass commits whatever it changed** (Claude, Dec 12 2026, after Lue's Mac
    run of ASML stopped twice with "database is locked" at the archive step).
    `pipeline.filings` deletes a company's insider_trades rows before reading its Form 4s,
    which opens a write transaction. The pass committed only after a Form 4 was stored or a
    10-K's headcount was read, so for a 20-F filer with no Form 4s (ASML) the delete stayed
    open on the step's connection, and the archive step's own connection could not migrate.
    The pass now commits once at its end, whatever it found; MSFT's earlier fix (the commit
    after a 10-K with no headcount sentence) is folded into it. Test:
    tests/test_filings_lock.py (a 20-F and a 6-K, no 10-K, no Form 4; fails without the
    commit).

172. **CEG: dollar figures rounded to whole millions** (Claude, Dec 12 2026, after Lue's first
    Mac run of CEG: five decumulation fails of exactly $1M, income tax 2023Q2, 2024Q2 and
    2024Q3, revenue 2024Q2 and 2024Q3). Constellation files every dollar figure in whole
    millions, so a quarter derived from two year-to-date totals can differ from the tagged
    quarter by up to $1.5M. company.yaml gets the `default` unit_usd entry of decision 119
    (as AVGO), which also adds net income's rounding to eps_rebuild (decision 160).
173. **eps_rebuild also allows for share counts filed rounded** (Claude, Dec 12 2026, same
    run: FY2024 3,749 / 315 = $11.902 against $11.89 printed, FY2025 2,319 / 314 = $7.385
    against $7.40). Constellation files diluted shares in whole millions; EPS $11.89 on
    $3,749M implies about 315.3M, and the four 2025 quarters (314, 314, 313, 313) average
    313.5M, which rounds to the 314M filed while 2,319 / 313.5 = $7.397. Net income is to
    common shareholders (minority interests out), so the gap is rounding, not the
    numerator. Where company.yaml gives a `diluted_shares` rounding entry (in shares),
    eps_rebuild adds EPS x half a unit / shares to its tolerance (FY2024 $0.019, FY2025
    $0.012) and the check's text shows it. Companies without the entry are unchanged; an
    EPS off by more than both roundings still fails (tests/test_ceg.py).

166. **A declared share step that is neither a split nor an acquisition is flagged, not failed**
    (Claude, Dec 12 2026, fixing KKR's Mac run at Lue's ask; for Lue's review). KKR's
    cover-page count went from 592,607,251 (Q1 2022 10-Q, as of May 4 2022) to 859,833,444
    (Q2 2022 10-Q, as of Aug 4 2022), 1.45x. The Q2 2022 10-Q's statement of changes in equity
    gives the cause: the Reorganization Mergers of May 31, 2022, in which KKR acquired KKR
    Holdings and issued 266,759,143 shares of common stock (the Series II preferred, 258,259,143
    shares, cancelled). It is not Global Atlantic (bought for cash, Feb 2021 and Jan 2024).
    KKR Holdings was already consolidated, so revenue and costs do not step: declaring it as an
    acquisition (decision 154) would wrongly stop growth comparisons across 2022Q2. company.yaml
    `bases.share_steps` now lists such a step with its date and the filing that gives the
    count, and split_continuity flags a step outside 0.8x-1.25x between two points whose
    window (after the earlier quarter's end, up to the later one's) holds a declared date.
    An undeclared step still fails.

167. **KKR's figures get the thousands rounding tolerance** (Claude, Dec 12 2026, same run).
    KKR's statements are "(Amounts in Thousands)". 2024Q3 equity-based compensation is
    $184,668K tagged against $184,669K from the nine- and six-month totals: three figures each
    rounded to $1K. company.yaml gives a `default` entry of `unit_usd: 1000` (decision 119),
    which allows $1,500 in decumulation and $2,500 in quarter_sum for every dollar metric. A
    gap of $2,000 or more still fails.

168. **A rounding unit that changes over the years: `unit_usd_from` (MLM)** (Claude, Dec 12
    2026, fixing MLM's Mac-run fails at Lue's ask; for Lue's review). Martin Marietta filed in
    $ thousands through the Q3 2019 10-Q, in $ millions to one decimal from the FY2019 10-K
    through the FY2023 10-K, and in whole millions from the Q1 2024 10-Q (statement headers).
    Lue's Dec 12 run failed 25 decumulations by exactly one such unit ($1K in 2016-2017, $0.1M
    in 2020-2022, $1M in 2024-2026). One `unit_usd` would either leave the old years failing
    or allow a million on figures filed to the thousand, so a `rounding_tolerances` entry may
    give `unit_usd_from`: the first fiscal period filed at each unit, mapped to the unit
    (company.yaml quotes the filings). A check's period takes the coarsest unit in force from
    Q1 of its year to that quarter (a fiscal year: to Q4), since its year-to-date figures were
    filed earlier that year; then half a unit per rounded figure, as decision 119. Before the
    first step, or for a period that is not a quarter or year, the plain check stands.
    Entries with `usd` or `unit_usd` are unchanged.
176. **AXON: one mis-tag, one revision kept as first filed, one superseded stated rate**
    (Claude, Dec 12 2026, fixing Lue's first Mac run of AXON: 13 fails; for Lue's review).
    Three company.yaml `fact_exclusions`, each shown by the filings' own figures. (1) The
    FY2019 10-K tags 2017's full-year net income ($5,207K) on a Q4 2017 context; Q4 was a
    $2,071K loss (FY2017 and FY2018 10-Ks), so the quarter comes from the year-to-date
    figures. This fixes quarter_sum net_income 2017FY, eps_rebuild 2017Q4 and
    owner_eps_rebuild 2017Q4. (2) The Q3 2024 10-Q revised FY2021 net income to -$56,339K
    (errors that "impacted our previously issued 2021 and 2022 annual financial
    statements"), but no 2021 quarter, EPS or share count was re-filed, so FY2021 stays as
    first filed (-$60,018K, decision 151's `first_filed` mechanism): eps_rebuild 2021FY
    -$0.907 against -$0.91. (3) Q1 2023's stated rate (-7.8%) belongs to the first-filed
    tax and pre-tax income; the FY2024 10-K revised both (-7.1%) and states no new rate, so
    tax_rate_tieout passes over it (decision 155) and finds no other rate to compare.
    tests/test_axon.py. To confirm with a rerun on the Mac.
177. **AXON amortization filed in $0.1M** (Claude, Dec 12 2026). Axon files
    AmortizationOfIntangibleAssets to the $0.1M (Q1 2026 $11.5M, six months $24.9M; Q3
    2026 $13.4M against $38.4M - $24.9M = $13.5M), while the company default is $1K, so
    the eight quarter_sum and decumulation fails of $0.1M (2016-2026) are rounding:
    intangible_amortization gets a $0.1M unit in rounding_tolerances (decision 119;
    $0.25M on a year's sum, $0.15M on a derived quarter).

174. **A stated tax rate that ties to its own filing's figures is flagged, not failed**
    (Claude, Dec 12 2026, fixing QCOM's Mac run at Lue's ask; for Lue's review). Qualcomm's
    Q1 FY2019 10-Q (0001728949-19-000012, Note 1 "Revision of Prior Period Financial
    Statements" and Note 11) corrected "an immaterial error related to the recognition of
    certain royalty revenues of our QTL ... segment" in Q3 FY2017 through Q4 FY2018. The
    effective rates (EffectiveIncomeTaxRateContinuingOperations) for Q2 and Q3 FY2018 were
    tagged once, in their own 10-Qs, and describe the figures as first filed: Q2 -5 / 358 =
    -1.4% (stated -1%), Q3 -263 / 956 = -27.5% (stated -28%). The build uses the revised
    figures (Q2 -13 / 317 = -4.1%, Q3 -268 / 934 = -28.7%), so the tie-out failed though
    neither number is wrong. `tax_rate_tieout` now, before failing, recomputes income tax /
    pre-tax income from the stated rate's own filing (same accession, same period, the
    metrics' usual candidate concepts); if that ties within the 0.5-point rounding it is a
    flag naming the filing, otherwise still a fail. No restatement basis is declared: the
    revision touches a few lines of seven quarters, and a basis would drop every Q3 FY2017
    to Q4 FY2018 fact not re-filed after Jan 30, 2019. The revised figures stay in the
    build, as for any later filing.
162. **Tencent's own free cash flow is stored as `tencent_fcf`, not `company_reported_fcf`**
    (Claude, Dec 12 2026, after Lue's first Mac run of TCEHY: 9 fails, "no computed FCF to
    compare"; for Lue's review). The `company_reported_fcf` check compares the terminal's
    FCF (operating cash flow less capex) with the company's figure to $1M. Tencent's
    quarterly releases print no operating cash flow or cash flow statement (only capex and
    the FCF total in the text), so there is no computed FCF to compare, and Tencent's own FCF
    also subtracts payments for media content and lease liabilities, a different definition.
    The nine quarters stay typed as filed (RMB billions) under `tencent_fcf`, a series for
    charts, and the check no longer runs for Tencent. No figure is estimated to fill the
    gap. Typing operating cash flow would need the interim and annual reports' cash flow
    statements (half years and years only).
    **Updated by decision 316:** core FCF now deducts cash paid for capital expenditures, so Tencent's own figure
    differs only by media content and lease payments. It stays a series of its own.

163. **A chart trace's ratio, diff or sum may take a trace as a part (Tencent's owner EPS in
    RMB)** (Claude, Dec 12 2026, building the TCEHY Operations charts on Lue's OK). Owner
    EPS in RMB is (non-IFRS profit less stock pay, both typed in RMB) / diluted shares; the
    core owner EPS is in US$ per ADR, and mixing it with RMB figures would put an exchange
    rate in one chart. kpis.yaml traces now allow `ratio: [{diff: [a, b]}, c]`: a part
    that is a mapping is computed as a trace first (operations.py `trace_points`). Plain
    references work as before. Tencent's five charts keep every series in RMB as filed or
    use core figures only in ratios or as a share count, so no exchange rate enters them.
170. **IFRS EPS numerator: profit to the parent less tagged preferred share dividends
    (GFL)** (Claude, Dec 12 2026, fixing Lue's Dec 12 GFL run; for Lue's review). GFL tags no
    numerator for ordinary shareholders, only ifrs-full
    AdjustmentToProfitLossForPreferenceShareDividends (C$92.2M 2023, C$80.3M 2024, C$50.4M
    2025, 40-F 0001104659-26-016748). Diluted EPS (C$-2.11, C$9.99) divides what is left after
    them, so `eps_rebuild` on net income alone failed by $0.155 and $0.096 a share. Where no
    numerator is tagged, the check now takes the share of profit attributable to the parent
    left after the tagged deductions, both read in the filing currency, so no exchange rate
    enters (2024 US$-1.539 vs -1.540; 2025 US$7.151 vs 7.150). A tagged numerator still ranks
    first, so BN and the other filers are unchanged. Owner EPS is not changed (GFL's
    scenarios use owner FCF, and the Series A preferred converted on Nov 12, 2026).
171. **GFL checks run per fiscal year only; entry at the run's Dec 11 close** (Claude, Dec 12
    2026). GFL's quarters are neither in XBRL (6-Ks) nor typed (decision 144), so the
    quarter checks (quarter sums, year-to-date to quarter) have nothing to run on; what runs
    is per fiscal year over 2022-2025 (EPS rebuild, share-count steps, restatements), hence 7
    passes, now 9 with no fails. Typing the quarters from the releases (decision 124) would
    add the quarter checks; left to Lue (05). scenarios.yaml entry is now the Dec 11 close
    $41.13 from the run's price feed (was the Dec 8 close $41.05).
182. **The filing tie-out reads a restating filing under the concept the build used**
    (Claude, Dec 12 2026, for ISRG after Lue's second Mac run). verify_filing compares each
    quarter with its first filing under one fixed concept per metric, and accepts a
    difference only when a later filing holds our number. It looked for that later number
    under the same fixed concept, so a period restated only under a new tag could never
    match: Intuitive's Q3 2017 cost of revenue is $239.3M under CostOfRevenue in the first
    10-Q (0001035267-17-000147) and $239.7M under CostOfGoodsAndServicesSold in the Q3 2018
    10-Q, which ours uses (decision 153). Later filings are now read under the concept the
    build stored for the quarter first, then the fixed one. The check is not looser: a pass
    still needs a later filing that holds our exact number, and it counts as "restated or
    reclassified" in the summary. Test: tests/test_phase6.py
    ::test_tieout_reads_a_restating_filing_under_the_concept_the_build_used.
169. **EPS numerator under the two-class method: net income less the participating
    securities' share (MLM)** (Claude, Dec 12 2026, after Lue's second MLM run; for Lue's
    review). Martin Marietta's unvested awards earn dividends, so diluted EPS divides net
    income less their share. It tags only that share
    (ParticipatingSecuritiesDistributedAndUndistributedEarningsLossDiluted: 2016 $1,775K, 2017
    $2,029K, 2018 $806K, 2019 $900K, 2020 $600K, 0 from 2022) and its own mlm: concept for the
    rest, which companyfacts does not carry, so eps_rebuild on net income failed 2016-2020 by
    up to $0.03. Where no numerator is tagged, `eps_numerators` now takes NetIncomeLoss less
    that share: 2016 $425,386K - $1,775K = $423,611K / 63,861K = $6.633 vs $6.63 (10-K
    0001193125-17-056282). A tagged numerator still ranks first, so other companies change
    only where they tag the share and no numerator.
180. **owner_eps_rebuild allows for rounding like eps_rebuild** (Claude, Dec 12 2026, same
    run). Owner EPS is filed EPS less after-tax one-offs per share and owner net income is
    filed net income less the same one-offs, so the check's gap is filed EPS against filed net
    income / shares. MLM files both in whole millions from 2024 (shares to 0.1M), and 2024Q1-Q3
    and 2026Q1 missed $0.01 by up to half a cent. The check now adds the net income and
    diluted-share rounding tolerances company.yaml gives (decisions 160, 173), as eps_rebuild
    does. MLM gains `rounding_tolerances.diluted_shares.unit_usd_from` (thousands to Q3 2019,
    0.1M after), which also clears eps_rebuild 2024FY ($1,995M / 61.6M = $32.39 vs $32.41).
181. **A restatement that is only the same figure printed coarser passes, not flags**
    (Claude, Dec 12 2026, same run; Lue asked why MLM has 263 flags, 222 of them
    restatements). The check flagged every later-filing value that differs. A filer that
    moves from thousands to millions refiles each comparative year rounded (MLM's FY2019
    10-K gives 2017 net income $713.3M for $713,342K), which is no restatement. The check now
    passes a change where the later value is the earlier one rounded to 10^j (j = 1..6, at most
    a tenth of the value, and the earlier value not already that coarse), with "same figure
    rounded to ..." in its detail. Every other change is still flagged. How many of MLM's 222
    are precision-only is not known here (no SEC access in the cloud); the Mac rerun shows it.
159. **BRK-B: history from 2017, FY2020 revenue as first filed, class B shares from the
    Equivalent Class B member** (Claude, Dec 12 2026, from Lue's Mac sources in
    companies/BRK-B/sources; for Lue's review). Both quarter_sum revenue fails were vintages,
    not tags (revenue-2016-2020.csv): (1) the FY2018 10-K re-presented FY2016 revenues
    without investment gains ($215,114M, filed 2019-02-25, against $223,604M in the FY2016
    and FY2017 10-Ks), and Berkshire never re-filed the 2016 quarters, which add to
    $223,604M. history_start 2017 / coverage_start 2017Q1 (the MSFT decision-88 pattern),
    which also matches the one-offs (decision 178), whose first MD&A table is the 2017Q1
    10-Q. (2) The FY2022 10-K re-filed FY2020 revenues at $245,579M, $69M above the $245,510M
    the 2020 quarters add to and the FY2020 and FY2021 10-Ks show; a `first_filed`
    exclusion keeps $245,510M (decision 136 pattern). The $69M is not explained; it is under
    0.03% of the year. The class B EPS and share overrides now name
    StatementClassOfStockAxis=EquivalentClassBMember (survey: EPS 61 periods, shares 59,
    2015-12-31..2026-09-30, latest $26.92 and 2,150,404,500), the member Berkshire uses for
    "per average equivalent Class B share". The survey prints members without prefix, so the
    brka: and us-gaap: spellings are both candidates. CommonClassBMember was wrong: EPS stops
    at FY2016 and its shares are the B shares issued, not the whole company in B units.
178. **BRK-B owner EPS = Berkshire's operating earnings; business lines from the MD&A table**
    (Claude, Dec 12 2026; for Lue's review). Berkshire's MD&A opens each 10-Q and 10-K with
    net earnings by business "after deducting income taxes". The 40 tables in
    sources/mdna-after-tax.txt (2016 10-K to Q3 2026 10-Q) were transcribed by script; every
    column's rows add exactly to its printed net earnings (no tolerance), and
    tests/test_brkb.py re-reads the file and checks each value in manual_kpis.yaml and
    adjustments.yaml. Quarters are as first filed: 10-Q quarter columns, Q4 = the 10-K year
    less the Q3 10-Q nine months; each 10-Q's six- and nine-month columns equal its own
    quarters, so no recast falls inside a year. adjustments.yaml takes out, after tax and from
    net income only (amount_pretax_musd 0, the AXON Tax Act precedent): investment and
    derivative gains every quarter 2017Q1-2026Q3; the 2017 Tax Act gain ($29,106M, 2017Q4);
    the Kraft Heinz / Occidental impairments (2025Q2 $3,760M, 2025Q4 $4,495M); and the
    2020Q2 goodwill impairment, $10.9B from the table's footnote (printed to one decimal).
    The same lines less the 2020Q2 charge are Berkshire's own operating earnings (FY2025
    $44,486M / ~2,157M shares = $20.62, the write-up's figure). Not placed: the annual-only
    impairments of 2018, 2019, 2021 and 2022 (no quarter is stated), FX on non-USD notes and
    acquisition amortization (MD&A text, next textscan). The business lines (manual_kpis)
    fold Finance (2017-2018) and Pilot (2023-2024) into manufacturing, service and retailing
    and Non-controlled businesses into Other, as Berkshire later presented them.
179. **BRK-B owner EPS base re-based to the filings: $22.59** (Claude, Dec 12 2026). Trailing
    operating earnings 2025Q4-2026Q3 $47,234M over Q3 2026's 2,150,404,500 class B
    equivalent shares = $21.97, plus the write-up's after-tax amortization $0.62 [L]. The
    write-up's FX step (-$0.27 for FY2026E) is left out until FX is read from the 10-Qs.
    The base moves from $22.6 to $22.59, so the IRRs are unchanged at $560.72 (2.3% at 22x,
    4.9% at 25x); the FY2031 $28.5 stays the write-up's [L].

184. **verify ties a quarter whose three-month value is excluded to the filings' year-to-date
    figures** (Claude, Dec 12 2026, fixing SPGI's second Mac run at Lue's ask; for Lue's
    review). Decision 112 leaves out a three-month value superseded by a later
    year-to-date basis, so the build's quarter is a year-to-date difference that matches
    neither the first nor the latest filing's three-month value, and `verify_filing`
    failed it (SPGI 2019Q2 cost of revenue: $452M first filed, $471M in 2020, ours $459M =
    the Q2 2019 10-Q's six months $898M less the Q1 10-Q's $439M). Where company.yaml
    excludes the first filing's three-month value, verify now compares ours with the
    year-to-date value in that filing less the previous quarter's year-to-date value in the
    filing that first reported it, read from the archived instances; a mismatch still
    fails, and the summary counts these quarters on their own. Nothing else is loosened.

186. **BRK-B: owner EPS base per quarter's shares ($22.57), Treasury Bills and stocks from
    XBRL, Lue's three choices** (Claude, Dec 12 2026, after Lue's Mac run at 1:55 PM PT; for
    Lue's review). (1) Decision 179 divided the four quarters' operating earnings by
    2,150,404,500, which is the nine-month 2026 figure, not Q3's (the build reads Q3 as
    2,139.557M). The base now adds the four quarters' operating EPS, each over its own average
    equivalent class B shares as the build reads them (per-share convention (a)): $4.73 +
    $5.26 + $6.03 + $5.94 = $21.95, + $0.62 amortization [L] = $22.57. The IRRs at $560.72
    stay 2.3% at 22x and 4.9% at 25x (they rest on FY2031 $28.5 [L]); the current multiple is
    24.8x, so the rule still gives 22x. (2) kpis.yaml reads Treasury Bills
    (brka:USTreasuryBills) and stocks at fair value (us-gaap:EquitySecuritiesFvNi) from the
    Insurance and other column (ProductOrServiceAxis=InsuranceAndOtherMember; survey: 35
    quarter ends 2017-12-31..2026-09-30, latest $336.7B and $335.5B), and the stocks by
    Berkshire's three industry groups (EquitySecuritiesByIndustryAxis, 2018-12-31 on; the
    three add to $335,515M). The survey prints no prefixes, so each line is written with the
    axis spellings it can have (srt / us-gaap; us-gaap / brka for the industry axis) and the
    chart takes the first that has the quarter. Float, FX on non-USD notes and acquisition
    amortization are stated in the MD&A text only and wait on a textscan that prints the
    figures (05). (3) Lue (Dec 12): the look-through valuation stays in the write-up and the
    engine's consolidated case is the cross-check; correlation group with BN (`brookfield`,
    BN's and BAM's spelling); the ticker stays BRK-B.

187. **BRK-B: FX on non-USD debt as one-offs, float from the MD&A text** (Claude, Dec 12
    2026, from Lue's textscans pushed as 2e0fbef; for Lue's review). The write-up's owner EPS
    takes out Berkshire's after-tax foreign currency exchange gains (losses) on its and
    BHFC's euro, pound and yen notes. adjustments.yaml now holds them for 2018Q1-2026Q2 (34
    quarters, `brkb-<q>-fx`, after tax, net income only, as the investment gains): the
    quarter column of the Other earnings table (2019-2024) or the MD&A sentence (2022Q3,
    2025-2026); 2018 from the 2019 filings' comparative columns; Q4 and three other quarters
    derived from the year or year-to-date as filed (2024Q4 from FY2024 "$1.15 billion",
    so to $10M). tests/test_brkb.py finds every filed value in its filing's text and
    recomputes every derived one. Not placed: FY2017 ($(655)M, no quarters) and 2026Q3 (the
    Q3 10-Q's first FX sentence gives no figure). The owner EPS base ($22.57) is unchanged
    until 2026Q3 is read: the other three trailing quarters are gains of $1,192M (~$0.55 a
    share), so the base will fall. Float is a manual series, 2017Q1-2026Q3, as each 10-Q and
    10-K states it (rounded to the billion, $0.1B from 2026), on the Treasury Bills chart.
    Amortization: the Other earnings table gives after-tax acquisition accounting expenses
    of $690M, $681M and $693M for 2021-2023 (~$0.30 a share), well under the write-up's
    $0.62 [L]; 2024-2026 are not read yet, so the base keeps $0.62 and the gap is Lue's to
    look at.

188. **BRK-B: acquisition amortization one-offs, 2024Q4 FX to the dollar** (Claude, Dec 12
    2026, from Lue's textscans pushed as e3eafc1; for Lue's review). acquisition.txt holds the
    Other earnings table for every 10-Q and 10-K: after-tax acquisition accounting expenses
    are $(690)M for 2021 (year only), by quarter for 2022-2024, and not printed from 2025.
    adjustments.yaml now holds 2022Q1-2024Q4 (`brkb-<q>-amortization`, after tax, net income
    only, like the FX lines): nine quarters filed (the 2022 ones from the 2023 10-Qs'
    comparative columns) and the three Q4s derived from the year less nine months. The FY2024
    10-K's table gives FX as $1,151M, so 2024Q4 FX is now $1,249M (was $1,248M from "$1.15
    billion"). tests/test_brkb.py finds each filed amount in its filing and recomputes each Q4.
    Q3 2026 FX: the 10-Q's MD&A names FX only as a reason other earnings fell $145M; the
    figure, if stated, is pre-tax in the notes, so 05 asks for one more scan. The owner EPS
    base stays $22.57 ($0.62 amortization [L], no FX step) until Lue picks the amortization
    figure (filings ~$0.25 for FY2024, ~$0.30-0.32 for 2021-2023, or the write-up's $0.62)
    and Q3 2026 FX is read.

189. **BRK-B: owner EPS amortization from the filings, base $22.20** (Lue, Dec 12 2026: "Use
    the filings"). The base adds after-tax acquisition accounting expenses at FY2024's $531M
    (FY2024 10-K Other earnings table, the last year Berkshire printed it), a quarter over
    each trailing quarter's class B shares (convention (a)), $0.25, in place of the
    write-up's $0.62 [L]: $21.95 + $0.25 = $22.20 (was $22.57). Current multiple 25.3x, so
    the exit rule still gives 22x. The scenario IRRs (2.3% at 22x, 4.9% at 25x) rest on the
    write-up's FY2031 $28.5 [L] and do not move; the EPS-flat stress at 22x goes from -2.4%
    to -2.7%. The FX step waits on Q3 2026 FX (05).

190. **BRK-B: FY2031 owner EPS $27.8** (Lue, Dec 12 2026: "Use $27.8 for 2031"). The
    write-up's FY31E $28.5 [L] grew from its $22.6 FY26E base at ~4.6% a year. The same rate
    over five years from the $22.20 base (decision 189) gives 22.20 x 1.046^5 = $27.80, which
    the consolidated scenario now uses. At $560.72: 1.8% at 22x (was 2.3%), 4.4% at 25x (was
    4.9%), -0.2% at 20x, -3.4% at 17x. When the FX step re-bases owner EPS, the FY2031 figure
    is recomputed the same way (base x 1.046^5) and Lue is told.

191. **KKR removed from the terminal** (Lue, Dec 12 2026: "lets delete kkr tab and related
    information"). companies/KKR/ and its KPI tests are gone, so the site, the nightly job and
    every all-company command skip it. The declared share step (decision 166) and thousands
    rounding (decision 119) stay as general features; their tests now live in
    tests/test_share_steps.py with KKR's figures as a fixture. Decisions 132-133, 166-167 and
    the DATA_NOTES entries stay as the record.

200. **A gap report: every blank on the dashboard with its reason** (Lue, Dec 12 2026: "check
    each company throughly, and if there are empty ones, root cause them"). `terminal gaps
    [TICKER] [--info]` reads the built site files (`data/site/data/<T>.js`), so it checks
    exactly what the browser shows, tab by tab, and follows each blank back through the
    export: a blank Metrics field names the input missing in its basis quarter and that
    input's own null or held reason (a quarter missing, a basis break, no concept, a loss
    under a multiple, decision 99 across an acquisition). It names kpis.yaml charts the
    export left off (no trace has a point) with each reference's point count and its rows in
    manual_inputs; manual_kpis.yaml rows the last `terminal run` did not load; and company
    files changed after the site was written (build "stale"). Core Financials metrics
    (revenue, operating income, net income, EPS, EBITDA, FCF, SBC, shares, owner EPS, cash,
    debt) count as blanks; optional ones (dividends, buybacks, cost lines) only with
    `--info`. It computes no number and changes nothing; output to
    `data/reports/gaps-latest.md` (one company: `gaps-<T>.md`).

201. **A cover page that counts each share class apart adds the classes up** (Lue's gap
    report run, Dec 13 2026: BAM, GOOGL, META and MA had no market cap, "no cover-page shares
    in filing"). These companies tag `dei:EntityCommonStockSharesOutstanding` only by
    `us-gaap:StatementClassOfStockAxis` member, with no total, and companyfacts carries no
    dimensional facts. A concept_overrides entry `prefix:Concept[axis=*]` now loads, from the
    archived XBRL instances, the sum over that axis's members per filing and period (each
    member counted once; facts on any other axis, or on more than one, left out), stored
    under the entry as written so the cover-page match by accession (`Builder._cover`) reads
    it like any filed count. Exact-member entries still load beside it. It fits only where
    the classes share one economic unit: BAM (class B 21,280 shares beside 1.598B class A),
    Alphabet (A, B and C), Meta and Mastercard (B converts one to one); a company whose
    classes convert at other rates keeps `market_cap_shares: diluted` (Visa, decision 117).
    BAM also reads class A diluted EPS and diluted shares, as Visa does (Q3 2026: 1,612.7M x
    $1.64 = $2,645M, net income to the common stockholders).

202. **The gap report lists single missing quarters** (Qualtrim review, Dec 13 2026: SPGI
    2026Q3 and MLM 2024Q3 cash flow, CEG 2026Q3, all blank where Qualtrim has a value, none
    in the report). Counting filled points hid one empty quarter in a long series. For core
    Financials metrics, every empty quarterly point after the series' first value is now a
    "partial" gap naming its periods (six listed, then a count) with the null reasons; the
    empty start of the history is not one.

203. **A debt line the balance sheet does not print is zero, when that is what the filing
    shows** (Lue's round-two gap run, Dec 13 2026: total debt blank in 5 to 34 quarters for
    MA, CDNS, SPGI, V, QCOM, CEG, MLM, SNPS, AVGO, META, GOOGL and AXON, and every quarter for
    ISRG, because one of long-term or short-term debt had no value and total debt = their
    sum). Companies tag no zero for a line they do not have. With no candidate value for
    `long_term_debt` or `short_term_debt` at a quarter end, the build now gives 0 (status
    derived, formula naming this decision) only when all three hold: the balance sheet is
    tagged that day (an `Assets` value), no other us-gaap debt concept of that kind is
    tagged that day (`debt_concepts`: names with Debt, Borrowing, NotesPayable,
    CommercialPaper and the like, current or not, without Securities, FairValue, Interest,
    Maturity and other non-balance words), and none was tagged at the balance sheet before.
    Otherwise the line stays blank and its reason names the concept found, so an override
    can pick it (WM's long-term debt), or says it was tagged a quarter earlier and is not now
    (more often a move into a dimension, BAM's by consolidated entity, than a repayment).
    Not for IFRS filers or a metric with concept_sums.

204. **concept_sums parts load from the archived XBRL like overrides** (GOOGL: no
    undimensioned diluted share count before 2023Q2, 33 of 47 quarters blank). A part
    written `us-gaap:X[axis=member]` in `concepts` or `or_concepts` is now archive-loaded by
    `terminal run` (`CompanyConfig.archive_concepts`). GOOGL's diluted shares are the
    undimensioned total where filed, else class A (which counts class B as converted, per
    the EPS note) plus class C (tagged CapitalClassC to 2026-03-31); its EPS falls back to
    class A's, the same for every class.

205. **A quarter with no tagged diluted EPS divides net income to common stockholders where
    it is tagged** (Qualtrim verify, Dec 13 2026: Broadcom's Q4 EPS high while its mandatory
    convertible preferred was outstanding). The fallback was net income / diluted shares;
    where `NetIncomeLossAvailableToCommonStockholdersDiluted` (or Basic) gives the quarter,
    filed or as year to date less the previous year to date in the same concept, and it
    differs from net income by $0.5 or more, it is the numerator instead (build.py
    `_eps_to_common`). Broadcom Q4 FY2021: $6,437M - $4,523M = $1,914M, not $1,989M.
    Broadcom's nine-month FY2022 diluted shares (435M, preferred as converted) are left out
    beside the year's 423M (not converted), so Q4 FY2022 shares and EPS are blank.

206. **Axon's re-filed FY2021 and FY2022 kept as first filed** (Qualtrim verify, Dec 13
    2026). The Q3 2024 10-Q and the FY2024 10-K re-filed both years for seven lines without
    re-filing a quarter, so Q4 = re-filed year - first-filed nine months mixed two bases.
    company.yaml fact_exclusions with `first_filed: true` keep the first-filed vintage.

207. **Qualtrim differences sorted in the reading files** (Dec 13 2026). A difference that is
    a definition gets `definition` text (Broadcom and Martin Marietta buybacks include shares
    withheld for taxes; Broadcom dividends include the preferred); a Qualtrim slip, a
    re-filed quarter or an estimated Q4 EPS is left out of `values` with a note.

208. **owner_eps_rebuild takes the same claim off owner net income as decision 205 takes
    off net income** (Lue's Mac run, Dec 13 2026: AVGO 2021Q4 owner EPS $0.4568 against
    $0.4743 rebuilt). The check took a preferred claim only where a numerator was filed for
    the exact period; a quarter whose diluted EPS is derived now also uses the year to date
    less previous year to date in `NetIncomeLossAvailableToCommonStockholdersDiluted`, then
    Basic (rules.py `derived_numerators`). Broadcom Q4 FY2021: ($2,034.8M - $75M) / 4,290M =
    $0.4568, as owner EPS.

209. **Decision 203's "tagged at the balance sheet before" applies to long-term debt only;
    GOOGL's class C member is Alphabet's own** (Lue's round-three gap run, Dec 13 2026).
    Current debt comes and goes as notes fall due within a year, so a current line tagged a
    quarter earlier and absent now is 0 when nothing current is tagged that day (short-term
    holes in MA 2018 and 2020, META, QCOM, SPGI, CEG 2025Q1, ASML and CDNS were this
    guard). Long-term debt keeps it (BAM's moved into a dimension). The round-three fact
    query loaded GOOGL's class A diluted shares but no us-gaap CapitalClassC part, so the
    class C part is now `goog:CapitalClassCMember` (the filer's prefix, like brka: for
    BRK-B); the Mac block checks it loads. Overrides from the same run, each a tag the
    company switched to: BAM capex `PaymentsToAcquireOtherPropertyPlantAndEquipment`;
    BRK-B cash `CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents` from 2018
    (includes restricted cash); QCOM and V equity including the nil noncontrolling interest
    (the AVGO precedent).

210. **Dividends and buybacks with no tag are zero when the cash flow statement is tagged;
    more debt tags read** (Lue's round-four gap run, Dec 13 2026). Companies tag no zero for
    a payment they did not make, so a non-payer's dividends or buybacks were blank (META 15
    quarters, AMZN 13, ROAD 12, AXON 8, ISRG 3, GOOGL 2). A quarter or year with no
    candidate value is 0 when operating cash flow is tagged for the same year to date and no
    other concept of that kind (Dividend; Repurchase or TreasuryStock; not income, proceeds
    or receivables) has a value for the period, including a dividend declared or shares
    repurchased in the equity statement; otherwise blank, naming what is tagged. A dividend first paid in Q2 or later (no
    earlier year to date) is the year to date (GOOGL Q2 2024). us-gaap only, not on a
    restated basis. Debt: `LiabilitiesOtherThanLongtermDebtNoncurrent` is not debt ("OtherThan",
    ISRG, which has none); a debt tag filed as 0 (an undrawn credit line, AXON's year ends)
    does not stop decision 203's zero; `LongTermDebtAndCapitalLeaseObligations` joins the
    long-term defaults (WM every quarter, AVGO 2022Q4-2025Q3) and
    `LongTermDebtAndCapitalLeaseObligationsCurrent` the short-term ones (CEG); AXON's
    2022-2024 convertible notes are an override. Berkshire tags debt only by segment, so
    decision 203 gave false zeros (2017Q1-2019Q3, 2025Q1-2026Q3): company.yaml
    `debt_tagged_by_dimension` turns decision 203 off for a company, with the reason.

211. **Money received does not block decision 210's zero; GOOGL, QCOM and BAM tags**
    (Lue's round-five gap run, Dec 13 2026). A dividend from an equity-method investee
    (`EquityMethodInvestmentDividendsOrDistributions`, ROAD and BRK-B) and treasury shares
    reissued (`StockIssuedDuringPeriodValueTreasuryStockReissued`, ROAD) are money in, so
    "Investment" and "Reissued" join the words that do not count as a payment of that kind.
    GOOGL files its dividend payments line as `PaymentsOfOrdinaryDividends` in some filings
    and `PaymentsOfDividends` in others, so it reads both, as one line (`same_line_concepts`).
    QCOM's FY2016-FY2017 10-Qs tag operating cash flow only as the continuing-operations
    total, read where the total is not tagged. BAM's Q2 2025 10-Q files 2024 capex at $127M
    for six months and $124M for Q2, where its later filings give $3M for Q1, $5M for nine
    months and $8M for the year; both facts are excluded with that reason (Claude, for Lue's
    review), so Q2 2024 capex is not $124M.

212. **Current debt from the combined total; stock pay zero for a company that grants none;
    INTC cash, QCOM operating cash flow** (Lue's round-six gap run, Dec 14 2026). Where the
    balance sheet tags no current debt line but does tag
    `DebtLongtermAndShorttermCombinedAmount` beside long-term debt, current debt is the
    total less long-term debt (Mastercard: $6,357M less $5,858M = $499M at June 30, 2018; 0
    in Q1-Q3 2020, where the two are equal); no long-term debt that day, or more than the
    total, leaves it blank. Stock pay with no tag is 0, under decision 210's rule (cash flow
    statement tagged, nothing of the kind with a value), only for a company whose
    company.yaml sets `no_stock_pay` with the reason: Berkshire, whose filings tag and
    describe no stock-based compensation (its only stock options are replacement options
    from an acquisition), for Lue's review. Intel's cash reads the cash-flow total with
    restricted cash where the balance-sheet line is missing (2021Q4-2024Q3; the two are equal
    wherever both are tagged before 2025). Qualcomm's operating cash flow mixes its two
    operating totals as one line (`same_line_concepts`; it tags no discontinued operations),
    filling Q4 FY2016 and Q4 FY2017. GOOGL's dividend caption confirmed ("Dividend payments")
    and its 2015 $47M kept as filed.

213. **A first quarter tagged only inside the half-year is the half-year less Q2** (Lue's
    round-seven gap run, Dec 14 2026). Where a flow has no three-month value for the first
    quarter but the half-year and the second quarter are both filed in the same concept,
    the first quarter is their difference (not per share). Until now this ran only on a new
    basis (restated half-year less restated Q2); it now runs for any first quarter. ROAD tags
    October-December D&A only inside the six months: FY2024 $44.1M - $23.1M = $21.0M (the
    same as its depreciation line), FY2025 $66.5M - $36.2M = $30.3M, FY2026 $87.2M - $44.2M
    = $43.0M. The EPS check does the same for the numerator: BAM's Q1 2024 net income to
    common stockholders is tagged only inside the half-year of its Q2 2025 10-Q, $936M -
    $495M = $441M, the figure its Q1 2025 10-Q prints for the year before ($441M over
    1,592.1M diluted shares is $0.277 against $0.28 filed). Net income ($373M) stays the
    company's net income.

214. **ROAD's FY2023 and FY2024 annual D&A back to the figures as first filed; the other D&A
    quarters stay blank** (Lue's round-eight gap run, Dec 14 2026). The latest annual
    `DepreciationDepletionAndAmortization` for ROAD's FY2023 ($68.9M) and FY2024 ($80.0M) are
    the prior year's depreciation, not the cash flow line: the FY2024 results release prints
    $79,100K and $92,920K (Q4 $21,331K and $25,452K), and Q4 came out at $11.1M and $12.4M.
    Both are excluded with `first_filed`, for Lue's review. D&A quarters for GOOGL (to 2024),
    MSFT (to FY2025 Q4), AVGO (FY2020-FY2024) and ISRG (from 2022) stay blank: their filings
    tag depreciation or intangible amortization only for the year in those periods (Microsoft
    states quarterly depreciation in words only from its FY2026 10-Qs), and decision 95 needs
    both parts per quarter. Not estimated.

215. **Lue's four choices of Dec 14, and ROAD's D&A years left out whole** (gap report round
    ten, Dec 14 2026). (1) **SPGI, mixed basis.** Lue: restate the old quarters ex-Mobility if
    the releases allow it, else show a mixed basis. They do not allow it cleanly: the
    releases give Mobility's revenue and segment operating profit, but not its interest,
    tax, net income, EPS or cash flows, and the discontinued-operations note covers the 3
    and 9 months only. So `ttm_across: true` on SPGI's continuing-operations restatement
    lets a TTM window sum quarters on both sides of 2026Q3; the window's basis is `mixed`
    (periods.ttm_across names the earlier basis; `basis.mixed_window`), its formula says so,
    and the Overview says "TTM figures mix bases". Growth against a different basis stays
    blank. Undone by the FY2026 10-K's recast quarters. (2) **SAFRY, half years.** Lue:
    "lets just do half year". `half_years: true` in company.yaml builds H1 (the six months
    as filed) and H2 (the year less H1; shares 2 x year - H1) as periods of their own
    (period_type `H`, labels 2025H1); a year's per-share values sum the halves; TTM is the
    last two halves; valuation and growth use halves with a lag of two; a half takes the
    one-offs of its two quarters; FX translates halves before years. Nothing is split
    evenly. Not combined with a restatement (the build refuses). (3) **SAFRY charts.** The
    eight charts proposed Dec 12, built from 132 figures typed from seven Safran releases
    (manual_kpis.yaml, EUR as printed; H2 the year less H1 [derived]); the Operations pool
    reads half years beside quarters. Blank where Safran states nothing: Q2 2026 organic and
    aftermarket growth, Q3 2026 segment revenue (a picture only), 2024 buybacks apart from
    2025, 2024 LEAP quarters after Q1. Tripwire lines S1 10%, S3 60%, S8 7% from Lue's Nov 9
    report as okayed in the proposal. (4) **CNSWF scenarios** stay blank until Lue pastes
    the research. (5) **ROAD.** Round nine's `first_filed` changed nothing: every stored
    filing of FY2023 and FY2024 carries the wrong figure ($68.9M, $80.0M; the earliest is
    the FY2025 10-K). Both are now excluded whole, so the year falls back to depreciation
    plus intangible amortization where both are tagged, else stays blank, for Lue's review;
    the release's $79.1M and $92.9M are not typed until the Mac shows which concept carries
    them. Also: ASML's Installed Base Management share divided a euro figure by US$ revenue
    (a share near zero); it now divides by system plus service sales, both in euros. SAFRY's
    FY2025 and H1 2026 `filed` dates are the release dates (Feb 13 and Jul 28, 2026).

216. **Round eleven: ASML's latest market cap, SAFRY's June 2025 balances, what stays blank**
    (gap report round eleven, Dec 14 2026). (1) **ASML** uses `market_cap_shares: diluted`
    (decision 117's mechanism, as for TCEHY and SAFRY): its quarterly 6-Ks carry no cover-page
    share count (none in the Q3 2026 6-K, 0001628280-26-065813), so 2026Q3 had no market cap,
    EV or multiple. The diluted weighted-average count is typed every quarter from ASML's US
    GAAP statements (383.5M in Q3 2026). It is a period average, so it runs a little above
    the quarter-end count while ASML buys back shares; the prior quarter's count is not
    carried forward. (2) **SAFRY 2025H1** gets its statement of financial position at June
    30, 2025 (cash EUR6,707M, borrowings EUR2,427M current and EUR2,411M non-current, equity
    attributable EUR13,222M; Safran's H1 2025 condensed statements, media 448857, whose Dec
    31, 2024 column matches the FY2024 figures already typed). (3) **SAFRY net income** is
    right as built: H1 2025 IFRS EUR5,045M / 0.9154 = US$5,511M; it carries the hedge
    mark-to-market gain (Safran's adjusted H1 2025 is EUR1,587M), which adjustments.yaml
    takes out of the clean view. (4) **SAFRY SBC stays blank**: the statement of changes in
    equity gives the IFRS 2 expense net of tax only (EUR49M H1 2025, EUR81M 2025, EUR79M
    2024), and the H1 2025 note gives two plans' expense (performance shares EUR41M, free
    shares EUR26M) without saying they are the whole; nothing gross and complete to type.
    (5) **ROAD 2023Q4 and 2024Q4 D&A stay blank**: the FY2024 release's $79.1M and $92.9M are
    the "depreciation, depletion, accretion and amortization" line of its adjusted EBITDA
    reconciliation, tagged in no filing; typing them would put a release figure on a
    different definition into a filed series. (6) **SPGI 2026Q3 FCF and SBC** wait on the Mac:
    whether the nine-month cash flow is on the same basis as H1 decides if Q3 = 9M less H1
    can be shown on the labelled mixed basis (decision 215).

217. **SPGI 2026Q3 cash flows stay blank until the H1 2026 comparative is restated** (replaced by 322; gap
    report round twelve, Dec 14 2026). The Q3 2026 10-Q (0000064040-26-000058) gives the
    nine months on continuing operations only: it starts from income from continuing
    operations, then stock-based compensation $127M, capital expenditures $93M
    (PaymentsToAcquireProductiveAssets) and operating cash flow from continuing operations
    $3,661M, with Mobility only as one-line discontinued totals (operating $371M, investing
    -$15M). The H1 figures it would be subtracted from are as first filed, Mobility in
    (SBC $95M, capex $65M, operating cash flow $2,476M). Nine months less H1 would therefore
    understate Q3 by Mobility's H1 share: the same 10-Q's restated 2025 comparative shows
    Mobility's nine-month 2025 SBC at $12M ($167M first filed vs $155M restated) and capex at
    $16M ($149M vs $133M), against a Q3 of about $30-40M. Not a mixed basis that a label can
    carry (decision 215 sums whole quarters), but a wrong quarter, so it is not built.
    Operating cash flow on the total basis ($4,032M less $2,476M = $1,556M) is not used
    either: Q3 still has discontinued cash flows (income from discontinued operations -$58M
    in Q3, separation costs) and capex and SBC have no total nine months to pair with it.
    The gap closes by itself: the Q2 2027 10-Q restates H1 2026 on continuing operations,
    and the build then takes Q3 2026 as nine months less H1, both on the restated basis.
    Until then, the 2026Q3 FCF, SBC and the TTM figures that need them stay blank with the
    reason the build gives.

218. **TSM's market cap from the diluted count; the foreign listings checked against their
    own filings** (deep check, Dec 14 2026). (1) **TSM** uses `market_cap_shares: diluted`
    (decision 117's mechanism, as ASML in 216): TSMC's quarterly consolidated statements
    print no cover-page share count, so the typed 2026Q3 left market cap, EV, P/S,
    EV/EBITDA, P/B and the FCF yields blank (Lue's Dec 14 gap run). The diluted
    weighted-average count is typed every quarter (25,931,952 thousand in Q3 2026, against
    25,932,370 thousand issued at Sep 30, 2026 per the capital stock note, so the two agree
    within 0.002%); translation divides it by the ADR ratio of 5. (2) **Nothing else was off
    at the source.** TSM, TCEHY, SAFRY and CNSWF were checked line by line for their latest
    period, and TCEHY 2024Q3 and FY2024-FY2025, against the company's own statements in its
    reporting currency (DATA_NOTES, "Foreign listings deep check"); every typed figure
    matched. (3) **ADR ratios** stand: TSM 5 (20-F cover), TCEHY 1 and SAFRY 0.25
    (unsponsored programs, "each repr 1 share" and "ADR 1/4" in two brokers' listings;
    no depositary notice read), GFL, ASML and CNSWF 1. (4) **TCEHY diluted shares stay
    derived** (profit attributable / diluted EPS) so that EPS rebuilds, though they run
    0.7% above Tencent's own weighted diluted count (FY2025 9,309.1M vs 9,244M; FY2024
    9,473.4M vs 9,408M; 2025 annual results announcement, note 6): Tencent's diluted EPS
    also takes subsidiaries' share schemes off the numerator (RMB1,572M in 2025). Market
    cap is therefore about 0.7% high for TCEHY; left for Lue (05).

219. **BRK-B: Q3 2026 FX from the XBRL, owner EPS $21.81, FY2031 $27.3** (Claude, Dec 14
    2026, from Lue's XBRL print pushed as c04a406; for Lue's review). The notes' FX sentence
    stops after the FY2022 10-K and the Q3 2026 10-Q's text gives no figure. Its XBRL tags
    ForeignCurrencyTransactionGainLossBeforeTax on Berkshire's and BHFC's senior notes
    (companies/BRK-B/sources/fx5.txt), which ties to the notes where both exist (2020Q1
    $228M, 2021Q1 $720M, 2022Q1 $716M, FY2022 $1.7B): Q3 2026 pre-tax $(459)M, first six
    months $745M, nine months $286M. After tax at the first six months' own ratio ($575M /
    $745M): $(354)M, placed as `brkb-2026q3-fx` [filed, derived]. The owner EPS base now
    takes out the trailing four quarters' FX ($617M, $249M, $326M, $(354)M, each over its
    quarter's shares, $0.39): $21.95 + $0.25 - $0.39 = $21.81 (was $22.20). FY2031 by
    decision 190's rule: $21.81 x 1.046^5 = $27.3 (was $27.8). At $560.72 (25.7x, exit rule
    22x): 1.4% at 22x, 4.0% at 25x, -0.5% at 20x, -3.7% at 17x; EPS flat at 22x -3.1%.

220. **BRK-B: the cross-check scenario is the base case** (Claude, Dec 14 2026, after Lue's
    Mac rerun at 2773be2). The valuation reads the gate's growth and the hold / trim / sell
    lines from the scenario whose id is `base` (valuation/scenarios.py, today_view and run);
    BRK-B's one scenario had the id `consolidated`, so the gate showed "owner-EPS growth not
    positive: PEG undefined" and the lines had no base case. A data fix, not a code bug: the
    scenario's id is now `base`, its label unchanged. The gate now reads 4.6% a year ($21.81 to
    $27.3): owner P/E 25.7x needs 20% growth above 25x, and PEG 25.7 / 4.6 = 5.6 vs 2, so it
    still vetoes, now for the stated reasons. Base return 1.4% is below the 10-year Treasury,
    so the line reads "sell most" (a holder's test that starts a written review, never a
    trade). The probability-weighted IRR stays "set probabilities": one scenario and no
    probability in the write-up, as for most companies here; Lue's call whether to set one.

221. **META: Scenario A is the base case** (Claude, Dec 14 2026, at Lue's pick, "Scenario A").
    The value gate and the hold / trim / sell lines read the scenario whose id is `base`
    (decision 220); META's two cases had the ids `a_depressed_base` and `b_new_run_rate`, so
    its gate line was blank. Lue's Nov 2 report names no base case (only 50/50 to 70/30
    blends leaning to A), so Lue chose: A's id is now `base`, its label ("A: depressed base"),
    22x exit and FY2031 owner EPS $54.02 unchanged. The gate then reads owner-EPS growth of
    about 11.8% a year ($30.95 to $54.02 over five years): owner P/E 22.2x at $687.34, PEG
    about 1.9 vs 2 [derived by hand; the Mac run gives the figures].

222. **META: the 2019 Altera tax charge is a one-off** (Claude, Dec 14 2026, at Lue's word, "Take
    it out"). In Q2 2019 Meta recorded a cumulative income tax expense of $1.11B after the
    Ninth Circuit panel reversed the Tax Court in Altera Corp. v. Commissioner (stock pay in
    cost-sharing arrangements); it catches up several earlier years, so it is left out of
    owner EPS like the 2017 Tax Act charge (tax only, no pre-tax amount). 2019 owner EPS
    rises to about $8.55 ($18,485M + $5,000M FTC + $1,110M over 2,876M diluted shares)
    [derived by hand; the Mac run gives the figure]. TTM owner EPS and the IRRs are unchanged.

223. **QCOM: dividends from PaymentsOfOrdinaryDividends** (Claude, Dec 14 2026, fresh Qualtrim
    review of all companies, Lue's ask). Dividends were blank in all 44 quarters (the
    Buybacks and dividends chart had no dividend bars): the default candidates
    PaymentsOfDividends / PaymentsOfDividendsCommonStock end at Dec 2013, and from FY2012
    Qualcomm tags the cash flow statement's dividends line PaymentsOfOrdinaryDividends, in
    three-month or year-to-date form every quarter to Q4 FY2026 ($717M in Q1 FY2016, $895M in
    Q1 FY2024; SEC companyfacts read in Lue's Chrome). Qualtrim shows the same figures
    (crosscheck file, 2020Q1-2026Q4). Override in companies/QCOM/company.yaml.

224. **QCOM: short-term debt is the balance sheet's DebtCurrent** (Claude, Dec 14 2026, same
    review). The defaults take LongTermDebtCurrent before DebtCurrent; for Qualcomm that is the
    current portion of term notes only, without the commercial paper the balance sheet's
    "short-term debt" line adds (June 25, 2017: $2,495M DebtCurrent = $1,496M current notes +
    about $1B paper). Total debt was too low by the paper in 18 fiscal quarters (2016Q4,
    2017Q3-2019Q4, 2020Q3-Q4, 2021Q4, 2022Q3-Q4 and the latest two: Sept 27, 2026 $2,492M
    against $1,993M), and blank at Dec 25, 2016 and Mar 26, 2017, where only
    CommercialPaper is tagged ($1,749M, $1,998M). Order now DebtCurrent, ShortTermBorrowings, CommercialPaper,
    LongTermDebtCurrent. Qualtrim's debt is long-term debt alone for QCOM (2017Q3 $19,403M),
    so it is no check here; the filings are.

225. **AXON: current convertible notes in short-term debt** (Claude, Dec 14 2026, same review).
    At Mar 31 and Sept 30, 2024 Axon's 2027 convertible notes were classified current
    (convertible at the holders' option) and tagged only ConvertibleNotesPayableCurrent
    ($677.9M, $679.5M), with ConvertibleLongTermNotesPayable zero, so total debt was blank in
    2024Q1 and 2024Q3. ConvertibleNotesPayableCurrent is now the last short-term candidate.
    Qualtrim shows the same $677.9M and $679.5M.

226. **AVGO: Q2 FY2021 current debt** (Claude, Dec 14 2026, same review). The 10-Q for May 2,
    2021 tags the current portion of debt only as LongTermDebtAndCapitalLeaseObligationsCurrent
    ($278M; the next quarter's LongTermDebtCurrent is $279M), which AVGO's override left out,
    so total debt was blank that quarter. Added as the third candidate; no other quarter
    changes (the first two are tagged wherever it is). 2018Q1 stays blank: that quarter was
    filed by Broadcom Limited under its own CIK, before Broadcom Inc.

227. **META: Dec 31, 2015 notes payable** (Claude, Dec 14 2026, same review). The only debt
    tagged at Dec 31, 2015 is NotesPayableCurrent, $201M (FY2015 and FY2016 10-Ks; zero at
    Dec 31, 2014 and 2016), so the absent-line rule (decision 203) left total debt blank in
    2015Q4. It is a filed borrowing, so it is now the last short-term candidate: 2015Q4 total
    debt $201M. Qualtrim shows 0 there (a definition difference, not stored).

228. **AMZN: 2017Q2 capex filled; 2017Q1 on the re-filed figure** (Claude, Dec 14 2026; Lue,
    Dec 14: "yes fill it"). The Q2 2017 10-Q tags capex only as
    PaymentsForProceedsFromProductiveAssets ($2,501M net of incentives as first filed; the Q2
    2018 10-Q re-files it gross at $3,113M), so capex and FCF were blank. That concept is now
    the third capex candidate, and the quarter takes the re-filed $3,113M (FCF $737M, as
    Qualtrim). Filling Q2 alone left the four 2017 quarters $287M short of the year's $11,955M
    (quarter_sum would fail), because Q1 still took the first-filed $1,861M while the Q1 2018
    10-Q re-files it at $2,148M on the same gross basis. So the first-filed Q1
    PaymentsToAcquirePropertyPlantAndEquipment fact is excluded (fact_exclusions) and Q1 takes
    $2,148M: the quarters now add to $11,954M, and Q1 FCF is -$3,767M, as Qualtrim.

229. **MLM and SNPS: restated-period cash and debt as first filed** (Claude, Dec 14 2026; Lue,
    Dec 14: "show figures as first filed"). A restatement for discontinued operations re-files
    the income and cash flow statements of the old quarters, but not their balance sheets, so
    under decision 99 (only facts filed on the restated basis count) cash and debt were blank
    at MLM's Sept 30, 2024, Mar 31 and June 30, 2025 and at SNPS's FY2023 quarter ends and
    Jan 31, 2024. New restatement flag `balance_first_filed`: for cash and the debt lines only,
    a period with no figure on the basis takes the first-filed balance sheet, labelled "as
    first filed: no balance sheet on the <id> basis (decision 229)". Other balance-sheet lines
    and every flow stay blank there. Set for MLM and SNPS. First-filed figures (SEC): MLM cash
    $52M / $101M / $225M, debt $4,043M / $5,414M / $5,416M; SNPS cash $1,155M-$1,686M, debt
    $17M-$21M.

230. **AMZN: net sales by country chart dropped** (Claude, Dec 14 2026, Qualtrim review round
    13). The chart Lue asked for on Dec 11 ("Add both") was built on the assumption that
    Amazon tags country sales every quarter. It does not: the FY2025 10-K tags
    RevenueFromContractWithCustomerExcludingAssessedTax on srt:StatementGeographicalAxis
    (country:US, DE, GB, JP) for the three full years only, the 10-Qs carry no geographic
    revenue (checked: Q3 2026), and there is no rest-of-world member. A quarterly flow series
    gets no points (Lue's `terminal survey AMZN` found nothing), so the chart was always
    empty. Removed with its five metrics, leaving AMZN's seven OK'd charts. If wanted, a
    yearly version needs annual-only KPI series, which the Operations tab does not have yet.

231. **CEG: stock pay from the expense note, where it is filed** (Claude, Dec 15 2026; Lue,
    Dec 14: "Fill them in"). CEG's cash flow statement has no stock-based compensation line,
    so `ShareBasedCompensation` finds nothing. The share-based compensation note tags the
    pre-tax expense as `AllocatedShareBasedCompensationExpense`, now the second sbc
    candidate: FY2025 $385M, FY2024 $332M, FY2023 $178M and the 2021-2022 10-Q quarters. The
    10-Qs from 2023 state no stock pay figure in their text or tags (checked: the Q2 2026
    10-Q, 0001868275-26-000104), so the 2023+ quarters, Q4 and the SBC-based TTMs stay
    blank; the annual SBC and the annual FCF after stock pay fill.

232. **BAM: common equity from 2025Q4 and debt at 2025Q4 and 2026Q3 typed from the
    balance sheets** (Claude, Dec 15 2026; Lue, Dec 14: "Fill them in"). From the FY2025
    10-K BAM tags equity only with non-controlling interests, and debt only as LongTermDebt
    at Mar 31 and Jun 30, 2026. `companies/BAM/filed_quarters.yaml` (us-gaap) types equity
    of the common stockholders (total equity less the two non-controlling interest lines,
    which equals common stock less treasury shares plus paid-in capital, retained earnings
    and AOCI) at Dec 31, 2025 $8,118M, Mar 31 $7,592M, Jun 30 $7,513M and Sep 30, 2026
    $9,426M, and debt as the three borrowing lines added (corporate, subsidiaries, consolidated
    funds) at Dec 31, 2025 $2,940M and Sep 30, 2026 $5,987M, the basis of the two tagged
    quarters. Qualtrim's Sep 30, 2026 debt is $5.99B, the same total; corporate borrowings
    alone are $3,466M. The redeemable non-controlling interests ($1,390M preferred, $1,529M
    funds) stay outside both.

233. **CNSWF: operating income as revenue less total expenses** (Claude, Dec 15 2026; Lue,
    Dec 14: "Fill them in"). Constellation's income statement is by nature of expense and
    prints no operating-profit line, so operating income (and EBITDA, return on capital and
    margins with it) was blank. Typed in `filed_quarters.yaml` as revenue less the printed
    total of expenses (staff through amortization of intangibles), labelled DERIVED, for every
    period from each release: 2024 quarters 311 / 313 / 389 / 450 (FY 1,464), 2025 382 /
    469 / 500 / 544 (FY 1,895), 2026 436 / 491 / 564. It stops above foreign exchange, the
    IRGA/TSS membership liability revaluation, finance income and costs, equity investees and
    impairment. Stock pay stays blank: no release prints or mentions a share-based payment
    line. Scenarios stay blank until Lue pastes his research.

234. **TCEHY: D&A from EBITDA** (Claude, Dec 15 2026; Lue, Dec 14: "Fill them in"). Tencent's
    releases print EBITDA, operating profit and other gains/(losses), net, but no D&A or cash
    flow statement. Tencent defines EBITDA as operating profit less other gains/(losses), net,
    plus depreciation and amortisation, so D&A is EBITDA - operating profit + other gains,
    typed DERIVED for 2023Q1-2026Q3 (quarters add to each year exactly: FY2023 RMB59,008M,
    FY2024 56,213M, FY2025 66,028M). EBITDA and EV/EBITDA fill; the terminal's EBITDA is
    operating profit plus this D&A, so it keeps other gains/(losses) that Tencent's own
    EBITDA takes out (Q3 2026: 78,896M against 79,439M printed). Quarterly operating cash flow
    stays blank: the releases state it in some quarters' text only, never for the first
    quarter, and the full statements are only in the HKEX PDF reports.

235. **GFL: quarterly ledger and share counts typed from the 6-K releases** (Claude, Dec 15
    2026; Lue, Dec 14: "Fill them in"). GFL's quarters carry no XBRL and its 40-F years tag
    no revenue under `Revenue` and no D&A or capex, so GFL had fiscal years only and no
    market cap. `companies/GFL/filed_quarters.yaml` now holds 2024Q1-2026Q3 and the 2024 and
    2025 years from Exhibit 99.1 of each results 6-K (income statement, cash flow, balance
    sheet, diluted shares) and the EPS note of the interim statements filed two days later
    (amounts attributable to preferred shareholders). Three choices: (1) 2025 quarters stay
    as first filed; the 2026 releases restate them for acquisition accounting (Q2 2025
    pre-tax 302.2 to 282.9, Dec 31, 2025 equity 7,302.8 to 7,231.1), and the first-filed
    figures are the ones the 2025 40-F agrees with; (2) 2024 quarters are the 2025 releases'
    prior-year columns (continuing operations) under their own typed accession, so no
    prior-year column is read as the quarter's filing; (3) operating income is DERIVED as
    revenue less cost of sales less SG&A, since GFL prints no such line. Code: two typed keys
    and one cover key in `sec/typed.py` (`preferred_dividends`, `dilutive_effect_on_profit`,
    `shares_outstanding`, the last stored as the cover-page share count under the release's
    accession, 436.0M at Sep 30, 2026), and `rules.ifrs_common_shares` adds back the dilutive
    effect on profit the 40-F tags (Q2 2025: C$264.4M + 4.5M = 268.9M / 383.2M = $0.70).
    Every quarter's diluted EPS rebuilds within $0.01.

236. **Dated research evidence: MSFT FY27 Q1 pilot only** (2026-12-15). Raw reports and
    the phase framework stay private, local, git-ignored and read-only. Audited summaries
    exclude personal information. The terminal may show only sanitized, structured evidence
    explicitly authored in `companies/MSFT/kpis.yaml` with dated SEC citations. To keep the
    snapshot reproducible, label it FY27 Q1 even after newer filings arrive. Read numeric
    rows from the gated series for the cited period only; leave missing or withheld values
    blank. One quarter cannot validate the full forecast path. Freeze forecasts until that
    review and warn about the legacy basis rather than silently repricing. No decision layer.

237. **Peer series on an Operations chart: `company:` on a trace** (2026-12-15). MSFT's
    cloud chart compares Azure with AWS and Google Cloud. Copying the peers' figures into
    MSFT's manual_kpis.yaml would hold the same filed number twice, and the copies would
    go stale when AMZN and GOOGL rebuild. Instead a trace may name another company in the
    terminal (`company: AMZN`): the whole trace (references, growth, basis breaks) is
    computed in that company's own pool, then each quarter is placed on this company's
    quarter ending in the same calendar month. Peer quarters with no such quarter are
    left out. No site code changed; the x axis stays the host's fiscal labels, which the
    chart subtitle explains. The chart is growth only, never a share of a market.

238. **Chart-first hybrid layout** (Lue, 2026-12-18). Show more charts at once while
    keeping every chart and its supporting evidence. Use horizontal navigation, a minimal
    light theme and an ink and teal dark theme. Remember the density choice locally:
    Compact (default) allows up to three columns, Comfortable up to two. Use fewer columns
    as the screen narrows. Let readers collapse dated research while keeping stale-data
    and basis warnings visible. Keep Reset accessible in chart cards and expanded dialogs
    (decision 82). Revisit the layout if narrow screens are hard to use or charts become
    harder to read.

239. **Charts first on Google (GOOGL)** (Lue, 2026-12-18). Repeated commentary makes
    the dashboard harder to scan. Replace the dated research cards with on-demand cash
    and EPS tables and SEC sources. Keep stale-data and forecast-basis indicators visible.
    On Operations, keep explanations in chart-title definitions instead of repeating
    them beneath each title. Preserve the underlying figures. Wait for Lue's review
    before changing other companies.

240. **Charts first by default** (Lue, 2026-12-18). Extend the Google pilot (239)
    to all companies, including future additions. On Operations, put caption details
    in the title definition; keep the caption visible if there is no definition.
    This applies even without dated research. Where research exists, default to
    on-demand tables and sources with visible warnings. Keep the explicit `cards`
    option for research. Neither choice depends on the grid density setting.

241. **Operations focus chips and CAGR band** (Lue, 2026-12-20). Chips replace the
    Operations legend; one series is focused and the rest fade to 0.3 but stay drawn. The
    band under the plot reads only the focused series: the Financials 1Y-10Y CAGR for
    amounts (and a stacked chart's Total chip), latest value plus the change vs 1Y/3Y/5Y
    for percentages (points) and multiples (x). Spans across a basis or acquisition break
    are omitted, as on Financials. Default focus: the chart's `focus:` in kpis.yaml if set;
    else Total on a stacked chart; else the amount series with the most computable CAGRs,
    so a card never opens on a row of dashes. Why: one legend plus a table per series was
    too many numbers to read (GOOGL pilot); the chart still shows the whole mix.

242. **Operations hover card** (Lue, 2026-12-20). On Operations charts, hovering a period
    shows one card beside the column instead of Plotly's label per trace: the period and its
    end date, Total (stacked charts), the stacked bars top to bottom, other amounts, then
    rates under a divider, with the focused series tinted and the column shaded. Values come
    from the export in the axis format (amounts at least one decimal, percentages one); a
    management figure keeps its [mgmt] tag. A tap shows it on phones; a tap elsewhere hides
    it. NFLX and GFL no longer need `stack_total` (the card carries the total). Why: the
    per-trace labels scattered and overlapped on stacked charts; Lue chose this design (H1)
    from three mockups. Financials keeps Plotly's hover for now.

243. **Growth across a basis break: shown, marked** (Lue, 2026-12-20). On Financials and
    Operations the CAGR rows, the Operations change row, the Financials YoY line and the
    Operations growth lines now compute across a restatement or acquisition instead of
    leaving it blank. Such a figure is marked: "*" on the cell label with a footnote naming
    the breaks from `bases` ("* Across Oaktree consolidated, 2026-07-31: reported, not
    like-for-like"), an open marker on the YoY line, "*" in the hover card. Gates, scores and
    valuation medians keep decision 99 (growth.yoy with keys leaves such pairs out), and a TTM
    that mixes bases stays blank. Why: blanking left BAM, MLM, CEG, GFL and SPGI Operations
    tabs with only a latest value (28 charts); the reported growth is a fact as long as it
    says it is not organic.

244. **A fourth quarter is not derived across a recast** (lead, 2026-12-20, company review).
    When an operating KPI's quarter comes from a year-to-date difference (the year less nine
    months) and a later filing recast the earlier months by more than one unit of its decimals
    while the year still stands as first filed, the quarter is left blank. Why: the difference
    mixes two definitions (MLM 2025Q4 East Group: the FY2025 10-K's $3,194M on the old groups
    less the recast nine months' $2,578M = $616M, against $775M on the old groups). It fills
    once the next 10-K recasts the year. Blanks today: MLM 2025Q4 East and West (revenue and
    earnings), SPGI 2025Q4 Ratings and Indices operating profit, MSFT 2017Q4 old segment
    operating income, GOOGL 2019Q4 Google Network revenue. A rounding re-report (ISRG 2021
    services, $678.3M then $678.2M tagged to $0.1M) does not count.

245. **Google ad metrics: bridge an unreported Q4 visually** (Lue, 2026-12-20).
    On the Search and Network charts, a dashed segment connects Q3 to the following Q1
    for paid clicks, cost per click, impressions and cost per impression when Q4 is missing.
    The chart labels the trend as inferred. There is no Q4 point, tooltip value or input to
    growth calculations. Alphabet's 2021–2025 10-Ks give annual changes, not Q4 changes;
    the Q4 releases do not give the quarterly rates either. The connector makes the trend
    easier to follow without treating an annual rate as a quarterly one. Network revenue
    keeps its own dotted line. Other missing periods stay gaps.

246. **GOOGL 2025Q4 D&A stays blank; Qualtrim's EBITDA is a different definition** (Lue,
    2026-12-20: why is GOOGL's TTM EBITDA blank when Qualtrim shows one, and does the SEC
    filing have EBITDA?). Alphabet's FY2025 10-K tags no total D&A and no intangible
    amortization: the cash flow statement reports only "Depreciation of property and
    equipment" ($21,136M; 2025Q4 $6,040M after the nine months' $15,096M). The 2026 Q1 10-Q
    reclassified $1,283M of intangibles out of other non-current assets and began disclosing
    amortization expense: 2025Q1-Q3 $122M / $124M / $129M and 2026Q1-Q3 $178M / $367M /
    $375M; no 2025Q4 or FY2025 amortization was filed, so 2025Q4 D&A (depreciation +
    intangible amortization, decision 95) is blank and every TTM/annual window that includes
    2025Q4 has no EBITDA. Decision 214's GOOGL blank now runs through 2024 and 2025Q4
    (2025Q1-Q3 are filled from the 2026 10-Qs); not estimated. Qualtrim's EBITDA is not
    comparable: for 2026Q2 its $147,135M is net income $112,193M + income tax $26,560M +
    non-operating interest $1,278M + depreciation $7,104M, which includes the
    equity-security marks in other income and leaves out the $367M intangible amortization;
    the terminal's operating EBITDA for the quarter is $48,241M (operating income $40,770M
    + D&A $7,471M). Alphabet's 10-K/10-Q state no EBITDA (0 XBRL facts, 0 mentions in the
    2025 10-K and the archived
    filings); EBITDA is a non-GAAP measure computed from the filed inputs.

247. **GOOGL's EBITDA card names the missing quarter and offers a Build view** (Lue,
    2026-12-20: do 1+2 for Google only). The EBITDA definition is unchanged (operating
    income + D&A; decisions 16 and 95): nothing is estimated and amortization is never
    toggled off. For a company with `ebitda_build: true` (GOOGL only for now), the
    Financials EBITDA card (1) says `Not reported: 2025Q4 intangible amortization not filed`
    when blank, naming the latest quarter whose operating income is filed but a D&A part is
    not (read from the exported series, so it clears when a filing
    supplies the quarter; a held-back value is not a filing gap); and (2) adds an EBITDA /
    Build switch. Build is a table of each period's operating income, depreciation,
    intangible amortization and EBITDA (USD millions) from the same series, `—` where a
    part is missing and the total blank; the card notes EBITDA is blank where a part is not
    filed (latest 2025Q4 intangible amortization). Quarterly EBITDA for 2025Q1-Q3 and
    2026Q1-Q3 stays as it was.

248. **Scenario cases by id; CNSWF, SNPS, AMZN and TSM updated** (Lue, 2026-12-20). The
    Scenarios top row shows the cases with id `bear`, `base` and `bull`; any other case is
    an extra case (probability 0 unless the report weights it), shown under "Other cases".
    (1) **CNSWF** scenarios from Lue's Dec 15 report on normalized FCFA2S per share (a
    stated basis, as GFL's owner FCF and BN's DE): FY0 $100.1 [L, est], FY2031 $151 / $202 /
    $259, exit 20.5x, 25/50/25, AI erosion $127 as an extra case; closes decision 215 (4).
    The site gives 8.8 / 15.3 / 21.2% against the report's 8.7 / 15.2 / 21.1%: the engine's
    dividend is a share of each year's FCFA2S, the report holds $85M flat. (2) **SNPS** FY0
    is the filed FY2026 owner EPS $10.464 (the same metric as the earlier TTM $9.82), as of
    the 10-K date Dec 17 at $474.32 (45.3x); the FY2031 cases are unchanged; the buy zone is
    current again. (3) **AMZN** rebuilt from the Dec 12 report: bear AWS slows 2028 $12.98,
    base $17.31, bull MS path $19.49, 25/50/25; AWS leverage, capex at street, ads slower
    and AI-lab stress kept at their Dec 12 figures as extra cases; Leo capitalized dropped
    (not in the Dec 12 report). (4) **TSM** "Revenue by customer headquarters" gets decision
    245's dashed Q3-to-Q1 bridge on its six series (Q4 is never typed: the annual report uses
    other regions); no Q4 value or hover is drawn.

249. **BN's quarters are typed from the 6-K interim reports** (Lue, 2026-12-20: "I invest in
    BN and want all of its useful information"; extends decisions 116 and 118).
    `companies/BN/filed_quarters.yaml` holds Q1 and Q3 of 2023-2026 from each interim
    report's Exhibit 99.1, as first filed, and 2026 Q2 from the half-year 6-K
    (0001001085-26-000021), whose XBRL is not in SEC companyfacts; Q4 is the 40-F year less
    nine months (the builder). Common equity is typed at each quarter end (BN tags it only
    with a dimension, which companyfacts drops); Dec 31 equity comes from the next Q1
    report's comparative column. Debt is corporate borrowings only; non-recourse borrowings
    of managed entities are left out. Direct costs are not typed (BN's `CostOfSales` is a
    narrower line), so gross profit, operating income and EBITDA stay blank. Market cap uses
    diluted shares (Lue), the count BN's per-share figures use: 2,346.9M at 2026Q3, $97.0B
    at $41.35. Every quarter's diluted EPS rebuilds within $0.01; 0 check fails. DE per
    share stays BN's main measure on Operations (decision 116). FY2026 waits for the new
    parent's first annual filing.

250. **Phased research is committed, without personal data** (Lue, 2026-12-20).
    `companies/phase_research/` (39 files) is tracked. Removed from every report: Lue's
    weights, cost basis, account types, trades and lots, holdings snapshots, tax-lot notes,
    broker, employer, role and residence; the framework's edge and blind-spot step (Phase 1
    step 16; 17-18 renumbered) and every report's edge / blind-spot items; conflict
    disclosures, compliance flags and "public information only" reminders. Holding status
    and personal decision history are also removed, even without amounts or dates.
    Omit Apple references unless necessary for the research and directly supported by a
    cited official company source or a major newsroom's own factual reporting. Omit
    rumors regardless of outlet. Research scenarios and model calculations are unchanged.
    The unredacted originals remain in `portfolio/phase_research_originals/` (git-ignored).
    The phase-research skill records the rule and `tests/test_research_public.py` checks
    for common violations. Ruff excludes the folder (reports and one research script).

251. **Exclude-switch choices are remembered between visits** (Lue, 2026-12-20). The page
    keeps the active selection in the URL and in the browser's local storage. It does not
    store a separate selection per company. This replaces decision 56's "never saved".

252. **Feature exclusions that materially move reported P/E** (Lue, 2026-12-20). Feature a
    label when excluding it on its own changes reported TTM P/E by more than 5% at the
    latest close or on any trading date in the preceding five years. Use the basis
    available on each date and compare only positive, non-held EPS on both sides; rank
    by the largest absolute move. All other labels remain individually selectable in
    **More adjustments**, with a checked count. Do not change saved selections, combine
    adjustments automatically or remove covered companies. No-price exports omit the rank.

253. **Put chart explanations in title help and give wide tables room** (Lue,
    2026-12-20). Chart notes move from card footers into title help, also in expanded
    charts. Keep visible missing states, open YoY markers, CAGR asterisks and dashed gap
    connectors. Cards align by row. Return breakdown and Tripwires span the grid and
    scroll locally on narrow screens; tripwire readings display the source unit. Show
    the Piotroski reason instead of an empty table. Scenarios follow decision 248;
    the calculator starts from `base` by ID, or the first calculable case if absent.

254. **Name the per-share basis of CNSWF's scenarios** (2026-12-21; decision 248).
    Optional `presentation_basis` labels name the per-share measure and its matching
    multiple in Scenarios and the Technicals buy zone. CNSWF calls them normalized
    FCFA2S/share and price-to-FCFA2S. Other companies keep their existing labels.
    These fields do not change inputs, assumptions, or calculations.

255. **Put currency units on Financials chart ticks** (Lue, 2026-12-21). Match Operations:
    use dollar ticks with one scale per chart for totals (for example `$20B`), and
    dollar ticks for per-share amounts (for example `$2`). Remove the separate monetary
    axis titles. Leave percentages, shares and the EBITDA Build table in their own units.

256. **Fixed price depth, fixed growth slots, inline share ticks** (Lue, 2026-12-21).
    Daily prices start Jan 1 eleven years back for every company (`PRICE_HISTORY_YEARS`),
    not at the fundamentals start; a later listing starts at its first trade. Splits in that
    window go in company.yaml with their filing; spin-offs the feed books as splits go in
    `price_distributions` (accepted by the check, not adjusted: prices stay price-only).
    Every growth band keeps all its slots (1Y 2Y 3Y 5Y 10Y; Operations changes vs 1Y/3Y/5Y);
    a slot the data does not reach reads "—" with the reason as tooltip. Share-count axes
    tick inline like money (`4B`, `500M`) without an axis title.

257. **Overview YoY follows the chart rule** (Lue, 2026-12-21; extends 243). Overview
    revenue and earnings growth (Q, YoY) show the reported figure across a restatement or
    acquisition, marked "*", with the breaks named as on the Financials YoY line. "—" only
    when there is no year-earlier value above zero, with that reason. Gates, scores,
    tripwires and valuation medians keep decision 99.

258. **Same filing coverage for every SEC filer** (Lue, 2026-12-21). Earnings markers and
    Form 4s read the full EDGAR index, not only the recent block. Headcount is the figure the
    latest 10-K states, with its as-of date; blank with a reason when the 10-K gives no
    total or no date (never summed). News lists 6-K, 20-F and 40-F like 8-K; non-SEC filers
    show a reason. Site builds delete exports no longer in the manifest.

259. **One scenario case set, research-only weights, the close on as_of** (Lue, 2026-12-21;
    extends 248). Scenarios lead with Bear, Base, Bull by id on every view; other cases
    follow, collapsed, in file order. Headings read Bear / Base / Bull with the research's
    own name after it when different; "Central" is Base. A standard case the research does
    not give is a "Not in research" placeholder, never valued or weighted, and listed in 05.
    Probabilities come only from the research; with none the row reads "No probabilities in
    research". Unnamed research weights ("25/50/25") are read in Bear/Base/Bull order, and
    the source comment says so. `entry_price` is null (the Tiingo close on `as_of`) for
    every company, old quotes kept as comments; NFLX moves with its Phase 4 golden values
    re-based to that close (dated note), in the scenario refresh from the current reports.

260. **Operations in the reporting currency, scaled like Financials** (Lue, 2026-12-21).
    Every Operations chart for a company is in its reporting currency, never mixed. `core:`
    series for a foreign filer come from its quarters as built before translation to US$
    (`quarters_reported_currency`), never converted back with an exchange rate. The tab
    names the currency once. Financials stays in US$ (decision 109). A money axis picks one
    scale per chart from the values in range (decision 255); hovers and bands keep the
    exact unit in `kpis.yaml`.

261. **Chart ranges are remembered** (Lue, 2026-12-21). A range chosen on a card is kept per
    card, not per company, and remembered between visits in local storage, like the
    exclude switches (decision 251). Untouched cards open on 2Y; Technicals follows the same
    rule. When a company's data is shorter than the range, the card shows all of it and
    says how much ("2.8Y of data"). Replaces "per session" in decision 84.

262. **Fundamentals history from 2016 where the filings allow** (Lue, 2026-12-21).
    `history_start` 2016 for SNPS and CDNS, and for ASML (FY2016–22) and TSM (FY2016–20) as
    20-F years only. ASML FY2016–17 are as restated for ASC 606 in the 2018 20-F, the basis
    of every later year. Second XBRL tags fill ASML operating cash flow (FY2016) and
    dividends (FY2019 on), and TSM D&A from the expense notes (decision 122). The build keeps
    every exclusion listed for the same item and period. Not moved, each with its reason in
    05: MSFT, ISRG, AVGO (restatement or predecessor bases), BRK-B (decision 159), CEG, ROAD,
    BN, GFL, BAM (shorter or different listings) and the non-SEC filers.

263. **Skip empty chart starts and share capital-return range choices** (2026-12-21;
    extends 261–262). In Financials, Operations and Valuation, start at the first
    plotted period inside the selected range. Keep zero values, disclosure markers
    and later gaps; CAGR still reads the full history. Expanded charts follow the
    same rule. Operations capital-return charts share `capital_return`; migrate
    unambiguous saved choices. Use Financials for generic EPS, share-count and
    stock-compensation comparisons; keep Operations charts with distinct company KPIs.

264. **Rebase NFLX Phase 4 to the Dec 14 research rerun** (2026-12-21; implements 259).
    Use the Dec 11 Tiingo close and Treasury yield. Take starting and ending EPS
    and scenario weights from the rerun; keep the existing per-case exit choices
    and cap, so the weighted return is not the report's common-exit figure.
    Rebase only Phase 4 tests using independent return and discount calculations.
    Keep the FY31 haircut distinct from the FY26 stress and leave driver verification
    pending rather than fitting drivers to the published EPS.

265. **Use fixed cash dividends for the December TCEHY rerun** (2026-12-21;
    extends 111, 125 and 259). A scenario can state a flat annual dividend per
    share instead of an earnings payout. TCEHY uses its Dec 11 ADR close, the
    December report's core EPS and case weights, its 10.7x exit, and the report's
    exchange rate. Include held-flat stakes once in whole-ADR returns and price
    lines; subtract them from the quote only for the core P/E gate. The weighted
    result remains the mean of case IRRs, not an IRR on weighted cash flows.
    Leave legacy payout-model calculations unchanged.

266. **Show research cases that sit outside the weighted blend** (2026-12-21;
    extends 259). A report may explicitly exclude a visible case from its complete
    probability mix. Keep that case's probability blank and label the exclusion.
    A genuinely unknown standard-case probability still blocks the blend. META's
    December mix weights Base 50%, Bull 25%, and Plateau 25%, with Bear shown
    separately. Apply the approved 22x exit; retain the report's 20x comparison.

267. **Manual profile facts are a cited fallback, never an override** (2026-12-21).
    `company.yaml` `profile` may give ceo, hq, exchanges, industry, incorporated and
    headcount, each with source, url and as_of from an official document (annual report,
    20-F/40-F, IR release, exchange listing). Use one only where EDGAR submissions, Form 4
    titles or the filed headcount give nothing, and show it as [L] with its link. CNSWF,
    SAFRY and TCEHY file nothing on EDGAR and foreign filers had no Form 4s, so those rows
    were blank; a stale manual entry must not hide a filed value. Headcount from a 20-F or
    a 40-F's annual information form follows decision 258: the stated year-end total with
    its date, never an FTE, average, undated figure or sum.

268. **Form 4 plan purchases and the ADR basis** (2026-12-21). A code-P line whose own
    footnotes name the issuer's employee stock purchase plan stays as filed but is counted
    apart from open-market buys. An ADR issuer's ordinary-share lines are shown in ADR
    equivalents (`adr_ratio`), leaving the ADR premium visible. Extra issuer CIKs for
    Form 4s go in `form4_ciks` (BN after its re-domicile).

269. **Piotroski on the tests that apply** (Lue, 2026-12-21). When a test's input is
    absent from a company's filings in every year on file (no gross profit line, no
    current/non-current split, no long-term debt line), score the remaining tests as
    "N of M", never as a /9 score: `score` stays null and the partial score is a separate
    field. Basis breaks, missing years and one-off gaps stay unscored. CEG gross margin and
    BRK-B leverage stay n/a with no proxy.

270. **History from 2016 for restated or predecessor years** (2026-12-21; supersedes 88
    and 153 on the FY2016 start). `annual_only` builds a year from its annual figures when
    only the year was re-filed on the new basis (MSFT and ISRG FY2016, ASC 606), leaving
    its quarters empty. `fact_ciks` reads the companyfacts of the same reporting entity
    under another CIK (a predecessor or successor issuer: AVGO's Broadcom Limited, BN's
    Brookfield Corporation Ltd.), only in the company's own taxonomy, so a change of
    accounting basis never mixes in; where both file a period, the later filing wins.
    `eps_rebuild` honours `fact_exclusions`. BN's Dec 2022 distribution of 25% of the asset
    manager is a basis break (Lue). CEG keeps its 2023 start (decision 146; Lue).

271. **Insider names shown first-last; identity by owner CIK** (2026-12-21). Form 4 owner
    names show as "First Middle Last": all-capitals names in title case, mixed case as
    filed, suffixes last, surname particles kept with the surname; companies and funds as
    filed. The filed name stays as `insider_filed`. Names the rule cannot order come from
    company.yaml `insider_names` by owner CIK, with a source. A single-owner line is keyed
    by owner CIK, so one person filing under two spellings counts once. Headcount dates
    that are a day show in ISO with the filing's words kept; a phrase that is not a day is
    never given one. An empty insider list says why (BAM: every Form 4 in its index is BAM
    as an owner of another issuer).

272. **A 6-K earnings release is read from its own words** (Lue, 2026-12-21; extends 258).
    Each 6-K in the price window is classified from its main document (lowest EX-99 by the
    SGML header, else the 6-K after its cover signature). It is a release when the headline
    names the registrant, a reports/announces verb, a results metric and a period, or the
    lead says it published results for a period. Notices, monthly revenue, meetings,
    investor days, interim statements, conversions and other entities' results are not;
    the subject must match the registrant's name at filing time. The quarter is the one
    the words name (annual = Q4), ended 1-120 days before filing; the first release per
    quarter is kept. The date is the release's dateline when 0-7 days before filing, else
    the filing date. A quarter with no recognised release stays missing.

273. **One return basis at today's price** (2026-12-21; extends 125 and 265). With
    held-flat stakes or a fixed cash dividend, the Scenarios breakdown total and the
    hold/trim/sell status are the whole-share cash-flow return the tiles show: stakes once
    in the exit, price not reduced. A payout model without stakes keeps the framework total
    (growth x multiple effect + trailing yield). The gate keeps price less stakes. Cases
    without an exit read "No exit (stress reference)".

274. **December scenario refresh choices** (Lue, 2026-12-21; applies 259). BRK-B on the
    report's ex-stakes basis ($21.88 FY26, $145 stakes, 19x; the consolidated cross-check
    retired). SAFRY: "Aftermarket normalizes" in the Bear slot, 25x kept with 20x as the
    comparison, Dec 10 close. BN and BAM: "Management-like" in the Bull slot; BN keeps an
    unweighted ex-carry case at 17.1x. CEG: Political bear in the Bear slot, no Bull. MA, V
    and SPGI start from the reports' owner EPS (adjusted less SBC), not decision 100's
    basis, so FY0 and FY31 share one basis; SPGI's $4.15 dividend is FY27. MSFT adopts the
    Dec 15 proposal (22.8x, no weights, flat $3.92). SNPS keeps decision 248's anchor with
    the Dec 13 cases. GFL uses the central $5.19 stakes for every case. The engine's
    pre-tax payout dividends stay for all companies; reports that tax and separately grow
    dividends (BAM most) read lower.

275. **Home page: research groups as tiles, ranked by expected return** (Lue, 2026-12-21).
    With no company in the address the site opens on the home page, chosen from three
    mockups (design B, simplified). Sections are Lue's research groups, set per company as
    `research_group` (the `companies/phase_research/Group-*` folder holding its report);
    tiles inside a group are sorted by the scenario-weighted expected return at today's
    close, or the base case labelled "Base only" when the research gives no probabilities.
    The heading says "expected return at today's price", never "undervalued". One 15%
    hurdle line (every `target_return` is 0.15 today). A tile shows price, day change,
    return, status and the bear/base/bull bar; badges only for "In buy zone" and research
    over 60 days old; the rest is in the tooltip. The page reads only `data/summary.js`,
    built from the exported payloads. The next-print date is kept on the hosted copy
    although it sits in the private position block: it is an estimate from public filings.

276. **Home compares weighted returns at the latest close only** (Lue, 2026-12-21;
    supersedes the return display in 275). No research-price switch or base-case
    fallback. A company without a weighted return stays visible with an em dash and
    the existing data note when available. Missing values sort after numeric returns
    within each group and do not count toward the 15% hurdle. The research date and
    scenario cases remain available for context; Company Scenarios is unchanged.

277. **Home compares Base with Base in six groups** (Lue, 2026-12-22; supersedes
    276 and the Home grouping in 275). Use the Base case's annual return at the
    latest close for every headline, sort and 15% comparison. Label the measure
    once, not with individual "Base only" badges. No Base return means a dash,
    sorted last, never a substitute from another case or a weighted return.
    Research probabilities remain available on Scenarios where documented; they
    are not required. Home groups are for navigation, independent of the eight
    research folders and the correlation groups.

278. **META adopts the Dec 22 r2 installed-mix cases without weights** (Lue,
    2026-12-22). Use the revision's Bear, Base and Bull FY2031 owner EPS from
    the installed server/building mix illustration, not a claim about future
    purchases. The old Plateau case and probabilities do not transfer. Keep the
    common 22× exit, $2.10 annual cash dividend and no separate stakes, with
    Dec 21 as the price of record. The terminal uses the FY26E–31 endpoints;
    the research's annual investment and replacement schedules, FY27-based gate
    and separate capped valuation remain in the report.

279. **MSFT adopts the Dec 22 cases at the common 22×** (Lue, 2026-12-22; supersedes
    the MSFT part of 274). Bear, Base and Bull calendar-2031 owner EPS come from the
    Dec 22 model, unweighted, with a flat $3.92 dividend and Dec 21 as the price of
    record. The $18.51 trailing anchor is unchanged. Base no longer assumes margins
    before depreciation expand every year; only Bull does. The exit is fixed at 22×,
    not the Dec 15 research-date multiple of 22.8×, so MSFT and META compare on one
    exit multiple and the same Bear/Base/Bull AI backdrop. The history and slowdown
    caps are off, as for META.

280. **GOOGL adopts the Dec 22 cases at 22×** (Lue, 2026-12-23; supersedes 107). Bear,
    Base and Bull 2031 owner EPS come from the Dec 22 model, unweighted, with a flat $0.88
    dividend, no stakes and Dec 21 as the price of record, on the same AI backdrop as META
    (278) and MSFT (279). The $10.82 trailing anchor is unchanged. The old Base held
    operating margin near 32% while spending rose; the new one lets depreciation follow
    spending. The Nov 22 consensus-path and video-risk cases do not transfer, because they
    were solved on the old spending; they remain in that report.

281. **SPGI exits at 25×** (Lue, 2026-12-23). A higher
    exit for a lasting moat is not double counting, because the five-year EPS path ends in
    2031 and the moat does not. 25× stays the ceiling for every company, and a historical
    median or today's multiple can only lower it. SPGI's 22× was the short-history default,
    not a view on its moat, and MA and V already use 25×. EPS, dividends and probabilities
    are unchanged. The 20× cap still applies if the trend tripwire is met.

282. **MSFT exits at 25×; GOOGL and META stay at 22×** (Lue, 2026-12-23; supersedes the
    22× exit in 279). MSFT's multiple on Dec 21 was 24.8×; 25× is that rounded, since the
    forecast is far less precise than the difference. GOOGL and META stay lower because of
    2031 earnings quality, not moat: in Base, free cash flow after stock pay is 35% and 18%
    of owner earnings (MSFT 79%) and EPS grows 1.7% and 0.1% that year. Raise them if
    spending slows or cash flow catches up with earnings.

283. **Case stories and signals live in the four hyperscaler reports** (Lue, 2026-12-23).
    Each current report carries the Bear, Base and Bull story, five or six measurable
    signals and a dated reading log. Growth lines are midpoints between the case paths;
    margin lines run from today's average to what recent new sales earned; existing
    tripwires are reused, not duplicated. Every earnings report adds a log row, and a case
    counts as more likely when most rows agree two quarters running. No probabilities.
    Lines move only before the data they judge.

284. **MSFT, GOOGL, AMZN and META share one set of cases** (Lue, 2026-12-23; replaces the
    cases in 278, 279 and 280). Bear: margins before depreciation 5% lower everywhere, the
    planned build through 2028, then spending cut 20% a year. Base: new sales earn halfway
    between today's average margin and the two-year margin on new sales, spending roughly
    flat. Bull: new sales earn the full two-year margin, spending rises. Each company adds
    one risk in Bear and one gain in Bull (OpenAI; Search and TPU; AI labs and robots; the
    New Mexico penalty, AI products and Reality Labs). Asset lives, mix and tax no longer
    differ by case. The rule lowers META's Base, because its recent margin is below its
    average. Exits: MSFT and AMZN 25×, GOOGL and META 22×; AMZN joins at 25× because it
    still grows 9% in 2031 and earns 12% on new investment. AMZN's Dec 12 test cases and
    25/50/25 weights are dropped, as GOOGL's were in 280: they rest on the old spending.

285. **TCEHY uses the shared hyperscaler rules** (Lue, 2026-12-23: "yes lets do bear base
    bull case"; replaces the four Dec 14 cases and their weights). Same Bear, Base and Bull
    rules as 284. Its loss on new AI products is a separate line held flat at RMB60B a year
    before depreciation, as Reality Labs is for META; it ends by 2031 in Bull. Bear's own
    risk is AI agents taking ads from WeChat, which absorbs the Erosion case. Depreciation
    follows spending, and surplus cash buys shares, as in the MSFT model. A US ban is in no
    case: Lue treats it as position sizing. Exit 10.5×, today's core multiple rounded.
    Stakes stay credited after haircuts (125), because that multiple excludes them.

286. **A low price cannot push a strong moat's exit below 15×, and cases can exit at
    different multiples** (Lue, 2026-12-23; replaces 285's single 10.5× exit and relaxes the
    framework's §7.4 for strong moats). The stock's own median can still set a lower exit
    and 25× stays the ceiling. Bear gets no lift: it exits at today's multiple if that is
    below 15×, because investors do not pay more when the bad story is happening. TCEHY Base
    and Bull exit at 15× (median since May 2023 20.4×, 2026 median 14.8×), Bear at 10.5×.
    About half of TCEHY's Base return is that higher multiple, so the report shows the 10.5×
    result beside it. INTC's 13× comes from its own history and does not change.

287. **MSFT, GOOGL, AMZN and META exit at 20× in Bear and 25× in Bull** (Lue, 2026-12-23;
    extends 286 and replaces 284's one multiple per company). 20× is the framework's cap for
    slowing companies and 25× its ceiling. Base stays: MSFT and AMZN 25×, GOOGL and META 22×.
    Forecasts do not change. Bear falls 2 to 4 points a year; GOOGL and META Bull rise about
    3. The 2022 lows (GOOGL 16.1×, META 7.4×) are in the shared report as a warning, not used:
    a brief panic is not a five-year exit.

288. **Home's case bar uses colour, not marks, for 0% and 15%** (Lue, 2026-12-23). The bar runs
    from Bear to Bull with one line for Base; it is red below 0%, gray to 15% and green above,
    over a faint −30% to +30% scale. The Bear and Bull returns sit under its ends without
    names (the page's top line says which is which), and the big number carries one small
    word, Base. The two dots and the 0% and 15% lines are gone. If a case is missing, the bar
    covers the others (CEG has no Bull).

289. **TSM follows the hyperscalers' spending and exits at 15×, 20× and 25×** (Lue,
    2026-12-23; replaces the Nov 24 cases, their 25/50/25 weights and the single 20× exit).
    Rules for the other chip companies too: AI sales follow the four's yearly spending in
    each case (284), other AI buyers grow at the same pace, and margins are set before
    depreciation, which then follows the company's own spending. TSM's part of each dollar
    the four spend is flat in Bear, up 7.5% a year in Base and 10% in Bull (reported price
    rises are 5–10%). Base is the best guess, with no haircut: caution belongs in Bear (Lue:
    "should that be bear's job?"). Lue chose 25× for Bull, above TSM's own 21.4× median,
    which 286 would have used as the limit. Taiwan is in no case; it is position sizing.

290. **AVGO: AI sales jump in 2028, then hold; exits 15×, 20× and 25×** (Lue, 2026-12-23;
    replaces the Dec 13 cases, their 25/50/25 weights, the guide-miss path and the single 22×
    exit). AI sales are a share of the four's yearly spending (284, 289): 21% from 2028 in Base,
    falling to 14% by 2031 in Bear and rising to 25% in Bull. Base's 2028 is close to
    management's $230B, because binding purchase commitments ($96.5B for fiscal 2028) back it;
    Lue confirmed holding it flat after that. Bear pays out half of the $72B of lease
    guarantees. Spare cash buys shares, as for TCEHY (285). 20× is near AVGO's median before the
    AI boom.

291. **Each chip company's exit follows its own normal multiple and its moat** (Lue, 2026-12-23:
    "i agree with this dynamic kind of moat"; replaces the 15×, 20× and 25× in 289 and 290).
    Start from the multiple the company normally trades at, cap it at 25×, then adjust for the
    moat. Bear falls most where its own story breaks the moat.

    | | Bear | Base | Bull | Why |
    |---|---:|---:|---:|---|
    | ASML | 20× | 25× | 25× | Monopoly; Bear is a downturn. Not below 22× since 2017 |
    | TSM | 18× | 22× | 25× | Own median 21.4× |
    | SNPS, CDNS | 15× | 25× | 25× | Bear is AI breaking the moat |
    | AVGO | 12× | 18× | 22× | Customers can take chip work in-house |
    | QCOM | 12× | 17× | 20× | Own median 17–19× |
    | INTC | $20 a share | 13× | 17× | Own median 12.2× in good years; Bear loses money |

    ASML, SNPS, CDNS, QCOM and INTC move to the shared rules of 289, which drops their older
    cases, their weights and QCOM's fourth case. A case that ends in a loss has no P/E, so
    `exit_price` in `scenarios.yaml` states its value a share instead; Intel's is 0.9× book. SNPS
    and CDNS both pay 21% tax. ASML's 2026 EPS is $44.67, not $44.15: GAAP already counts stock
    pay. Cash and debt count only through interest. The China export bill is in no case until it
    is signed.

292. **MA, V and SPGI get a real Bear and count the costs they leave out** (approved by Lue,
    2026-12-23; replaces the Dec 13 cases, their 25/50/25 weights and, for Bear, the 25× exit of
    281). Exits are 20×, 25× and 25×.
    - **2026 EPS:** stock pay is no longer deducted twice. Legal, layoff and similar costs come
      back every year, so a normal year of them counts: 3% of adjusted profit at MA, 1% of
      sales at V (before tax) and 1.2% of sales at SPGI (before tax). Visa's US merchant case
      stays out, because class B holders pay for it. This gives $19.85, $13.09 and $17.36. The
      terminal's own owner EPS is unchanged.
    - **MA and V share one Bear:** the same rebate and AI-agent hits, a margin about 4 points
      lower and cash at 90% of profit. A US card-routing law costs MA 4 points of growth and V 5.
      It is unsigned and still in Bear, unlike the China chip bill (291), because it keeps
      coming back and hits the core US business directly.
    - **SPGI's Bear follows the hyperscalers' Bear** (284): borrowing and markets fall together in
      2029.
    - **The old conditional 20× caps become signals:** SPGI's for Q4 organic growth below 7.1%, and
      Visa's for slower growth in both Q1 and Q2 of fiscal 2027. Base already assumes slower
      growth, so a cap would count the same caution twice.

293. **Exits follow growth, and six companies get new cases** (approved by Lue, 2026-12-23;
    replaces the older cases of NFLX, CNSWF, AAPL, ISRG and AXON with their weights and extra
    cases, and MA's numbers in 292).
    - **Growth sets the highest exit; a weaker moat can lower it.** It is read at the end of the
      forecast: 22× when EPS grows about 10%, 25× from about 13–15%. 30× needs EPS and sales both
      growing 20% or more, with a long record of it (Lue: "if a company can grow consistently
      20%, we can give 30x"). Sales must qualify too, because margins catching up can lift profit
      for only a few years. This replaces the hard 25× cap of 291.
    - **SPGI's Base stays at 25×** though its EPS grows about 11% (Lue's choice).

    | | Bear | Base | Bull | Why |
    |---|---:|---:|---:|---|
    | NFLX | 15× | 20× | 25× | Viewing barely grows |
    | CNSWF | 12× | 20× | 25× | Growth must be bought, at falling returns; Bear is AI breaking the moat |
    | AAPL | 18× | 22× | 25× | Base EPS grows just under 10% |
    | ISRG | 18× | 25× | 25× | Bear is rivals breaking the near-monopoly |
    | AXON | 18× | 25× | 25× | Bull's sales grow 18% in 2031, short of 20% |
    | MA | 20× | 25× | 25× | As in 292 |

    - AXON's investment stakes are not credited, as at the hyperscalers. CNSWF's AI case is now
      its Bear. AAPL's court losses are a stress test, because they are separate from an iPhone
      slump. MA is built line by line, with no currency move in any case, as at V. Its Bear
      margin now comes from its cost lines and falls about 2.6 points, not the 4 of 292.
    - **A growth check, for AXON only for now:** its P/E on mature margins and a ten-year return,
      shown in the report beside the cases. It never makes a stock a buy by itself.

294. **A steady record can lift an exit; WM and GFL get new cases** (approved by Lue, 2026-12-23;
    replaces the older cases of WM and GFL, with GFL's weights).
    - **Growth still sets the starting exit (293). A proven steady record can lift it** to the
      company's own long-run normal multiple, never above 25×. Lue: the market pays high multiples
      for predictable earnings. Profit must have held up in 2008-09, 2020 and 2022. Bear always
      exits below Base.
    - **WM exits at 18/25/25×.** Its Base EPS grows only about 8% a year, but operating profit
      before unusual items fell just 8.5% in 2009 and 6% in 2020. Bear repeats WM's own 2008-11
      volumes and prices; its multiple averaged about 14-19× in 2007-12, so 18×, not the brief
      19.9× low of 2020.
    - **GFL exits at 18/25/25× owner cash,** after all capital spending, stock pay, the CEO's cash
      pay, deal costs and lease payments. WM's 25× EPS is about 27× its cash, so GFL still gets a
      discount for debt and less predictable results. Bear is WM's slump, plus weak oil, dearer
      refinancing and no deals.
    - **Side stakes count only when their profits are not in the earnings valued,** at a lower value
      in Bear. GFL: C$1.3B / C$2.6B / C$3.2B. A case may carry its own stake value; 125 allowed
      one for all cases.
    - **GFL's starting figure on the site is 2027,** SECURE's first full year, as in 145. 2026 owner
      cash is about US$0.53 a share and would make growth look far too high.

295. **Six rules that anchor every case** (approved by Lue, 2026-12-24). Vulcan's draft Bear moved
    from −34% to −24% to −15% a year in one day with no new fact, because nothing fixed how bad a
    Bear should be. The rules bind all companies, old and new:
    1. **Base sets the buy price.** Bear only informs how much to own, or whether to own it.
    2. **Every Bear has the same severity:** a serious but ordinary setback, sized on the company's
       own past downturns, or on close peers when its record is too short.
    3. **The worst period on record is a separate stress test,** such as a full repeat of 2008-11.
    4. **No forecast ends at the bottom of a slump.** It shows some recovery by the exit year or
       explains why the damage is permanent.
    5. **Numbers change for three reasons only:** a new fact, a proven error, or a rule change
       applied to every company. A question makes us check the evidence, not move the number.
    6. **Every change is logged** with its reason and the figures before and after.

    The check, fixed before any result was seen (no case changes during it):
    - **Measure:** peak-to-trough fall in yearly operating profit before unusual items, the same
      measure in the filed record and the model. A model's peak includes 2026.
    - **A downturn** is a fall of 5% or more. The worst one is the stress test; the ordinary size is
      the median of the others. With fewer than two downturns, use the closest peers and say so.
    - **Growth companies** that never had one are compared on their slowest filed growth instead.
    - **A Bear is flagged** when its fall is as large as the worst on record or smaller than the
      ordinary size, when 2031 is its lowest year without a reason for lasting damage, or when it
      joins problems that need not happen together. A lasting loss of moat may go beyond the
      ordinary size if the report says so and gives evidence.
    - WM and GFL (294) are included. The MLM, VMC and ROAD drafts wait for the result.

296. **What a Bear is, and the fix after the check in 295** (approved by Lue, 2026-12-24). Four of 25
    Bears passed clearly (NFLX, SPGI, AAPL, WM). Thirteen ended at the bottom, eleven joined
    unrelated problems, eight were too harsh and five too mild. Items 2 and 3 were worded after the
    results were seen.
    1. **Bear is normal bad times:** an ordinary recession or a 2022-style rise in rates, or the
       company losing its edge where evidence supports it. Crashes such as 2000, 2008 or a
       depression are not modelled as returns; Lue's hedge for them is cash, an emergency fund and
       no margin.
    2. **Size:** the profit fall sits between the company's ordinary and worst downturns. With fewer
       than two useful downturns, growth slows to about its slowest filed years instead.
    3. **Recovery:** profit is recovering by 2031 at a pace the company or its peers managed before,
       unless evidence supports lasting damage.
    4. **One story:** unrelated problems become separate stress tests.
    5. **Rates count once:** the lower Bear exit is the effect on multiples; debt coming due is also
       refinanced at higher rates.
    6. **Survival check:** beside the cases, say whether the company could get through its worst
       downturn on record without selling shares or breaking loan terms. It has no return.
    7. MLM, VMC, ROAD, WM and GFL share one recession, about half of 2008-11, from 2028. Then chips,
       the large AI spenders and the rest. Lue sees old and new figures before each is published.

297. **Vulcan's settings** (approved by Lue, 2026-12-24).
    1. None of its amortization ($89.0M in FY2025) is added back: most is purchased mining rights,
       which are used up like depletion, and no filing splits the yearly expense. `owner_eps_full`
       stays blank and `owner_eps` is the measure.
    2. MLM, ROAD and VMC form one correlation group, `us-construction`: one construction slump hits
       all three, so they count together when sizing.
    3. VMC is Tier 2.

298. **Recession Bears for MLM, VMC, ROAD, WM and GFL** (approved by Lue, 2026-12-24; replaces item 7
    of 296 for WM and GFL).
    1. MLM, VMC and ROAD: about half of 2008-11 from 2028, recovering by 2031. Exits 18x, 18x, 15x.
       Their Base and Bull are approved too, with MLM's 2026 EPS at $16.05 (permits and quarry
       rights stay a cost, as for VMC).
    2. WM and GFL: all of 2008-11. Half of it cuts WM's profit 4.4%, less than its ordinary 7.0%
       fall; 2008-11 was that ordinary downturn, and 2000-03 its worst. GFL takes half of the oil
       slump at SECURE; the full one is a stress test. Item 2 of 296 (size) outranks one shared size.
    3. Debt coming due is refinanced at higher rates in every Bear.
    4. Bear, Dec 22 close, before and after: MLM -27.6 to -12.0% a year, VMC -34.5 to -13.8%, ROAD
       -48.1 to -18.0% (drafts, never published); WM -8.9 to -9.2%, GFL -18.8 to -17.4%.
    5. Survival of a full 2008-11: WM and GFL yes; ROAD doubtful (4.07x debt to EBITDA against a
       4.00x limit as $699M falls due); MLM no ($1.5B short in 2029); VMC no on its own tons (5.9x
       against 3.50x), though it holds at 3.2x on MLM's. "No" means selling shares or lender relief.

299. **The seven chip companies share one ordinary downturn in Bear** (approved by Lue, 2026-12-24;
    replaces the Bears of 289 to 291). Base and Bull do not change.
    1. The four large cloud companies spend as published to 2028, cut 20% in 2029, stay flat in 2030
       and add 10% in 2031. Their filed cuts were 1% (2015), 7% (2023) and 27% (2008-09, without
       META).
    2. Bear exits: AVGO 12x to 15x, SNPS and CDNS 15x to 18x. The old ones assumed customers
       designing their own chips, or AI replacing engineers' work. Those are now separate stress
       tests and keep the lower exits. TSM 18x, ASML 20x, QCOM 12x and INTC $20 a share stay.
    3. Bear, Dec 22 close, before and after: TSM -8.9 to -4.3% a year, ASML -12.8 to -9.2%, AVGO
       -15.1 to -2.7%, QCOM -20.4 to -20.5%, INTC -18.9 to -18.9%, SNPS -15.7 to -9.5%, CDNS -21.1
       to -12.9%. Lue was first shown -2.1, -9.3 and -12.7% for AVGO, SNPS and CDNS: those still
       bought back shares on the way to the old exit. The approved exits now drive both (a proven
       error, rule 5 of 295).
    4. Two exceptions to the size rule: QCOM falls 62% against a worst of 50%, because losing a
       customer worth 22% of sales [filed] comes before the downturn; INTC falls 32% before
       depreciation against an ordinary 37%, but its Bear is valued on book.
    5. Survival: TSM, ASML, QCOM and SNPS yes; AVGO, INTC and CDNS probably. ASML was first shown
       to Lue as probably, from EUR 8.5B of cash that no filing supports; the filed cash and
       short-term investments are EUR 12.7B (a proven error, rule 5 of 295). It was tested on
       2008-09, not on 2000-01, its worst (EUR 542M profit to a EUR 546M loss), which does not scale
       to today's company. INTC's answer needs factory spending near $14B a year.

300. **Ordinary-downturn Bears for MSFT, GOOGL, AMZN, META and TCEHY** (approved by Lue, 2026-12-24;
    replaces the Bears of 284 to 287). Base and Bull do not change.
    1. The four spend as in 299: $1,035B, $1,010B, $808B, $808B and $888.8B in 2027-31. Ads, cloud,
       shopping and games slow and recover at each company's own filed pace, for or against the
       return. TCEHY cuts on its own record (RMB 260/185.8/100.2/132.9/185.8B). GOOGL keeps its
       $3.1B a year of fines and META its $18.5B Reality Labs loss.
    2. Exits stay 20x, and 10.5x for TCEHY.
    3. Bear, Dec 22 close, before and after: MSFT -4.9 to -3.2% a year, GOOGL -11.3 to -3.9%, AMZN
       -19.9 to -15.2%, META -13.5 to -19.7%, TCEHY -2.7 to +2.2%.
       (TCEHY corrected Dec 25, 2026: the share count starts from 9.15B, not 9.20B. Bear -2.6 to +2.3%, Base 12.2%, Bull 24.2%.)
    4. Size exceptions: MSFT, GOOGL, META and TCEHY fall more than their worst year on record
       because depreciation on what is already built keeps rising. At a constant depreciation share
       the falls are 8 to 19%. META's profit is 55% above its low in 2031 but slips 5% that year.
    5. Search and AI agents, the TPU, OpenAI and AI-lab orders, and META's $25B New Mexico penalty
       are separate stress tests.
    6. Survival: MSFT and AMZN yes; GOOGL and TCEHY probably; META unverified until its FY2026
       10-K gives yearly dates for $287B of commitments.
    7. SPGI's Bear uses the same spending path: 2031 EPS $19.88 to $20.06, -2.2 to -2.0%.

301. **Ordinary-recession Bears for MA, V, CNSWF, ISRG and AXON** (approved by Lue, 2026-12-24;
    replaces the Bears of 292 and 293). Base and Bull do not change.
    1. 2027 and 2028 are as in Base, the recession is 2029, then growth returns to Base's pace.
       MA and V share it. Routing law, rebates, AI agents, AI replacing software, rivals abroad
       and lost products are separate stress tests, at the old exits where they break the moat.
    2. Bear exits: MA and V 20x; ISRG and AXON 18x to 20x, the level of the other strong companies
       in an ordinary downturn; CNSWF 12x to 15x, below its own low of 18.2x (set in 2026 without a
       recession) and above two similar companies at 10 to 11x. Lue saw the draft's higher exits
       (22x, 22x, 18x); the lead lowered them after seeing the draft returns. One exit drives both
       the value and the buyback prices.
    3. Bear, Dec 22 close, before and after: MA -2.8 to +0.9% a year, V -3.2 to +1.1%, CNSWF -3.5
       to +6.1%, ISRG -16.9 to -8.0%, AXON -25.9 to -17.4%.
    4. Size: MA, V and CNSWF never shrink in Bear but grow more slowly than in almost any filed year.
       ISRG falls 17.3% against an ordinary 17.7%.
    5. Survival: MA, V, SPGI, CNSWF, ISRG and AAPL yes; NFLX probably; AXON doubtful, about $0.5B
       short when its 2031 convertible falls due unless it borrows again.

302. **Ordinary-downturn Bears for BAM, BN, CEG, BRK-B and SAFRY, and BAM's dividend** (approved by
    Lue, 2026-12-24). Only the Bears were rebuilt. Base and Bull still come from the December 13 and
    14 research, which predates the shared rules of 283 to 294, and have not been revisited; CEG has
    no Bull.
    1. 2027 and 2028 are as in Base, the bad year is 2029, then growth returns to Base's pace. BAM
       and BN share one 2022-style rate rise, and BAM's Bear flows into BN's. CEG has weak power
       prices and a year without growth, BRK-B a recession with lower bill rates, SAFRY fewer
       flights. Political caps, credit losses, the succession and slower parts growth are separate
       stress tests.
    2. Bear exits: BAM 22x to 20x, BN 15.3x to 14x, CEG 19.2x to 18x, BRK-B 19x to 17x (plus $145 of
       stakes), SAFRY 25x to 20x. The draft kept Base's exits, against 296 item 5. The lead used the
       re-rating test multiple already in each scenarios.yaml. SAFRY keeps 25x in Base.
    3. Proven error (rule 5 of 295): the site paid 113.6% of BAM's owner EPS every year, while its
       research has $2.19, $2.39, $2.60, $2.84 and $3.09. Base goes from 12.7 to 12.1% and Bull from
       16.0 to 15.0%, Dec 22 close. Bear pays out no more than it earns. (Lue was shown 14.9%: the
       lead's check used $51.40 instead of the $51.29 close. No assumption changed.)
    4. Bear, Dec 22 close, before and after: BAM 5.2 to 7.9% a year, BN 2.6 to 4.6%, CEG 3.5 to 0.8%,
       BRK-B 1.4 to -0.8%, SAFRY 6.8 to 0.2%.
    5. Survival: BRK-B yes; BN probably; BAM probably, if it cuts its dividend by about a third; CEG
       probably, but only by using its whole credit line, and short by $3.2B if its debt is cut to
       junk; SAFRY probably. SAFRY's Bear is sized on GE's engine business and its 56% profit fall
       in 2020 comes from a copy of its 2020 report.

303. **Period charts no longer label deals** (Lue, 2026-12-24: "can we get rid of them?"; narrows the
    labels of 99 and 243). Names such as "Houston sale" and "Calif. sale" and their dashed lines are
    gone from the Financials charts of every company. Growth across a deal stays marked by the open
    YoY points and the starred CAGRs, and the card's notes name the deals and dates. Restatement
    labels stay, because there the figures themselves change; so do the date charts on Valuation.

304. **GE and Safran share one set of cases** (approved by Lue, 2026-12-24; replaces Safran's Bear of
    302 and its December 13 Base and Bull; GE is new and is published once its page exists).
    1. They own CFM half each, so CFM56 visits, retirements and prices and LEAP growth are the same
       in both. Bear is an ordinary airline downturn in 2029: segment profit falls 9.9%, the average
       of GE's engine business in 2002 and 2010. Base has LEAP taking over as CFM56 fades. Bull has
       CFM56 visits holding until 2030.
    2. Exits 20/25/25x for both. Base at 25x is Lue's choice and an exception to 293, whose growth
       rule gives 22x (2031 EPS grows about 12% at GE and 10% at Safran). Reason: beside the
       technology, certification and safety rules mean that changing an engine can take decades.
    3. Safran's cash: the December 13 model left EUR 19.7B idle in 2031 and the first draft spent it
       all on shares. Its record is 30% of free cash flow on buybacks in 2015-25, so that is used
       after 2028. The rest stays as cash and counts only through interest, as at the chip companies.
       Counting it in full would add 0.6 points; not done, because part of it is needed (hedge
       deposits reached EUR 4.2B in 2022, customers have prepaid EUR 21B) and deals often take it.
    4. Return a year, Bear / Base / Bull, Dec 22 close: SAFRY 1.6 / 12.1 / 15.5%; GE -7.2 / 3.4 /
       7.6%. With the $570M Triumph gear deal of December 22 SAFRY is 1.7 / 12.1 / 15.6%.
    5. Survival of another 2020: both probably, by pausing the dividend.
    6. Price rules on parts, a fleet-wide LEAP fault, losing the next narrowbody engine, GE's
       insurance and Polish bank calls and Safran's hedge reset and surtax are separate stress tests.

305. **CPKC gets its first cases under the shared rules** (approved by Lue, 2026-12-24; replaces the
    December 12 research cases).
    1. Bear is an ordinary freight recession in 2029: 60% of each line's 2009 fall, so profit falls
       17.6%, between CP's ordinary fall (13.5%) and its worst (22.5%). Base has about 3% more freight
       and 2% more price a year. Bull has the trade rules settled and the Canada-Mexico route filling.
    2. Exits 18/25/25x. Base at 25x is Lue's choice and an exception to 293, whose growth rule gives
       22x (2031 EPS grows about 10%). Reason: a new Class I railroad is close to impossible to build
       or buy. MLM and VMC, also hard to copy, stay at 22x. The report shows the 22x return beside it.
    3. Bull's costs before fuel rise 2.5% a year at flat volume, not the draft's 1.5%: prices that rise
       3% a year go with dearer wages and materials. Its operating ratio ends at 53.1, not 51.6; the
       best quarter since 2021 was 55.3.
    4. Return a year, Bear / Base / Bull, Dec 24 close ($93.21): -0.9 / 9.9 / 15.7%. Base at 22x: 7.4%.
    5. EPS is CP's core EPS: KCS purchase accounting and UP-NS advocacy are out, the pension credit is in.
    6. Survival of 2007-09 again: probably, with the credit line or a dividend pause.
    7. The UP-NS merger, the end of the trade pact, CN and UP taking the Canada-Mexico route, and a full
       2009 are separate stress tests.

306. **Berkshire is valued in two parts, and gets three new cases** (approved by Lue, 2026-12-24;
    replaces its Bear of 302 and its December 14 Base and Bull).
    1. The operating businesses (railroad, utilities, factories, services, shops, underwriting) get a
       multiple. Cash, bonds and shares are added at market value, after 21% tax on share gains and
       less the parent's own debt. Interest, dividends and the Kraft Heinz and Occidental profit share
       leave EPS, so nothing counts twice.
    2. Reason: about half the price is investments. The old way put 19x on interest, which valued a
       dollar of cash at about 51 cents at Base's 2031 bill rate, and counted some holdings twice.
       Other companies' spare cash still counts only through interest (289, 304): theirs is small
       beside the business or partly needed. This is an exception for Berkshire, not a new rule.
    3. Bear: an ordinary 2029 recession, lower bill rates, and owned shares fall 25%. Base: a normal
       insurance year and $27B a year on deals and buybacks. Bull: the railroad closes its cost gap
       and larger deals put the cash to work.
    4. Exits on the businesses 15/19/22x. 19x is the growth rule's answer at 7% EPS growth. Bear moves
       from 17x to 15x because 17x was set for profit that included interest.
    5. Return a year, Bear / Base / Bull, Dec 24 close ($587.84): 1.9 / 6.3 / 10.9%; 15% prices $321, $396
       and $490. The report shows two checks beside them: 17x, and cash at 70 cents a dollar.
    6. Survival of 2008-09 again: yes.

307. **Constellation gets three new cases, its first Bull among them** (approved by Lue, 2026-12-24;
    replaces its Bear of 302 and its December 14 Base).
    1. EPS is built from output, prices and costs, not from analysts' averages. Output leaves the open
       row when a contract takes it, so nothing counts twice. AI demand follows the shared spending path.
    2. Bear keeps 302's shape: a power slump in 2029, profit before tax down 12.1%. Base has the signed
       contracts starting and power rising with inflation. Bull has customers signing near 2026's pace.
    3. Exits 18/20/22x. The growth rule (293) gives 22x for Base and 25x for Bull; both are one step
       lower because the company does not set its prices and the nuclear tax credit ends in 2032, a
       year after the forecast (293: a weaker moat can lower the exit).
    4. Return a year, Bear / Base / Bull, Dec 22 close ($279.81): -0.9 / 8.6 / 17.7%; 15% prices $135, $211
       and $314.
    5. The model's 2029 "base" EPS is $10.26 against the company's $11.40 to $11.90. The gap is left open,
       not tuned, until the February 2027 outlook.
    6. Survival: probably, only with its bank lines; $0.5B is left with them after a cut to junk.

308. **BAM and BN get three new cases each, on one BAM path** (approved by Lue, 2026-12-24; replaces their
    Bears of 302 and their December 13 Base and Bull).
    1. BAM's fees are built by strategy. Carried interest is half of management's figure, because
       Brookfield's last two three-year forecasts delivered 49% and 50%. Exits 20/22/25x: EPS before
       carried interest grows about 12% in Base and almost 15% in Bull (293).
    2. BN is a sum of parts: its BAM stake at BAM's exit, the insurer, listed stakes, property, funds and
       carried interest, less debt. The exits of 12.9/15.0/17.2x come out of that sum. The growth rule
       alone would allow 22x, too much for insurance and property.
    3. BN's leftover cash counts only through its interest, as at Safran (304): 4% at 15x is 60 cents a
       dollar. In full, Base returns 11.0% at the Dec 24 close; at nothing, 8.1%. Berkshire (306) stays
       the only company whose cash counts in full; its cash exists today.
    4. In Bear the insurer's gains fall with carried interest: $229M of its $519M Q3 profit was gains on
       real assets.
    5. Return a year, Bear / Base / Bull, Dec 22 close: BAM ($51.29) 7.4 / 11.3 / 18.1%, 15% price of Base $44;
       BN ($41.69) 4.9 / 10.4 / 18.8%, $34.
    6. Survival: BAM probably, by cutting its dividend about a third, and no if more than about 15% of its
       $8.8B of funding promises came due; BN probably, with loan limits unpublished.

    With this, all 32 companies follow 283 to 296. Cases now change only under rule 5 of 295.

309. **Research stands on official sources alone** (Lue, 2026-12-24). Lue plans to cancel Qualtrim, so
    the method must give correct data without it, for these companies and new ones.
    1. Analyst estimates are replaced by company guidance and our own cases.
    2. Every company has a plain-words story and a Bear, Base and Bull, each a story before a number.
    3. A KPI is kept only when it tests the story, drives a case or feeds a warning sign. One left out
       gets a line saying why.
    4. The latest quarter and year are checked in both the filing and the earnings release.
    5. Every blank is marked: not disclosed, can be worked out, or our gap. A chart that leaves out a
       filed line says so.

    6. Call transcripts are accepted (Lue, same day): the company's copy first, otherwise one widely
       used site for all companies, marked [mgmt]. Filings rank higher for reported results, and a
       forecast stays a forecast. A number that drives a case is checked for mishearing.

    7. Management's forecasts are logged against results. The record feeds the management score's
       say-do area and how much of a new forecast Base counts, as at BAM (308: half).

    Written into the phased framework (Part 4 rules 8 to 10; M7 in Part 6; Phase 1 steps 16 and 17; Phase 2 steps 7, 8
    and 11). A last check against Qualtrim, company by company, starts when Lue says so. The trial on GE
    found two gaps of ours, stock pay and SG&A, neither fixed yet; its KPIs matched.

310. **Filling blanks from filed lines** (Lue's data check, 2026-12-24; rules for all companies).
    1. A company that prints one selling, general and administrative line gets its own "SG&A" part in
       the costs chart. It is never split, and never shown beside marketing or G&A for the same period.
    2. Where no operating income is printed but every operating cost line is, operating income is
       worked out: revenue less those lines, before interest, non-operating pension items, other income
       and tax. It is marked derived with its formula, and EBITDA then follows the usual rule. GE:
       $2,427M for 2026Q3 from rounded lines. GE's own adjusted figure stays in Operations.
    3. Stock pay filed only in the 10-K note is shown for the year (as at CEG). The equity statement's
       quarterly credit is another measure ($371M against $325M at GE in 2025) and does not fill it.
    4. A card that stays empty says why, from a reason kept in company.yaml.
    5. The costs chart adds an "Other costs" part (Lue: yes), the total less the lines drawn, so the bars
       reach the total. Gaps under 0.5% are rounding and get none; nor does a company that files no
       cost split, or a period where a gain leaves the lines above the total.

311. **Cash and debt cover the same company** (Lue, 2026-12-25: "if we don't count the debt, we don't count the
    cash"; rule for all companies). Net cash and enterprise value take cash and debt from the same set of
    entities. Debt with no claim on the company is left out together with the cash of whoever owes it, and the
    card says how much was left out.
    - **BN:** debt stays its own corporate borrowings ($16,056M at 2026Q3); cash becomes its own cash and
      financial assets ($2,148M), not the group's $14,238M. Net debt $13,908M, was $1,818M. Another $266,013M
      is owed by the entities it manages, "virtually none" with recourse to BN.
    - **BAM** (changes 232): borrowings of consolidated funds ($1,676M at 2026Q3) come out, because the funds' cash
      ($31M) already is and the 10-Q says there is no recourse. Borrowings of subsidiaries ($845M, Oaktree)
      stay, because that cash is counted. Debt $4,311M, was $5,987M.
    - No case changes.

312. **One accounting basis per company** (TSM data check, 2026-12-25; the rule for any 20-F or 40-F filer).
    A fourth quarter is the year less nine months, so both must follow the same accounting rules. TSMC's
    20-F uses the IASB's IFRS; its quarters, releases and guidance use Taiwan's, which books the tax on
    undistributed earnings in another year. The terminal uses the basis of the quarters: years 2016-2024
    are typed from TSMC's own annual statements, and `typed_first` in company.yaml (with the reason) makes a
    typed figure win over the SEC data for the same line and period. Off by default, so no other company
    changes. FY2024 net income reads NT$1,173.3B (20-F: NT$1,158.4B).

313. **A sold business and the lines its sale does not touch** (SNPS data check, 2026-12-25). Three settings, all off
    by default, so no other company changes.
    - `unchanged_lines` on a restatement (company.yaml): lines the restatement left as they were, which then take the
      value first filed when no later filing repeats it. A sale restates the income statement; Synopsys's cash flow
      statement still covers the whole company. Check first that every period filed both ways is equal.
    - `discontinued_da`: the sold business's depreciation, from its note, comes off the cash flow line, so EBITDA adds
      back the depreciation of the business whose operating income it starts from. Where the note gives none for a
      quarter, that quarter is blank with the reason.
    - `filed_from` and `filed_before` on a KPI (kpis.yaml): read only filings on one side of a restatement. With
      `filed_from`, a first quarter filed only before it is the restated half-year less the second quarter.

314. **Take the printed line, whichever tag carries it** (ROAD data check, 2026-12-25; replaces decision 216 for ROAD).
    ROAD moved its cash flow line for depreciation and amortization to a tag of its own in FY2023, so company.yaml lists that tag
    first and the two blank fourth quarters fill. Stock pay is the note's total, because the cash flow line of most
    10-Qs left out the employee purchase plan. Where a tag contradicts the printed table (private and public work in the
    10-Ks), the table is typed. `current_portion_lt` in a typed US report now stores debt due within a year.

315. **One rule list, checked by script where it can be** (Lue asked for one framework, 2026-12-25; from the reviews of GE, BAM, BN, TSM,
    SNPS and ROAD). The causes A to O and decisions 309 to 314 become 15 rules (12). `terminal consistency` checks 12 of
    them, two fully and ten in part; three need a person with the filing.
    - It only reads. A finding is a question: company, rule, period, our value, the other value and where it stands.
    - Each rule says what it could not check, so a clean run is not read as a finished review.
    - A finding is explained in company.yaml (`accepted_findings`) with a reason and its filing, for named periods. An
      explanation that matches nothing is reported.
    - **The gate:** a company marked `reviewed` may have no unexplained finding. The test is on since
      step B (December 25): GE, BAM, BN, TSM, SNPS and ROAD are marked, with 35 accepted findings.
    - Tried and dropped: a tag for the sold business's depreciation in companyfacts (no company has one; the filings' notes
      are read instead), and jumps in every KPI (growth and seasons drowned the real ones; now steady lines only).

316. **Read the full document before working a figure out; Tencent's capital spending is the cash paid** (TCEHY's data review,
    2026-12-25). TCEHY was typed from the press release copy, which leaves out the cash flow statement, the
    notes and the share counts. Share counts were then worked back from EPS, and quarterly buybacks and R&D were called
    "not printed". The HKEX announcement of the same day prints them.
    - New cause P, under rules R1 and R8: a figure is worked out or left blank only after the fullest document of that period
      was read. `terminal consistency` reports share counts that equal net income over EPS.
    - TCEHY's capital expenditures on the Financials tab are the cash paid (rule R5), printed each quarter to RMB0.1B. The
      amount booked, which the cases and signals quote, is on the Operations tab.
    - Buybacks are the statement of changes in equity, the one line printed every quarter. The years differ from cash paid by
      0.1% in 2024 and 2025 and by 2.8% in 2023.
    - The EPS check now also uses a filed dilution effect on profit where there are no preferred dividends.

317. **An excluded one-off moves the cost line that holds it, or is named** (2026-12-25; for every company; for Lue's review).
    Excluding an item in operating income lowered total costs but no cost line, so the bars passed the total.
    - `cost_lines` in adjustments.yaml gives the item's amount by cost line, with `cost_lines_source`. It is entered only as read
      in a filing. The line, gross profit and gross margin then follow in that view.
    - An item with no line given moves no line. The costs chart draws it as "Excluded, line not given", below zero for a charge.
      "Other costs" stays as reported, because taking the item from there would be a guess too.
    - Reported figures, net income, EPS, owner EPS and free cash flow do not change.

318. **A tripwire with a second condition shows "first sign", not "fired"** (2026-12-25; for every company; for Lue's review).
    One reading cannot show "two quarters in a row" or "and no such measure by March".
    - `needs:` on a tripwire in thesis.yaml names what is still missing. When the reading crosses the line, the status is
      "first sign" and the table shows that text. It never counts as fired, so it contradicts no premise.
    - It is checked by hand at each results. When the second condition is met too, `needs` is removed and the rule fires.
    - Without `needs` nothing changes. No threshold changed.

319. **A fourth quarter never mixes two bases** (2026-12-25; for every company; for Lue's review).
    A 10-K restates three years, the next 10-Qs only the last one's quarters. The oldest year is then restated and its nine months are not, so
    the year less nine months puts the whole change into one quarter. Decision 244 covered only the reverse case.
    - `terminal consistency` reports it under R10, for every KPI on a chart. The figures stay until that company's review.
    - The fix is one series per basis (`first`, `filed_from`, `filed_before` in kpis.yaml), drawn apart, as at MSFT.
    - A debt line printed only when there is an amount counts as none when it is absent, if another line of the same sum is filed
      (`if_printed` on `concept_sums`, given per company).
    - `own_line_source` names the filing that prints a one-off as a cost line of its own. Excluding it takes it out of "Other costs".

320. **No quarter mixes two bases, no stack hides a part** (2026-12-25; for every company; for Lue's review). Extends 319 from charted KPIs to
    the statement lines, after META's data review.
    - R2 reports a quarter worked out from a restated year to date less an earlier one as first filed, over 1%. Quiet when the shorter
      figure was first filed after the longer (already on the new basis) or a person settled it (`fact_exclusions`, `filed_quarters.yaml`).
    - R10 reports a stacked chart drawn without one of its parts in a period, when the parts usually add up to revenue or 100%.
    - A `ttm` trace is an amount, so its card shows growth rates, not points.
    - A finding at a finished company is fixed at that company, never accepted to make the gate pass.

321. **An investment gain is a one-time item** (Lue, 2026-12-25; for every company). Extends the policy at AMZN, GOOGL and META.
    - Gains, losses and impairments on stakes in other companies leave owner EPS in the quarter they are booked: stakes sold, stakes still
      held and marked to a new price, and write-downs. Losses leave as gains do.
    - One row a quarter in `adjustments.yaml`, for the total the filing states. An item inside that total gets no row of its own.
    - Tax: the filing's own after-tax amount or tax rate where it gives one, else 21% [est], 35% before 2018.
    - Stays in: interest and dividends on cash, bonds, derivatives, currency moves, and the share of profits of companies run together with
      others, unless a company's approved policy says otherwise. BAM's unrealized carried interest stays in.
    - Where investing is the business itself (BN, BAM), nothing is taken out without Lue.
    - A case that starts from the old figure is recomputed and reported old and new; a return that moves over 0.1 points goes to Lue first.
    - R2 (decision 320) no longer reports a fourth quarter when the whole change is a line now printed apart that was nil in the shorter period:
      both figures are then on one basis (SNPS building sales, CDNS's legal loss).

322. **The filing that holds a figure must be saved and read** (SPGI's data review, 2026-12-25; rules R2 and R6 in 12; for Lue's review).
    - R2 counts results 8-Ks with no press release on disk. An "earningsrelease" file named by ticker and quarter is one, with or without a hyphen or a cut-off end.
    - After a sale or spin-off, read every 8-K up to the first 10-Q after it: old quarters without the sold business are often printed only there. Type them in
      `filed_quarters.yaml`, and list the filing in `bases` as `recast_filings`, so that it counts as the new basis though it is dated before that 10-Q.
    - A year as first filed never meets nine months first filed later under a renamed tag. R2 reports it; `last_filed: true` in `fact_exclusions` reads the year as last filed.
    - This replaces decision 217: Mobility's own 10-Q gives the capital spending and stock pay that were missing, so SPGI's 2026Q3 cash flow is worked out for the whole company.
    - What would change it: tagged data that carries such 8-Ks.
323. **A quarter's figure is read from the quarter's words, and a year from the filing its quarters belong to** (MA's data review, 2026-12-25; rules R2 and R10 in 12; for Lue's review).
    - A page can split a word ("gro wth"). A text pattern then misses the quarter's sentence and takes the year to date's. R10 reads each filing again with the spaces left out and reports a different earlier figure.
    - Where a release prints a table of the quarter, the pattern reads the table before any sentence.
    - A year restated twice, its nine months once, is on two bases. R2 reports it; `as_filed_in` in `fact_exclusions` names the filing whose year stands beside those nine months.
    - After a change of presentation, look for an 8-K under Item 7.01 with old quarters on the new basis. We save results 8-Ks (Item 2.02) only.
    - What would change it: tagged data that carries these figures by quarter.
324. **Free cash flow takes off software at every company** (Lue, 2026-12-26). It subtracts cash spent on software a company builds for itself or to sell, whether the cash flow statement prints it inside
    the property line or on a line of its own.
    - Why: it is spent every year, and Visa, GE and others already print one line that holds it. Leaving out Mastercard's own line made its free cash flow $726M too high in 2025.
    - Not covered: buying a company, and a one-time purchase of patents, licenses or customer lists (SNPS's $16.7B for Ansys).
    - How: `capex` stays the printed line. The metric `software_spending` holds software printed apart, and free cash flow is operating cash flow less both. No amount means no free cash flow, never the figure
      before software. A line that ended counts as zero only from the date in `none_since`.
    - Every company has an answer in `company.yaml` `software`: `own_line`, `in_capex`, `no_line` or `mixed`, with the filing. R5 reports a company without one, and a printed software or intangibles line that is
      neither subtracted nor explained.
    - On a line of its own: MA (every period from 2016), SNPS (up to fiscal 2023), ASML (its intangible assets line, mostly software it uses, as in ASML's own free cash flow).
    - Left as it was, for Lue: lines that mix software with something else (TSM, TCEHY, CDNS, META, GOOGL) and SAFRY, where Safran's three lines were already taken off. Both figures are in 05.
    - What would change it: a filing that splits a mixed line.
