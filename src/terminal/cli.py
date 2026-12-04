"""terminal: fetch, build, check, show and export one company's numbers."""

from __future__ import annotations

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

app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="Personal equity research terminal (Phases 0-1).",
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
    "fcf",
    "sbc",
    "fcf_ex_sbc",
    "diluted_shares",
    "fcf_ex_sbc_per_share",
]
HEADERS = {
    "operating_cash_flow": "OCF",
    "capex": "Capex",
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
        typer.echo(f"error: {e}", err=True)
        raise typer.Exit(2) from e
    typer.echo(
        f"{ctx.ticker}: {r['seen']} facts seen, {r['new']} new, {r['total']} stored. "
        f"Network calls: {r['network_calls']}, cache hits: {r['cache_hits']}."
    )


@app.command()
def build(ticker: str):
    """Normalize stored facts into quarterly and annual series (reported and clean)."""
    ctx = _ctx(ticker)
    r = pipeline.build(ctx)
    typer.echo(
        f"{ctx.ticker}: {r['quarters']} quarters, {r['rows']} values, "
        f"{r['manual_inputs']} manual inputs, {r['restatements']} restated facts logged."
    )


@app.command()
def check(ticker: str):
    """Run every check and the golden tests; write the check report."""
    ctx = _ctx(ticker)
    run_id, results, path = pipeline.check(ctx)
    fails = [r for r in results if r.status == "fail"]
    flags = [r for r in results if r.status == "flag"]
    typer.echo(
        f"{ctx.ticker} run {run_id}: {len(results) - len(fails) - len(flags)} pass, "
        f"{len(fails)} fail, {len(flags)} flag. Report: {path}"
    )
    for r in fails:
        typer.echo(
            f"  FAIL {r.check} {r.metric} {r.period}: expected {r.expected}, "
            f"got {r.actual} ({r.detail})"
        )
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
        hdr = ["Period"] + [HEADERS[m] for m in TABLE]
        typer.echo(" | ".join(f"{h:>15}" for h in hdr))
        for fp in periods:
            cells = [fp]
            for m in TABLE:
                p = cols[m].get(fp)
                if (fp, m) in held:
                    cells.append("HELD")
                elif p is None or p.value is None:
                    cells.append("—")
                else:
                    tag = "*" if p.status == "derived" and m == "diluted_shares" else ""
                    cells.append(_fmt(m, p.value) + tag)
            typer.echo(" | ".join(f"{c:>15}" for c in cells))
        typer.echo("* derived (Q4 diluted shares = 4 x FY - 3 x 9M). HELD = failed a check.")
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


@app.command()
def run(ticker: str, refresh: bool = typer.Option(False)):
    """fetch + build + check + the quarterly table."""
    fetch(ticker, refresh)
    build(ticker)
    try:
        check(ticker)
    finally:
        show(ticker, None, View.quarterly, False, Convention.a, False)


if __name__ == "__main__":
    sys.exit(app())
