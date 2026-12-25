---
name: phase-research
description: Run or refresh phased stock research from the local framework. Filings first, no price in Phase 1, committed outputs with no personal position data. Use for "do phases research on <ticker>", a phase rerun, or a light refresh.
---

# Phase research

## Read first, or stop

- Required local reference, from the repository root:
  `companies/phase_research/Phased-Stock-Research-Framework-Dec15-2026.md`
  (from this skill folder: `../../../companies/phase_research/Phased-Stock-Research-Framework-Dec15-2026.md`).
- Read it before any phase work. Do not copy it into the skill, docs, or a report.
- **If it is missing, stop.** Say the framework is missing and do not run from memory.
- Check `docs/project/10-phase-research-progress.md` for run status. After a run,
  record only non-sensitive progress and open research questions.
- For methodology, follow Appendix F's source precedence over the framework summary
  and this outline. Privacy and scope limits below always apply.

## Privacy and scope

- Reports and the framework live in `companies/phase_research/`, which is **committed to
  git**. Write every report as neutral company research that anyone may read. It is still
  never exported to the site.
- **Nothing about the owner in a report:** no holding status (held, not held, watcher,
  tranche filled, sold earlier), no past trades or decisions, no record, lessons,
  weaknesses or admiration notes, no preferences or choices attributed to the owner, no
  weights, cost basis, account type, lots, broker, tax notes, job or residence, and no
  action that depends on a holding (hold, no adds, trim). A generic framework verdict
  ("Tier 3; pass at this price") is fine; so are generic rules ("Tier 2 cap 6–8% of the
  sleeve") and trim / sell-most price lines titled neutrally.
- No "edge" or "blind spot" sections, no "public information only" reminders, compliance
  flags or conflict disclosures, and nothing implying the owner has domain or inside
  knowledge of any industry.
- **Apple:** omit references by default, including in peer and supplier reports. Keep one
  only when a figure, case or calculation needs it and the cited source directly supports
  the statement. Open the source and verify the claim. Cite the issuer and filing section
  (`[filed: <company> <form>, <section>]`) and link the filing in Sources. For an official
  company release or website, cite `[company: <issuer>, <title>](<official URL>)`. For a
  major newsroom's own factual reporting, cite `[news: <outlet>, <title>](<article URL>)`.
  Omit rumors, anonymous sourcing, analyst and supply-chain notes, aggregation, and
  inferred relationships or plans.
- If a step (Phase 3.5 sizing) would need the owner's holdings, ask in chat and keep the
  answer out of the file, or keep it in the git-ignored `portfolio/`.
- `tests/test_research_public.py` scans the folder and fails on such lines; run it before
  finishing. Never copy from `portfolio/phase_research_originals/` into the committed tree.
- Research only. No trading instructions, sizing, tranches or decision logging.
  The decision layer in `docs/project/05-open-items.md` stays deferred; do not request
  or populate those inputs. Stop at Phase 3 by default. Phases 3.5 and 4 each require
  explicit authorization and are non-actionable analysis only.
- **SNPS and CDNS are numbers-only runs.** Refresh the numbers and tie-outs; leave the
  narrative as written; do not invent changes.
- No invented changes: every changed number or claim traces to a filing, release, call
  transcript or dated source. Missing = blank with a reason.

## Who owns the reasoning

The lead model reads the primary evidence and prior analysis, chooses and explains
the assumptions, challenges the strongest contrary case and owns the conclusions.
Delegate source extraction and code, not investment judgment. Give the implementer
explicit inputs, formulas, units, timing and tests. Independently check a material
cash-flow or earnings bridge and the valuation before accepting the result.

## Order of work

1. **Phase 1 — Business.** No price, market cap or multiples. Key-debate register, moat
   direction, management score, tier, company story and KPI list. If price was already visible, say so.
2. **Phase 2 — Earnings.** Tie-outs, GAAP to non-GAAP to owner EPS bridge, base year,
   guidance (no analyst estimates, decision 309), forecast, Bear/Base/Bull stories,
   peer forensic check.
3. **Phase 3 — Valuation.** Price enters here. Exit multiple, IRR band, 15% entry, gate,
   spread, sensitivity, reverse DCF, re-rating and stress tests.
4. **Phase 3.5, if authorized:** evidence, constraints and expiry.
5. **Phase 4, if authorized:** premises, observable risks and checkpoints.
6. **Technical map** only if asked: descriptive context, never changes the valuation or gate.

## Connecting the phases

- On a refresh or rebuild, read the original thesis and the latest report or
  proposal, not just the terminal inputs. Check which assumptions were actually
  adopted. Respect the phase order: defer valuation sections until Phase 3.
  Name the versions and sections reviewed, missing evidence and scope skipped.
  A focused model revision does not replace a full business review.
- In Phase 2, map each material debate to a forecast driver, a stress test or
  an explicit unresolved question. Preserve existing tripwires and contrary
  evidence. Show why the incremental sales should earn the assumed margin;
  test the strongest alternative, including a favorable one. A prior forecast
  or correlation is not evidence that the assumptions will persist.
- When reinvestment drives value, reconcile demand, pricing and productive
  capacity with the budget. Separate expansion from renewal, commissioning
  from purchase, and accounting life from economic retirement. Check utilization,
  cost per useful unit, commitments, rental and lease cash flows, and renewals
  just beyond exit. Do not add replacements already funded in the budget.
  Compare flexible cuts with delayed cuts under weak demand. Label proxies and
  test their limits; do not infer product returns from group profits.
- For companies exposed to the same economic shift, use a common Bear/Base/Bull
  backdrop, but explain each company's monetization, costs, timing and financing
  separately. Preserve sourced probabilities or extra cases; never invent weights.
- In Phase 3, show prior published results alongside a like-for-like comparison
  where reproducible. Hold quote date, horizon, exit multiple, dividends and
  stake treatment constant to isolate earnings changes. Separate new evidence,
  changed judgment, accounting corrections and market moves. Flag incompatible
  EPS or cash definitions rather than forcing a reconciliation.

## Hard rules (apply, do not restate)

- Report the 15% five-year base-case owner-earnings IRR threshold and gate separately.
  Bands expire at earnings. Flag two or more periods of deterioration in the moat metric.
- Cap the exit multiple at the lowest of the 10-year median owner P/E, 25x and the
  research-date owner P/E (also 20x if decelerating). Preserve lower assumptions.
  Do not reset it at a hypothetical entry price or on a price-only refresh.
- Bottom line first; label every key number; end with Not verified and sources.

## R1-R10

- R1 apply the rule, then flag the misfit under "Framework questions"; never soften the base.
- R2 no filings, no prices: only Phase 1 questions, a what-changed list and possible tie-outs.
- R3 no adjustment without a same-basis source; otherwise leave it in, label the year and
  show the sensitivity.
- R4 show the gate and implied P/E at the observed and threshold prices, keeping the exit fixed.
- R5 run sources and uses to the exit year; name uncredited cash as conservatism.
- R6 a carried number expires after one run; re-read it or mark it carried, usable once.
- R7 tie out cash, the FCF build and net cash or debt, not only revenue.
- R8 for existing research tripwires, show threshold, latest reading, source and status.
- R9 split every entry-price change into new information, price/rates and method correction;
  two method corrections in a row means no band until the model is rebuilt from filings.
- R10 reconcile the headline; show ADR prices in USD and home currency at a dated rate.
  Compare with the latest saved file and open reruns with what changed.

## Rerun or refresh

- **Full rerun:** an earnings report has come out since the file date, or the file predates
  2026-11-22. Redo the authorized scope only.
- **Light refresh:** the file is current and no report since. Check new filings and material
  news; update price, Treasury, IRR band, threshold (R9 split), existing indicators
  and Not verified. Date the refresh even if nothing material changed.
- Header for either: name/date, phases actually run, days since the last report, prior file,
  label key and what was read or not read. From Phase 3 include the price of record,
  share count, market cap, 10-year Treasury and sources.

## Files

- Treat reports and prior runs as read-only except for approved privacy redactions.
  Create a new dated file under
  `companies/phase_research/Group-<n>-<name>/<TICKER>-Phases-1-4-<MonDD-YYYY>.md`
  (framework naming). If it exists, use a unique revision suffix. Never overwrite or
  append to an existing report.
- A few files are not named by ticker: CP's are `CPKC-...`, BRK-B's are `BRKB-...`.
- Research-only names have no `companies/<T>/company.yaml`.
  Leave them research-only until Lue asks for a terminal company; do not add them to the
  site, the nightly job or the terminal company list.
