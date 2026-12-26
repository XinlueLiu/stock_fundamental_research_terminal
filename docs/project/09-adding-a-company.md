# Adding a company: the playbook

What MSFT taught (v0.4, Dec 6-7, 2026), written so the next company (GOOGL, AMZN, ...) takes
a session, not three. 04 "Adding a company" is the short command list; this is the full
method. The rules in 01 apply throughout: no invented numbers, never back-solve, tag every
figure's source.

The rules every figure must meet, and which of them a script checks: the table in [12](12-data-review-log.md).

## 0. What to get from Lue first

- **The report** (Phases 1-4 for the company): its thesis, tripwires (T1..), leading
  indicators (L1..), the charts it asks for, and the valuation inputs. The Operations tab
  draws the report's charts; the tripwire lines on them are only the ones Lue set.
- **Tier and correlation group** (company.yaml, [L]).
- **Scenario inputs** he states (year-5 owner EPS per case, multiple, probabilities). Enter
  only what is written; bear / bull given as returns or rules are left pending (05), never
  solved backwards from the returns (decision 94).
- **Peers** a chart compares against (they must be companies in the terminal).

## 1. Standard tabs (an hour, mostly waiting)

```sh
uv run terminal add TICKER          # company.yaml + blank judgment files
uv run terminal run TICKER          # fetch, build, 10-year filing archive, prices, checks, site
uv run terminal onboard TICKER      # data/reports/TICKER-onboarding-<date>.md
```

Read the onboarding report and fix in company.yaml, each with a `reason`, until `terminal
check TICKER` has 0 fails:

| Symptom | Fix | MSFT example |
|---|---|---|
| The first year's quarters do not add to the year | `history_start` (a restatement mixed with original figures) | FY2016, ASC 606 (decision 88) |
| A later filing restates earlier periods, or a large acquisition closes inside the history | `bases` (restatements / acquisitions) | SNPS: continuing operations, Ansys (decision 99) |
| A metric picked the wrong concept | `concept_overrides` | none |
| One bad fact | `fact_exclusions` | none |
| A tag is renamed, so a year's quarters are first filed under it a year later, already restated | `fact_exclusions` with `last_filed: true`: the build reads the year as last filed (SPGI 2016, decision 322) |
| After a sale, the old quarters without it are printed in an 8-K before the first 10-Q | type them in `filed_quarters.yaml` and list the 8-K under `recast_filings` in `bases` (SPGI, decision 322) |
| Later 10-Qs re-file a year's year-to-date figures on a new basis the year's 10-K does not have yet | `fact_exclusions` with `first_filed: true` (keeps the first-filed value) | WM: accretion moved into D&A in 2026 (decision 136) |
| Quarters miss the year by a rounding | `rounding_tolerances` (cite the rounded text) | depreciation "$11.1 billion" (decision 93) |
| A company files every dollar figure in whole millions, so YTD differences and quarter sums miss by $1M | `rounding_tolerances: {default: {unit_usd: 1000000, reason}}`, and a metric filed coarser gets its own `unit_usd` | META: depreciation in tens of millions (decision 119) |
| A company changed the precision it files at (thousands, then millions) | `rounding_tolerances: {default: {unit_usd_from: {"2015Q1": 1000, "2024Q1": 1000000}, reason}}`, the first period at each unit | MLM: thousands, $0.1M, whole millions (decision 168) |
| A metric missing that is a sum of two others | a fallback in `normalize/build.py derive` | D&A = depreciation + amortization (decision 95) |
| No operating income printed, but every operating cost is | `operating_income_from_costs`: `costs`, `if_printed` (lines shown only in some periods), `nonoperating_costs`, `nonoperating_income`, `reason`. `cost_of_revenue: false` where the statement has no such line | GE, BAM (decision 310) |
| Pay is printed as a cost line of its own | `concept_overrides: {personnel: [...]}` adds a Compensation part to the costs chart; never where pay sits inside other lines | BAM |
| Net income over diluted shares does not give the filed EPS | `concept_overrides: {net_income: [...]}` with the line the EPS note uses | BAM: `NetIncomeLoss` was before outside owners' share |
| A figure is right but would mislead (whole businesses, mostly other owners') | `card_notes: {revenue: "Whole businesses, including the outside owners' share."}`, one plain sentence | BN |
| A Financials card stays empty | `blank_reasons: {sbc: "GE gives stock pay once a year, in its 10-K."}`, short and plain; a test requires it | GE (decision 310) |
| A split in the history | `splits` with the 8-K | none |

Check the latest quarter and year in two official places, the filing and the earnings release
(decision 309), and give every blank a reason: not disclosed (documents named), can be worked out, or our
gap. A chart that leaves out a filed line says so. KPIs come from the company's story: keep one that
tests it, drives a case or feeds a warning sign, and note why any other was left out. Call transcripts
count, marked [mgmt]. No analyst estimates.

While Lue still has it, cross-check against a third party (Qualtrim, read-only, Lue's session): store the
readings as `companies/TICKER/crosscheck/<source>-<date>.yaml` and run `terminal verify
TICKER`. A difference is explained by a definition (DATA_NOTES), never tuned away.

**Software (decision 324).** Free cash flow takes off cash spent on software at every company. Read the investing section and the property note of the latest 10-K, the latest 10-Q and one old year, then fill in
`software` in `company.yaml`: `in_capex`, `own_line`, `no_line` or `mixed`, with the filing in `reason`. For `own_line`, name the tag in `concept_overrides` under `software_spending`. List a printed line you leave alone in
`not_subtracted`. A line that mixes software with something else goes to Lue in 05. `terminal consistency` (R5) reports a missing answer.

### 1b. Basis breaks: a restatement or a large acquisition

A later 10-K/10-Q can restate earlier years (a divestiture, a segment recast) and a large
acquisition makes the year before and the year after different businesses. Neither is a
growth rate. Put the break in `company.yaml`:

```yaml
bases:
  restatements:
    - id: continuing_ops          # short id, used in the site key
      label: "Continuing operations"
      first_filing: 2024-05-24    # the first filing that reports the restated figures
      annual_from: 2022           # first fiscal year restated
      quarterly_from: 2023Q1      # first quarter restated
      reason: "SIG divested; FY2024 10-K Note 3 restates FY2022-FY2023"
      bridge:                     # what the restatement removed, from the filing
        - metric: revenue
          period: 2022FY
          usd: 465828000
          source: "FY2024 10-K ..., Note 3, SIG revenue FY2022"
  acquisitions:
    - id: ansys
      label: "Ansys acquired"
      closed: 2025-07-17
      source: "8-K, Jul 17 2025"
```

What the build then does: periods before the break keep the original value and filing date
(as first filed); periods at/after it use only facts filed on/after `first_filing`; a
restated Q1 is the restated H1 minus the restated Q2; a restated FY uses its own value;
a FY or TTM that would mix bases is NULL "basis break", not a sum. Growth, CAGR, estimate
YoY and valuation medians do not cross a break; the site draws a dashed marker and leaves
the rate blank. `terminal check` runs `restatement_bridge`: first filed minus restated must
equal the stated divested amount (SNPS 2022FY $465.828M, 2023FY $524.605M, both pass). If
the first filing or the amount is not in a filing, leave it out and say so; never infer it
from the growth you want.

When the restated quarters before the break are never filed and the owner accepts a TTM
that mixes the two bases (SPGI's Mobility spin, decision 215), set `ttm_across: true` on the
restatement: TTM windows across the break are summed and marked `mixed` (formula and site
say so); growth across it stays blank.

## 2. Operating metrics: kpis.yaml (template: docs/examples/kpis.yaml)

Sources, in order of preference (the status the site shows):

1. **XBRL with a dimension** (filed): segments, products, regions, related parties.
   `uv run terminal survey TICKER` lists every dimensioned and company-specific fact the
   archived 10-Q / 10-K carry, with the quarters covered; `--match azure` narrows it. Copy
   the concept and member into `metrics:`.
2. **Filing text** (filed): growth rates, margins, seat counts stated in the earnings
   release (`docs: exhibit99`) or the 10-Q / 10-K (`docs: primary`). Write the pattern,
   then `uv run terminal textscan TICKER '<pattern>' [--docs primary] [--anchor ...]`:
   every archived document with the sentence it matched or "no match". Read the misses: a
   miss is either a quarter the figure was not given (fine) or wording the pattern does
   not cover (add a pattern).
3. **8-K exhibits not in XBRL** (filed, manual_kpis.yaml): a recast of history after a
   segment change. Transcribe by script from the exhibit's text, not by retyping, and
   check that quarters add to the year and segments add to the total.
4. **Earnings calls** (`status: stated`, shown [mgmt]): guidance, capex including leases,
   seat counts, customer shares. Quote the sentence in `source`.

Never: a figure from memory, an analyst estimate, or a number solved so a chart reaches a
target.

## 3. Traps MSFT exposed

- **Definitions change.** Segments recast (FY2027), "Azure and other cloud services" ->
  "Azure", seats re-based to include GitHub. Each definition is its own series (`first` /
  `last`, separate traces, dotted for the old one); never join them into one line.
- **Year-to-date sentences.** A 10-Q discusses the quarter, then the year to date; a
  pattern can pick the six-month figure. Use `anchor` (only the first sentence matching
  it is read; decision 89).
- **"Decreased" and "losses".** The `dir` group makes a number negative; `<group>_unit`
  scales million / billion.
- **Fiscal labels.** Periods use the company's fiscal year (MSFT 2027Q1 = Jul-Sep 2026).
- **Fourth quarters** of flow metrics come from the 10-K as year minus nine months; text
  metrics for Q4 often exist only on the call.
- **Tripwires with a second condition** ("two quarters", "and no such figure by March"): give the entry in thesis.yaml a
  `needs:` text, so one reading shows "first sign", not "fired". Remove it when that condition is met too (decision 318).
- **One-offs in operating income**: give `cost_lines` and `cost_lines_source` where a filing says which cost line
  holds the item, and leave them out where none does (decision 317).
- **One-offs below operating income** (investment marks): adjustments.yaml with the
  after-tax amount the company states (`amount_after_tax_musd`), so no tax rate is
  assumed (decision 91). Check which lines the switch moves against the company's own
  non-GAAP figures.
- **Gains, losses and impairments on stakes in other companies** are one-time items at every company (decision 321). Enter the
  stated total of each quarter, once, at the filing's own after-tax amount or rate, else 21% [est] (35% before 2018). Interest,
  bonds, derivatives, currency and operating associates' profits stay in. Where investing is the business (BN, BAM), ask first.
- **Sparse disclosures.** A figure given once is one dot; say so in the subtitle. A
  figure management stopped giving: `mark_gaps: true`. A series with under four quarters:
  tiles (`tiles_until`, decision 96).

## 3b. Traps SNPS exposed (decisions 99, 100)

- **Owner EPS**: read the company's non-GAAP reconciliation. The terminal adds after-tax
  amortization once to clean GAAP EPS; SBC is already expensed there, never deduct it again.
  One-offs go in adjustments.yaml; amortization does not.
- **Tax on one-offs**: use the company's own non-GAAP rate (`non_gaap_tax_rates`, quoted from
  the release) when quarterly effective rates swing; never a rate picked to match.
- **A us-gaap tag can change meaning** between filings (SNPS amortization: total, then the
  opex line only). Compare each period with the note's class sum; use the company's own
  concept via `concept_overrides`; exclude the one fact where the two meanings meet.
- **Exhibit names**: print-house names ("d123456dex991.htm") are matched; check that
  `terminal textscan` sees the releases before relying on them.
- **Shares x revenue**: a filed % of revenue becomes dollars with `times:`; a series that
  holds none of an acquisition (its own product group) can say `unaffected_by:`.
- **Restatements and acquisitions**: company.yaml `bases` (decision 99), with a bridge check
  tying first filed minus restated to the divested business.

**Second quarter without a half-year figure:** the build takes nine months less Q1 less Q3, each as filed.

## 3c. Traps CDNS exposed (decisions 101, 102)

- **52/53-week years ending in early January** are the year before (FY2020 ended Jan 2,
  2021). Check the onboarding table for a missing year.
- **One line, two tags** (10-K vs 10-Q concept): `same_line_concepts`, with the caption
  from both filings. **One metric, two lines** (amortization in opex and in cost of
  revenue): `concept_sums`; compare with the release's reconciliation total.
- **Debt due within a year that only the debt note gives** (Amazon): the balance sheet holds it in accrued
  expenses, so no printed line warns. Add the note's parts in `concept_sums`; `terminal consistency` (R3) finds a missing one.
- **A sales axis renamed in 2018** (`us-gaap:ProductOrServiceAxis` became `srt:`): kpis.yaml `axis_aliases` joins them, as
  `member_aliases` does for a member with two names. Without it the lines start in 2017 or 2018 (R10 finds it).
- **Warehouse costs printed apart** (Amazon): name the tag under `fulfillment` in `concept_overrides`; no default reads it.
- **Debt tagged only by segment or entity** (Berkshire, decision 210): decision 203 would
  read the missing undimensioned tag as zero debt. Set `debt_tagged_by_dimension` to the
  reason and the lines stay blank until an override names the parts.
- **Full statements only for the half and the year** (Safran, decision 215): set
  `half_years: true`. The build makes H1 and H2 (the year less H1) as periods, TTM is two
  halves, and Operations charts can name half-year manual figures (`2025H1`). Not with a
  restatement.
- **No stock pay at all** (Berkshire, decision 212): set `no_stock_pay` to the reason, with
  the filing text, and SBC is 0 where nothing of the kind is tagged; otherwise it stays blank.
- **Exhibit names** come in four styles (the fourth spelled out, "exhibit991_...", ROAD);
  `SELECT kind, count(*) FROM archive` should show exhibit99 rows. When the pattern is
  widened, `terminal archive` refills earnings 8-Ks archived without their exhibit
  (decision 139); compare `textscan`'s document count with the number of releases.
- **No per-item non-GAAP tax**: the rate may be only in the CFO commentary's outlook table.

## 3d. A foreign filer (20-F, IFRS, ADR; decision 109)

- company.yaml: `currency` (TWD), `taxonomy: ifrs-full`, `fx_series` (the FRED daily
  series in units of that currency per US$, DEXTAUS for NT$) and `adr_ratio` (shares per
  ADR). Without `fx_series` the config is refused.
- Everything shows in US$ per ADR; each value's formula gives the rate. adjustments.yaml
  amounts stay in the filing currency (millions).
- A 20-F filer's quarterly 6-Ks usually carry no XBRL: check `onboard` for empty quarters
  before promising quarterly charts.
- If the quarters have no XBRL, type them: `filed_quarters.yaml` (decision 110), from the
  company's reviewed quarterly statements, three-month and year-to-date columns, with a
  `comparative_of` entry for any prior-year figure a later report restated. The checks tie
  them to the 20-F years. See companies/TSM.
- Check that the quarters and the 20-F follow the same accounting rules: the fourth quarter worked out
  must give the EPS the company released. If not, type the years from the statements that match the
  quarters and set `typed_first` (decision 312).

## 3e. A company with nothing on EDGAR (decision 121)

- company.yaml `cik: null`. The SEC steps (fetch, filings, archive, tie-out) are skipped;
  `currency` and `fx_series` work as in 3d when the reports are not in US$.
- Type every quarter in `filed_quarters.yaml` from the company's own reports: set
  `form: QR` once for the file, and `form: AR` on each annual year (Q4 = the year less
  nine months, as for TSMC). Give each report its source address.
- Where the report prints no equity-to-owners total or splits debt into lines, type the
  lines (`issued_capital`, `aoci`, `retained_earnings`, the four `debt_with(out)_recourse_*`)
  and add them up with company.yaml `concept_sums`. See companies/CNSWF.
- A line that moves between layouts (Constellation's membership liability, inside "debt with
  recourse" until 2025, its own line from 2026): type each layout as printed and give the
  concept_sum `or_concepts`, the old layout's lines (decision 122).
- Prices: check Tiingo carries the US ticker before promising market figures.
- A FRED series quoted in US$ per unit (DEXUSEU for the euro): add `fx_inverted: true`
  (decision 123).
- A half-year reporter: type each half as `year_to_date` at the half-year end, and any
  quarterly revenue in `three_months`. Quarterly owner EPS stays blank until half years are
  supported (05); one-offs go on the half's last quarter. See companies/SAFRY.
- Quarterly releases that print three-month columns only (no year-to-date column) are fine:
  a three-month period inside an annual-only year counts as a quarter end, and Q4 is typed
  from the annual release's fourth-quarter column (decision 124). See companies/TCEHY.
- Stakes or other assets valued apart from the multiple: `base.non_core_per_share` in
  scenarios.yaml (decision 125); keep the owner EPS used free of their profit. If they grow,
  add `base.non_core_grows: true` and give every case its own exit value (decision 306).

## 4. Chart patterns (all in kpis.yaml, no code)

| Question | Pattern |
|---|---|
| How do the businesses compare? | segment revenue bars + margin line (`ratio`, `scale: 100`, `axis: y2`) |
| Is the growth engine slowing? | product revenue bars + growth line, tripwire `refs` |
| Price vs volume | revenue growth vs unit / seat growth, the gap as `diff` |
| Is spending paying off? | margin % vs capex / revenue |
| Say-do | guide range (manual, `fill`) vs actual (`dots`) |
| Disclosure tracker | `kind: dots`, `mark_gaps: true` |
| Customer concentration | tiles until four quarters, then bars |
| Clean earnings | reported line vs `diff` with the one-off, one-off as bars |
| Growth vs peers | `company: <T>` on a trace reads another company's series, placed on the quarter ending the same month (MSFT `cloud_peers`, decision 237); growth only, never share |

Each chart gets a one-line `sub` (what is drawn, in words a non-accountant reads) and an
`explain` box (what it answers; where each number comes from). Keep text short.

## 5. Checks before committing

- `terminal check TICKER` 0 fails; `terminal verify TICKER` against the cross-check.
- Spot-check one value per chart against the filing (state which in the worklog).
- Every manual value has source, date, status; every adjustment has provenance.
- The site: every tab of the company, light and dark, console clean.
- Docs: 06 entry; DECISIONS for any new rule; 05 for inputs waiting on Lue; DATA_NOTES for
  data quirks.

## 6. Prompt for a session that adds a company

```
Add TICKER to the terminal (docs/project/09-adding-a-company.md is the method; MSFT in
companies/MSFT is the worked example). My report is <path>. Do steps 1 and 5 without
asking. For step 2, list the operating metrics and the charts you propose (source and
status of each) and wait for my OK before building them. Never enter a number that is not
in a filing or a call transcript; leave my missing inputs pending in 05.
```
