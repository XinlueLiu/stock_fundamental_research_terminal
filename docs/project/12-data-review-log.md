# 12. Data review log

Lue's company-by-company check, started December 24, 2026 (decisions 309, 310). Each entry says what was
wrong or missing, what the filing says, **why our process let it through**, and the check that would have
caught it. After all 32, this file decides what to change in the framework (Phase 2 rules, 09 and
`terminal check`), so that a new company comes out right without a third-party site.

**How to use it**

- Read this file before starting the next company: look for the same causes there first.
- Write the entry before the company's commit. Keep it short. The filing decides, never Qualtrim.
- The step-by-step checklist is [11](11-company-review.md); this file holds what it missed.
- Name the cause by its letter below; add a letter when a new kind turns up.

## After all 32: the test (Lue, December 25, 2026)

1. Turn the causes below into framework rules and automatic checks.
2. Choose a company we do not have. Do its phase research and add it with official sources only, without
   opening Qualtrim. Commit that version, so the result cannot be adjusted afterwards.
3. Only then compare it with Qualtrim, and log every difference here with its cause.
4. Pass: every difference is a definition or Qualtrim's error. If one is ours, fix the framework first,
   then the number, and test again with another company.

## Causes so far

| | Cause | Seen at | Check to add to the framework |
|---|---|---|---|
| A | A printed line is not read by any metric, and nothing says so | GE and 13 others: SG&A | Compare the parts of the costs chart with the total; look at any gap over 3%. Done: "Other costs" shows it |
| B | A subtotal is not printed, and we stopped at "not reported" | GE: operating income, so EBITDA | Before leaving a blank, ask whether the printed lines give it. Rebuild it a second way (from pre-tax profit) |
| C | A figure is given only once a year, in a note | GE: stock pay | Search the 10-K notes before calling a line missing; say "yearly only" on the card |
| D | A blank has no reason | GE and 11 others | A test now requires a reason for every empty Financials card |
| E | A code path never tested for a kind of company | CNSWF, SAFRY, TCEHY: nightly filings step | Run each nightly step once for each kind of filer: 10-Q, foreign, not on EDGAR |

## GE (December 24, 2026): done

| Item | Before | Now, with source | Cause |
|---|---|---|---|
| Operating income | Blank | $2,427M in 2026Q3: revenue less every printed operating cost (10-Q statement of operations). The rebuild from pre-tax profit is within $2M in all 15 quarters | B |
| EBITDA | Blank | $2,763M in 2026Q3. Starts in 2023Q3: no earlier depreciation is filed without GE Vernova | B |
| SG&A | Missing, unsaid | $1,114M in 2026Q3 (10-Q) | A |
| Stock pay | Blank | $192M, $286M, $325M for 2023-2025 (10-K note). The equity statement's quarterly credit is another measure ($371M in 2025), so it is not used | C |

- **Our choice, worth knowing:** free cash flow starts from the continuing businesses' cash flow, as GE does.
- **Differences that are Qualtrim's:** 2023Q1 and Q4 revenue still hold GE Vernova; 2025Q3 revenue is $12,221M
  against $12,181M filed; SG&A before 2025Q3 is not the filed line; free cash flow uses total cash flow; EBITDA
  includes other income; 2025 segment figures mix the old and new segments.
- **KPIs:** all four of Qualtrim's were already there. None added.
- **Readings:** `companies/GE/crosscheck/qualtrim-2026-12-24.yaml`.
