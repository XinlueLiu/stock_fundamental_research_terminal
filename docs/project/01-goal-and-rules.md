# 01. Goal and rules

## What we are building

A focused equity research terminal covering about 20 companies. **NFLX is first and
is run as a verification project**: every number is
checked against golden values and primary sources before more companies are added.

The terminal:

1. pulls financials straight from SEC filings (XBRL), and keeps the filings locally;
2. normalizes them into quarterly, TTM and annual series, as reported and "clean";
3. applies Lue's judgment from per-company YAML files (one-offs, KPIs, tripwires, scenarios);
4. computes the metrics of Lue's investment framework (owner EPS, gates, spread, IRR band,
   entry / trim / sell lines, position and tax rules);
5. shows everything in a static website (HTML/CSS/JS + Plotly) built from verified data.

It replaces paid tools like Qualtrim for the companies Lue follows. Lue's view (Dec 4,
2026): Qualtrim has no proprietary data, so the terminal should be fully independent of it;
Qualtrim is now only a dated cross-check.

## The method it implements

Lue's investment framework ("Investment Framework and Phased Research Protocol", version
Nov 14, 2026; file `investment_framework.md` at the repo root, committed to this private repo)
is the source of the features. The parts that drive the terminal:

- **Sequence**: Layer 0 business research, Layer 1 tier, Layer 2 valuation, Layer 3
  sizing, Layer 4 sell discipline, Layer 5 tax, Layer 6 behavior.
- **Owner EPS** = non-GAAP EPS minus after-tax SBC plus after-tax acquired-intangible
  amortization (where not already added back), shown as a bridge from GAAP EPS. (The
  terminal's Phase 3 owner EPS follows the brief's simpler definition: diluted EPS minus
  after-tax one-offs. See DECISIONS 22.)
- **IRR band** (primary, the only buy trigger): 5-year IRR at today's price with a 15%
  hurdle for every name. Exit multiple = lowest of the stock's 10-year median owner
  multiple, 25x and the current multiple; 20x cap for decelerating businesses
  ("dead-anchor cap"). Cases rebuilt since Dec 23 instead set each exit by growth and
  moat, normally up to 25x; 30x needs EPS and sales both growing 20%+ (DECISIONS 293).
  A record of steady profits can lift it to the company's own long-run normal, never above 25x
  (294).
- **Case rules** (DECISIONS 295): Base sets the buy price; every Bear is a serious but ordinary
  setback sized on past downturns; the worst on record is a separate stress test; no forecast
  ends at the bottom of a slump; numbers change only for a new fact, a proven error or a rule
  change applied to every company; every change is logged.
  Bear is an ordinary recession, a 2022-style rate rise or an evidenced loss of moat, with
  recovery by the exit year; crashes get a survival check, not a return (296).
- **Gate** (veto only): owner P/E at most 25x, PEG at most 2.0 (growth capped at 20),
  never above 30x.
- **Spread cross-check**: (FCF minus SBC) / market cap minus the 10-year Treasury,
  against the stock's own history. Report only.
- **Sell side**: expected 5-year return at today's price below about 8% means trim
  20-30%; below about 4.5% means sell most.
- **Labels on every key number**: whose ([mine], [cons], [mgmt], [news]) and what kind
  ([filed], [derived], [est]). The terminal uses [filed]/[derived]/[est]/[cf] plus source
  class [M]/[C]/[L].
- **Technical analysis is a supplement only**: it may time adds inside a fundamentally
  set zone, never trigger a sale or move the zone (framework 7.3).

Note: `config/framework.yaml` and the Phase 3 code follow the brief (written before the
Nov 14 framework consolidation); for example the brief's growth gate is "P/E at most 2.5x
forward growth". Aligning them to the Nov 14 framework is part of the paused gap review
(05-open-items.md).

## Non-negotiable rules (from the brief, still in force)

1. **Filings first.** Reported financials come from 10-K / 10-Q XBRL. Earnings-release
   figures are manual inputs tagged [M] until the 10-Q is filed. Aggregators are never
   inputs; they appear only in cross-checks.
2. **Provenance on every stored value** (status filed / derived / est / cf; source class M
   / C / L; filed values keep concept, unit, period, form, accession, filed date; derived
   values keep formula and input ids).
3. **Never invent, interpolate or silently fill a number.** Missing = null with a reason.
4. **SEC fair access**: User-Agent from `SEC_USER_AGENT`, at most 10 requests a second,
   every raw response cached; closed periods never re-fetched without `--refresh`.
5. **Only official APIs or downloads whose terms allow personal use. No scraping of sites
   that forbid it.** (So: MarketWatch CSVs Lue downloads by hand are fine as a backfill
   or cross-check; automated daily scraping of MarketWatch is not. Tiingo is the daily
   price source.)
6. **Company judgment lives in YAML Lue edits**, never hard-coded.
7. **Checks gate output.** A value that fails a check is excluded from reports and the
   site and shown in the review queue.
8. **If a golden value mismatches, stop and show the raw facts behind both numbers.
   Never tune code to hit a number.** Pending inputs are flagged, never back-solved.
9. **Ask before adding a dependency** outside the stack.

## Working rules (how Lue wants the work run)

- **Version branches (from 2026-12-04).**
  - `main`: the latest release (what Lue wants to ship; the hosted site is to be built
    from it, see 05);
  - `v0.1`, `v0.2`, ...: one branch per version. The newest is the development branch,
    where all new work goes; older ones stay as the record of each release (Lue,
    2026-12-04: keep them, do not delete).
  To release: fast-forward `main` to the development branch and branch the next version
  from `main`. Assistants work only on the development branch and never move `main`
  without Lue asking.
  (Before Dec 4 the work was one stacked branch per phase, PRs #1 to #7; all of it is in
  `main` and `v0.1`.) Outside the scheme: `publisher`, an orphan branch holding only the
  built site, force-pushed every night by `terminal publish` (decision 66). It is the one
  push that happens without Lue; never merge it or branch from it.
- **Local first (Dec 4, 2026).** Work happens in the local checkout (macOS, zsh, uv
  since Dec 5; Windows before then). Commit locally; **Lue pushes** when ready. Don't leave work
  only on a cloud branch that Lue then has to fetch.
- **Keep `docs/project/` current after every piece of work** (see README.md here).
- **Plain language** in docs and replies. Lead with the result.
- **Security**: never ask for or paste secrets. `TIINGO_API_KEY` stays in the local
  environment. Configure `SEC_USER_AGENT` with a name and contact email for SEC
  requests. Tiingo data is personal use only: anything for other people must be
  built with `terminal site --no-prices`. Lue's own hosted copy (decision 66) keeps prices
  at an unlisted link with no login, built with `--no-private`; it is for Lue alone and the
  link is not shared.
- **Private data stays out of git**: `portfolio/` (lots, portfolio) is git-ignored, as is
  `data/` (cache, database, site, reports, technical CSVs). The framework file,
  `investment_framework.md`, is committed (Lue, 2026-12-04: the repo is private); the
  site never includes it.
- **Phase research is committed, without position data**: `companies/phase_research/`
  is tracked in git (Lue, 2026-12-20) but never exported to the site. It must never state
  Lue's own position (weights, cost basis, account, lots, trades, broker, employer or
  residence); `tests/test_research_public.py` fails on such lines. Lue's unredacted
  originals stay in the git-ignored `portfolio/phase_research_originals/`. Treat reports
  as read-only apart from that redaction. See 04 for the skill and its scope.
- **Browser use** (when allowed): read only, no downloads, no dialogs; aggregator values
  read this way are stored dated as cross-checks.

## Stack

Python 3.13 (Lue chose it over the brief's 3.12), uv, httpx, pydantic, PyYAML, SQLite (one
file), Typer, pytest, ruff. Front end: static HTML/CSS/JS with Plotly (plotly.min.js
copied from the Python package, no CDN). Streamlit was removed in the static-site branch.
