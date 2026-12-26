"""terminal: fetch, build, check, show and export one company's numbers."""

from __future__ import annotations

import contextlib
import csv
import sys
from enum import StrEnum
from pathlib import Path

import typer

from terminal import pipeline
from terminal.checks import report, rules
from terminal.config import paths
from terminal.metrics.series import Point, Store, view_series
from terminal.normalize.concepts import INSTANT, PER_SHARE, UNITS, label
from terminal.sec.client import SecAccessError

# sysexits' EX_TEMPFAIL: a download failed on the provider's side (Tiingo's hourly limit, an
# SEC 502, a network error) after the retries. The nightly job reports it as a warning.
TRANSIENT_EXIT = 75

app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="Personal equity research terminal.",
)


class View(StrEnum):
    quarterly = "quarterly"
    ttm = "ttm"
    annual = "annual"


class Convention(StrEnum):
    a = "a"
    b = "b"


TABLE = [
    "operating_cash_flow",
    "capex",
    "software_spending",
    "fcf",
    "sbc",
    "fcf_ex_sbc",
    "diluted_shares",
    "fcf_ex_sbc_per_share",
]
HEADERS = {
    "operating_cash_flow": "OCF",
    "capex": "Capex",
    "software_spending": "Software",
    "fcf": "FCF",
    "sbc": "SBC",
    "fcf_ex_sbc": "FCF ex-SBC",
    "diluted_shares": "Dil. shares (M)",
    "fcf_ex_sbc_per_share": "$/sh ex-SBC",
}


def _ctx(ticker: str):
    try:
        return pipeline.open_context(paths(), ticker.upper())
    except FileNotFoundError as e:
        typer.echo(f"error: {e}", err=True)
        raise typer.Exit(2) from e


def _fmt(metric: str, v: float | None) -> str:
    if v is None:
        return "—"
    unit = UNITS.get(metric, "USD")
    if unit == "USD/shares":
        return f"{v:,.4f}"
    return f"{v / 1e6:,.3f}"


def _held(ctx) -> dict[tuple[str, str], str]:
    last = report.latest_run(ctx.conn, ctx.ticker)
    return rules.held(last) if last else {}


def _start_filter(ctx, pts: list[Point]) -> list[Point]:
    """Show quarters from coverage_start on, and fiscal years after its year."""
    start = ctx.company.config.coverage_start
    return [
        p
        for p in pts
        if (p.fiscal_period >= start if "Q" in p.fiscal_period else p.fiscal_period[:4] > start[:4])
    ]


@app.command()
def fetch(ticker: str, refresh: bool = typer.Option(False, help="Re-download from SEC.")):
    """Fetch SEC companyfacts (disk-cached) and store every fact."""
    ctx = _ctx(ticker)
    try:
        r = pipeline.fetch(ctx, refresh=refresh)
    except SecAccessError as e:
        raise _download_error(e) from e
    typer.echo(
        f"{ctx.ticker}: {r['seen']} facts seen, {r['new']} new, {r['total']} stored. "
        f"Network calls: {r['network_calls']}, cache hits: {r['cache_hits']}."
    )
    if "fx_error" in r:
        typer.echo(f"error: exchange rate {r['fx_error']}; the stored rates were kept", err=True)
        raise typer.Exit(TRANSIENT_EXIT)


@app.command()
def add(ticker: str):
    """Start a company: draft companies/<T>/company.yaml from SEC data (CIK, name, fiscal
    year end) and blank judgment files. Existing files are never overwritten. Then run
    `terminal run <T>` and read `terminal onboard <T>`."""
    from terminal.config import sec_user_agent
    from terminal.onboard import lookup, write_files
    from terminal.sec.client import SecClient

    p = paths()
    try:
        d = lookup(SecClient(p.sec_cache, sec_user_agent()), ticker)
    except (LookupError, SecAccessError) as e:
        typer.echo(f"error: {e}", err=True)
        raise typer.Exit(2) from e
    written = write_files(p.company_dir(d.ticker), d)
    exch = ", ".join(d.exchanges) or "no exchange listed"
    typer.echo(
        f"{d.ticker}: {d.name}, CIK {d.cik}, fiscal year ends {d.fiscal_year_end}, {exch}, "
        f"SIC {d.sic}; history from FY{d.history_start}."
    )
    files = ", ".join(written) if written else "nothing (all files exist)"
    typer.echo(f"  wrote {files} in {p.company_dir(d.ticker)}")
    typer.echo(f"  next: terminal run {d.ticker}, then terminal onboard {d.ticker}")


@app.command()
def onboard(ticker: str):
    """The onboarding report for a new company: which XBRL concept each metric used, which
    periods have no value and why, the check results, and leads for concept overrides.
    Writes data/reports/<T>-onboarding-<date>.md."""
    from terminal.onboard import report_markdown

    ctx = _ctx(ticker)
    _require_build(ctx)
    run_id, results, _ = pipeline.check(ctx)
    path = ctx.paths.reports / f"{ctx.ticker}-onboarding-{pipeline._today().isoformat()}.md"
    text, summary = report_markdown(ctx, results)
    path.write_text(text, encoding="utf-8")
    typer.echo(f"{ctx.ticker}: {summary}. Report: {path}")


@app.command()
def survey(
    ticker: str,
    match: str = typer.Option(None, help="Only concepts or members containing this text."),
):
    """What the company tags in its archived 10-Q / 10-K XBRL beyond the plain statements
    (segments, products, regions, customers, investees, its own concepts): one line per
    concept and dimension, with periods covered and the latest value. The raw material for
    companies/<T>/kpis.yaml. Needs `terminal archive <T>` first."""
    from terminal.onboard import survey_facts
    from terminal.sec.archive import docs_of, path_of
    from terminal.sec.xbrl import parse_instance

    ctx = _ctx(ticker)
    cik = _sec_cik(ctx)
    docs = [
        (
            r["filed"],
            parse_instance(
                path_of(ctx.paths.sec_cache, cik, r["accession"], r["doc"]).read_bytes()
            ),
        )
        for r in docs_of(ctx.conn, ctx.ticker, "xbrl")
        if path_of(ctx.paths.sec_cache, cik, r["accession"], r["doc"]).is_file()
    ]
    if not docs:
        typer.echo(
            f"error: no archived XBRL for {ctx.ticker}: run terminal archive {ctx.ticker}", err=True
        )
        raise typer.Exit(2)
    rows = survey_facts(docs, match, f"{ctx.ticker.lower()}:")
    for r in rows:
        dims = (
            " | ".join(f"{a.split(':')[-1]}={m.split(':')[-1]}" for a, m in r.dims)
            or "(no dimension)"
        )
        latest = f"{r.latest:,.0f}" if abs(r.latest) >= 100 else f"{r.latest:g}"  # % or ratio
        typer.echo(
            f"{r.concept:60.60} {dims:70.70} periods {r.periods:3} quarters {r.quarters:3} "
            f"{r.first}..{r.last} latest {latest}"
        )
    typer.echo(f"{len(rows)} concept/dimension combinations in {len(docs)} filings.")


@app.command()
def textscan(
    ticker: str,
    pattern: str = typer.Argument(..., help="A regular expression, as in kpis.yaml text_metrics."),
    docs: str = typer.Option(
        "exhibit99", help="exhibit99 (earnings releases) or primary (10-Q / 10-K)."
    ),
    anchor: str = typer.Option(None, help="Read only the first sentence matching this."),
    full: bool = typer.Option(
        False,
        help="Print the whole match with each filing's accession and report date, not the "
        "first 160 characters (to transcribe a table from every filing; decision 158).",
    ),
):
    """Test a text pattern against every archived document of one kind before it goes into
    kpis.yaml `text_metrics`: the sentence it matches in each filing, or no match."""
    from terminal.onboard import text_scan
    from terminal.sec.archive import docs_of, path_of
    from terminal.sec.filings import html_text

    ctx = _ctx(ticker)
    cik = _sec_cik(ctx)
    found = [
        (r, path_of(ctx.paths.sec_cache, cik, r["accession"], r["doc"]))
        for r in docs_of(ctx.conn, ctx.ticker, docs)
        if docs != "primary" or r["form"].startswith("10-")
    ]
    found = [(r, p) for r, p in found if p.is_file()]
    rows = [(r["filed"], r["form"], html_text(p.read_bytes())) for r, p in found]
    hits = 0
    for (r, _), (filed, form, quote) in zip(found, text_scan(rows, pattern, anchor), strict=True):
        hits += quote != "-- no match --"
        if full:
            typer.echo(f"{filed} {form:6} {r['accession']} {r['report_date']} {quote}")
        else:
            typer.echo(f"{filed} {form:6} {quote[:160]}")
    typer.echo(f"{hits} of {len(rows)} documents match.")


@app.command()
def build(ticker: str):
    """Normalize stored facts into quarterly and annual series (reported and clean)."""
    ctx = _ctx(ticker)
    r = pipeline.build(ctx)
    typer.echo(
        f"{ctx.ticker}: {r['quarters']} quarters, {r['rows']} values, "
        f"{r['manual_inputs']} manual inputs, {r['restatements']} restated facts logged."
    )


def _sec_cik(ctx) -> str:
    """The CIK of an SEC filer; a company with none (decision 121) has no archive to read."""
    cik = ctx.company.config.cik
    if cik is None:
        typer.echo(
            f"error: {ctx.ticker} is not an SEC filer (cik: null); its figures are typed in "
            "filed_quarters.yaml",
            err=True,
        )
        raise typer.Exit(2)
    return cik


def _require_build(ctx) -> None:
    n = ctx.conn.execute("SELECT COUNT(*) FROM quarters WHERE ticker=?", (ctx.ticker,)).fetchone()
    if not n[0]:
        typer.echo(
            f"error: no built data for {ctx.ticker} yet. Run `terminal run {ctx.ticker}` "
            "(fetch + build + check) first.",
            err=True,
        )
        raise typer.Exit(2)


@app.command()
def check(ticker: str):
    """Run every check and the golden tests; write the check report."""
    ctx = _ctx(ticker)
    _require_build(ctx)
    run_id, results, path = pipeline.check(ctx)
    fails = [r for r in results if r.status == "fail"]
    flags = [r for r in results if r.status == "flag"]
    typer.echo(
        f"{ctx.ticker} run {run_id}: {len(results) - len(fails) - len(flags)} pass, "
        f"{len(fails)} fail, {len(flags)} flag. Report: {path}"
    )
    for r in fails[:25]:
        typer.echo(
            f"  FAIL {r.check} {r.metric} {r.period}: expected {r.expected}, "
            f"got {r.actual} ({r.detail})"
        )
    if len(fails) > 25:
        typer.echo(f"  ... and {len(fails) - 25} more in the report")
    if fails:
        raise typer.Exit(1)


@app.command()
def show(
    ticker: str,
    metric: str = typer.Option(None, help="One metric; omit for the standard table."),
    view: View = typer.Option(View.quarterly),
    clean: bool = typer.Option(False, help="Apply adjustments.yaml."),
    convention: Convention = typer.Option(
        Convention.a,
        help="Per-share TTM: a = sum of quarterly per-share values on "
        "diluted shares; b = TTM total / cover-page shares (Qualtrim).",
    ),
    provenance: bool = typer.Option(False, help="Print status and formula."),
):
    """Print a series, or the standard quarterly table when no metric is given."""
    ctx = _ctx(ticker)
    store = Store(ctx.conn, ctx.ticker)
    held = _held(ctx)
    name = "clean" if clean else "as reported"
    if metric is None:
        cols = {
            m: {
                p.fiscal_period: p
                for p in view_series(store, m, view.value, clean, convention.value)
            }
            for m in TABLE
            if m != "software_spending" or m in ctx.company.config.concept_overrides
        }
        periods = [
            p.fiscal_period
            for p in _start_filter(
                ctx, view_series(store, "fcf", view.value, clean, convention.value)
            )
        ]
        typer.echo(
            f"{ctx.ticker} {view.value}, {name}; $ millions, shares millions, "
            f"per-share convention ({convention.value})"
        )
        hdr = ["Period"] + [HEADERS[m] for m in cols]
        typer.echo(" | ".join(f"{h:>15}" for h in hdr))
        for fp in periods:
            cells = [fp]
            for m in cols:
                p = cols[m].get(fp)
                if (fp, m) in held:
                    cells.append("HELD")
                elif p is None or p.value is None:
                    cells.append("—")
                else:
                    tag = "*" if p.status == "derived" and m == "diluted_shares" else ""
                    cells.append(_fmt(m, p.value) + tag)
            typer.echo(" | ".join(f"{c:>15}" for c in cells))
        footnote = (
            "* derived (H2 diluted shares = 2 x FY - H1). HELD = failed a check."
            if store.cadence == "H"
            else "* derived (Q4 diluted shares = 4 x FY - 3 x 9M). HELD = failed a check."
        )
        typer.echo(footnote)
        return
    if metric not in UNITS:
        typer.echo(f"unknown metric {metric}; one of: {', '.join(sorted(UNITS))}", err=True)
        raise typer.Exit(2)
    pts = _start_filter(ctx, view_series(store, metric, view.value, clean, convention.value))
    conv = f", convention ({convention.value})" if metric in PER_SHARE else ""
    unit = (
        "$"
        if UNITS[metric] == "USD/shares"
        else ("millions" if UNITS[metric] == "shares" else "$ millions")
    )
    kind = " (instant)" if metric in INSTANT else ""
    typer.echo(f"{ctx.ticker} {label(metric)}{kind}, {view.value}, {name}{conv}; {unit}")
    for p in pts:
        if (p.fiscal_period, metric) in held:
            line = f"{p.fiscal_period:>8}  HELD ({held[(p.fiscal_period, metric)]})"
        elif p.value is None:
            line = f"{p.fiscal_period:>8}  — ({p.null_reason})"
        else:
            line = f"{p.fiscal_period:>8}  {_fmt(metric, p.value):>14}  [{p.status}]"
            if provenance and p.formula:
                line += f"  {p.formula}"
        typer.echo(line)


@app.command()
def export(
    ticker: str,
    csv_out: bool = typer.Option(True, "--csv", help="CSV output."),
    out: Path = typer.Option(None, help="File path; default data/exports/."),
):
    """Export every metric, period and view as a long CSV with provenance."""
    ctx = _ctx(ticker)
    held = _held(ctx)
    out = out or ctx.paths.data / "exports" / f"{ctx.ticker}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = ctx.conn.execute(
        """SELECT q.*, p.filing_accn FROM quarters q LEFT JOIN periods p
           ON p.ticker=q.ticker AND p.fiscal_period=q.fiscal_period
           WHERE q.ticker=? ORDER BY q.view, q.metric, q."end", q.period_type""",
        (ctx.ticker,),
    ).fetchall()
    cols = [
        "ticker",
        "metric",
        "view",
        "period_type",
        "fiscal_period",
        "start",
        "end",
        "value",
        "unit",
        "status",
        "source_class",
        "concept",
        "formula",
        "input_refs",
        "filing_accn",
        "null_reason",
    ]
    with out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow([*cols, "held"])
        for r in rows:
            h = held.get((r["fiscal_period"], r["metric"]))
            vals = [r[c] for c in cols]
            if h:
                vals[cols.index("value")] = None
            w.writerow([*vals, h or ""])
    typer.echo(f"wrote {len(rows)} rows to {out}")


def _download_error(e: Exception) -> typer.Exit:
    """Print a failed download and pick the exit code: 75 when only a later run can help
    (the error says `transient`), 2 when the request itself is wrong (no key, a 404)."""
    typer.echo(f"error: {e}", err=True)
    return typer.Exit(TRANSIENT_EXIT if getattr(e, "transient", False) else 2)


@app.command()
def prices(ticker: str, refresh: bool = typer.Option(False, help="Re-download from Tiingo.")):
    """Load daily closes (Tiingo, disk-cached) from Jan 1 eleven years back on."""
    _load_prices(ticker, refresh)


def _load_prices(ticker: str, refresh: bool, provider=None) -> None:
    """`provider` lets `update` share one Tiingo session across companies."""
    from terminal.prices.tiingo import PriceAccessError

    ctx = _ctx(ticker)
    try:
        r = pipeline.prices(ctx, refresh=refresh, provider=provider)
    except PriceAccessError as e:
        raise _download_error(e) from e
    typer.echo(
        f"{ctx.ticker}: {r['bars']} daily bars, {r['first']} to {r['last']}. "
        f"Network calls: {r['network_calls']}."
    )


@app.command()
def treasury(refresh: bool = typer.Option(False, help="Re-download from FRED.")):
    """Load the 10-year Treasury yield (FRED DGS10)."""
    import httpx

    from terminal.prices.treasury import TreasuryAccessError

    ctx = _ctx(_any_ticker())
    try:
        r = pipeline.treasury(ctx, refresh=refresh)
    except (TreasuryAccessError, httpx.HTTPError) as e:  # FRED's URL is fixed: always transient
        typer.echo(f"error: {e}", err=True)
        raise typer.Exit(TRANSIENT_EXIT) from e
    d, v = r["last"]
    typer.echo(f"DGS10: {r['rows']} observations, latest {v:.2f}% on {d}.")


@app.command()
def update(ticker: str = typer.Argument(None, help="One company; default: all.")):
    """The once-a-day job, scheduled for 1:05 PM Pacific (after the 4:00 PM ET close):
    refresh the latest closes, the Treasury yield and the EDGAR filing index (new Form 4s
    and 8-Ks), then re-run the checks. SEC filings
    are refreshed with `fetch --refresh` after a new 10-Q or 10-K.

    A step that fails does not stop the run: a download that fails on the provider's side
    (Tiingo's hourly limit, an SEC 502) keeps the stored data, and the run ends with a list
    of what was skipped. Exit 1 when a check fails or a step fails for another reason, else
    75 when something was skipped, else 0."""
    from terminal.prices.tiingo import Tiingo

    p = paths()
    tickers = (
        [ticker.upper()]
        if ticker
        else sorted(x.name for x in p.companies.iterdir() if (x / "company.yaml").is_file())
    )
    # one Tiingo session for all companies: SPY (the beta benchmark) is downloaded once, and
    # after a 429 no more calls are spent in this hour
    provider = Tiingo(p.data / "cache" / "prices" / "tiingo")
    skipped: list[str] = []
    errors: list[str] = []
    _update_step("treasury", skipped, errors, treasury, True)
    for t in tickers:
        _update_step(f"{t} prices", skipped, errors, _load_prices, t, True, provider)
        # new Form 4s and 8-Ks (one index call; filed documents are cached)
        _update_step(f"{t} filings", skipped, errors, filings, t, False)
        _update_step(f"{t} archive", skipped, errors, archive, t, False)  # new 10-Q/10-K/8-K
        _update_step(f"{t} checks", skipped, errors, check, t)
        _technical_map(t)
    _refresh_local_site()  # the local site with today's data, every built company
    for s in skipped:
        typer.echo(f"skipped: {s} (download failed after retries; the stored data was kept)")
    for s in errors:
        typer.echo(f"failed: {s}")
    if errors:
        raise typer.Exit(1)
    if skipped:
        raise typer.Exit(TRANSIENT_EXIT)


def _update_step(label: str, skipped: list[str], errors: list[str], fn, *args) -> None:
    """Run one step of `update` and file its outcome, so one company cannot end the run.
    A failing check exits 1 and lands in `errors`, as does any unexpected exception (its
    traceback is printed)."""
    import traceback

    try:
        fn(*args)
    except typer.Exit as e:
        if e.exit_code == TRANSIENT_EXIT:
            skipped.append(label)
        elif e.exit_code:
            errors.append(label)
    except Exception:  # noqa: BLE001 - reported and failed below, never swallowed
        traceback.print_exc()
        errors.append(label)


def _technical_map(ticker: str) -> None:
    """Write the technical map when prices are loaded; skip quietly otherwise."""
    try:
        technicals(ticker, None)
    except typer.Exit:
        typer.echo(f"Skipping the technical map for {ticker.upper()}: no prices loaded.")


def _pct(v, d=1):
    return "—" if v is None else f"{v * 100:+.{d}f}%"


@app.command()
def framework(ticker: str):
    """Phase 3: owner EPS, quality gates, spread rule, buybacks, tripwires, not-verified."""
    ctx = _ctx(ticker)
    _require_build(ctx)
    f = pipeline.framework_view(ctx)
    echo = typer.echo
    echo(
        f"{ctx.ticker} framework"
        + (
            f", price {f['price']:,.2f} on {f['price_date']}"
            if f["price"]
            else ", no prices loaded"
        )
    )
    echo("\nOwner EPS (convention a: sum of quarters)")
    for oy in f["owner_years"]:
        qs = ", ".join(
            f"{q.fiscal_period} {q.owner_eps:.3f}{' [est]' if q.status == 'est' else ''}"
            for q in oy.quarters
        )
        if oy.owner_eps is None:
            echo(f"  FY{oy.year}: open, needs consensus EPS for {', '.join(oy.missing)} ({qs})")
        else:
            echo(
                f"  FY{oy.year}: owner {oy.owner_eps:.2f} vs reported {oy.reported_eps:.2f}"
                f"{' (includes estimates)' if oy.estimated else ''} ({qs})"
            )
    echo("\nQuality gates")
    for g in f["gates"]:
        val = "—" if g.value is None else f"{g.value:,.3f}"
        if g.id == "liquidity" and g.value is not None:
            val = f"${g.value / 1e6:,.0f}M"
        thr = "" if g.threshold is None else f" (limit {g.comparison} {g.threshold:g})"
        echo(
            f"  {g.status.upper():6} {g.label}: {val}{thr}; {g.basis}"
            + (f"; {g.detail}" if g.detail else "")
        )
    s = f["spread"]
    echo("\nSpread rule (real FCF yield - 10Y, points)")
    if s["current"] is None:
        echo("  no data (needs prices and Treasury)")
    else:
        echo(
            f"  {s['current']:+.2f} on {s['date']}; average {s['average']:+.2f} since "
            f"{s['since']}; entry {s['entry']}, add {s['add']} (tier {s['tier']}): {s['status']}"
        )
    echo("\nBuybacks (last 4 quarters)")
    for b in f["buybacks"][-4:]:
        echo(
            f"  {b['period']}: ${(b['dollars'] or 0) / 1e9:,.2f}B, "
            f"{(b['shares_repurchased'] or 0) / 1e6:,.1f}M sh at "
            + (f"${b['avg_price']:,.2f}" if b["avg_price"] else "—")
            + f", {_pct(b['pct_fcf'], 0).lstrip('+')} of FCF, diluted shares "
            f"{_pct(b['diluted_shares_yoy'])} YoY"
        )
    t = f["trend"]
    echo(
        f"\nTrend tripwire A ({t['metric']} YoY): {t['status']}: "
        + ", ".join(f"{fp} {v:.1f}%" for fp, v in t["readings"])
    )
    if f["tripwires"]:
        echo("\nCompany tripwires")
        for r in f["tripwires"]:
            val = "—" if r.reading is None else f"{r.reading:,.2f}"
            echo(
                f"  {r.status.upper():7} {r.id}: {r.metric} {val} {r.comparison} {r.threshold:g}"
                f" ({r.period or 'n/a'}); next read {r.next_read or '—'}"
                + (f"; still needs {r.needs}" if r.status == "first sign" else "")
            )
    for p in f["premises"]:
        flag = f"  CONTRADICTED by {', '.join(p['contradiction'])}" if p["contradiction"] else ""
        echo(f"  premise {p['id']} [{p['status']}]: {p['text']}{flag}")
    echo(f"\nNot verified ({len(f['not_verified'])})")
    for n in f["not_verified"]:
        echo(f"  [{n['kind']}] {n['item']}: {n['value']}. Settle: {n['settle']}")
    if f["decisions"]:
        echo("\nDecisions")
        for d in f["decisions"]:
            echo(
                f"  {d['date']} {d['decision']}"
                + (f" at {d['price']:,.2f}" if d["price"] else "")
                + (f" ({_pct(d['since'])} since)" if d["since"] is not None else "")
                + f": {d['reason']}"
                + (f" | zone {d['buy_zone']}" if d["buy_zone"] else "")
                + (f" | wrong if {d['wrong_if']}" if d["wrong_if"] else "")
            )


def _cash_path(path: list[float]) -> str:
    return " / ".join(f"${d:.2f}" for d in path)


@app.command()
def value(ticker: str):
    """Phase 4: scenarios, IRR grid, entry prices, trim / sell-most lines, stress cases."""
    ctx = _ctx(ticker)
    _require_build(ctx)
    v = pipeline.valuation_view(ctx)
    echo = typer.echo
    if v is None:
        echo(f"No companies/{ctx.ticker}/scenarios.yaml yet.")
        raise typer.Exit(1)
    n = v["horizon"]
    measure = (v.get("presentation_basis") or {}).get("per_share", "owner EPS")
    echo(
        f"{ctx.ticker} valuation as of {v['as_of']}: entry ${v['entry_price']:,.2f} "
        f"({v['entry_source']}); FY{v['base_year']} {measure} {v['eps0']} ({v['eps0_source']});"
        f" 10Y {v['treasury'] * 100:.2f}% ({v['treasury_source']})"
    )
    flat = v.get("dividend_per_share")
    path = v.get("dividend_path")
    if flat is not None:
        dividend = f"${flat:.4f} cash per share each year"
    elif path is not None:
        dividend = f"{_cash_path(path)} cash per share, FY{v['base_year'] + 1}-{v['end_year']}"
    else:
        dividend = f"{v['dividend_payout']:.1%} of each year's {measure}"
    echo(f"Dividends: {dividend}, counted in return and entry price ({v['dividend_source']})")
    for s in v["scenarios"]:
        if s.get("own_dividends"):
            echo(f"  {s['label']} pays its own: {_cash_path(s['dividends'])}")
    mults = list(v["scenarios"][0]["irr_grid"]) if v["scenarios"] else []
    echo(f"\n{n}-year IRR by exit multiple (FY{v['end_year']} {measure})")
    width = max([10, *(len(s["label"]) for s in v["scenarios"])])
    echo(f"  {'scenario':<{width}}{'$/share':>8}" + "".join(f"{m + 'x':>7}" for m in mults))
    for s in v["scenarios"]:
        eps = f"{s['fy_end_owner_eps']:.2f}" if s["fy_end_owner_eps"] else "—"
        echo(
            "  "
            + s["label"].ljust(width)
            + eps.rjust(8)
            + "".join(f"{_pct(s['irr_grid'][m]).lstrip('+'):>7}" for m in mults)
        )
    for s in v["scenarios"]:
        if s["irr"] is not None:
            stated = s.get("exit_price")
            stakes = s["non_core_per_share"]
            outside = "investments" if "non_core_today_per_share" in v else "stakes"
            echo(
                f"  {s['label']}: "
                + (f"${stated:g} a share" if stated else f"{s['applied_multiple']:g}x")
                + (f" + ${stakes:.2f} a share in {outside}" if stakes and not stated else "")
                + (f" ({s['cap']})" if s["cap"] else "")
                + f" -> IRR {_pct(s['irr'])}; one tier lower {_pct(s['re_rating_irr'])}"
                + (f"; p={s['probability']:g}" if s["probability"] is not None else "")
                + ("; excluded from weighting" if s.get("excluded_from_weighting") else "")
            )
    echo(
        "  probability-weighted IRR: "
        + (
            _pct(v["weighted_irr"])
            if v["weighted_irr"] is not None
            else v["probability_note"] or "—"
        )
    )
    base = next((s for s in v["scenarios"] if s["id"] == "base"), None)
    if base:
        r = v["rules"]["target_return"]
        echo(
            f"\nEntry price for {r:.0%} a year (base): "
            + ", ".join(f"{m}x ${p:,.2f}" for m, p in base["entry_for_target"].items())
        )
    for m, ln in v["lines"].items():
        echo(
            f"Lines at {m}x: trim ${ln['trim']:,.2f} (Treasury + 3), sell most "
            f"${ln['sell_most']:,.2f} (Treasury)"
        )
    echo(f"\nReverse DCF: {measure} growth implied by the entry price")
    for x in v["reverse_dcf"]:
        echo(
            f"  {x['required_return']:.0%} required, {x['multiple']:g}x exit: "
            f"{_pct(x['implied_eps_cagr'])} a year"
        )
    echo("\nStress cases")
    for s in v["stress"]:
        echo(f"  {s['label']}: " + ", ".join(f"{m}x {_pct(i)}" for m, i in s["irr"].items()))
    td = v.get("today")
    if td:
        cash_irr = td.get("return_basis") == "cash_flow_irr"
        label = "cash-flow IRR" if cash_irr else f"expected {n}-year return"
        case_nc = {s["id"]: s["non_core_per_share"] for s in v["scenarios"]}
        outside = "investments" if "non_core_today_per_share" in v else "stakes"
        echo(f"\nAt today's price ${td['price']:,.2f} ({td['date']}): {label}")
        for r in td["scenarios"]:
            if r["total"] is None:
                continue
            current = "—" if r["current_multiple"] is None else f"{r['current_multiple']:.1f}x"
            if r.get("exit_price") is not None:
                echo(f"  {r['label']}: {_pct(r['total'])}; value then ${r['exit_price']:g} a share")
                continue
            effect = f"multiple + {outside} effect" if cash_irr and case_nc[r["id"]] else "effect"
            echo(
                f"  {r['label']:5} {_pct(r['total'])} = {measure} growth {_pct(r['eps_growth'])}, "
                f"multiple {current} -> {r['exit_multiple']:g}x "
                f"{effect} {_pct(r['multiple_effect'])}, "
                f"dividend {_pct(r.get('dividend_effect', r.get('dividend_yield')))}"
            )
        if td["lines"]:
            ln = td["lines"]
            echo(
                f"  base case: {td['status']} (trim below {ln['trim']:.2%}, sell most below "
                f"{ln['sell_most']:.2%}; DGS10 {ln['treasury_date']})"
            )
        g = td["gate"]
        echo(f"  gate (veto only): {g['status']}")
        for r in g.get("rows", []):
            echo(f"    {'ok ' if r['ok'] else 'NO '} {r['label']}: {r['detail']}")
    sg = v.get("sensitivity")
    if sg:
        echo(f"\nSensitivity: IRR from ${sg['entry_price']:,.2f} (growth x exit multiple)")
        echo("  growth" + "".join(f"{str(m) + 'x':>8}" for m in sg["multiples"]))
        for g, row in zip(sg["growth"], sg["irr"], strict=True):
            echo(f"  {g:>5.0%} " + "".join(f"{_pct(x).lstrip('+'):>8}" for x in row))
    for note in v["notes"]:
        echo(f"  note: {note}")


@app.command()
def decide(
    ticker: str,
    decision: str = typer.Option(..., help="e.g. buy, add, hold, trim, sell, doubt mode"),
    reason: str = typer.Option(...),
    price: float = typer.Option(None),
    on: str = typer.Option(None, help="YYYY-MM-DD; default today"),
    buy_zone: str = typer.Option(None, help="For a pass: the buy zone then, e.g. '<= $64'"),
    wrong_if: str = typer.Option(None, help="For a pass: what would show the caution wrong"),
):
    """Append a dated decision to companies/TICKER/decisions.yaml (the decision log). Use
    --decision pass with --buy-zone and --wrong-if for the passed-ideas log; every entry is
    graded later against the price (Framework tab)."""
    from datetime import date

    from terminal.company import Decision
    from terminal.judgment.thesis import append_decision, load_decisions

    p = paths()
    d = Decision(
        date=date.fromisoformat(on) if on else date.today(),
        decision=decision,
        price=price,
        reason=reason,
        buy_zone=buy_zone,
        wrong_if=wrong_if,
    )
    path = append_decision(p.company_dir(ticker.upper()), d)
    ctx = _ctx(ticker)
    load_decisions(ctx.conn, ctx.company)
    typer.echo(f"Logged {d.date} {d.decision} in {path}")


@app.command()
def filings(
    ticker: str,
    offline: bool = typer.Option(False, help="Use the cached filing index; no network."),
):
    """Phase 5: EDGAR filing index, Form 4 insider trades and the annual-report headcount."""
    ctx = _ctx(ticker)
    try:
        r = pipeline.filings(ctx, refresh_index=not offline)
    except SecAccessError as e:
        raise _download_error(e) from e
    typer.echo(
        f"{ctx.ticker}: {r['filings']} filings indexed, {r['form4_docs']} Form 4s "
        f"({r['insider_lines']} lines), headcount {r['headcount'] or '—'}. "
        + (f"{r['earnings_6k']} earnings releases on 6-K. " if r.get("earnings_6k") else "")
        + f"Network calls: {r['network_calls']}, cache hits: {r['cache_hits']}."
    )
    for accession in r["unread_6k"]:
        typer.echo(f"warning: 6-K {accession} not read, SEC cannot serve it now", err=True)


@app.command()
def archive(
    ticker: str,
    offline: bool = typer.Option(False, help="Use the cached filing index; no network."),
):
    """Phase 6: download every 10-K, 10-Q and earnings 8-K of the last `archive.years`
    years that the local archive does not hold yet, and read the operating KPIs from them."""
    ctx = _ctx(ticker)
    try:
        r = pipeline.archive(ctx, refresh_index=not offline)
    except SecAccessError as e:
        raise _download_error(e) from e
    typer.echo(
        f"{ctx.ticker}: {r['new_filings']} new filings, {r['refilled']} refilled "
        f"({r['new_documents']} documents); archive holds {r['filings']} filings, "
        f"{r['documents']} documents, "
        f"{r['megabytes']} MB. KPI rows: {r['kpis']}. "
        f"Network calls: {r['network_calls']}, cache hits: {r['cache_hits']}."
    )
    for i in r.get("incomplete", []):
        typer.echo(f"error: {i['accession']} left incomplete: {i['error']}", err=True)
    if r.get("incomplete"):
        raise typer.Exit(TRANSIENT_EXIT)


@app.command()
def verify(ticker: str):
    """Phase 6: compare our numbers with the filings, identities and third-party
    cross-checks; writes the dated discrepancy report."""
    from terminal.checks import verify as vf

    ctx = _ctx(ticker)
    _require_build(ctx)
    v = pipeline.verification(ctx)
    today = pipeline._today().isoformat()
    text = vf.render_report(ctx.ticker, today, v)
    out = ctx.paths.reports / f"{ctx.ticker}-verification-{today}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    n = {s: sum(r.status == s for r in v["results"]) for s in ("pass", "flag", "fail")}
    typer.echo(
        f"{ctx.ticker} verification: {n['pass']} pass, {n['flag']} flag, {n['fail']} fail. "
        f"Report: {out}"
    )
    if n["fail"]:
        raise typer.Exit(1)


_MET = {True: "met", False: "not met", None: "n/a"}
_JUDGED = {True: "met", False: "not met", None: "not judged"}


def _money(v, d=0):
    return "—" if v is None else f"${v:,.{d}f}"


@app.command()
def company(ticker: str):
    """Phase 5: profile, consensus estimates and revisions, insider trades, news."""
    ctx = _ctx(ticker)
    _require_build(ctx)
    c = pipeline.company_view(ctx)
    echo = typer.echo
    p = c["profile"]
    echo(f"{p['name']} ({ctx.ticker}), CIK {p['cik']}")
    echo(
        f"  Industry (SIC {p.get('sic') or '—'}): {p.get('industry') or '—'}; "
        f"{', '.join(p.get('exchanges') or []) or '—'}; {p.get('filer_category') or ''}"
    )
    echo(
        "  CEO: "
        + (
            ", ".join(f"{o['insider']} ({o['role']})" for o in p["ceo"])
            or "—" + " (run `terminal filings` for Form 4 roles)"
        )
    )
    hc = p["headcount"]
    quote = f': "{hc["text"]}"' if hc and hc.get("text") else ""  # a manual count has no quote
    echo(
        f"  Headcount: {hc['value']:,.0f} ({hc['source']}{quote})"
        if hc
        else f"  Headcount: — ({p['headcount_reason'] or 'run `terminal filings`'})"
    )
    for k in ("website", "ir_website"):
        if p["manual"].get(k):
            echo(f"  {k}: {p['manual'][k]} [L]")
    b = p["beta"]
    echo(
        f"  Beta vs {b['benchmark']}: {b['value']:.2f} over {b['months']} months"
        if b["value"] is not None
        else f"  Beta: — ({b['reason']})"
    )
    pio = p["piotroski"]
    echo(
        "  Piotroski F-score: "
        + (pio.get("summary") or f"— (FY{pio['year']}: {pio['reason']})")
    )
    for t in pio["tests"]:
        mark = {True: "pass", False: "fail", None: "n/a"}[t["pass"]]
        echo(f"    {mark:4}  {t['test']}: {t['detail']}")
    e = c["estimates"]
    echo(
        f"\nConsensus snapshots: {e['snapshots']}"
        + (
            f", latest {e['latest_snapshot']} ({e['age_days']} days"
            + (", STALE" if e["stale"] else "")
            + ")"
            if e["latest_snapshot"]
            else " (add companies/" + ctx.ticker + "/estimates.yaml)"
        )
    )
    for r in e["rows"]:
        echo(
            f"  {r['metric']} {r['period']}: mean {r['mean']:,.2f}"
            + (
                f" (range {r['low']:,.2f} to {r['high']:,.2f})"
                if r["low"] is not None and r["high"] is not None
                else ""
            )
            + (f", {r['analysts']} analysts" if r["analysts"] else "")
            + (f", YoY {_pct(r['yoy'])}" if r["yoy"] is not None else "")
            + (
                f", revised {_pct(r['revision'])} since {r['first_date']}"
                if len(r["trail"]) > 1
                else ""
            )
            + (" [CUT CHAIN: dead-anchor warning]" if r["cut_chain"] else "")
        )
    for f in e["forward_pe"]:
        echo(f"  Forward P/E {f['period']}: " + (f"{f['pe']:.1f}x" if f["pe"] else "—"))
    s = c["insiders"]["summary"]
    echo(f"\nInsiders, open market, {s['since']} to {s['as_of']}:")
    if c["insiders"]["reason"]:
        echo(f"  no Form 4 lines: {c['insiders']['reason']}")
    for k in ("buys", "sells"):
        x = s[k]
        echo(
            f"  {k}: {x['transactions']} lines by {x['insiders']} insiders, "
            f"{x['shares']:,.0f} shares, {_money(x['value_usd'])}"
            + (
                f", {x['plan_10b5_1_share']:.0%} under 10b5-1 plans"
                if x["plan_10b5_1_share"] is not None
                else ""
            )
        )
    for b in s["by_insider"][:8]:
        echo(
            f"    {b['insider']} ({b['role']}): sold {_money(b['sold_usd'])}, "
            f"bought {_money(b['bought_usd'])}, last {b['last']}"
        )
    pp = s["plan_purchases"]
    if pp["transactions"]:
        echo(
            f"  not counted as buys: {pp['transactions']} employee stock purchase plan lines "
            f"by {pp['insiders']} insiders, {_money(pp['value_usd'])}"
        )
    echo(f"  plus {s['other_lines']} award, exercise, tax, gift and plan lines")
    echo("\nNews (latest 10):")
    for n in c["news"][:10]:
        echo(f"  {n['date']}  {n['publisher']}: {n['title']}  {n['url'] or ''}")


@app.command()
def position(ticker: str):
    """Phase 5: position card, tranches, debates, checkpoint calendar, tax lots."""
    ctx = _ctx(ticker)
    _require_build(ctx)
    v = pipeline.position_view(ctx, company_v=pipeline.company_view(ctx))
    echo = typer.echo
    c = v["card"]
    if c:
        echo(
            f"{ctx.ticker} position: {c['mode']} mode; tier {c['tier']}; cap "
            + (f"{c['cap']:.1%}" if c["cap"] is not None else "— (no tier cap set)")
            + "; weight "
            + (f"{c['weight']:.2%}" if c["weight"] is not None else "— (no portfolio files)")
            + (f"; headroom {c['headroom']:.2%}" if c["headroom"] is not None else "")
            + (" OVER CAP" if c["over_cap"] else "")
        )
        if c["deadline"]:
            echo(
                f"  Deadline: {c['deadline']}"
                + (f" ({c['deadline_date']}, {c['days_left']} days)" if c["deadline_date"] else "")
            )
        for t in c["tranches"]:
            echo(
                f"  Tranche {t['id']} {t['action']} {t['size'] or ''}: price gate "
                f"{t['price_gate'] or '—'} ({_MET[t['price_ok']]}), "
                f"evidence: {t['evidence_gate'] or '—'} ({_JUDGED[t['evidence_met']]})"
                + (f", not before {t['not_before']}" if t["not_before"] else "")
                + (" -> READY" if t["ready"] else "")
                + (" (would exceed cap)" if t["over_cap"] else "")
            )
        for d in c["rule_48h"]:
            if d["waiting"]:
                echo(
                    f"  48-hour rule: {d['decision']} on {d['date']} executes from "
                    f"{d['earliest_execution']}"
                )
    else:
        echo(f"{ctx.ticker}: no position card yet (thesis.yaml `position` and `tranches`).")
    for d in v["debates"]:
        echo(
            f"  Debate {d['id']}: {d['question']} [{d['status']}"
            + (", resolvable" if d["resolvable"] else ", not resolvable")
            + (f", by {d['by']}" if d["by"] else "")
            + (", OVERDUE" if d["past_due"] else "")
            + "]"
        )
    t = v["tax"]
    if t:
        echo(
            f"\nLots: {t['shares']:,.2f} shares, cost {_money(t['cost'])}, "
            f"value {_money(t['value'])}"
            f", P/L {_pct(t['pl_pct'])}"
        )
        for r in t["lots"]:
            echo(
                f"  {r['id']} {r['account']} ({r['account_type']}) {r['date']}: "
                f"{r['shares']:,.2f} @ "
                f"{r['cost_per_share']:,.2f} -> {_pct(r['pl_pct'])} ({r['term']} term)"
            )
        w = v["wash_sale"]
        echo(
            f"  Wash-sale: last buy {w['last_buy'] or '—'}, "
            f"next planned buy {w['next_planned_buy'] or '—'}; "
            + (
                f"clean loss sale window {w['window'][0]} to {w['window'][1]}"
                if w["window"]
                else "no clean window this year"
            )
        )
        for x in w["wash_sales"]:
            echo(
                f"  WASH SALE: {x['sale']} on {x['date']}, loss {_money(x['loss'])}, replaced by "
                + ", ".join(
                    f"{r['lot']} ({r['account']}{', permanent' if r['permanent'] else ''})"
                    for r in x["replacements"]
                )
            )
    elif not v["has_private_files"]:
        echo("\nNo portfolio/ files (lots.yaml, portfolio.yaml): tax layer and weights are off.")
    echo("\nCalendar:")
    for e in v["calendar"]:
        echo(
            f"  {e['date']}  {e['event']}"
            + (f" [{e['status']}]" if e["status"] else "")
            + f"  ({e['source']})"
        )


@app.command()
def portfolio():
    """Phase 5: weights by tier and correlation group, fund look-through."""
    ctx = _ctx(_any_ticker())
    v = pipeline.portfolio_view(ctx)
    echo = typer.echo
    if v is None:
        echo("No portfolio/ files yet (portfolio.yaml, lots.yaml). See docs/examples/portfolio/.")
        raise typer.Exit(1)
    echo(f"Portfolio {v['as_of']}: {_money(v['total'])}")
    for h in v["holdings"]:
        echo(
            f"  {h['ticker']:6} {h['kind']:5} {_money(h['value']):>14} {h['weight'] or 0:7.2%}"
            f"  tier {h['tier'] or '—'}  {h['correlation_group'] or '—'}"
        )
    echo("By tier: " + ", ".join(f"{k} {w:.1%}" for k, w in v["by_tier"].items()))
    echo("By correlation group: " + ", ".join(f"{k} {w:.1%}" for k, w in v["by_group"].items()))
    if v["lookthrough"]:
        echo("Look-through (direct + via funds):")
        for x in v["lookthrough"][:15]:
            echo(
                f"  {x['ticker']:6} {x['total']:.2%} (direct {x['direct']:.2%}"
                + "".join(f", via {f} {w:.2%}" for f, w in x["via"].items())
                + ")"
            )
    for o in v["overlaps"]:
        echo(f"  Overlap: {o['ticker']} ~ {o['with']} ({o['degree']}) {o['note'] or ''}")
    for n in v["notes"]:
        echo(f"  note: {n}")


@app.command("report")
def report_cmd(
    ticker: str,
    out: Path = typer.Option(None, help="Output file; default data/reports/<T>-report-<date>.md"),
):
    """Phase 5: write the research report skeleton with every computed number filled in."""
    from datetime import date

    from terminal import reportgen
    from terminal.site.export import plain_data

    ctx = _ctx(ticker)
    _require_build(ctx)
    comp = pipeline.company_view(ctx)
    run = report.latest_run(ctx.conn, ctx.ticker) or []
    fails = sum(r.status == "fail" for r in run)
    checks = {
        "status": "not run" if not run else ("PASS" if not fails else "FAIL"),
        "run_id": ctx.conn.execute(
            "SELECT MAX(run_id) FROM checks_log WHERE ticker=?", (ctx.ticker,)
        ).fetchone()[0],
        "fails": fails,
        "flags": sum(r.status == "flag" for r in run),
    }
    text = reportgen.render(
        ctx.ticker,
        ctx.company.config.name,
        plain_data(pipeline.framework_view(ctx)),
        plain_data(pipeline.valuation_view(ctx)),
        plain_data(comp),
        plain_data(pipeline.position_view(ctx, company_v=comp)),
        checks,
        date.today(),
    )
    out = out or ctx.paths.reports / f"{ctx.ticker}-report-{date.today().isoformat()}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    typer.echo(f"Report written to {out}")


@app.command()
def tripwires(
    out: Path = typer.Option(
        None, help="Output file; default data/exports/newsletter-tripwires.md"
    ),
):
    """Export every company's tripwires and baselines for the daily newsletter prompt
    (framework 7.7): labelled by fiscal period, no calendar dates, with the escalation rule."""
    from terminal.judgment import thesis as th

    p = paths()
    blocks = []
    for d in sorted(x for x in p.companies.iterdir() if (x / "company.yaml").is_file()):
        ctx = _ctx(d.name)
        blocks.append(th.newsletter_block(ctx.company, th.tripwires(ctx.conn, ctx.company)))
    text = (
        "Tripwires for the daily newsletter (paste into its prompt; update when tripwires "
        "change)\n\n" + "\n\n".join(blocks) + "\n\n" + th.ESCALATION + "\n"
    )
    out = out or p.data / "exports" / "newsletter-tripwires.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    typer.echo(text)
    typer.echo(f"Written to {out}")


@app.command()
def technicals(
    ticker: str,
    out: Path = typer.Option(
        None, help="Output file; default data/reports/<T>-Technical-Map-<MonDD-YYYY>.md"
    ),
):
    """Technical map (framework 7.3): trend, momentum, levels, buy zone, drawdowns, earnings
    reactions; writes the map file. A supplement only: it never triggers a sale."""
    from terminal.checks import market
    from terminal.metrics import technicals as tech

    ctx = _ctx(ticker)
    today = pipeline._today()
    t = pipeline.technicals_view(ctx, today)
    if t is None:
        typer.echo(f"{ctx.ticker}: no prices loaded; run terminal prices {ctx.ticker}", err=True)
        raise typer.Exit(2)
    echo = typer.echo
    echo(f"{ctx.ticker} technical map, bars to {t['as_of']}, close ${t['close']:.2f}")
    for x in t["trend"]:
        echo(f"  {x['horizon']:6} {x['ma']:>3}-day {x['state'] or 'n/a'}")
    echo(f"  RSI {t['rsi']:.1f}  MACD hist {t['macd']['hist']:+.2f}  ATR ${t['atr']:.2f}")
    z = t["zone"]
    if z["top"] is not None:
        echo(
            f"  Buy zone top ${z['top']:.2f}"
            + (f" (EXPIRED: release {z['expired']})" if z["expired"] else "")
        )
    for x in t["ranges"]["1Y"]["levels"]:
        echo(
            f"  1Y {x['kind']:10} ${x['price']:.2f} x{x['touches']} "
            + ("in zone" if x["in_zone"] else "")
        )
    mw = market.marketwatch_checks(ctx.conn, ctx.company, ctx.paths.data)
    text = tech.render_map(ctx.ticker, ctx.company.config.name, t, today, mw)
    out = out or ctx.paths.reports / tech.map_filename(ctx.ticker, today)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    echo(f"Technical map written to {out}")


def _refresh_local_site() -> None:
    """Rewrite data/site with every company that has built data on this machine.

    `run` and `update` used to pass their own ticker, which left only that company in the
    local site's list; companies not yet built here are skipped with a note."""
    from terminal.site.export import export_site
    from terminal.store import connect

    p = paths()
    configured = sorted(x.name for x in p.companies.iterdir() if (x / "company.yaml").is_file())
    conn = connect(p.db)
    built = [
        t
        for t in configured
        if conn.execute("SELECT 1 FROM quarters WHERE ticker=? LIMIT 1", (t,)).fetchone()
    ]
    missing = [t for t in configured if t not in built]
    out = p.data / "site"
    sizes = export_site(p, built, out)
    for t, n in sizes.items():
        typer.echo(f"{t}: {n / 1e6:.1f} MB")
    if missing:
        typer.echo(f"Not on the site yet (run `terminal run <T>` first): {', '.join(missing)}")
    typer.echo(f"Site written to {(out / 'index.html').resolve()}")


@app.command()
def site(
    ticker: str = typer.Argument(None, help="One company; default: all built companies."),
    out: Path = typer.Option(None, help="Output folder; default data/site."),
    no_prices: bool = typer.Option(
        False, "--no-prices", help="Leave prices out (required before publishing anywhere)."
    ),
    open_: bool = typer.Option(False, "--open", help="Open the site in the browser."),
    no_private: bool = typer.Option(
        False, "--no-private", help="Leave the Position tab out (your own hosted copy)."
    ),
):
    """Export verified data and write the static site (HTML/CSS/JS, no server needed)."""
    from terminal.site.export import export_site

    p = paths()
    tickers = (
        [ticker.upper()]
        if ticker
        else sorted(x.name for x in p.companies.iterdir() if (x / "company.yaml").is_file())
    )
    out = out or p.data / "site"
    try:
        sizes = export_site(p, tickers, out, prices=not no_prices, private=not no_private)
    except ValueError as e:
        typer.echo(f"error: {e}", err=True)
        raise typer.Exit(2) from e
    for t, n in sizes.items():
        typer.echo(f"{t}: {n / 1e6:.1f} MB")
    index = (out / "index.html").resolve()
    typer.echo(f"Site written to {index}")
    if open_:
        import webbrowser

        webbrowser.open(index.as_uri())


@app.command()
def gaps(
    ticker: str = typer.Argument(None, help="One company; default: every company on the site."),
    info: bool = typer.Option(False, "--info", help="Also list optional items with no data."),
):
    """Every blank or thin spot on the dashboard, tab by tab, with the reason the data gives
    (decision 200). Reads data/site (run `terminal site` first); writes
    data/reports/gaps-latest.md (one company: gaps-<T>.md)."""
    from terminal.metrics import kpis
    from terminal.site import gaps as gp

    p = paths()
    folder = p.data / "site" / "data"
    tickers = (
        [ticker.upper()]
        if ticker
        else sorted(x.name for x in p.companies.iterdir() if (x / "company.yaml").is_file())
    )
    rows, parts, missing = [], [], []
    for t in tickers:
        f = folder / f"{t}.js"
        if not f.is_file():
            missing.append(t)
            continue
        cfg = kpis.load_config(p.company_dir(t))
        charts = {c["id"]: c for c in (cfg.charts if cfg else [])}
        found = gp.company_gaps(gp.load_payload(f), list(charts))
        ctx = _ctx(t)
        for g in found:
            if g.tab == "operations" and g.item in charts and g.detail.startswith("in kpis"):
                g.reasons = gp.dropped_reasons(ctx.conn, t, charts[g.item])
        stale = gp.stale_manual(
            ctx.conn, t, {(k.metric, k.period) for k in ctx.company.manual_kpis}
        )
        if stale:
            found.insert(0, stale)
        old = gp.stale_site(f, p.company_dir(t))
        if old:
            found.insert(0, old)
        rows.append(gp.summary_row(t, found))
        parts.append(gp.markdown(t, found, info))
    text = gp.report(rows, parts, missing)
    p.reports.mkdir(parents=True, exist_ok=True)
    name = f"gaps-{ticker.upper()}.md" if ticker else "gaps-latest.md"
    (p.reports / name).write_text(text, encoding="utf-8")
    typer.echo(text)


@app.command()
def consistency(
    ticker: str = typer.Argument(None, help="One company; default: every company."),
    gate: bool = typer.Option(
        False, "--gate", help="Exit 1 when a reviewed company has an unexplained finding."
    ),
):
    """The framework's rules on every figure (decision 315): what a person should compare with the
    filing, and what each rule could not check. Reads only: no figure changes, no network.
    Writes data/reports/consistency-latest.md (one company: consistency-<T>.md)."""
    from terminal.checks import consistency as cs
    from terminal.company import load_company
    from terminal.store import connect_read_only

    p = paths()
    found = sorted(x.name for x in p.companies.iterdir() if (x / "company.yaml").is_file())
    results, reviewed = {}, {}
    for t in [ticker.upper()] if ticker else found:
        company = load_company(p.company_dir(t))
        with contextlib.closing(connect_read_only(p.db)) as conn:
            results[t] = cs.run(cs.Data(conn, company, p))
        reviewed[t] = company.config.reviewed
    p.reports.mkdir(parents=True, exist_ok=True)
    path = p.reports / f"consistency-{ticker.upper() if ticker else 'latest'}.md"
    path.write_text(cs.report(results, reviewed), encoding="utf-8")
    typer.echo(cs.table(results, reviewed))
    typer.echo(f"Details, and what was not checked: {path}")
    if gate and (failed := cs.gate(results, reviewed)):
        typer.echo("Gate: " + "; ".join(failed), err=True)
        raise typer.Exit(1)


@app.command()
def dashboard():
    """Write the static site from the latest data and open it in the browser."""
    site(None, None, False, True, False)


@app.command()
def publish(
    out: Path = typer.Option(None, help="Clone of the site repo; default data/publish."),
):
    """Rebuild your hosted copy (prices kept, Position tab left out, not indexed) in its git
    clone and force-push it; Cloudflare Pages serves it. Run nightly after `update`."""
    from datetime import date

    from terminal.site.publish import PublishError, commit_and_push, ensure_clone

    out = out or paths().data / "publish"
    try:
        ensure_clone(out)
        site(None, out, False, False, True)
        changed = commit_and_push(out, f"Site {date.today().isoformat()}")
    except PublishError as e:
        typer.echo(f"error: {e}", err=True)
        raise typer.Exit(1) from e
    typer.echo("Pushed." if changed else "No changes; pushed the existing commit.")


def _any_ticker() -> str:
    found = sorted(p.name for p in paths().companies.iterdir() if (p / "company.yaml").is_file())
    if not found:
        typer.echo("error: no company folders under companies/", err=True)
        raise typer.Exit(2)
    return found[0]


@app.command()
def run(ticker: str, refresh: bool = typer.Option(False)):
    """Everything in order: fetch + build, then Treasury and prices (when TIINGO_API_KEY is
    set), then check, then the technical map and the site (also when a check fails: failing
    values are held back in the site), then the quarterly table."""
    from terminal.prices.tiingo import api_key

    fetch(ticker, refresh)
    build(ticker)
    filings(ticker, False)
    archive(ticker, False)
    treasury(refresh)
    if api_key():
        prices(ticker, refresh)
    else:
        typer.echo("Skipping prices: TIINGO_API_KEY is not set.")
    try:
        check(ticker)
    finally:
        _technical_map(ticker)
        _refresh_local_site()
        show(ticker, None, View.quarterly, False, Convention.a, False)


if __name__ == "__main__":
    sys.exit(app())
