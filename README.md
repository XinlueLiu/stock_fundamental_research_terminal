# Stock fundamental research terminal

A personal equity research terminal: SEC XBRL facts in, verified quarterly series out,
with provenance on every number. Built like a verification project: golden values,
checkers, regression tests, and nothing fails silently. See `docs/BRIEF.md` for the brief.

Status: **NFLX, live at the hosted copy** (Phases 0 to 6, technicals, framework gaps, the
site redesign, the nightly GitHub job). **MSFT added on `v0.4`** (the framework to add
companies: `terminal add`, `terminal onboard`, per-company operating metrics; not on `main`
yet). `main` = the published site (built from it nightly), `v0.1` to `v0.3` = kept
releases, `v0.4` = development. Start
with `docs/project/README.md`: the handoff folder with the goal, rules, phases, commands
and open items, kept current after every piece of work.

## Setup

Needs [uv](https://docs.astral.sh/uv/). Python 3.13 is installed by uv if missing.

```sh
uv sync
```

SEC requires a User-Agent naming you. Set it once per shell:

```sh
export SEC_USER_AGENT="Your Name you@example.com"        # macOS / Linux
$env:SEC_USER_AGENT = "Your Name you@example.com"        # Windows PowerShell
```

Prices come from Tiingo's free plan (personal use only, no redistribution). Get a key at
tiingo.com and set it the same way:

```sh
export TIINGO_API_KEY="..."                              # macOS / Linux
$env:TIINGO_API_KEY = "..."                              # Windows PowerShell (this shell)
setx TIINGO_API_KEY "..."                                # Windows, permanent (new shells)
```

## Commands

```sh
uv run terminal fetch NFLX            # SEC companyfacts -> data/cache + data/terminal.db
uv run terminal build NFLX            # normalize: quarters, FY, reported and clean views
uv run terminal check NFLX            # all checks + golden values; writes data/reports/
uv run terminal show NFLX             # the standard quarterly table
uv run terminal show NFLX --metric fcf_ex_sbc --view ttm --clean
uv run terminal show NFLX --metric fcf_ex_sbc_per_share --view ttm --convention b
uv run terminal show NFLX --metric diluted_shares --provenance
uv run terminal export NFLX --csv     # data/exports/NFLX.csv, long format with provenance
uv run terminal add MSFT              # start a company: drafts companies/MSFT/ from SEC data
uv run terminal onboard MSFT          # onboarding report: concept per metric, gaps, checks
uv run terminal survey MSFT --match azure   # what it tags in XBRL (segments, products...)
uv run terminal textscan MSFT 'Azure revenue increased (?P<g>\d+)%'   # test a text pattern
uv run terminal run NFLX              # fetch + build + check + table
uv run terminal prices NFLX           # daily closes from Tiingo (first run: full history)
uv run terminal treasury              # FRED DGS10, the 10-year Treasury yield
uv run terminal update                # the daily job: closes + Treasury + checks, all companies
uv run terminal site                  # export verified data + write the static site to data/site/
uv run terminal dashboard             # same, then open data/site/index.html in the browser
uv run terminal framework NFLX        # Phase 3: owner EPS, gates, spread, buybacks, tripwires
uv run terminal decide NFLX --decision hold --price 63.95 --reason "..."   # decision log
uv run terminal value NFLX            # Phase 4: scenarios, IRR grid, entry/trim/sell lines, reverse DCF, stress
uv run terminal filings NFLX          # Phase 5: EDGAR index, Form 4 insider trades, 10-K headcount
uv run terminal company NFLX          # profile, Piotroski, beta, consensus revisions, insiders, news
uv run terminal position NFLX         # position card, tranches, debates, calendar, tax lots, wash sales
uv run terminal portfolio             # weights by tier and correlation group, fund look-through
uv run terminal report NFLX           # Markdown report: numbers filled in, judgment left to write
uv run terminal archive NFLX          # Phase 6: 10 years of 10-K/10-Q/earnings 8-K, kept locally; then only new ones
uv run terminal verify NFLX           # Phase 6: tie-out to the filings, identities, cross-checks; dated report
uv run terminal technicals NFLX       # technical map (framework 7.3): writes NFLX-Technical-Map-MonDD-YYYY.md
```

## Dashboard

The dashboard is a static site: plain HTML, CSS and JavaScript with interactive Plotly
charts, in `src/terminal/site/static/`. `terminal site` exports the verified,
check-gated data (`data/site/data/<TICKER>.js`) next to it, so `data/site/` is a complete
site: open `index.html` from disk, or upload the folder to any static host. Nothing runs
on a server; the numbers change when you re-export (`terminal update` does it daily).
Values held back by a failing check are exported as null with the reason.

**Publishing:** Tiingo's free plan is for personal use and forbids redistributing its
prices. Anything other people can open must be exported with `terminal site --no-prices`
(fundamentals, Treasury and checks only). A page only you can open is fine either way.

The site has:

- **Ranges are per chart**: each chart card has a compact dropdown (1D, 1W, 1M, 6M, YTD,
  1Y, 2Y, 3Y, 5Y, 10Y, All) and keeps its own choice for the session. Fundamentals charts
  show at least the last year of filings. Click a chart card on Overview, Financials,
  Valuation, Company or Operations (not its controls) to open it large with the same range
  buttons; Reset zoom and double-click work there too. Zooming a chart changes only the
  dates: drag, wheel or pan, and the value axis stays at the chart's opening range. The
  window is clamped to the data, so it cannot run past the first or last date. The header
  shows the company name and last close only.
- **Fundamentals view** Quarterly / TTM / Annual, at the right of the tab row, and **Exclude
  switches** on Overview, Financials and Valuation: one per `adjustments.yaml` item, all off
  = as reported. Financial charts show YoY growth as a line (the legend names the metric and
  "YoY %") and, under it, a growth band: a cell per 1Y / 2Y / 3Y / 5Y / 10Y CAGR with the
  label above a large value, green when up, red when down, "—" when an end is not positive.
  The band is the same in the card and the expanded dialog. The old growth sentence under
  each chart is gone.
- **Overview**: price (with its 1Y/2Y/3Y/5Y/10Y CAGR band) and the metrics panel (market cap, EV, P/E, P/S, EV/EBITDA, P/B,
  FCF yield, SBC-adjusted FCF yield, SBC as % of FCF, margins, YoY growth, cash, debt, net
  cash, 10-year Treasury, yield minus Treasury). The Treasury over time is on Valuation,
  against the SBC-adjusted FCF yield.
- **Financials**: revenue, EBITDA, operating income, net income, EPS, FCF, FCF ex-SBC
  (total and per share), SBC, buybacks, dividends, diluted shares (weighted average),
  costs and expenses (stacked by type, with the total), cash vs
  debt, margins. A red × marks a value held back by a failing check.
- **Valuation**: historical P/E, P/FCF, P/S, EV/EBITDA and SBC-adjusted FCF yield against the
  Treasury, point in time (each day uses the latest quarter already filed that day).
- **Framework** (Phase 3): "does the business pass the rules?": a scorecard (quality gates
  passed, growth trend / tripwire A, owner EPS, buybacks and diluted shares), then the
  gates one line each (how each is computed on hover), the owner EPS bridge for any fiscal
  year (reported EPS, one-offs, stock pay), buybacks as price paid vs the share price
  (quarter table closed). Company tripwires, premises and the decision log appear once
  `thesis.yaml` / `decisions.yaml` have entries. The spread rule, the not-verified list and
  manual KPIs stay in `terminal framework` and the report, not on the site. Rules live in
  `config/framework.yaml`; company judgment in `companies/<TICKER>/`.
- **Scenarios** (Phase 4): "if you buy at today's close and hold 5 years": Bear / Base /
  Bull tiles (return a year, EPS growth a year, exit P/E, from
  `companies/<TICKER>/scenarios.yaml`) plus a fourth tile,
  "Your scenario" (buy price, years, EPS, growth, exit P/E, target: returns the
  year-5 EPS and price and the highest price for the target; in the browser only,
  never saved). A collapsed Details section keeps the return breakdown, valuation gate,
  price lines, exit-multiple grids and stress cases.
- **Company** (Phase 5): profile from filings (CEO from Form 4 titles, 10-K headcount, SIC),
  beta, Piotroski F-score, website (company.yaml `profile`), insider buys and sells over
  the price chart, and news (8-Ks plus `news.yaml`). Consensus snapshots stay in the
  terminal (`estimates.yaml`), not on the site.
- **Position** (Phase 5, private): position card (mode, caps, weight, tranches, 48-hour
  rule), key debates, the checkpoint calendar, tax lots with the wash-sale window, and the
  portfolio by tier, correlation group and fund look-through. Left out of `--no-prices`.
- Check rows, verification and the Qualtrim reconciliation stay internal: `terminal
  check` / `terminal verify`, reports in `data/reports/`. Failing values are still left
  blank on the charts; the verdict is not shown on the site.

## Daily update

One price a day is enough for this tool. Run `uv run terminal update` after the close, at
about 3:00 PM Pacific or later (Tiingo had the day's close by 2:36 PM Pacific on
2026-12-04). No scheduled task for now: the daily job will run on the host once the site is
hosted (docs/project/04-operations.md has a local `schtasks` recipe if ever wanted). It
needs `SEC_USER_AGENT` and `TIINGO_API_KEY` set. A missed day is harmless: the next run
fetches the full series again (one call).

`fetch` reads the disk cache when it has one and makes no network call; pass `--refresh`
after a new 10-Q or 10-K. Views: `quarterly`, `ttm`, `annual`. Metrics: revenue,
operating_income, net_income, eps_diluted, operating_cash_flow, capex, fcf, sbc,
fcf_ex_sbc, fcf_per_share, fcf_ex_sbc_per_share, diluted_shares, shares_outstanding, cash,
long_term_debt, short_term_debt, total_debt, buybacks.

## Tests

```sh
uv run pytest           # unit tests, NFLX golden tests, site export (all offline)
uv run ruff check .
```

## Layout

- `companies/<TICKER>/` – your judgment: `company.yaml`, `adjustments.yaml`,
  `manual_kpis.yaml`, `thesis.yaml`, `decisions.yaml`, `scenarios.yaml`, `estimates.yaml`,
  optional `news.yaml`
- `portfolio/` – private, git-ignored: `lots.yaml` and `portfolio.yaml` (templates in
  `docs/examples/portfolio/`)
- `src/terminal/sec/` – SEC client (User-Agent, 10 req/s, disk cache) and fact loader
- `src/terminal/normalize/` – fiscal calendar, de-cumulation, splits, metric-to-tag map
- `src/terminal/judgment/` – adjustments (clean view) and manual KPIs
- `src/terminal/metrics/` – quarterly / TTM / annual views, per-share conventions
- `src/terminal/checks/` – checkers, the gate, and the check report
- `src/terminal/prices/` – Tiingo client, split adjustment, FRED Treasury
- `src/terminal/metrics/` also holds `growth.py` (YoY, CAGR, ranges) and `valuation.py`
  (point-in-time multiples)
- `src/terminal/valuation/` – Phase 4 scenario engine (IRR, caps, lines, reverse DCF, stress)
- `src/terminal/sec/filings.py`, `form4.py` – EDGAR index, archive documents, Form 4 parser
- `src/terminal/portfolio/` – lots, tax layer (wash sales), portfolio view
- `src/terminal/reportgen.py` – the research report generator
- `src/terminal/sec/archive.py`, `xbrl.py` – the local filing archive and the XBRL instance reader
- `src/terminal/metrics/kpis.py` – operating KPIs from the archived filings (Operations tab)
- `src/terminal/metrics/technicals.py` – technical map inside the buy zone (Technicals tab)
- `src/terminal/prices/marketwatch.py` – reads hand-downloaded MarketWatch CSVs (price cross-check)
- `src/terminal/checks/verify.py` – Phase 6 verification and the dated discrepancy report
- `companies/<T>/crosscheck/` – dated third-party readings (cross-check only)
- `src/terminal/site/` – site export and the static HTML/CSS/JS in `static/`
- `tests/golden/nflx.yaml` – frozen golden values
- `docs/` – `DATA_NOTES.md` (quirks), `DECISIONS.md` (choices), `CHECKS.md` (checks)
- `data/` – cache, database, reports, exports (git-ignored)
