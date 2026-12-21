# Company review: one company's Operations and Financials tabs

The checklist used in the December 2026 review (BAM to MA, worklog 2026-12-20). One agent
reviews one company; the lead reads its report and diff, checks one number, rebuilds the
site and commits. Rules from 01 apply throughout: every number comes from a filing or a
typed source with its citation; never back-solve; ask before a dependency.

## Scope

- Edit only `companies/<T>/` (kpis.yaml, company.yaml, manual_kpis.yaml) and, for a text
  pattern, a test in `tests/test_<t>_text.py` or `tests/test_<t>*.py`.
- Shared code (`src/`, `app.js`, `styles.css`) is the lead's: describe the problem and the
  fix in the report instead of editing it.
- Do not commit. Do not run `terminal site` into `data/site`; build your own copy:
  `uv run terminal site <T> --out /private/var/folders/jd/rdmft2f9165_brzkr9jfk6vc0000gn/T/opencode/site-<T>`.
- `uv run terminal run <T>` and `uv run terminal check <T>` after a change (no `--refresh`:
  FRED rate-limits). `terminal archive <T>` only if exhibits or filings are missing.
- Several agents share `data/terminal.db` (rollback journal, 5 s lock wait), so wrap every
  `terminal` command in one lock: `lockf -k /private/var/folders/jd/rdmft2f9165_brzkr9jfk6vc0000gn/T/opencode/terminal-db.lock uv run terminal run <T>`.

## Tools (in `data/googl-pilot/`, git-ignored)

- Screenshots: `SITE=<copy>/index.html OUT=<dir> node tab-sheet.mjs '["<T>"]' operations`
  (and `financials`); writes `<OUT>/<tab>-<T>.png` (1440 px, Compact). Crop with
  `sips -c <h> <w> --cropOffset <y> <x>`; read the crop, not the whole page, to save context.
- Evaluate in the page: `SITE=... node cdp-eval.mjs <T> operations "<js expression>"`
  (e.g. a chart's `data`, `_fullLayout.xaxis.range`).
- Scans of the export: `python3 ops-stale.py <copy>/data` (series that end early or are
  empty), `python3 fin-scan.py <copy>/data` (Financials metrics blank in the TTM view).

## What to check, chart by chart

1. **Stale or empty series.** A trace that stops years before the chart (AMZN backlog at
   2020) or has no points. Find out why: a concept no longer tagged (read the 10-Q text; a
   `text_metrics` pattern, `instant: true` for a balance), a member renamed
   (`member_aliases`, after confirming the same figure under both names), exhibits not
   archived (MA). Stopped by the company (ASML bookings, NFLX memberships): leave it; the
   band says "Last reported".
2. **Default focus.** The band under the chart must describe the chart's subject. Set
   `focus:` in kpis.yaml when the default picks a side series: refund bars over a margin,
   gross debt in a "Net debt" chart, total growth in an "Organic growth" chart, GAAP EPS
   where the company's measure is operating EPS, a lumpy quarter where a twelve-month line
   exists, a stacked total that leaves out corporate costs.
3. **Two totals.** A stacked chart with its own filed total line gets a second, summed
   "Total" chip. Name the filed line exactly `Total` (put any qualifier in `sub`).
4. **Axis units.** `div`, `prefix`, `suffix` must fit the stored values (manual values are
   in whole units unless the file says otherwise). Tick labels like "$1.5BM" or "$15MB"
   mean a missing or wrong `div`; a stray `scale:` on one trace is a leftover.
5. **Numbers.** For every figure you change or newly show, check one value against the
   source (database row and the filing sentence or table) and report both.
6. **Financials.** Cards that read "Not reported" or show gaps: read the `null_reason` in
   `quarters` (`sqlite3 data/terminal.db`). A concept the company tags differently is a
   `concept_overrides` entry in company.yaml, with the filing line and accession in a
   comment (BAM buybacks). Combined concepts that mix in something else (AVGO amortization
   with right-of-use) stay blank and go in the report.
7. **Basis breaks.** Figures across an acquisition or restatement carry "*" and a footnote
   (decision 243); check the footnote names the right break.

## Report (what comes back to the lead)

- Per change: file, what and why, the before and after figure, the source checked.
- Shared-code problems found, with the evidence (screenshot crop path, values).
- Questions for Lue: judgment calls not made (colour of a debt increase, lumpy quarterly
  flows, a company to switch to half years).
- Test and check results: `uv run pytest -q`, `uv run ruff check .`, `terminal check <T>`.
