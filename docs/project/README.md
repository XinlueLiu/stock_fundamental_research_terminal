# Project handoff: start here

This folder is the single place to pick up the research-terminal project with no other
context: a new model, a cleared chat, or Lue coming back after a break. Read the files
in order. Everything here is kept current (see "Keeping this folder current" below).

| File | What it answers |
|---|---|
| [01-goal-and-rules.md](01-goal-and-rules.md) | What we are building, for whom, and the rules that cannot be broken |
| [02-architecture.md](02-architecture.md) | How the code is laid out, how data flows, the database tables, the site |
| [03-phases.md](03-phases.md) | Every phase so far: what it does, its branch and PR, its gate, its status |
| [04-operations.md](04-operations.md) | Setup, every command, the daily job, testing, publishing, environments |
| [05-open-items.md](05-open-items.md) | What is left: inputs waiting on Lue, deferred work, paused ideas |
| [06-worklog.md](06-worklog.md) | Dated log of each work session: what changed and where |
| [07-code-guidelines.md](07-code-guidelines.md) | How to write and check code here (read before touching `src/`) |
| [08-mac-setup.md](08-mac-setup.md) | Moving the workspace to a Mac: setup commands, OpenCode, a prompt for a fresh session |
| [09-adding-a-company.md](09-adding-a-company.md) | The method for adding a company (from MSFT): inputs, sources, traps, chart patterns, checks |
| [10-phase-research-progress.md](10-phase-research-progress.md) | The phase-research tracker: each company's status, next run, open questions |
| [11-company-review.md](11-company-review.md) | The per-company review checklist for the Operations and Financials tabs (one agent per company) |
| [12-data-review-log.md](12-data-review-log.md) | What each company's data check found, why it was missed, and what to change in the framework. Read before each review |

Deeper reference, kept alongside the code (read when you touch that area):

- `docs/BRIEF.md`: the original brief (Phases 0 to 5) Lue wrote.
- `docs/DECISIONS.md`: every design decision, numbered, with the reason.
- `docs/DATA_NOTES.md`: every data quirk found (SEC tags, splits, XBRL concepts, Qualtrim
  definitions).
- `docs/CHECKS.md`: every check, its tolerance and what a fail or flag means.
- `README.md` (repo root): landing page, screenshots and quick start; see
  [04-operations.md](04-operations.md) for every command.
- Lue's investment framework: `investment_framework.md` at the repo root (committed;
  the repo is private, and the site never includes it). It is the method the
  terminal implements; Part 6 (phased research) and Part 7 (companion workflows) are the
  feature source.
- For phase research, use `.opencode/skills/phase-research/SKILL.md`.
  See [04](04-operations.md#phase-research-committed-no-position-data) for the required local
  framework and [10](10-phase-research-progress.md) for progress.

## How to resume in five minutes

1. Read 01 to 05 here, and 07 before writing code (every model, every tool; AGENTS.md
   rule 5). Check `05-open-items.md` for what Lue is waiting on and what is next.
2. Work in Lue's local repo on the development branch (`v0.10` now; see 03, "Branches");
   do not move `main` or the release branch unless Lue asks (see 01, "Working rules").
3. Before you end any piece of work: update this folder (at least `06-worklog.md`, plus
   whichever of 03 and 05 changed), run the tests, and commit locally.

## Keeping this folder current (standing rule from Lue, 2026-12-04)

After every piece of work, whatever it is, update these files so nothing is tracked only
in a chat:

- `06-worklog.md`: add a dated entry (what was asked, what was done, branch/commit, what
  is left).
- `03-phases.md`: when a phase or branch starts, changes status, or gets a PR.
- `05-open-items.md`: add new open items; move finished ones to the worklog.
- `04-operations.md`: when a command, setting or environment step changes.
- `02-architecture.md`: when a module, table, or site tab is added.
- `docs/DECISIONS.md` / `DATA_NOTES.md` / `CHECKS.md`: as before, for decisions, data
  quirks and checks.
