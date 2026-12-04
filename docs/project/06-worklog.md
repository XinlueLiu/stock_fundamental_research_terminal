# 06. Work log

Newest first. One entry per piece of work: date, what was asked, what was done, where it
lives, what is left.

## 2026-12-04: handoff docs (branch `claude/project-handoff-docs`, local)

- Asked: a complete, detailed document set so a fresh model can pick up the work from it
  alone; update it after every piece of work; work locally first, Lue pushes.
- Done: `docs/project/` (this folder: README plus 01 to 06); `CLAUDE.md` and `AGENTS.md`
  at the repo root pointing any assistant here; README status line refreshed. Committed in Lue's local repo
  on `claude/project-handoff-docs`, stacked on `claude/phase-6-verification`. Not pushed.
- Also asked the same day, then paused by Lue: the Technicals tab and the framework gap
  review (notes kept in 05, section C).

## 2026-12-04: Phase 6 verification (PR #7, `claude/phase-6-verification`)

- Asked: a verification phase (agentic Qualtrim check in Lue's Chrome, other sources);
  a local archive of 10 years of filings and earnings reports; Qualtrim's operating
  numbers built from the filings.
- Done: Qualtrim Insights read in Lue's browser (values stored in
  `companies/NFLX/crosscheck/qualtrim-2026-12-04.yaml`); filing archive; operating KPIs
  from XBRL; `terminal verify`; Operations and Verify tabs. 0 fails (details in 03).
- Left: Lue's review; price and Treasury cross-checks on the PC; parsing the letters.

## 2026-12-04: Phase 5 breadth (PR #6)

- Insiders, profile, news, estimates, position card, tax lots, wash sales, portfolio view,
  report generator. Left: Lue's private inputs (05, A).

## 2026-12-04: Phase 4 valuation (PR #5)

- Scenarios, IRR grid, entry / trim / sell lines, reverse DCF, stress, Scenarios tab.
  Left: Nov 10 driver paths and probabilities, two spec rounding questions (05, A).

## 2026-12-04: static site (PR #4)

- Streamlit replaced by a static HTML/CSS/JS + Plotly site; Lue signed off; Streamlit
  removed.

## 2026-12-04: Phase 3 judgment (PR #3)

- Owner EPS, quality gates, spread rule, buybacks, tripwires, decisions, not-verified
  list. Left: Lue's inputs (05, A).

## 2026-12-04: Phase 2 dashboard (PR #2)

- Tiingo prices, DGS10, ranges, growth, valuation multiples, daily update. Approved by
  Lue after a live run.

## 2026-12-04: Phases 0 and 1 (PR #1)

- Fact store, SEC client, normalization, checks, golden tests, CLI. 431 checks pass; 20
  golden quarters match.
