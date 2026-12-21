# 08. Moving the workspace to a Mac

How to continue this project on a Mac with no other context. Written 2026-12-04, when the
work moved from Lue's Windows PC. Nothing here contains a secret; keys are typed by hand.

## What comes with `git clone`, and what does not

| Item | With the clone? | On the Mac |
|---|---|---|
| Code, tests, `companies/`, `config/`, docs | yes | nothing to do |
| `investment_framework.md` (Lue's framework) | yes (committed 2026-12-04, private repo) | nothing to do |
| OpenCode project settings: `.opencode/opencode.jsonc` (default agent `lead`, `explore` on DeepSeek) and `.opencode/agents/` (`lead` Opus, `coder` DeepSeek, `reviewer` inherits the lead's model, edits denied) | yes | sign in to the providers (step 5) |
| `AGENTS.md` / `CLAUDE.md` (rules for every model) | yes | nothing to do |
| `TIINGO_API_KEY`, `SEC_USER_AGENT` | no (secrets) | set by hand (step 3) |
| `data/` (database, SEC and price caches, local site, reports, MarketWatch CSVs) | no (git-ignored) | rebuild (step 4) or copy from the PC |
| `companies/phase_research/` (phased research, redacted of position data) | yes (committed 2026-12-20) | nothing to do |
| `portfolio/` (lots, holdings, unredacted research originals) | no (git-ignored, private) | copy by hand only if needed |
| OpenCode sessions (this chat) | no (`~/.local/share/opencode/opencode.db` on the PC) | start fresh with the prompt below |
| OpenCode provider logins | no | sign in again (step 5) |
| Nightly website build | runs on GitHub Actions from `main` | nothing to do |
| Windows task `ResearchTerminalNightly`, `data/publish` clone | PC only (task disabled) | not needed on the Mac |

## 1. Tools

```bash
# Homebrew, if missing: see https://brew.sh
brew install git gh
curl -LsSf https://astral.sh/uv/install.sh | sh     # or: brew install uv
exec zsh                                            # reload the shell so `uv` is found
```

Install the OpenCode desktop app (https://opencode.ai). The in-app browser the agents use
for site checks is part of the desktop app.

## 2. Code

The repo is private, so git needs a GitHub login first. Clone it **outside** folders that
iCloud syncs (`~/Documents`, `~/Desktop` when "Desktop & Documents" is on): iCloud marks
files hidden, evicts them ("dataless") and makes "name 2" conflict copies. Python 3.13 on
macOS skips a hidden `.pth` file, so the editable install breaks with
`ModuleNotFoundError: No module named 'terminal'` (seen 2026-12-04 in `~/Documents`).

```bash
gh auth login        # GitHub.com -> HTTPS -> log in with a web browser
mkdir -p ~/code && cd ~/code
git clone https://github.com/XinlueLiu/stock_fundamental_research_terminal.git
cd stock_fundamental_research_terminal
git checkout v0.9    # the development branch (see 03); main = latest release
uv sync              # creates .venv with Python 3.13 and the locked dependencies
ls -lO .venv/lib/python3.13/site-packages/*.pth   # must not say "hidden"
```

If the `.pth` file is still flagged hidden: `chflags nohidden
.venv/lib/python3.13/site-packages/*.pth`. Never `pip install terminal`: that is an
unrelated PyPI package; `uv sync` installs this project and `uv run ...` runs it.

## 3. Environment variables

Same values as on the PC (`$env:TIINGO_API_KEY`, `$env:SEC_USER_AGENT` in PowerShell there).
`SEC_USER_AGENT` is "Name email", the contact SEC asks automated clients for.

```bash
echo 'export TIINGO_API_KEY="paste-your-key-here"' >> ~/.zshrc
echo 'export SEC_USER_AGENT="Your Name your@email.com"' >> ~/.zshrc
exec zsh
echo $TIINGO_API_KEY | cut -c1-4    # prints the first four characters
```

## 4. Local data

Either rebuild (a few minutes; about 170 MB of SEC filings and prices are downloaded once):

```bash
uv run terminal run NFLX       # fetch, build, filings, archive, Treasury, prices, checks, site
uv run pytest -q               # expect all to pass (179 on 2026-12-07)
uv run ruff check .            # expect "All checks passed!"
open data/site/index.html      # the local site, Position tab included
```

or copy `data/` from the PC (zip it there, unzip into the repo folder on the Mac). The
MarketWatch CSVs in `data/technical/` exist only on the PC and only feed one cross-check
flag; copy them if you want that check.

## 5. OpenCode

1. Open the repo folder in the OpenCode desktop app. It reads `.opencode/` and `AGENTS.md`
   from the folder, so the agents and the default `lead` agent are already set.
2. Sign in to the providers the agents use, the same way as on the PC:
   - `claude-agent/opus` (lead): the Claude provider; sign in with Lue's Claude
     account.
   - `opencode/deepseek-v4.1-flash-free` (coder, explore): OpenCode's own free model; sign
     in to OpenCode.
   The reviewer sets no `model:` line (2026-12-15), so it inherits the model of the session
   that launches it: whatever the lead runs on. Sign in to the provider that model belongs
   to; no separate reviewer login is needed.
   Check in OpenCode's model list that the models appear. The free models have a
   usage limit; when one is reached, the lead does the work itself or you switch the
   agent's `model:` line in `.opencode/agents/<name>.md` (commit the change).
3. Copying `opencode.db` from the PC is not recommended: sessions are tied to the PC's
   folder path (`C:\Users\...`), so they would not attach to the Mac's folder.

## 6. Branches and publishing (unchanged)

- Work on the development branch (`v0.9`); `main` moves only when Lue asks (fast-forward, never force).
- The website (`zentrinsic.pages.dev`) is built from `main` every night at 04:59 UTC by
  `.github/workflows/nightly.yml`; publish now from GitHub: Actions > Nightly site > Run
  workflow. `publisher` holds only the built site; never merge or branch from it.

## 7. Prompt for a fresh session

Paste this as the first message in a new OpenCode session (agent `lead`):

```
You are continuing work on my stock research terminal repo (Python + a static Plotly site
for NFLX and MSFT). Work in this local repo on branch v0.9 (the development branch). Do not
move `main` unless I ask; when I ask to "update main", fast-forward main to v0.9 (never
force). I push only when I say so, or ask you to.

Start by reading, in order: AGENTS.md, docs/project/README.md, docs/project/01 to 05, 07
and 08. The newest entries at the top of docs/project/06-worklog.md describe the last
session; docs/DECISIONS.md is numbered 1-95 (newest at the bottom). My investment
framework is investment_framework.md at the repo root.

State as of 2026-12-07:
- Branches: main = 1f35b05 (the published site, NFLX); v0.4 = development (the framework
  to add companies, MSFT added; not on main yet); v0.1-v0.3 kept; publisher = built site
  only (never merge or branch).
- Hosting: zentrinsic.pages.dev (Cloudflare Pages, deploys `publisher`). Built nightly at
  04:59 UTC by .github/workflows/nightly.yml on GitHub Actions from `main` (decision 67);
  I can run it from Actions > Nightly site. TIINGO_API_KEY and SEC_USER_AGENT are GitHub
  repository secrets. The Windows task on my old PC is disabled.
- Privacy: the hosted copy is built with --no-private (no Position tab); report-only data
  (spread rule, not-verified list, manual KPIs, consensus estimates, technical gaps) stays
  out of the site export; no personal name or email on the published side.
- Last session redesigned the site tab by tab for less text and readable charts
  (decisions 65, 68-80): log axis for spiky valuation charts; crosshair hover with exact
  dates and a one-day date-shift fix; Financials colours (orange = YoY only), one diluted
  shares chart, one costs chart, YoY outliers marked off scale; Overview price CAGR band;
  Operations right after Financials with value-only hovers and a region total; Scenarios
  as "return if you buy today" with a your-scenario tile; Framework as a scorecard (gate
  limits ROC >= 15%, net debt / operating income <= 2.5x, buybacks <= 100% of FCF), owner
  EPS bridge chart, buybacks as price paid vs share price; Technicals as tiles + one
  indicator row; Company website, no consensus.
- v0.4 (decisions 86-95): `terminal add` / `terminal onboard`; operating metrics, filing-text
  figures and the Operations charts per company in companies/<T>/kpis.yaml; MSFT complete
  on every tab (recast 8-K transcribed, earnings-call figures tagged [mgmt], OpenAI marks
  as one-offs, owner EPS on the Nov 14 definition, EBITDA from filed depreciation +
  amortization); cross-checked against Qualtrim (companies/MSFT/crosscheck).
- The work moved from Windows to this Mac on Dec 5 (docs/project/08-mac-setup.md); the
  keys are in my login shell, run the terminal through `zsh -ic '...'`.

How I like to work:
- Current focus: the data visualisation site. The investment decision layer (tripwires,
  thesis, positions, probabilities) is deferred until I reopen it.
- Less text on the site: numbers and status on screen, explanations in hovers or closed
  sections. Propose a layout before a big redesign and let me choose.
- Never invent or back-solve numbers; spot-check any number shown on the site against the
  data (data/site/data/NFLX.js or the database) and say what you checked.
- After every piece of work: update docs/project/ (06-worklog entry at the top, plus 02,
  03, 05 and README when they change; a DECISIONS.md entry for design decisions), run
  `uv run terminal site`, `uv run pytest -q` and `uv run ruff check .`, check
  the site in the browser (console clean, light and dark), commit on v0.9, and paste the
  docs/project/07-code-guidelines.md review checklist.

Open items worth knowing (docs/project/05-open-items.md): the WBD fee's 19% tax rate is an
estimate awaiting the 10-K tax note; scenario EPS paths and probabilities are my pending
inputs (MSFT bear / bull too); the MSFT server-life margin chart waits for my OK on the
method; candidate site work includes the debt maturity ladder and parsing shareholder
letters.

First: confirm the setup (git status and branch, latest commits, `uv run pytest -q`,
whether data/terminal.db exists, whether TIINGO_API_KEY and SEC_USER_AGENT are set,
without printing their values), tell me briefly what you understand the state to be,
then wait for my next request.
```
