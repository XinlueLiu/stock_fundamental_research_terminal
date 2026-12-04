"""Everything the dashboard shows, as plain data. No Streamlit here, so it is testable."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import pandas as pd

from terminal import pipeline
from terminal.checks import report, rules
from terminal.config import Paths
from terminal.metrics import growth, valuation
from terminal.metrics.series import Store, view_series
from terminal.normalize.concepts import UNITS, label
from terminal.prices.store import adjusted, load_bars, load_treasury

VIEWS = {"Quarterly": "quarterly", "TTM": "ttm", "Annual": "annual"}


@dataclass
class Data:
    ctx: pipeline.Context
    held: dict[tuple[str, str], str]
    run: list[rules.CheckResult] | None

    @property
    def ticker(self) -> str:
        return self.ctx.ticker


def load(paths: Paths, ticker: str) -> Data:
    ctx = pipeline.open_context(paths, ticker)
    run = report.latest_run(ctx.conn, ctx.ticker)
    return Data(ctx, rules.held(run) if run else {}, run)


def framework(d: Data) -> dict:
    return pipeline.framework_view(d.ctx)


def is_built(d: Data) -> bool:
    row = d.ctx.conn.execute("SELECT COUNT(*) FROM quarters WHERE ticker=?", (d.ticker,))
    return row.fetchone()[0] > 0


def companies(paths: Paths) -> list[str]:
    if not paths.companies.is_dir():
        return []
    return sorted(p.name for p in paths.companies.iterdir() if (p / "company.yaml").is_file())


# ---- fundamentals --------------------------------------------------------------------
def series(
    d: Data, metric: str, view: str, clean: bool, rng: str, convention: str = "a"
) -> pd.DataFrame:
    """One metric in one view over a range, with YoY growth and the gate applied."""
    pts = view_series(Store(d.ctx.conn, d.ticker), metric, view, clean, convention)
    rows = []
    for p in pts:
        h = d.held.get((p.fiscal_period, metric)) or d.held.get(
            (p.fiscal_period, metric.removeprefix("ttm_"))
        )
        rows.append(
            {
                "period": p.fiscal_period,
                "end": p.end,
                "value": None if h else p.value,
                "status": p.status,
                "formula": p.formula,
                "held": h,
                "null_reason": p.null_reason,
            }
        )
    df = pd.DataFrame(
        rows, columns=["period", "end", "value", "status", "formula", "held", "null_reason"]
    )
    if df.empty:
        df["yoy"] = []
        return df
    df["yoy"] = growth.yoy(list(df["value"].astype(object).where(df["value"].notna(), None)), view)
    years = growth.fundamentals_years(rng)
    if years is not None:
        n = years * (1 if view == "annual" else 4)
        df = df.tail(n)
    return df.reset_index(drop=True)


def range_growth(df: pd.DataFrame, view: str) -> dict:
    """Change and CAGR from the first to the last period shown, plus the latest YoY."""
    vals = df.dropna(subset=["value"])
    if len(vals) < 2:
        return {"change": None, "cagr": None, "latest_yoy": None}
    first, last = vals.iloc[0], vals.iloc[-1]
    yrs = (last["end"] - first["end"]).days / 365.25
    latest_yoy = df["yoy"].iloc[-1] if len(df) else None
    reason = None
    if first["value"] <= 0:
        reason = (
            f"Growth not meaningful: {first['period']} starts from a negative or zero base "
            f"({first['value']:,.0f})."
        )
    return {
        "reason": reason,
        "change": growth.growth(first["value"], last["value"]),
        "cagr": growth.cagr(first["value"], last["value"], yrs) if yrs >= 1 else None,
        "latest_yoy": None if pd.isna(latest_yoy) else latest_yoy,
        "from": first["period"],
        "to": last["period"],
    }


def scale(metric: str) -> tuple[float, str]:
    unit = UNITS.get(metric, "USD")
    if unit == "USD/shares":
        return 1.0, "$"
    if unit == "shares":
        return 1e6, "M shares"
    return 1e6, "$M"


# ---- prices and Treasury --------------------------------------------------------------
def prices(d: Data, rng: str) -> tuple[pd.DataFrame, dict]:
    adj = adjusted(d.ctx.conn, d.ticker)
    if not adj:
        return pd.DataFrame(columns=["date", "close", "open"]), {}
    bars = {b.date: b for b in load_bars(d.ctx.conn, d.ticker)}
    factor = {dt: (bars[dt].close / c if c else 1.0) for dt, c in adj}
    w = growth.window(adj, rng)
    df = pd.DataFrame(
        {
            "date": [x for x, _ in w],
            "close": [c for _, c in w],
            "open": [(bars[x].open / factor[x]) if bars[x].open else None for x, _ in w],
        }
    )
    return df, growth.range_change(adj, rng)


def treasury(d: Data, rng: str) -> tuple[pd.DataFrame, dict]:
    rows = load_treasury(d.ctx.conn)
    if not rows:
        return pd.DataFrame(columns=["date", "yield"]), {}
    w = growth.window(rows, rng)
    df = pd.DataFrame({"date": [x for x, _ in w], "yield": [v for _, v in w]})
    first, last = w[0][1], w[-1][1]
    return df, {"latest": last, "latest_date": w[-1][0], "change_bp": (last - first) * 100}


# ---- valuation -----------------------------------------------------------------------
def snapshot(d: Data, clean: bool) -> dict | None:
    return valuation.snapshot(d.ctx.conn, d.ticker, clean)


def multiples(d: Data, clean: bool, rng: str) -> pd.DataFrame:
    hist = valuation.history(d.ctx.conn, d.ticker, clean)
    if not hist:
        return pd.DataFrame()
    df = pd.DataFrame(hist)
    last = df["date"].iloc[-1]
    start = growth.range_start(last, rng, list(df["date"]))
    if rng == "1D":
        start = growth.range_start(last, "1M")  # a multiple over one day is one point
    return df[df["date"] >= start].reset_index(drop=True)


def reconciliation(d: Data) -> pd.DataFrame:
    r = valuation.qualtrim_reconciliation(d.ctx.conn, d.ticker)
    rows = []
    for (view, conv), (fp, v) in r.items():
        rows.append(
            {
                "View": "As reported" if view == "reported" else "Clean",
                "Convention": "a: sum of quarterly per-share (diluted)"
                if conv == "a"
                else "b: TTM total / cover-page shares (Qualtrim)",
                "Quarter": fp,
                "TTM FCF ex-SBC per share": v,
            }
        )
    return pd.DataFrame(rows)


def check_summary(d: Data) -> dict:
    if not d.run:
        return {"status": "not run", "fails": 0, "flags": 0, "run_id": None}
    fails = sum(r.status == "fail" for r in d.run)
    flags = sum(r.status == "flag" for r in d.run)
    run_id = d.ctx.conn.execute(
        "SELECT MAX(run_id) FROM checks_log WHERE ticker=?", (d.ticker,)
    ).fetchone()[0]
    return {
        "status": "PASS" if not fails else "FAIL",
        "fails": fails,
        "flags": flags,
        "run_id": run_id,
        "held": len(d.held),
    }


def report_text(d: Data) -> str | None:
    p = d.ctx.paths.reports / f"{d.ticker}-checks-latest.md"
    return p.read_text() if p.is_file() else None


def fmt_money(v: float | None) -> str:
    if v is None or pd.isna(v):
        return "—"
    a, sign = abs(v), "-" if v < 0 else ""
    if a >= 1e12:
        return f"{sign}${a / 1e12:,.2f}T"
    if a >= 1e9:
        return f"{sign}${a / 1e9:,.2f}B"
    if a >= 1e6:
        return f"{sign}${a / 1e6:,.0f}M"
    return f"{sign}${a:,.2f}"


def fmt_pct(v: float | None, digits: int = 1) -> str:
    return "—" if v is None or pd.isna(v) else f"{v * 100:+.{digits}f}%"


def fmt_x(v: float | None) -> str:
    return "—" if v is None or pd.isna(v) else f"{v:,.1f}x"


__all__ = [
    "Data",
    "load",
    "companies",
    "series",
    "range_growth",
    "prices",
    "treasury",
    "snapshot",
    "multiples",
    "reconciliation",
    "check_summary",
    "label",
    "date",
]
