# Stock fundamental research terminal

A personal equity research terminal: SEC XBRL facts in, verified quarterly series out,
with provenance on every number. Built like a verification project: golden values,
checkers, regression tests, and nothing fails silently. See `docs/BRIEF.md` for the brief.

Status: **Phases 0 and 1 done for NFLX** (fact store, normalization, checks, CLI). The
dashboard, judgment layer and valuation engine are later phases.

## Setup

Needs [uv](https://docs.astral.sh/uv/). Python 3.13 is installed by uv if missing.

```sh
uv sync
```

SEC requires a User-Agent naming you. Set it once per shell:

```sh
export SEC_USER_AGENT="Your Name you@example.com"        # macOS / Linux
$env:SEC_USER_AGENT = "Your Name you@example.com"        # Windows PowerShell
```

## Commands

```sh
uv run terminal fetch NFLX            # SEC companyfacts -> data/cache + data/terminal.db
uv run terminal build NFLX            # normalize: quarters, FY, reported and clean views
uv run terminal check NFLX            # all checks + golden values; writes data/reports/
uv run terminal show NFLX             # the standard quarterly table
uv run terminal show NFLX --metric fcf_ex_sbc --view ttm --clean
uv run terminal show NFLX --metric fcf_ex_sbc_per_share --view ttm --convention b
uv run terminal show NFLX --metric diluted_shares --provenance
uv run terminal export NFLX --csv     # data/exports/NFLX.csv, long format with provenance
uv run terminal run NFLX              # fetch + build + check + table
```

`fetch` reads the disk cache when it has one and makes no network call; pass `--refresh`
after a new 10-Q or 10-K. Views: `quarterly`, `ttm`, `annual`. Metrics: revenue,
operating_income, net_income, eps_diluted, operating_cash_flow, capex, fcf, sbc,
fcf_ex_sbc, fcf_per_share, fcf_ex_sbc_per_share, diluted_shares, shares_outstanding, cash,
long_term_debt, short_term_debt, total_debt, buybacks.

## Tests

```sh
uv run pytest           # unit tests + NFLX golden tests (offline, frozen fixture)
uv run ruff check .
```

## Layout

- `companies/<TICKER>/` – your judgment: `company.yaml`, `adjustments.yaml`,
  `manual_kpis.yaml`, `thesis.yaml`
- `src/terminal/sec/` – SEC client (User-Agent, 10 req/s, disk cache) and fact loader
- `src/terminal/normalize/` – fiscal calendar, de-cumulation, splits, metric-to-tag map
- `src/terminal/judgment/` – adjustments (clean view) and manual KPIs
- `src/terminal/metrics/` – quarterly / TTM / annual views, per-share conventions
- `src/terminal/checks/` – checkers, the gate, and the check report
- `src/terminal/prices/` – interfaces only (Phase 2)
- `tests/golden/nflx.yaml` – frozen golden values
- `docs/` – `DATA_NOTES.md` (quirks), `DECISIONS.md` (choices), `CHECKS.md` (checks)
- `data/` – cache, database, reports, exports (git-ignored)
