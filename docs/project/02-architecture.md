# 02. Architecture

## Data flow

```
SEC companyfacts (JSON) ──fetch──> data/cache/sec/ ──> facts table (insert-only, original + latest)
                                                          │
company.yaml (splits, concept overrides) ──build──> periods, quarters (quarterly/TTM/annual,
adjustments.yaml (one-offs → clean view)                   as reported + clean, provenance)
manual_kpis.yaml (company-reported FCF etc.)               │
                                                          ▼
Tiingo (daily OHLCV + splits) ──prices──> prices   FRED DGS10 ──treasury──> treasury
MarketWatch CSVs (by hand, data/technical/) ──check──> price cross-check (flags)
prices + scenarios (buy zone) ──technicals──> technical map (site tab + Markdown file)
EDGAR submissions + Form 4 XML + 6-K releases ──filings──> filings, insider_trades,
                                     filing_text_facts, earnings_releases
EDGAR archive (10-K/10-Q/8-K docs) ──archive──> data/cache/sec/archives/ + archive table
                                     └─ XBRL instances ──> filing_kpis (region revenue, content…)
                                                          │
checks (rules, market, framework, breadth, verify) ──check──> checks_log + data/reports/*.md
                                                          │  (a failing value is held back)
judgment YAML (thesis, scenarios, estimates, decisions) + portfolio/ (private)
                                                          ▼
                     terminal site ──> data/site/ (index.html, app.js, data/<T>.js, data/summary.js)
```

Everything is offline after the first download: the SEC cache, the Tiingo JSON cache and
the filing archive are reused; `--refresh` re-downloads (keeping the old copy under
`history/`).

## Repository layout

| Path | What |
|---|---|
| `companies/<T>/company.yaml` | identity, CIK, fiscal year end, tier, correlation group, research group (the `companies/phase_research/Group-*` folder), splits (with 8-K source), concept overrides, fact exclusions (proven mis-tags, quoted), coverage/history start, KPI list, `bases` (restatements and acquisitions, decision 99) |
| `companies/<T>/adjustments.yaml` | one-time items → the clean view (e.g. NFLX 2026Q1 WBD $2.8B fee) |
| `companies/<T>/kpis.yaml` | optional: operating metrics from the company's own XBRL (concepts, dimension members, derived sums), the Operations charts, and the company's wording for shared terms |
| `companies/<T>/manual_kpis.yaml` | values not in XBRL (company-reported FCF, consensus EPS), each with source and date |
| `companies/<T>/thesis.yaml` | tripwires, premises, debates, position (mode/caps), tranches, checkpoints (NFLX: empty, waiting on Lue) |
| `companies/<T>/decisions.yaml` | decision log (`terminal decide` appends) |
| `companies/<T>/scenarios.yaml` | Phase 4 bear/base/bull/stress inputs (drivers or direct FY+5 owner EPS; optional `base.dividend_payout`, `base.dividend_per_share` or `base.dividend_path`; non-core value held flat at exit, with optional case overrides, decisions 125 and 294) |
| `companies/<T>/estimates.yaml` | dated consensus snapshots (NFLX: waiting on Lue) |
| `companies/<T>/news.yaml` | optional manual news |
| `companies/<T>/crosscheck/*.yaml` | dated third-party readings (NFLX: `qualtrim-2026-12-04.yaml`) |
| `config/framework.yaml` | shared framework rules: quality gates, spread lines, trend tripwire, insiders, benchmark, estimates, position caps, archive years, verification tolerance |
| `portfolio/` | **private, git-ignored**: `lots.yaml`, `portfolio.yaml` (templates in `docs/examples/portfolio/`) |
| `data/` | **git-ignored**: `cache/sec/` (SEC JSON + `archives/<cik>/<accession>/`), `cache/prices/` (Tiingo JSON), `terminal.db`, `reports/`, `site/`, `publish/` (clone of this repo on the `publisher` branch), `logs/` (nightly log), `exports/`, `technical/` (Lue's MarketWatch CSVs) |
| `.github/workflows/nightly.yml` | the nightly job on GitHub's runners (decision 67): from `main`, `fetch --refresh` + `build` per company, `update`, `publish`; database and cache kept in the Actions cache |
| `scripts/nightly.ps1` | the Windows fallback, run by the `ResearchTerminalNightly` scheduled task: `update`, then `publish` (disabled since 2026-12-04: the GitHub job builds the site) |
| `tests/` | pytest suite, `golden/nflx.yaml` (golden values, incl. `pending` rows), `fixtures/sec/` (frozen SEC responses and a trimmed real 10-Q archive) |
| `docs/` | BRIEF, DECISIONS, DATA_NOTES, CHECKS, `examples/`, and this `project/` handoff folder |
| `.opencode/skills/phase-research/SKILL.md` | the phase-research skill: points to the local framework, encodes the workflow, privacy and rerun rules |
| `companies/phase_research/` | **committed, no position data**: Lue's phased research (`Group-*/`) and the framework reference, redacted of personal position data (guarded by `tests/test_research_public.py`); never exported, never built as a company. Unredacted originals: `portfolio/phase_research_originals/` (git-ignored) |

The CLI, site and nightly job discover companies only through `companies/<T>/company.yaml`.

**MSFT FY27 Q1 pilot (decision 236).** The terminal reads only explicitly authored,
sanitized evidence records with dated SEC citations from `companies/MSFT/kpis.yaml`.
Raw reports and the phase framework are read-only; audited summaries omit personal
information. Keep the snapshot period visible and resolve each number against that exact
period in the gated series, never the latest value. Show a legacy-basis warning and keep
forecasts frozen pending full-path review. No decision layer.

**Charts first (decisions 239, 240).** Every company's Operations chart titles open a
definition on hover, click or tap, in the grid and the expanded view. The chart's
`sub` caption shows first in that box instead of under the title (`opHeading()` in
`app.js`). A chart without an `explain:` definition keeps its caption visible. Where
`research:` exists, `presentation` defaults to `compact`. Financials gets an EPS
bridge, Operations a cash flow table, and every reviewed tab a Sources button with
the dated SEC links. Stale snapshots and forecast-basis warnings stay visible as
buttons. `presentation: cards` brings back the older card; no company uses it.

### Source modules (`src/terminal/`)

| Module | Role |
|---|---|
| `config.py` | paths (project root or `TERMINAL_HOME`), settings, `TERMINAL_TODAY` date pin |
| `company.py` | loads company.yaml and the judgment files |
| `store.py` | SQLite schema, migrations (rebuildable tables are dropped when columns change) |
| `pipeline.py` | the steps the CLI runs (fetch, build, prices, treasury, filings, archive, verification, check) |
| `cli.py` | Typer CLI (`terminal ...`), see 04-operations.md |
| `sec/client.py` | EDGAR client: User-Agent, 10 req/s, disk cache |
| `sec/facts.py` | companyfacts → facts table; company-specific concepts named in concept_overrides loaded from the archived instances (decision 100); `fact_ciks` adds the same entity's facts under a predecessor or successor CIK, own taxonomy only (decision 270) |
| `sec/filings.py` | submissions index, archive keys, document fetch |
| `sec/typed.py` | a company's `filed_quarters.yaml` (quarters typed from its filed statements) → facts, `frame = 'typed'` (decision 110) |
| `sec/form4.py` | Form 4 XML → insider trades; ESPP lines apart, ADR equivalents (decision 268), display names first-last with `insider_names` overrides (decision 271); `form4_ciks` adds issuer CIKs |
| `sec/sixk.py` | 6-K earnings releases classified from their own words → earnings_releases (decision 272); one 6-K SEC cannot serve is named, skipped and retried next run, two in a row stop the run |
| `sec/archive.py` | Phase 6 local filing archive (download once, SHA-256, verify) |
| `sec/xbrl.py` | XBRL instance parser (dimensions, typed members, precision) |
| `normalize/periods.py`, `shares.py`, `concepts.py`, `build.py` | fiscal calendar, de-cumulation, split basis, Q4 share derivation, metric→concept map (us-gaap and IFRS), build quarters |
| `normalize/fx.py` | a foreign filer's values from its currency to US$ per ADR, at FRED daily rates (decision 109) |
| `judgment/` | adjustments (clean view), manual KPIs, estimates, news, thesis (tripwires, premises, not-verified list), position (card, tranches, debates, calendar) |
| `metrics/series.py`, `growth.py` | quarterly/TTM/annual views, per-share conventions (a)/(b), growth and ranges; a TTM or growth rate that would mix bases is NULL "basis break" (decision 99) |
| `metrics/basis.py` | the comparability key: which restatement covers a period, the acquisition footprint (none / partial / full), key combination and equality; used by every growth, valuation and site path |
| `metrics/valuation.py` | point-in-time multiples and the valuation snapshot; `multiples_from_here: true` on a restatement in company.yaml starts them at its first filing (GE: the older price still held GE Vernova) |
| `metrics/framework.py` | Phase 3: owner EPS (and after SBC), quality gates (incl. return on capital, liquidity), spread rule, buybacks, trend tripwire |
| `metrics/profile.py` | profile, beta, Piotroski |
| `metrics/kpis.py` | Phase 6: operating KPIs from archived XBRL, as listed in `companies/<T>/kpis.yaml` (decision 87); `times` turns a filed share into dollars (decision 100) |
| `metrics/textkpis.py` | figures stated only in filing text (growth rates, seats, margin %), per company `text_metrics` in kpis.yaml, each with its quoted sentence (decision 89) |
| `metrics/operations.py` | the Operations tab per company: the `charts:` in kpis.yaml resolved into ready-to-draw series (kpi: / manual: / core: / text:, merged lists, ratio, diff, sum, yoy), or tiles while a chart has too little history (decision 96); traces export `measure` (amount / pct / multiple / ratio), charts export an optional validated `focus` override, and points their comparability key `k` (decision 241) |
| `onboard.py` | `terminal add` (draft company files from SEC data), the onboarding report (decision 86), and `terminal survey` / `textscan` (what a company tags and states, for its kpis.yaml; decision 98) |
| `metrics/technicals.py` | technical map (framework 7.3): split-adjusted OHLCV, moving averages, RSI, MACD, ATR, gaps, swing-point levels, volume profile, buy zone from Phase 4, zone reach, drawdowns, earnings reactions, the Markdown map |
| `prices/marketwatch.py` | reads Lue's hand-downloaded MarketWatch CSVs (never fetches) |
| `valuation/scenarios.py` | Phase 4 (returns count dividends, decision 111): scenarios, IRR grid, entry/trim/sell lines, reverse DCF, stress; at today's price: expected return (decomposed) vs trim / sell-most lines, the Nov 14 gate; sensitivity grid |
| `prices/` | provider interface, Tiingo, FRED DGS10, price store |
| `portfolio/` | private holdings models, tax lots and wash-sale windows, portfolio view |
| `checks/` | rules (Phase 1, incl. `restatement_bridge`), market (prices/Treasury), framework_checks (3), breadth_checks (5), verify (6), report writer |
| `reportgen.py` | Markdown research report with computed numbers filled in, judgment left to write |
| `site/export.py` + `site/static/` | export of check-gated data to `data/site/data/<T>.js` and `data/summary.js` (the home page's one row per company, read from the same payloads); the static site (index.html, app.js, styles.css, favicon.svg); builds that leave the PC add `robots.txt` and `_headers` (noindex) |
| `sec/statements.py` | Reads the archived statement pages (R2.htm...) of 10-K and 10-Q filers: each printed line with its label, tag and figures. The one place that shows which tag is on the statement |
| `checks/consistency.py`, `checks/consistency_rules.py` | `terminal consistency`: the rules of 12 on the stored figures, with acceptances and the gate (decision 315). Read-only, no network; changes no figure |
| `site/gaps.py` | `terminal gaps`: reads the built `data/site/data/<T>.js` and lists every blank or thin spot per tab with the reason the export holds for it (decision 200); computes nothing |
| `site/publish.py` | `terminal publish`: commit the hosted build in `data/publish/` as the single commit of the orphan `publisher` branch and force-push it there only (decision 66) |

(`src/terminal/dashboard/` only holds stale `__pycache__` from the removed Streamlit app.)

**Filling blanks (decision 310).** `sga` is the combined SG&A line. `export.sga_once` blanks it wherever
marketing or G&A has a value for the same period and view, the one place that rule lives.
`operating_income_from_costs` in company.yaml works out operating income where none is tagged
(`Builder._operating_income_from_costs`): status `derived`, the formula names every line, and the
`decumulation` check compares it with pre-tax income less the non-operating lines. `blank_reasons`
(metric to sentence, known metrics only) shows on an empty Financials card. `card_notes` (metric, `cash_debt`
or `margins`, to one sentence) shows under a card's title where the figure needs a warning (`finSub` in app.js).

**Two accounting bases (decision 312).** `typed_first` in company.yaml (a reason) puts typed facts ahead of
SEC facts when `is_original` and `is_latest` are set (`facts._refresh_flags`), so every reader agrees.
`crosscheck/` files can compare in the filing currency: `ours: quarters_reported_currency.<metric>`.

**Opt-in metrics.** `concepts.OPT_IN` (now `personnel`, Compensation) have no default concept: the site and
`terminal gaps` leave them out unless `concept_overrides` names one. The filing tie-out in
`checks/verify.py` reads a metric's own `concept_overrides` before the default tags.

**Scenario dividends.** `base.dividend_per_share` is fixed annual cash in the same currency
and share unit as EPS and price, paid at each year-end. It is mutually exclusive with
`base.dividend_payout`; omitting both retains the filing-derived payout. A third choice,
`base.dividend_path`, states one cash amount for each year (decision 302: BAM, whose dividend
and EPS grow apart). Only one of the three may be given, and a path needs exactly
`horizon_years` values. With a base path, a case may state its own `dividend_path` (BAM's Bear
holds it flat in 2029); every other case, the stress rows, the price lines, the reverse DCF, the
growth grid and "Your scenario" use the base one, and the page says so. Cash-flow IRR
discounts dividends and the exit (`EPS × multiple + non-core value`) at the whole-share
entry price. The engine resolves `non_core_per_share` once per case: a missing or null
override inherits `base.non_core_per_share`; zero does not. Scenarios reads the resolved
figure; Home reads the engine's latest-close breakdown. That value is held flat unless
`base.non_core_grows` is true (decision 306: BRK-B). The base figure is then today's, used for
today's multiple and the gate, every case must state its own at the exit, and the page shows both. Stated cash or stakes use the
whole-share IRR for that breakdown and sell-side status. A payout without stakes retains
the growth, multiple and trailing-yield breakdown. The current multiple subtracts the
case's stakes. The gate, growth sensitivity, stress and Technicals buy zone use Base's
stakes, as do the Base entry, trim and sell-most lines.

## Database tables (`data/terminal.db`)

Never dropped: `facts`, `manual_inputs`, `restatements`, `checks_log`, `decisions_log`,
`archive` (the filing archive's record). Rebuildable (dropped and rebuilt when columns
change): `quarters`, `quarters_reported_currency`, `periods`, `prices`, `treasury`,
`insider_trades`, `filings`, `filing_kpis`, `text_kpis`. Also `splits`, `filing_text_facts`,
`earnings_releases`.

Key columns:

- `facts`: ticker, concept, unit, start, end, value, form, accession, filed, is_original, is_latest
- `quarters`: ticker, metric, fiscal_period, start, end, value, provenance, formula, input_refs
- `quarters_reported_currency`: ticker, metric, fiscal_period, end, value, status, currency: a
  foreign filer's reported quarters and halves before translation to US$, written by `build`;
  Operations `core:` series read them (decision 260). Empty for US$ filers.
- `periods`: ticker, fiscal_period, period_type, start, end, filing_accn, filed, **basis**
  (as_first_filed or a restatement id), **acquisitions** (JSON id -> none / partial / full;
  decision 99)
- `prices`: ticker, date, open, high, low, close, volume (all raw, as traded), split_factor,
  div_cash, source
- `archive`: ticker, accession, form, filed, report_date, doc, kind (primary / xbrl /
  summary / statement / exhibit99), sha256, bytes, archived_at, complete
- `filing_kpis`: ticker, metric, fiscal_period, start, end, value, unit, concept, basis
  (quarter / ytd_diff / instant / derived), accession, filed, first_value, rounding

## The site (`terminal site` → `data/site/`)

No company in the address (bare URL or `#home`): Home reads only `data/summary.js`
(decision 277, superseding 275–276 for grouping and returns). `site/export.py` assigns
six display groups in `HOME_GROUPS` order, independent of the eight `research_group`
folders. New tickers appear under Ungrouped until assigned; tests check exact coverage.
`expected` is the annual return from `scenarios.today.scenarios` for `id: base`, field
`total`, the same as the Base breakdown. It drives tile order, colour and Clear 15%
(inclusive). Zero counts; missing returns sort after negatives and show — with a reason
on hover. No research-date or weighted fallback. The bar (`caseBar`, decision 288:
colour changes at 0% and 15%) and hover use latest-close Bear/Base/Bull; extra cases, probabilities and weighted returns stay on Scenarios.

**Layout for v0.7 (decision 238).** Keep horizontal navigation and all charts. Remember
the density locally (`terminal.density`): Compact (default, up to three columns) or
Comfortable (up to two), with fewer columns on narrower screens. Collapsing dated
research leaves stale-data and basis warnings visible in its summary; the full content
stays in the disclosure.

Static files, opened from disk or any static host. URL hash keeps company, tab, view and
the excluded items (`x=`). The view toggle
(Quarterly/TTM/Annual) sits at the right of the tab row. Each chart card owns a compact
range dropdown (1D 1W 1M 6M YTD 1Y 2Y 3Y 5Y 10Y All; opens on 2Y, decision 84; 1Y minimum on the insider chart).
A range chosen on a card is kept per card, the same for every company, and remembered
between visits in local storage (`terminal.ranges`; Technicals' Range in `terminal.state`).
When the plotted history is shorter than the chosen range, the card says how much is
shown ("2.8Y of data", decision 261). Financials, Operations and Valuation start each plot at its first
plotted period in the selected window. Interior and later gaps stay on the axis, and
Financials and Operations CAGR bands still use full history. Capital-return charts in
Operations share `op:capital_return`; an existing choice wins, otherwise a single agreed
choice from unambiguous old keys carries forward. Clicking a chart card (outside its controls
or a zoom drag) opens it large in a dialog with the same range buttons (decision 64): Technicals
charts have no menu of their own, and their dialog buttons (1M to 5Y) share the tab's Range;
charts without a time axis (Scenarios heatmaps, projected EPS, Framework buybacks and
spread, Position look-through) open with no range buttons. All in `chartCard()` /
`expandChart()`; the old click-for-values-and-provenance dialog is gone. Overview,
Financials and Valuation start with the Exclude switches, one per adjustments.yaml item
("WBD termination fee [ ] exclude"), all off = as reported (decision 56). Per-share values
use convention (a) only (decision 54). Every chart can be
zoomed: dragging, the wheel or a pan changes only the dates, never the value axis. The y
axes are locked (`fixedrange`), and x is clamped to the data's own extent, so no zoom can
show a window with no data in it (only a range the user set is clamped; Plotly's own
autorange is left alone); panning keeps the window width and stops at the ends. A "⤢ Reset"
button sits in the card's title row, left of the range dropdown (in the dialog, left of the
range buttons; decision 82), always shown, a no-op until zoomed, highlighted while zoomed. It
and double-click both return to the opening view: autorange, or the range fixed in the
layout; a log multiple axis stays log. Plotly's double-click tip is off. Legend clicks toggle
a trace at once, without Plotly's 500 ms double-click wait; a double-click on one entry shows
only it (decision 83). Operations charts have no legend: focus chips replace it (decision
241), and their hover is one card per period built from the export (`opHoverModel`,
`opShowHover`; decision 242). All in `plot()` in `app.js`. The header shows the last close with its
date and when the copy was built, in Pacific time (decision 81). Terms with a dotted
underline (metrics, chart titles, tiles) open a short explanation on click or tap: what it
means and how the site computes it, from `site/static/glossary.js` via `term()` /
`showTerm()` in `app.js` (decision 85). Tabs:

| Tab | Phase | Content |
|---|---|---|
| Overview | 2 | Exclude switches (one per label: a recurring item such as MSFT's OpenAI marks is one switch, decision 91), price, metrics panel (the Treasury is a row there; its chart is on Valuation) |
| Financials | 2 | statements charts with growth and a labelled 1Y/2Y/3Y/5Y/10Y CAGR band (same in the card and the dialog); held-back values marked; a flagged company's (`ebitda_build`) EBITDA card names the missing filing part ("Not reported: 2025Q4 intangible amortization not filed") and offers an EBITDA / Build table of its parts (GOOGL first, decision 247); toggle cards for FCF (FCF / per share / & SBC / SBC adj. / per share) and owner EPS (owner / & SBC / + amortization where available); standalone stock-based compensation (SBC) and diluted shares (weighted average); a Costs and expenses card (stacked types with the total); 14 charts. Orange is reserved for YoY lines (decision 69) |
| Operations | 6 | per company, from companies/<T>/kpis.yaml `charts` (decision 87). NFLX: revenue by region, region YoY, content spend vs amortization, cash/amortization ratio, content obligations, paid memberships. MSFT (12): segments, Azure, M365 growth vs seats, Cloud gross margin vs capex, OpenAI exposure, FCF vs SBC vs buybacks, net income ex OpenAI marks, Azure guide vs actual, capex guide vs actual, Copilot disclosure tracker, RPO and OpenAI share, old segments. Chips replace the legend and focus one visible trace per chart (Total first on stacked amount bars unless a visible Total trace exists; default focus: optional kpis.yaml `focus`, Total when computable, else the amount trace with the most computable CAGR cells, ties in kpis.yaml order, else the old order; percent-only charts keep the first trace; decision 241), keeping all traces drawn with non-focused ones faded. The band under the plot shows the focused series: Financials 1Y/2Y/3Y/5Y/10Y CAGR for amount levels (when no span has a number, Latest in the axis format first then the "—" cells), latest + vs 1Y/3Y/5Y points changes for percentages, latest + x changes for multiples, latest + axis change for ratios; latest uses the axis format and changes use max(1, axis decimals); spans across a basis or acquisition break are shown and marked * (decision 243). Every band keeps all its slots (five CAGR, or vs 1Y/3Y/5Y), on every tab: a slot the series does not reach reads "—" with the reason as its tooltip ("history starts 2025Q1", "no value for 2024Q3", on the Price card "price history starts 2022-02-02"; decision 256) |
| Valuation | 2 | point-in-time P/E, P/FCF, P/S, EV/EBITDA, SBC-adj FCF yield vs Treasury |
| Scenarios | 4 | one question, "buy at today's close, hold 5 years": Bear/Base/Bull tiles by id, always in that order (return, EPS growth, exit P/E; a case the research lacks is a "Not in research" placeholder) and a "Your scenario" tile fed by its calculator (session only); one row under them: the probability-weighted return at today's close, or "No probabilities in research" (decision 259); other cases collapsed; collapsed Details: return breakdown, gate, price lines, exit-P/E grids, stress (decision 71) |
| Framework | 3 | scorecard tiles (gates, growth trend, owner EPS, buybacks), gates one line each, owner EPS bridge (waterfall, any fiscal year or one of the last eight quarters; an amortization step when tagged, decision 92; quarter table closed), buybacks: price paid vs share price (table closed); tripwires, premises, decisions only when filled; no spread rule (decision 72) |
| Technicals | tech | own range 1M / 6M / 1Y / 2Y / 3Y / 5Y; tiles (trend, momentum, buy zone with reach, ATR; detail on hover); price chart (candles or line, 20/50/100/200-day averages, buy-zone band, support/resistance, volume, volume by price); RSI, MACD, ATR in one row; closed Reference: levels with evidence, earnings reactions, drawdowns (gaps only in the report, decision 78). Dropped by `--no-prices` |
| Company | 5 | profile (with website), beta, Piotroski, insiders over price, news; no consensus estimates (decision 79) |
| Position | 5 | private: position card, debates, calendar, tax lots, wash-sale window, portfolio (dropped by `--no-prices`) |

Dated research cards (decision 236) read gated core cash and EPS in USD, even when
`currency` names a foreign filing currency. Manual Operations charts keep their own units.
The review's TTM end and the frozen scenario base year are labelled independently.

A company with `bases` (decision 99) exports a comparability key per point (`k`) and a
`bases` block; Operations charts also export `k` per point for every company, for their focus
band (decision 241). The Financials and Valuation charts draw a dashed marker at each basis
or acquisition break and break the bars there; YoY and CAGR across a break are shown as
reported and marked (open YoY markers, "*" and a footnote naming the break; decision 243,
site only: gates keep decision 99); a valuation median that spans a break says "(mixed basis)". A TTM whose four quarters mix bases is blank (the gap is the break,
not missing data).

Checks, verification and the Qualtrim reconciliation are internal (decision 58): they run
in `terminal check` / `terminal verify` and write `data/reports/`, but are not on the site
(removed: the Verify and Checks tabs, the reconciliation card). The site blanks held-back
values on the charts; the check verdict is not shown anywhere on the site.
