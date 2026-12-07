# Adding a company: the playbook

What MSFT taught (v0.4, Dec 6-7, 2026), written so the next company (GOOGL, AMZN, ...) takes
a session, not three. 04 "Adding a company" is the short command list; this is the full
method. The rules in 01 apply throughout: no invented numbers, never back-solve, tag every
figure's source.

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
| A metric picked the wrong concept | `concept_overrides` | none |
| One bad fact | `fact_exclusions` | none |
| Quarters miss the year by a rounding | `rounding_tolerances` (cite the rounded text) | depreciation "$11.1 billion" (decision 93) |
| A metric missing that is a sum of two others | a fallback in `normalize/build.py derive` | D&A = depreciation + amortization (decision 95) |
| A split in the history | `splits` with the 8-K | none |

Then cross-check against a third party (Qualtrim, read-only, Lue's session): store the
readings as `companies/TICKER/crosscheck/<source>-<date>.yaml` and run `terminal verify
TICKER`. A difference is explained by a definition (DATA_NOTES), never tuned away.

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
- **One-offs below operating income** (investment marks): adjustments.yaml with the
  after-tax amount the company states (`amount_after_tax_musd`), so no tax rate is
  assumed (decision 91). Check which lines the switch moves against the company's own
  non-GAAP figures.
- **Sparse disclosures.** A figure given once is one dot; say so in the subtitle. A
  figure management stopped giving: `mark_gaps: true`. A series with under four quarters:
  tiles (`tiles_until`, decision 96).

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
