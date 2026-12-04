"""Export verified data for the static site.

The site is plain HTML/CSS/JS that renders everything in the browser. This module writes
the data it renders: one `data/<TICKER>.js` per company and a `data/manifest.js`. They are
JavaScript files (`window.TERMINAL...=`) rather than JSON so the site also works when
index.html is opened straight from disk (browsers block fetch() on file:// pages).

The check gate applies here: a value held back by a failing check is exported as null
with the reason, exactly as the old dashboard showed it.
"""

from __future__ import annotations

import json
import math
import shutil
from dataclasses import asdict, is_dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

from terminal import pipeline
from terminal.checks import report, rules
from terminal.config import Paths
from terminal.metrics import growth, valuation
from terminal.metrics.series import Store, view_series
from terminal.normalize.concepts import PER_SHARE, UNITS, label
from terminal.prices.store import adjusted, load_bars, load_treasury

STATIC = Path(__file__).parent / "static"
VIEW_KEYS = ("quarterly", "ttm", "annual")
VALUATION_FIELDS = (
    "price",
    "market_cap",
    "enterprise_value",
    "pe_ttm",
    "p_fcf_ttm",
    "ps_ttm",
    "ev_ebitda_ttm",
    "pb",
    "fcf_yield",
    "sbc_adj_fcf_yield",
    "treasury_10y",
    "sbc_adj_fcf_yield_minus_10y",
)


def _r(v, digits=6):
    """Round for size; keep 6 significant digits after the point for per-share values."""
    if v is None or (isinstance(v, float) and (math.isnan(v) or math.isinf(v))):
        return None
    if isinstance(v, float):
        return round(v, digits) if abs(v) < 1e4 else round(v, 1)
    return v


def _plain(o):
    if is_dataclass(o):
        return _plain(asdict(o))
    if hasattr(o, "model_dump"):
        return _plain(o.model_dump())
    if isinstance(o, dict):
        return {str(k): _plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_plain(v) for v in o]
    if isinstance(o, (date, datetime)):
        return o.isoformat()
    return _r(o)


def _series(store, held, metric, view, clean, conv):
    pts = view_series(store, metric, view, clean, conv)
    vals = []
    rows = []
    for p in pts:
        h = held.get((p.fiscal_period, metric)) or held.get(
            (p.fiscal_period, metric.removeprefix("ttm_"))
        )
        v = None if h else p.value
        vals.append(v)
        rows.append(
            {
                "p": p.fiscal_period,
                "end": p.end.isoformat(),
                "v": _r(v),
                "st": p.status,
                "f": p.formula,
                "held": h,
                "null": p.null_reason,
            }
        )
    for r, g in zip(rows, growth.yoy(vals, view), strict=True):
        r["yoy"] = _r(g)
    return rows


def company_data(ctx: pipeline.Context) -> dict:
    t = ctx.ticker
    conn = ctx.conn
    run = report.latest_run(conn, t) or []
    held = rules.held(run)
    store = Store(conn, t)
    metrics = sorted(m for m in store.metrics() if m in UNITS)
    series: dict = {}
    for m in metrics:
        series[m] = {f"reported.{v}": _series(store, held, m, v, False, "a") for v in VIEW_KEYS}
    adj = adjusted(conn, t)
    bars = {b.date: b for b in load_bars(conn, t)}
    prices = []
    for d, c in adj:
        b = bars[d]
        k = b.close / c if c else 1.0
        prices.append([d.isoformat(), _r(c, 4), _r(b.open / k, 4) if b.open else None])
    tre = load_treasury(conn)
    if adj:
        since = adj[0][0] - timedelta(days=400)
        tre = [(d, v) for d, v in tre if d >= since]
    h = valuation.history(conn, t) if adj else []
    hist = {
        "reported": {
            "date": [x["date"].isoformat() for x in h],
            "basis": [x["basis_quarter"] for x in h],
            **{f: [_r(x.get(f)) for x in h] for f in VALUATION_FIELDS},
        }
    }
    snap = {"reported": _plain(valuation.snapshot(conn, t)) if adj else None}
    recon = [
        {"view": view, "conv": conv, "period": fp, "value": _r(v)}
        for (view, conv), (fp, v) in valuation.qualtrim_reconciliation(conn, t).items()
    ]
    fails = sum(r.status == "fail" for r in run)
    flags = sum(r.status == "flag" for r in run)
    run_id = conn.execute("SELECT MAX(run_id) FROM checks_log WHERE ticker=?", (t,)).fetchone()[0]
    cfg = ctx.company.config
    return {
        "ticker": t,
        "name": cfg.name,
        "tier": cfg.tier,
        "currency": cfg.currency,
        "labels": {m: label(m) for m in metrics},
        "units": {m: UNITS[m] for m in metrics},
        "per_share": sorted(PER_SHARE),
        "series": series,
        "prices": prices,
        "price_source": "Tiingo (personal use only; do not publish)" if prices else None,
        "treasury": [[d.isoformat(), _r(v, 3)] for d, v in tre],
        "valuation": hist,
        "snapshot": snap,
        **_adjustments(ctx, store, metrics),
        "reconciliation": recon,
        "checks": {
            "run_id": run_id,
            "status": "not run" if not run else ("PASS" if not fails else "FAIL"),
            "fails": fails,
            "flags": flags,
            "held": [{"period": p, "metric": m, "reason": r} for (p, m), r in held.items()],
            "results": [
                {
                    "check": r.check,
                    "metric": r.metric,
                    "period": r.period,
                    "expected": _r(r.expected),
                    "actual": _r(r.actual),
                    "status": r.status,
                    "detail": r.detail,
                }
                for r in run
            ],
        },
        "framework": _plain(pipeline.framework_view(ctx)),
        "scenarios": _plain(pipeline.valuation_view(ctx)),
        **_breadth(ctx),
        **_phase6(ctx),
        "technicals": _technicals(ctx),
    }


def _diff(rep: dict, alt: dict) -> dict:
    """reported - alternative, where both are numbers and they differ."""
    out = {}
    for k, r in rep.items():
        a = alt.get(k)
        if r is not None and a is not None and abs(r - a) > 1e-9 * max(1.0, abs(r)):
            out[k] = _r(r - a)
    return out


def _adjustments(ctx: pipeline.Context, store: Store, metrics: list[str]) -> dict:
    """The site's Exclude switches (all off by default = as reported). Adjustments are
    additive, so each item ships as its effect: reported minus the stored view with only
    that item applied (`x:<id>`), per metric and view, and on the valuation bases (the
    TTM and quarter values the multiples are built from). The browser subtracts the
    effects of the items that are on; multiples are recomputed from the adjusted bases."""
    from terminal.normalize.build import item_view

    conn, t = ctx.conn, ctx.ticker
    rep_bases = {b.fiscal_period: b for b in valuation.quarter_bases(conn, t)}
    items = []
    for a in ctx.company.adjustments:
        xv = item_view(a.id)
        effects: dict = {}
        for m in metrics:
            for v in VIEW_KEYS:
                rep = {p.fiscal_period: p.value for p in view_series(store, m, v, False)}
                alt = {p.fiscal_period: p.value for p in view_series(store, m, v, xv)}
                d = _diff(rep, alt)
                if d:
                    effects.setdefault(m, {})[v] = d
        bases = {}
        for b in valuation.quarter_bases(conn, t, xv):
            r = rep_bases.get(b.fiscal_period)
            linear = {k: x for k, x in b.values.items() if not k.endswith("_yoy_q")}
            d = _diff({k: r.values.get(k) for k in linear}, linear) if r else {}
            if d:
                bases[b.fiscal_period] = d
        items.append(
            {
                "id": a.id,
                "label": a.label or a.item,
                "item": a.item,
                "period": a.period,
                "effects": effects,
                "bases": bases,
            }
        )
    return {
        "adjustments": items,
        "valuation_bases": {
            fp: {k: _r(v) for k, v in b.values.items() if not k.endswith("_yoy_q")}
            for fp, b in rep_bases.items()
        },
    }


def _technicals(ctx: pipeline.Context) -> dict | None:
    """Technical map (framework 7.3). Built from Tiingo bars, so dropped by --no-prices."""
    t = pipeline.technicals_view(ctx)
    if t is None:
        return None
    t["series"] = {
        k: [_r(x, 4) if k != "date" else x for x in v] if k not in ("volume",) else v
        for k, v in t["series"].items()
    }
    return _plain(t)


INSIDER_FIELDS = (
    "date",
    "insider",
    "role",
    "code",
    "acq_disp",
    "shares_adj",
    "price_adj",
    "value",
    "plan_10b5_1",
    "accession",
    "owned_after",
    "split_factor",
)


def _breadth(ctx: pipeline.Context) -> dict:
    """Phase 5. `company` is public (filings, your snapshots); `position` holds private
    data (lots, weights) and is removed by export_site when publishing."""
    comp = pipeline.company_view(ctx)
    ins = comp["insiders"]
    ins["trades"] = [
        {k: t[k] for k in INSIDER_FIELDS}
        | {"owned_after": _r((t["owned_after"] or 0) * t["split_factor"])}
        for t in ins["trades"]
        if not t["derivative"]
    ]
    pos = pipeline.position_view(ctx, company_v=comp)
    return {"company": _plain(comp), "position": _plain(pos)}


def _phase6(ctx: pipeline.Context) -> dict:
    """Operating KPIs from the archived filings, and the verification view."""
    from terminal.metrics import kpis

    keep = ("fiscal_period", "end", "value", "basis", "accession", "first_value")
    ks = {
        m: [{k: (_r(r[k]) if k in ("value", "first_value") else r[k]) for k in keep} for r in rs]
        for m, rs in kpis.series(ctx.conn, ctx.ticker).items()
    }
    v = pipeline.verification(ctx)
    return {
        "kpis": ks,
        "verification": {
            "archive": v["archive"],
            "crosscheck": [_plain(r) for r in v["crosscheck"]],
        },
    }


def _js(var: str, payload) -> str:
    return f"{var} = {json.dumps(payload, separators=(',', ':'), allow_nan=False)};\n"


def export_site(paths: Paths, tickers: list[str], out: Path, prices: bool = True) -> dict:
    """Write the site to `out`: static files plus data/<T>.js and data/manifest.js."""
    out.mkdir(parents=True, exist_ok=True)
    for f in STATIC.iterdir():
        if f.is_file():
            shutil.copy(f, out / f.name)
    # plotly.js ships inside the plotly Python package: copying it keeps the site
    # self-contained (no CDN), so it works offline and from disk.
    import plotly

    shutil.copy(Path(plotly.__file__).parent / "package_data" / "plotly.min.js", out)
    data_dir = out / "data"
    data_dir.mkdir(exist_ok=True)
    written = {}
    for t in tickers:
        ctx = pipeline.open_context(paths, t)
        n = ctx.conn.execute("SELECT COUNT(*) FROM quarters WHERE ticker=?", (t,)).fetchone()[0]
        if not n:
            raise ValueError(f"no built data for {t}: run `terminal run {t}` first")
        payload = company_data(ctx)
        if not prices:  # for anything public: Tiingo's free terms forbid redistribution
            payload["prices"], payload["price_source"] = [], None
            payload["valuation"] = {k: {"date": []} for k in payload["valuation"]}
            payload["snapshot"] = {"reported": None}
            payload["technicals"] = None  # every value derives from Tiingo bars
            # personal data never leaves your machine in a publishable export
            payload["position"] = None
            # third-party values (aggregator charts) are for your own cross-checking only
            payload["verification"]["crosscheck"] = []
            payload["verification"]["crosscheck_hidden"] = True
        path = data_dir / f"{t}.js"
        path.write_text(
            "window.TERMINAL_DATA = window.TERMINAL_DATA || {};\n"
            + _js(f"window.TERMINAL_DATA[{json.dumps(t)}]", payload),
            encoding="utf-8",
        )
        written[t] = path.stat().st_size
    manifest = {
        "tickers": tickers,
        "generated": datetime.now(UTC).isoformat(timespec="seconds"),
        "prices": prices,
    }
    (data_dir / "manifest.js").write_text(_js("window.TERMINAL_MANIFEST", manifest), "utf-8")
    return written
