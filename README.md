# Zentrinsic

Compare earnings, cash flow and valuations across 29 companies, and trace figures back to
the SEC filings behind them.

[**Open Zentrinsic →**](https://zentrinsic.pages.dev/)

[![Zentrinsic dark theme: Alphabet (GOOGL) Financials charts in Compact density](docs/images/googl-financials.png)](docs/images/googl-financials.png)

[![Zentrinsic dark theme: Alphabet (GOOGL) Operations charts in Compact density](docs/images/googl-operations.png)](docs/images/googl-operations.png)

[![Zentrinsic dark theme: Alphabet (GOOGL) Technicals charts in Compact density](docs/images/googl-technicals.png)](docs/images/googl-technicals.png)

*Alphabet (GOOGL), Compact density, dark theme: Financials (TTM), Operations and Technicals. Click any for full size.*

## What it includes

- **Start on Home**: compare Base-case annual returns at the latest close within six
  groups and see which companies clear 15%. Open Scenarios for the other cases and
  probability-weighted returns where the research provides weights.
- **Compare 29 companies** across Overview, Financials, Operations, Valuation, Scenarios,
  Framework, Technicals and Company tabs (plus a private Position tab).
- **Read the charts**: per-chart 1D–All ranges, zoom and reset, expandable cards,
  Quarterly / TTM / Annual views, YoY growth and CAGR bands, light/dark themes, and
  Compact or Comfortable density.
- **Trace the numbers**: see whether a figure is filed or derived and where it came from;
  failed checks hold values back, missing data stays blank with a reason, and restatement
  or acquisition breaks are marked.
- **Test assumptions**: toggle one-off adjustments per company (all off = as reported), and
  explore Bear / Base / Bull scenarios from `companies/<T>/scenarios.yaml` or a
  browser-only "Your scenario" calculator.

## Quick start

Requires [uv](https://docs.astral.sh/uv/); `uv sync` installs Python 3.13 and locked dependencies.

```sh
git clone https://github.com/XinlueLiu/stock_fundamental_research_terminal.git
cd stock_fundamental_research_terminal
uv sync

export SEC_USER_AGENT="Your Name you@example.com"   # required by the SEC

uv run terminal run NFLX        # fetch, build, archive, checks, local site
uv run terminal site --open     # rebuild data/site/ for all built companies, then open it
```

On Windows PowerShell set `$env:SEC_USER_AGENT` the same way. Daily prices are optional:
set `TIINGO_API_KEY` in your environment (Tiingo's free plan is personal use only; see
below); without it, `run` skips prices. A fresh clone has no `data/`; the first `run NFLX`
downloads its SEC facts, 10-K/10-Q archive (several minutes), Treasury yield and, when the
key is set, prices. See the [operations guide](docs/project/04-operations.md) for daily
updates and every command.

## Privacy and Tiingo

Tiingo's free plan is personal use only and forbids redistribution. Keep personal data and
keys out of git, screenshots and shared builds.

- **`uv run terminal site --no-prices`** is required for anything other people can open:
  it drops prices, Technicals, the Position tab and third-party cross-check values.
- **`uv run terminal site --no-private`** drops only the Position tab while keeping Tiingo
  prices and Technicals, for your own unlisted hosted copy; not a redistribution build.
- Either non-default build writes `robots.txt` and no-index `_headers` to discourage search
  engines, but they are not access control. Keep `SEC_USER_AGENT` and `TIINGO_API_KEY` in
  your environment only; `data/` and `portfolio/` are git-ignored.
  `companies/phase_research/` is committed and must hold no personal position data
  (`tests/test_research_public.py`).

## Documentation and tests

- [Operations guide](docs/project/04-operations.md) — every command, daily update, publishing, browser checks.
- [Project handoff](docs/project/README.md) — goal, rules, architecture, phases, open items; [adding a company](docs/project/09-adding-a-company.md).
- [Decisions](docs/DECISIONS.md), [data notes](docs/DATA_NOTES.md), [checks](docs/CHECKS.md) — choices, data quirks, check rules.
- [Code guidelines](docs/project/07-code-guidelines.md) — engineering standards and review checklist.

```sh
uv run pytest -q      # offline tests
uv run ruff check .   # lint
```
