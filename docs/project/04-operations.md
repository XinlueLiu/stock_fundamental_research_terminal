# 04. Operations

## Where things run

- **Mac checkout (primary since 2026-12-05, local first)**: macOS, zsh, uv. Keep the
  checkout outside synced folders (see 08). Its
  `data/terminal.db` holds the real Tiingo prices and the filing archive (NFLX, MSFT).
  `SEC_USER_AGENT` and `TIINGO_API_KEY` are set in Lue's login shell: an assistant runs the
  terminal through it (`zsh -ic '...'`) so the key is used without being read.
- **Windows checkout (before Dec 5)**: the former primary;
  its scheduled task is disabled (the GitHub job builds the site).
- **An assistant working on the repo** should work in that local folder (Claude: through
  the desktop app's folder access) and commit there; Lue pushes. A cloud container clone
  is fine for experiments, but its `data/` is temporary and lost when the session ends,
  and anything committed only there has to be pushed and then fetched by Lue.
- **Cloud environment limits** seen so far: data.sec.gov, www.sec.gov,
  fred.stlouisfed.org and api.tiingo.com allowed; Stooq and Treasury.gov blocked; the
  Tiingo key is not visible there.

## Setup (once)

```powershell
uv sync
$env:SEC_USER_AGENT = "Your Name contact@example.com"   # replace with your SEC contact
setx SEC_USER_AGENT "Your Name contact@example.com"      # permanent, new shells
setx TIINGO_API_KEY "<your key>"                           # never paste it into chat or git
```

Other environment variables:

- `TERMINAL_HOME`: use another folder as the project root (tests and previews use it).
- `TERMINAL_TODAY=YYYY-MM-DD`: pin "today" for date windows (reproducible runs, tests).

## Commands

| Command | What it does |
|---|---|
| `uv run terminal add MSFT` | start a company: drafts `companies/MSFT/company.yaml` from SEC data (CIK, name, fiscal year end) and blank judgment files; never overwrites (decision 86) |
| `uv run terminal survey MSFT [--match azure]` | every dimensioned or company-specific fact in the archived 10-Q / 10-K XBRL: concept, member, periods and quarters covered, latest value (the raw material for kpis.yaml) |
| `uv run terminal textscan MSFT '<regex>' [--docs primary] [--anchor ...]` | test a kpis.yaml `text_metrics` pattern against every archived earnings release (or 10-Q / 10-K): the sentence matched in each, or no match |
| `uv run terminal onboard MSFT` | the onboarding report: XBRL concept used per metric, periods with no value and why, override leads, `bases` and the restatement bridge, all checks → `data/reports/MSFT-onboarding-<date>.md` |
| `uv run terminal run NFLX` | everything in order: fetch, build, filings, archive, Treasury, prices (if the key is set), check, then the technical map and the site (`data/site/index.html`, with every company built on this machine; any not built yet are named and left off), then the quarterly table |
| `uv run terminal update` | the daily job for all companies: closes, Treasury, filing index and new filings into the archive, checks, technical map per company, site export (every built company, as `run`). It does not refresh companyfacts: after a new 10-Q or 10-K, run `fetch NFLX --refresh` then `build NFLX` |
| `uv run terminal fetch NFLX [--refresh]` | SEC companyfacts → cache + facts; for a company with `fx_series` (TSM), also that FRED exchange-rate series |
| `uv run terminal build NFLX` | normalize to quarters / FY, reported and clean |
| `uv run terminal check NFLX` | all checks + golden values; writes `data/reports/` |
| `uv run terminal show NFLX [--metric m --view quarterly/ttm/annual --clean --convention a/b --provenance]` | tables in the terminal |
| `uv run terminal export NFLX --csv` | `data/exports/NFLX.csv` with provenance |
| `uv run terminal prices NFLX [--refresh]` | Tiingo daily prices from Jan 1 eleven years back (`PRICE_HISTORY_YEARS` in `pipeline.py`, decision 256), whatever year the fundamentals start; a later listing starts at its first trade. Without `--refresh` a cached file is reused as it is, so after the depth changes run `update` (it refreshes every company) or `prices T --refresh` |
| `uv run terminal treasury` | FRED DGS10 |
| `uv run terminal framework NFLX` | Phase 3 numbers |
| `uv run terminal decide NFLX --decision hold --price 63.95 --reason "..."` | append to the decision log; for the passed-ideas log use `--decision pass --buy-zone "<= $64" --wrong-if "..."` |
| `uv run terminal tripwires` | tripwires and baselines of every company for the daily newsletter prompt (fiscal periods, no dates, escalation wording) → `data/exports/newsletter-tripwires.md` |
| `uv run terminal value NFLX` | Phase 4 valuation, plus expected return and the gate at today's price, and the sensitivity grid |
| `uv run terminal filings NFLX` | EDGAR index, Form 4s, headcount (also run by `run`) |
| `uv run terminal company NFLX` | profile, Piotroski, beta, revisions, insiders, news |
| `uv run terminal position NFLX` | position card, tranches, debates, calendar, lots, wash sales |
| `uv run terminal portfolio` | weights by tier and correlation group, fund look-through |
| `uv run terminal report NFLX` | Markdown research report |
| `uv run terminal archive NFLX [--offline]` | Phase 6 filing archive, then operating KPIs |
| `uv run terminal verify NFLX` | Phase 6 verification report (exit code 1 on a fail) |
| `uv run terminal technicals NFLX` | technical map: prints trend, momentum, zone and 1Y levels; writes `data/reports/NFLX-Technical-Map-MonDD-YYYY.md` |
| `uv run terminal site [--no-prices] [--no-private] [--out DIR]` | export + write `data/site/`; `--no-prices` for anything others can see; `--no-private` drops only the Position tab (Lue's hosted copy; the home page keeps the next-print date); also writes `data/summary.js` for the home page |
| `uv run terminal consistency [TICKER] [--gate]` | the framework's rules (12) on every stored figure: what to compare with the filing, and what was not checked; writes `data/reports/consistency-latest.md`. `--gate` fails when a company marked `reviewed` has an unexplained finding (decision 315) |
| `uv run terminal gaps [TICKER] [--info]` | every blank or thin spot on the dashboard, tab by tab, with the reason the data gives (decision 200); reads `data/site/` (run `terminal site` first); writes `data/reports/gaps-latest.md` |
| `uv run terminal publish` | `site --no-private` into `data/publish/` (this repo, orphan branch `publisher`), commit, force-push to `publisher` only; Cloudflare Pages serves it (see Publishing) |
| `uv run terminal dashboard` | `site`, then open it in the browser |

Fresh-machine sequence for the current branch:

```powershell
git fetch origin; git checkout v0.9; git pull     # or main for the latest release
uv sync
uv run terminal run NFLX
uv run terminal verify NFLX
uv run terminal site
```

## Daily update (by hand for now)

Run `uv run terminal update` after the close. Tiingo had the day's close by 2:36 PM
Pacific on 2026-12-04, so run it at about 3:00 PM Pacific or later; earlier, the latest bar
is the previous day's. It refreshes prices, DGS10 (one day behind, FRED posts the next
day) and the EDGAR index, then rebuilds checks, the technical map and the site.

**Nightly job on GitHub (decision 67):** `.github/workflows/nightly.yml` rebuilds the
hosted site from `main` every night at 04:59 UTC (8:59 PM Pacific standard time, 9:59 PM in
daylight time; GitHub may start it some minutes late), so the PC can be off. Steps: check
out `main`, and `publisher` alone (depth 1) into `data/publish`; `uv sync --frozen`;
restore `data/terminal.db` and `data/cache/` from the Actions cache; for each company
`fetch --refresh`, `archive` (new filings only; before the build, because company concepts such as `snps:` amortization are read from the archive) and `build` (new 10-Q / 10-K numbers arrive by themselves), then
`update`, then `publish`; save the cache. With no cache (first run, or 7 days without a
run) the same steps rebuild everything from SEC, Tiingo and FRED. A failing check still
publishes (failing values are held back) and marks the run failed. The job sees only what
is committed on `main`; its database is separate from the PC's.

A download that fails on the provider's side does not fail the night (run #15, Dec 12:
Tiingo refused the 51st call of the hour, and one SEC 502 failed KKR's archive). Tiingo's
free plan allows 50 calls an hour; `update` makes one per company plus one for SPY (the
beta benchmark, shared), 33 for 32 companies. Tiingo and SEC retry 5xx and network errors
(Tiingo 3 tries, SEC 5, waits 1, 2, 4, 8 s); after a Tiingo 429 no more price calls are
made that run. Such a failure exits 75 and keeps the stored data; `update` goes on to the
next step and company and ends with `skipped: <ticker> <step>` lines. `archive` leaves a
filing SEC cannot fully serve incomplete, archives the rest, names it and exits 75; the next
run tries it again. Two such filings in a row stop it: SEC itself is down. The job lists those
as warnings in the run summary and stays green; any other failure (a failing check, a
404, a missing key) still fails it. FRED (the Treasury yield and the foreign filers'
exchange rates) counts as the provider's side: `treasury` and `fetch` both exit 75 when it
fails, and `fetch` keeps the SEC facts it stored (run #29, Dec 21: FRED answered the
runners with 403). With `FRED_API_KEY` set (a repository secret, also usable on the
PC) both use FRED's API instead of the keyless CSV.

Setup (Lue, once): repo Settings > Secrets and variables > Actions: add `TIINGO_API_KEY`,
`FRED_API_KEY` (free, fredaccount.stlouisfed.org) and `SEC_USER_AGENT` (same values as on the PC). The workflow must be on `main` (GitHub runs
schedules only from the default branch). Start the first run by hand: Actions > Nightly
site > Run workflow. Once it is green, disable the Windows task below
(`Disable-ScheduledTask -TaskName ResearchTerminalNightly`); otherwise both push
`publisher`, and the PC's copy comes from whatever branch is checked out.

**Nightly task on the PC (decision 66; replaced by the GitHub job, kept as a fallback):**
the Windows scheduled task
`ResearchTerminalNightly` runs `scripts/nightly.ps1` every day at 8:59 PM Pacific
(11:59 PM Eastern; both zones change for daylight saving together): `terminal update`, then
`terminal publish`. Publish runs even if update exits 1 (a failing check only holds values
back). Output: `data/logs/nightly.log`. The task wakes the PC from sleep ("Allow wake
timers" must be on in Windows power options) and runs as soon as possible after a missed
start; it does not run while the PC is shut down or Lue is logged out. It reads
`SEC_USER_AGENT` and `TIINGO_API_KEY` from the user environment (`setx`). A missed day is
harmless.

```powershell
Start-ScheduledTask ResearchTerminalNightly                    # run it now
Get-ScheduledTask ResearchTerminalNightly | Get-ScheduledTaskInfo   # last / next run
Unregister-ScheduledTask ResearchTerminalNightly -Confirm:$false     # remove it
```

## Tests and lint

```powershell
uv run pytest -q        # 190 tests, all offline (frozen SEC fixtures, synthetic prices)
uv run ruff check .
uv run ruff format --check .
```

Run them before every commit. If a golden value fails: stop, show the raw facts, never
tune (01-goal-and-rules.md).

Browser checks with the OpenCode in-app browser (Mac, 2026-12-05): its `click` tool works
only on the tab in front (`tabs.focus`) and only with the page scrolled to the top: once the
page is scrolled it fails with "DOM.getNodeForLocation: No node found". To click something
lower down, hide the cards above it (`style.display = "none"`) and `scrollTo(0, 0)`, then
click. Plotly legends and plain card areas have no ref; test those with `evaluate`.

Windows note: this PC's default text encoding is GBK, so any file read must pass
`encoding="utf-8"` (two tests that did not were fixed on `claude/technicals`).

On a machine whose database predates the Technicals work (now in every branch), run
`uv run terminal prices NFLX` once: the `prices` table gains high/low/volume columns, so it
is rebuilt (from the Tiingo cache, no download).

## OpenCode agents (settings)

- `.opencode/opencode.jsonc`: default agent `lead`; the built-in `explore` agent runs on
  `opencode/deepseek-v4.1-flash-free#high` regardless of the lead's model.
- `.opencode/agents/`: `lead` (primary) sets `model: claude-agent/opus#medium`; `coder`
  sets `opencode/deepseek-v4.1-flash-free#high`; `reviewer` sets **no** `model:` line since
  2026-12-15, so it inherits the model of the session that launches it (the lead's).
  OpenCode docs (opencode.ai/docs/agents#model): "A subagent uses its configured model, or
  inherits the parent session's model when none is configured."
- Switch the lead's model in the session; no config edit is needed.

## Adding a company (v0.4)

The full method (what to ask Lue, source order, traps, chart patterns, a session prompt)
is [09-adding-a-company.md](09-adding-a-company.md). For a company that files 10-K / 10-Q
with the SEC (non-SEC names such as TCEHY need a manual path, not built yet):

1. `uv run terminal add TICKER`: drafts `companies/TICKER/company.yaml` (CIK, name, fiscal
   year end) and blank judgment files. Never overwrites.
2. `uv run terminal run TICKER` (fetch, build, filings, the 10-year archive, prices, checks,
   site; the archive takes minutes the first time).
3. `uv run terminal onboard TICKER`, then read `data/reports/TICKER-onboarding-<date>.md`:
   which XBRL concept each metric used, metrics with no values (with leads), fails. Fix in
   company.yaml with a reason each time: `history_start` (a restated early year, MSFT
   FY2016), `concept_overrides`, `fact_exclusions`, `rounding_tolerances`, `splits` (with
   the 8-K), `bases` (a restatement or a large acquisition; decision 99). Rebuild
   (`terminal build`) and re-run until 0 fails. For `bases`, the first filing that restates
   history and the divested amount it states go in `restatements`; `terminal check` then
   runs `restatement_bridge` and must show it pass (SNPS is the worked example).
4. Operating metrics (optional): `companies/TICKER/kpis.yaml` (template
   `docs/examples/kpis.yaml`; see NFLX and MSFT): `metrics` (concept + dimension member
   from the company's own XBRL, listed by `terminal survey TICKER`), `text_metrics`
   (figures stated only in the text, each pattern tested with `terminal textscan`), `charts` (the Operations tab),
   `glossary`. Then `terminal archive TICKER --offline` and `terminal site`.
5. Figures not in any filing go in manual_kpis.yaml with source and date: `filed` for an
   8-K exhibit or release, `stated` for an earnings call ([mgmt]).
6. One-offs in adjustments.yaml (the Exclude switches); scenarios.yaml only with the
   owner's stated inputs.
7. Commit the company folder; the nightly job picks it up from `main`.

## Phase research (committed, no position data)

Use the `phase-research` skill for a full run or light refresh. Check
`docs/project/10-phase-research-progress.md` for status.

- Required local reference:
  `companies/phase_research/Phased-Stock-Research-Framework-Dec15-2026.md`. If it is
  missing, the skill stops; do not run from memory.
- Write a new dated file in `companies/phase_research/Group-*/` for each run. Never
  overwrite raw reports or prior runs. The tree is committed (since 2026-12-20) but stays
  out of site exports. Never write Lue's position into a report: no weights, cost basis,
  account, lots, trade dates or prices, broker, employer or residence. If a step needs
  them, ask Lue in chat or keep them in the git-ignored `portfolio/`.
  `tests/test_research_public.py` fails on such lines. Unredacted originals of the first
  39 files: `portfolio/phase_research_originals/`.
- Rerun after new earnings or if the prior report predates 2026-11-22; otherwise refresh.
  Keep the capped research-date exit multiple fixed on price-only updates.
- Filings first. No price in Phase 1. Stop at Phase 3 unless Lue explicitly authorizes
  private Phase 3.5 or 4 analysis. No trading instructions; decisions stay deferred (05).
- SNPS and CDNS are numbers-only runs: numbers and tie-outs, no rewritten narrative.
- Shared hyperscaler cases (terminal cases, decisions 284, 287 and 300): `uv run python
  scripts/hyperscalers_dec2026.py`. It runs the four engines below; their own reports still
  reproduce from them. `scripts/owner_multiple_history.py` prints their multiple history (Mac only).
  `BEAR_SPEND` is the Bear path that SPGI reads; `OLD_BEAR_SPENDING` keeps the December 23 path for
  the chip companies' "old Bear" stress tests.
- Survival sums, no return: `uv run python scripts/cloud_survival_dec2026.py` for the four and TCEHY
  (decision 300; also prints how far each Bear's profit falls) and `uv run python
  scripts/steady_survival_dec2026.py` for MA, V, SPGI, CNSWF, ISRG, AXON, AAPL and NFLX (301).
- GE and SAFRY cases (terminal cases, decision 304): `uv run python scripts/<ge|safry>_dec2026.py`.
  `cfm_dec2026.py` holds what they share (CFM56 and LEAP inputs, the airline downturn, exits), so
  change it for both. Survival sums: `uv run python scripts/aero_survival_dec2026.py`.
- CP cases (terminal cases, decision 305): `uv run python scripts/cp_dec2026.py`, built in C$ and
  divided by C$1.4339 per US$; it also prints the stress tests and what moves Base. Survival sums:
  `uv run python scripts/cp_survival_dec2026.py`.
- BRK-B cases (terminal cases, decision 306): `uv run python scripts/brkb_dec2026.py`; it also prints
  what the price pays for each part, the checks beside Base and the stress tests. Survival sums:
  `scripts/brkb_survival_dec2026.py`. What buyers paid before: `scripts/brkb_multiple_history.py`.
  Its investments grow, so scenarios.yaml says `base.non_core_grows: true`: the base figure is today's
  and each case states its own at the exit. Update today's figure at each 10-Q.
- CEG cases (terminal cases, decision 307): `uv run python scripts/ceg_dec2026.py`; survival sums in
  `scripts/ceg_survival_dec2026.py`.
- BAM and BN cases (terminal cases, decision 308): `uv run python scripts/bam_dec2026.py`, then
  `scripts/bn_dec2026.py`, which reads it, so change BAM first. BN's exits are results of a sum of
  parts: after any change copy EPS, exit and value together into scenarios.yaml. Survival sums:
  `scripts/brook_survival_dec2026.py`. `ordinary_bears_dec2026.py` now holds only shared sums.
- TCEHY cases on the same rules (terminal cases, decisions 285, 286 and 300): `uv run python
  scripts/tcehy_dec2026.py`, in RMB; the site divides by 6.7088.
  `scripts/tcehy_multiple_dec2026.py` prints the multiple history (Mac only: local prices).
- TSM, AVGO, ASML, SNPS, CDNS, QCOM and INTC cases (terminal cases, decisions 289–291 and 299;
  Base and Bull from 289–291, shared ordinary-downturn Bear from 299): `uv run python
  scripts/<ticker>_dec2026.py`. Each Bear script also prints its separate stress tests (customers
  designing their own chips, AI replacing work or licences, China; each keeps its approved exit).
  TSM and AVGO use the four's spending; ASML follows TSM, so change TSM first.
- Chip survival sums (decision 299): `uv run python scripts/chips_survival_dec2026.py`. No
  return; simple cash sums beside the seven Bears, ASML in EUR billions and the rest in US$,
  with Bear's fall in operating profit printed for each company.
- NFLX, CNSWF, AAPL, ISRG, AXON and MA cases (terminal cases, decisions 293 and 301): `uv run python
  scripts/<ticker>_dec2026.py`. CNSWF's EPS is free cash flow to shareholders a share; AXON's
  script also prints its growth check.
- MLM, VMC and ROAD cases (terminal cases, decision 298): `uv run python
  scripts/<ticker>_dec2026.py`. Each also prints the full 2008-11 repeat against its loan limit;
  that is a stress test with no return. The construction slump is shared, so change all three.
- WM and GFL cases (terminal cases, decisions 293–298): `uv run python scripts/wm_dec2026.py`
  and `uv run python scripts/gfl_dec2026.py`. WM uses US$ owner EPS; GFL uses US$ owner cash
  a share and prints the C$ cash bridge and comparisons with WM. The site takes the Dec 18
  forecast endpoints as fixed and uses GFL's 2027 Base cash a share as its starting figure;
  the model starts dividends from each case's 2027 cash and reprices buybacks at Dec 22.
- V and SPGI cases (terminal cases, decisions 292, 300 and 301): `uv run python scripts/<ticker>_dec2026.py`.
  SPGI's AI rating fees follow the four hyperscalers' spending; its Bear reads `BEAR_SPEND`.
- AMZN Dec 23 model: `uv run python scripts/amzn_dec2026.py`.
- GOOGL Dec 22 model: `uv run python scripts/googl_dec2026.py`.
- MSFT Dec 22 model: `uv run python scripts/msft_dec2026.py` prints the
  operating, equipment, funding and valuation tables offline. It imports the
  frozen December 15 forecast, not its database-dependent command. Run
  `uv run pytest -q tests/test_msft_{fleet,dec2026}.py tests/test_research_public.py`.
- META Dec 22 snapshot: `uv run python scripts/meta_dec2026.py` prints the dated
  FY26E–31 annual and valuation tables offline. `scripts/meta_dec2026.yaml` is the
  research-only scenario input (JSON subset of YAML); filing constants and the frozen
  market snapshot are in the script. Neither file feeds the site. Check the tables with
  `uv run pytest -q tests/test_meta_dec2026.py tests/test_research_public.py`.
- META same-day r2: `uv run python scripts/meta_dec2026_r2.py` prints the revised
  scenario tables using the original engine and `scripts/meta_dec2026_r2.yaml`.
  Run `uv run pytest -q tests/test_meta_dec2026_r2.py tests/test_research_public.py`.
  Offline research only; prices and filing anchors are not refreshed.

## Git workflow (local first)

Code branches, plus `publisher` (built site only, pushed nightly by `terminal publish`;
see Publishing): `main` (latest release: `v0.8` at `a9911b4`),
`v0.1` to `v0.8` (kept releases), `v0.9` (development). See 03 "Branches".

```powershell
git checkout v0.9                       # the development branch
# ... work, tests ...
git add -A; git commit -m "..."
# Lue: git push origin v0.9
```

Release (only when Lue asks), e.g. v0.4 -> release, start v0.5:

```sh
git checkout main; git merge --ff-only v0.4     # main = v0.4 (fails if not a fast-forward)
git checkout -b v0.5 main                       # new development branch; v0.1-v0.4 stay
git push origin v0.4 main v0.5
```

The first nightly run after a release that adds a company downloads that company's filing
archive into the Actions cache (MSFT: about 560 MB, 80 filings): expect it to run several
minutes longer once.

## Data you add by hand

- `companies/<T>/*.yaml`: judgment (see 02 for each file).
- `portfolio/lots.yaml`, `portfolio/portfolio.yaml`: private (templates in
  `docs/examples/portfolio/`).
- `data/technical/<ticker>/`: MarketWatch "Download Data" CSVs (NFLX 2019-2026 are there;
  split-adjusted, volume adjusted too). Read by `terminal check` as the second price
  source (check `verify_prices_marketwatch`). Download by hand only (its terms forbid
  automated downloads); overlapping files are fine (a date two files report differently
  is flagged).
- `companies/<T>/crosscheck/<source>-<date>.yaml`: third-party readings, dated.

## Reading Qualtrim in the in-app browser (cross-checks only)

Tested 2026-12-04 on Lue's PC: Lue is logged in to Qualtrim in the OpenCode desktop app's
browser, so `https://www.qualtrim.com/app/insights/<TICKER>` opens on his subscription.

- Load the browser skill, open the page with `tools.browser.tabs.open({ url })`, wait, then
  `snapshot`: the panels (Valuation, Cash Flow, Margins & Growth, Balance) are text and can be
  read directly; the Quarterly / Quarterly (TTM) / Annually toggles are tabs.
- Each chart card has an expand button right after its heading (the Revenue one has no
  label; others are "Expand chart" / "Expand price chart"). **The browser's `click` tool
  fails on this display** ("DOM.getNodeForLocation: No node found", 150% scaling). What
  works: `evaluate({ tabID, ref, script: "(el) => { el.scrollIntoView({block:'center'}); el.click(); return true; }" })`.
- The expanded chart is a dialog ("Revenue - NFLX") with a range picker (default All), the
  1Y / 2Y / 5Y / 10Y growth rates as text, a Close button and a "Download chart" button.
  Bars are drawn on a canvas, so per-period values need hovering or the chart's data, not
  the page text.
- Rules: read only. No downloads (do not press "Download chart"), no settings, no dialogs
  other than the chart's own. Store what is read dated in
  `companies/<T>/crosscheck/qualtrim-<date>.yaml`; it is never an input. Ad-hoc reads with
  Lue's go-ahead only, not a scheduled scrape.
- Reading the chart data (Lue, Dec 7 2026: allowed): the page loads it from
  `/api/insights/<T>/chart-flex/<type>/quarter` and `/api/insights/<T>/kpi-charts-flexible?range=quarter`.
  Read it from the network log (`network.get` with the body); when the log truncates a body,
  a plain `fetch` GET to the same endpoint inside the page, on Lue's session, is fine. Only
  the endpoints the page itself uses, a handful per company, nothing else.

## Publishing

Tiingo's free plan forbids redistribution. Anything another person can open must be built
with `terminal site --no-prices` (drops prices, the Position tab and third-party
cross-check values). No site for other people is hosted.

**Lue's hosted copy (decision 66).** For Lue to open from anywhere, with no login, at an
unlisted Cloudflare Pages link that is not shared. Built with `--no-private`: prices,
Technicals and everything else stay, the Position tab (lots, holdings, weights) is left
out. Any build that leaves the PC (`--no-prices` or `--no-private`) also gets `robots.txt`
(disallow all) and `_headers` (`X-Robots-Tag: noindex, nofollow`, read by Cloudflare
Pages) so search engines do not list it.

```
data/publish/  = clone of this repo, on the orphan branch `publisher` (build output only)
terminal publish → site --no-private into data/publish → commit → force-push to publisher
                 → Cloudflare Pages (production branch: publisher) deploys it
```

The repo stays private; only the built site is visible, at the `pages.dev` link.
`publisher` shares no history with `main` / `v0.x` and holds one commit, amended and
force-pushed each run, so it does not grow by the 2 MB data file per day. The push uses an
explicit refspec (`HEAD:refs/heads/publisher`), and `terminal publish` refuses to run unless
`data/publish` is on `publisher` and that branch shares no history with any other branch,
so it can never overwrite a code branch or publish the code checkout. The commit's author
and committer are always `terminal-publish <terminal-publish@users.noreply.invalid>`, never
your git identity; a commit made under any other identity is re-made on the next run.

Set up on 2026-12-04 (already done on Lue's PC):

```powershell
git clone -q --no-checkout . data\publish
git -C data\publish remote set-url origin (git remote get-url origin)
git -C data\publish switch -q --orphan publisher
git -C data\publish config core.autocrlf false   # push the files byte for byte
```

Left for Lue (once):

1. `uv run terminal publish`: the first push creates `publisher` on GitHub.
2. In Cloudflare: Workers & Pages → Create → Pages → Connect to Git → this repo (grant the
   Cloudflare GitHub app access to it). Production branch `publisher`, framework preset
   none, no build command, build output directory `/`. Pick a hard-to-guess project name:
   it becomes the `<name>.pages.dev` link.
3. **Then Settings → Builds & deployments → Branch control → Preview branches: None.**
   Otherwise every push to a version branch or `main` deploys the code tree (companies/ YAML, docs)
   to a preview link.
