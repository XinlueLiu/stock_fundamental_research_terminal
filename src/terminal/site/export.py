"""Export verified data for the static site.

The site is plain HTML/CSS/JS that renders everything in the browser. This module writes
the data it renders: one `data/<TICKER>.js` per company, a `data/manifest.js`, and the home
page's `data/summary.js` (one row per company, read from those payloads). They are
JavaScript files (`window.TERMINAL...=`) rather than JSON so the site also works when
index.html is opened straight from disk (browsers block fetch() on file:// pages).

The check gate applies here: a value held back by a failing check is exported as null
with the reason, exactly as the old dashboard showed it.
"""

from __future__ import annotations

import json
import math
import re
import shutil
import sqlite3
from dataclasses import asdict, is_dataclass
from datetime import UTC, date, datetime
from pathlib import Path

from terminal import pipeline
from terminal.checks import report, rules
from terminal.config import Paths
from terminal.metrics import growth, valuation
from terminal.metrics.series import Store, ttm, view_series
from terminal.normalize.concepts import OPT_IN, PER_SHARE, UNITS, label
from terminal.prices.store import adjusted, load_bars
from terminal.site.adjustment_rank import rank_adjustments

STATIC = Path(__file__).parent / "static"
VIEW_KEYS = ("quarterly", "ttm", "annual")
SITE_FRAMEWORK_DROP = frozenset({"spread", "not_verified", "manual_kpis"})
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


def plain_data(o):
    if is_dataclass(o):
        return plain_data(asdict(o))
    if hasattr(o, "model_dump"):
        return plain_data(o.model_dump())
    if isinstance(o, dict):
        return {str(k): plain_data(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [plain_data(v) for v in o]
    if isinstance(o, (date, datetime)):
        return o.isoformat()
    return _r(o)


def _keystr(key) -> str | None:
    """A comparability key as a short string the browser can compare with ===."""
    if key is None:
        return None
    b, footprint = key
    return b + ("|" + ",".join(f"{k}:{v}" for k, v in footprint) if footprint else "")


def _series(store, held, metric, view, clean, conv):
    pts = view_series(store, metric, view, clean, conv)
    vals = []
    keys = []
    rows = []
    for p in pts:
        h = held.get((p.fiscal_period, metric)) or held.get(
            (p.fiscal_period, metric.removeprefix("ttm_"))
        )
        v = None if h else p.value
        vals.append(v)
        keys.append(_keystr(p.key))
        rows.append(
            {
                "p": p.fiscal_period,
                "end": p.end.isoformat(),
                "v": _r(v),
                "st": p.status,
                "f": p.formula,
                "held": h,
                "null": p.null_reason,
                "k": _keystr(p.key),
            }
        )
    # The site shows YoY across a restatement or acquisition too, flagged `yx` so the chart
    # marks it as reported, not like-for-like (decision 243). Gates and scores keep using
    # growth.yoy with keys, which leaves such pairs out.
    same = growth.yoy(vals, view, keys, store.per_year)
    for r, g, kept in zip(rows, growth.yoy(vals, view, None, store.per_year), same, strict=True):
        r["yoy"] = _r(g)
        if g is not None and kept is None:
            r["yx"] = True
    return rows


def company_data(ctx: pipeline.Context, *, include_adjustment_rank: bool = True) -> dict:
    t = ctx.ticker
    conn = ctx.conn
    run = report.latest_run(conn, t) or []
    held = rules.held(run)
    store = Store(conn, t)
    opted_out = OPT_IN - set(ctx.company.config.concept_overrides)
    metrics = sorted(m for m in store.metrics() if m in UNITS and m not in opted_out)
    series: dict = {}
    for m in metrics:
        series[m] = {f"reported.{v}": _series(store, held, m, v, False, "a") for v in VIEW_KEYS}
    sga_once(series)
    adj = adjusted(conn, t)
    bars = {b.date: b for b in load_bars(conn, t)}
    prices = []
    for d, c in adj:
        b = bars[d]
        k = b.close / c if c else 1.0
        prices.append([d.isoformat(), _r(c, 4), _r(b.open / k, 4) if b.open else None])
    h = valuation.history(conn, t, start=ctx.company.config.multiples_start) if adj else []
    vkeys = {b.fiscal_period: _keystr(b.key) for b in valuation.quarter_bases(conn, t)}
    hist = {
        "reported": {
            "date": [x["date"].isoformat() for x in h],
            "basis": [x["basis_quarter"] for x in h],
            "k": [vkeys.get(x["basis_quarter"]) for x in h],
            **{f: [_r(x.get(f)) for x in h] for f in VALUATION_FIELDS},
        }
    }
    snap = valuation.snapshot(conn, t) if adj else None
    adjustments = _adjustments(ctx, store, metrics)
    if include_adjustment_rank and adj and adjustments["adjustments"]:
        adjustments["adjustment_rank"] = rank_adjustments(
            adjustments["adjustments"],
            adjustments["valuation_bases"],
            ((row["date"], row["basis_quarter"]) for row in h),
            as_of=snap["date"] if snap else None,
            current_basis=snap["basis_quarter"] if snap else None,
            # Like _series(), check the TTM point's fiscal-period key. The export gate
            # does not propagate earlier quarters' holds into subsequent TTM points.
            held=held,
        )
    cfg = ctx.company.config
    return {
        "ticker": t,
        "name": cfg.name,
        "tier": cfg.tier,
        "research_group": cfg.research_group
        and {"n": cfg.research_group_number, "name": cfg.research_group_name},
        "currency": cfg.currency,
        "cadence": store.cadence,  # Q, or H for a half-year filer (decision 215)
        "sec_filer": cfg.sec_filer,  # footer: SEC XBRL vs company reports (decision 121)
        "bases": _bases(cfg),
        "financials": _financials(cfg, series),  # EBITDA Build view and blank reason (decision 247)
        # why a Financials card is empty (company.yaml, decision 310)
        **({"blank_reasons": cfg.blank_reasons} if cfg.blank_reasons else {}),
        **({"card_notes": cfg.card_notes} if cfg.card_notes else {}),
        "labels": {m: label(m) for m in metrics},
        "units": {m: UNITS[m] for m in metrics},
        "per_share": sorted(PER_SHARE),
        "series": series,
        "prices": prices,
        "price_source": "Tiingo (personal use only; do not publish)" if prices else None,
        "valuation": hist,
        "snapshot": {"reported": plain_data(snap)},
        **adjustments,
        # Checks stay local (terminal check, data/reports/): the site ships only the
        # held-back values (blanked in the series), no verdict.
        # Left to `terminal framework` and the report: the spread rule (Valuation compares
        # the yield with the Treasury, decision 72) and the data-audit lists, not-verified
        # items and manual KPIs (verification stays internal, decisions 58 and 77).
        "framework": _site_framework(
            plain_data(pipeline.framework_view(ctx)),
            conn,
            t,
            {tripwire.id: tripwire.view for tripwire in ctx.company.thesis.tripwires},
        ),
        "scenarios": plain_data(pipeline.valuation_view(ctx)),
        **_breadth(ctx),
        **_phase6(ctx, series),
        "technicals": _technicals(ctx),
    }


SGA_PARTS = ("marketing", "g_and_a")


def sga_once(series: dict) -> None:
    """Blank the combined SG&A line wherever marketing or G&A has a value for the same period
    and view (decision 310), so the costs stack never counts a cost twice. The database keeps
    the filed line. Done per view, not in the build: when a company starts to split the line
    mid-year (Apple, FY2025), a TTM window that has no split total yet keeps the combined one."""
    for view, rows in series.get("sga", {}).items():
        split = {
            r["p"]: m
            for m in SGA_PARTS
            for r in series.get(m, {}).get(view, [])
            if r["v"] is not None
        }
        for r in rows:
            if r["v"] is not None and r["p"] in split:
                r.update(v=None, yoy=None, null=f"filed split: {split[r['p']]} is shown instead")


def _bases(cfg) -> dict | None:
    """The restatement and acquisition list the site draws markers from."""
    b = cfg.bases
    if not b or not (b.restatements or b.acquisitions):
        return None
    return {
        "restatements": [
            {
                "id": r.id,
                "label": r.label,
                "first_filing": r.first_filing.isoformat(),
                "annual_from": r.annual_from,
                "quarterly_from": r.quarterly_from,
            }
            for r in b.restatements
        ],
        "acquisitions": [
            {"id": a.id, "label": a.label, "closed": a.closed.isoformat()} for a in b.acquisitions
        ],
    }


def _site_framework(fw: dict, conn: sqlite3.Connection, ticker: str, views: dict[str, str]) -> dict:
    """The framework view without the report-only parts; each tripwire carries the unit of
    its reading so the site formats it (money, percent, count) instead of a raw number."""
    out = {k: v for k, v in fw.items() if k not in SITE_FRAMEWORK_DROP}
    out["tripwires"] = [
        {**t, "unit": _tripwire_unit(conn, ticker, t["metric"], views[t["id"]])}
        for t in out.get("tripwires", [])
    ]
    return out


def _tripwire_unit(conn: sqlite3.Connection, ticker: str, metric: str, view: str) -> str | None:
    """Use the unit of the source selected by judgment.thesis._reading."""
    if metric.startswith("manual:"):
        return _manual_unit(conn, ticker, metric.removeprefix("manual:"))
    if metric.endswith("_yoy"):
        return "pct"
    core = UNITS.get(metric.removesuffix("_ttm"))
    manual = _manual_unit(conn, ticker, metric)
    if not core or not manual or core == manual:
        return core or manual
    # The reading falls back to the manual row only when the requested built series is empty.
    store = Store(conn, ticker)
    points = (
        ttm(store, metric.removesuffix("_ttm"), view)
        if metric.endswith("_ttm")
        else (store.series(metric, view))
    )
    return core if any(p.value is not None for p in points) else manual


def _manual_unit(conn: sqlite3.Connection, ticker: str, metric: str) -> str | None:
    """The unit of the row judgment/thesis.py reads: the latest period, newest source."""
    row = conn.execute(
        """SELECT unit FROM manual_inputs WHERE ticker=? AND metric=?
           ORDER BY fiscal_period DESC, source_date DESC LIMIT 1""",
        (ticker, metric),
    ).fetchone()
    return row[0] if row else None


def _financials(cfg, series: dict) -> dict | None:
    """The Financials EBITDA card's Build switch and blank reason for a company with
    `ebitda_build: true` (decision 247); None otherwise. Read from the exported series, so
    a gap clears itself when a filing supplies the missing value."""
    if not cfg.ebitda_build:
        return None
    return {"ebitda_build": True, "ebitda_gap": _ebitda_gap(series)}


EBITDA_PARTS = (
    ("depreciation", "depreciation"),
    ("intangible_amortization", "intangible amortization"),
)


def _ebitda_gap(series: dict) -> dict | None:
    """The latest quarter whose EBITDA is blank because a D&A part was not filed: operating
    income is filed and a D&A part is null in the exported series (decision 95).

    Skips an EBITDA with a value, a held-back value (a check, not a filing gap), no operating
    income, or nothing missing (blank for another reason)."""
    rows = {
        m: {r["p"]: r for r in series.get(m, {}).get("reported.quarterly", [])}
        for m in ("operating_income", *[m for m, _ in EBITDA_PARTS])
    }
    for e in reversed(series.get("ebitda", {}).get("reported.quarterly", [])):
        p = e["p"]
        parts = [name for m, name in EBITDA_PARTS if (rows[m].get(p) or {}).get("v") is None]
        held = any(r.get("held") for r in (rows[m].get(p) for m in rows) if r)
        if (
            e["v"] is not None
            or e.get("held")
            or held
            or (rows["operating_income"].get(p) or {}).get("v") is None
        ):
            continue
        if parts:
            return {"period": p, "missing": " and ".join(parts)}
    return None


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
                **({"own_line": True} if a.own_line_source else {}),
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
        "valuation_keys": {fp: _keystr(b.key) for fp, b in rep_bases.items()},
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
    # Kept in `terminal technicals` and its report, not shown on the site (decision 78).
    for k in ("gaps", "statement"):
        t.pop(k, None)
    return plain_data(t)


INSIDER_FIELDS = (
    "date",
    "insider",
    "insider_filed",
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
    "per_adr",
)


def _breadth(ctx: pipeline.Context) -> dict:
    """Phase 5. `company` is public (filings, your snapshots); `position` holds private
    data (lots, weights) and is removed by export_site when publishing."""
    comp = pipeline.company_view(ctx)
    ins = comp["insiders"]
    # The chart plots every code P line as a buy, so plan purchases stay out of the list, as
    # derivative lines do; the summary counts them (`plan_purchases`, `other_lines`).
    ins["trades"] = [
        {k: t[k] for k in INSIDER_FIELDS}
        | {"owned_after": _r((t["owned_after"] or 0) * t["share_factor"])}
        for t in ins["trades"]
        if not t["derivative"] and not t["espp"]
    ]
    pos = pipeline.position_view(ctx, company_v=comp)
    # Consensus snapshots are licensed and not shown on the site (decision 79); the
    # position view above may still use them.
    site_comp = {k: v for k, v in comp.items() if k != "estimates"}
    return {"company": plain_data(site_comp), "position": plain_data(pos)}


def _research(evidence, series: dict) -> dict:
    """Pin the review to its fiscal quarter, independently of chart controls and new filings."""
    if not evidence:
        return {}
    quarter = evidence.quarter
    ends = {r["p"]: r["end"] for views in series.values() for r in views["reported.quarterly"]}

    def values(view, metrics):
        return {
            m: next(
                (
                    r["v"]
                    for r in series.get(m, {}).get(f"reported.{view}", [])
                    if r["p"] == quarter
                ),
                None,
            )
            for m in metrics
        }

    eps = ("eps_diluted", "owner_eps", "amortization_after_tax_per_share", "owner_eps_full")
    software = ("software_spending",) if "software_spending" in series else ()
    cash = ("operating_cash_flow", "capex", *software, "fcf", "sbc", "fcf_ex_sbc")
    return {
        "research": {
            **plain_data(evidence),
            "end": ends.get(quarter),
            "stale": any(p > quarter for p in ends),
            "quarterly": values("quarterly", cash + eps),
            "ttm": values("ttm", eps),
        }
    }


def _phase6(ctx: pipeline.Context, series: dict) -> dict:
    """Operating KPIs from the archived filings. (The verification view stays local.)"""
    from terminal.metrics import kpis, operations

    keep = ("fiscal_period", "end", "value", "basis", "accession", "first_value")
    ks = {
        m: [{k: (_r(r[k]) if k in ("value", "first_value") else r[k]) for k in keep} for r in rs]
        for m, rs in kpis.series(ctx.conn, ctx.ticker).items()
    }
    cfg = kpis.load_config(ctx.paths.company_dir(ctx.ticker))
    ops = operations.charts(ctx.conn, ctx.ticker, cfg, ctx.company.config.currency)
    for c in ops:
        for t in c.get("traces", []):  # a tile card (too little history) has none
            for p in t["points"]:
                p["v"] = _r(p["v"])
                p["k"] = _keystr(p.get("k"))
    return {
        "kpis": ks,
        "operations": ops,
        "glossary": operations.glossary(cfg),
        **_research(cfg.research if cfg else None, series),
    }


# Display order only: research_group still identifies the original report folder.
HOME_GROUPS = (
    ("Hyperscalers & Ads", ("AMZN", "GOOGL", "META", "MSFT", "TCEHY")),
    ("Semiconductors & EDA", ("ASML", "AVGO", "CDNS", "INTC", "QCOM", "SNPS", "TSM")),
    ("Payments & Benchmarks", ("MA", "SPGI", "V")),
    ("Software, Subscriptions & Devices", ("CNSWF", "NFLX", "AAPL", "ISRG", "AXON")),
    (
        "Infrastructure & Capital Allocators",
        ("CP", "GFL", "MLM", "VMC", "ROAD", "WM", "BN", "BAM", "CEG", "BRK-B"),
    ),
    ("Aerospace & Aftermarket", ("GE", "SAFRY")),
)
SUMMARY_CASES = ("bear", "base", "bull")  # the Scenarios tab's top tiles; other cases left out


def _home_group(ticker: str) -> dict | None:
    for n, (name, tickers) in enumerate(HOME_GROUPS, 1):
        if ticker in tickers:
            return {"n": n, "name": name}
    return None  # keep new companies visible under Ungrouped until assigned


def _summary_cases(s: dict) -> dict:
    """Only the latest-close breakdown supplies returns; research can still name a
    case when that breakdown is missing."""
    today = {c["id"]: c for c in (s.get("today") or {}).get("scenarios") or []}
    research = {c["id"]: c for c in s.get("scenarios") or []}
    out = {}
    for cid in SUMMARY_CASES:
        row = today.get(cid, {})
        c = research.get(cid) or row or None
        out[cid] = c and {
            "label": c.get("label", cid.title()),
            "today": row.get("total"),
            **({"no_exit": True} if row.get("no_exit") else {}),
        }
    return out


def _summary_zone(tech: dict | None) -> dict | None:
    """The Technicals tab's buy-zone tile in numbers: top, expired, inside, and the distance
    the tile shows (top / close - 1, negative = the zone is below the close)."""
    if not tech or tech["zone"]["top"] is None:
        return None
    z, close = tech["zone"], tech["close"]
    return {
        "top": z["top"],
        "expired": z["expired"],
        "in_zone": not z["expired"] and close <= z["top"],
        "distance": _r(z["top"] / close - 1),
    }


def summary_row(payload: dict, next_print: dict | None) -> dict:
    """One company's line for the home page, read from its exported payload (after any
    --no-prices / --no-private drops) so the two files can never disagree. `expected` is the
    Base annual return at the latest close, or None. `as_of` and `research_age_days` keep the
    research date in view. `next_print` is passed apart: it sits in the private position
    block but is public (a filing date)."""
    s = payload["scenarios"] or {}
    today = s.get("today") or {}
    cases = _summary_cases(s)
    px = payload["prices"]
    close, prev = (px[-1] if px else None), (px[-2] if len(px) > 1 else None)
    return {
        "ticker": payload["ticker"],
        "name": payload["name"],
        "tier": payload["tier"],
        "group": _home_group(payload["ticker"]),
        "close": close and {"date": close[0], "close": close[1], "prev": prev and prev[1]},
        "change_1d": _r(close[1] / prev[1] - 1) if close and prev and prev[1] else None,
        "expected": cases["base"] and cases["base"]["today"],
        "cases": cases,
        "status": today.get("status"),
        "gate": (today.get("gate") or {}).get("status"),
        "zone": _summary_zone(payload["technicals"]),
        "as_of": s.get("as_of"),
        "next_print": next_print and {"date": next_print["date"], "status": next_print["status"]},
    }


def summary(rows: list[dict]) -> dict:
    """The home page's file: every company's row, and the latest close across them, which
    research age is measured against (a weekend build still counts from Friday's close)."""
    latest = max((r["close"]["date"] for r in rows if r["close"]), default=None)
    for r in rows:
        r["research_age_days"] = (
            (date.fromisoformat(latest) - date.fromisoformat(r["as_of"])).days
            if latest and r["as_of"]
            else None
        )
    return {"latest_close": latest, "companies": rows}


def _js(var: str, payload) -> str:
    return f"{var} = {json.dumps(payload, separators=(',', ':'), allow_nan=False)};\n"


# Written only into builds that leave the PC (--no-prices / --no-private). robots.txt asks
# crawlers to stay out; `_headers` is Cloudflare Pages' per-path header file and adds
# noindex to every response, which also covers a link that leaks onto a crawled page.
ROBOTS_TXT = "User-agent: *\nDisallow: /\n"
NOINDEX_HEADERS = "/*\n  X-Robots-Tag: noindex, nofollow\n"


_COMPANY_JS = re.compile(r"[A-Z][A-Z0-9.\-]*\.js")


def remove_stale_exports(data_dir: Path, tickers: list[str]) -> list[str]:
    """Delete company files the manifest no longer lists (KKR.js outlived the removal of
    companies/KKR, decision 191: each build only overwrote the files it wrote). Only
    `<TICKER>.js` names are touched; manifest.js and anything else stay."""
    keep = {f"{t}.js" for t in tickers}
    gone = sorted(
        p.name
        for p in data_dir.iterdir()
        if p.is_file() and _COMPANY_JS.fullmatch(p.name) and p.name not in keep
    )
    for name in gone:
        (data_dir / name).unlink()
    return gone


def export_site(
    paths: Paths, tickers: list[str], out: Path, prices: bool = True, private: bool = True
) -> dict:
    """Write the site to `out`: static files plus data/<T>.js and data/manifest.js.

    `prices=False` drops everything built from Tiingo bars (for anyone else to see);
    `private=False` keeps prices but drops the Position tab (lots, holdings, weights), for
    Lue's own hosted copy. Either one marks the build as leaving the PC: no indexing."""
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
    rows = []
    for t in tickers:
        ctx = pipeline.open_context(paths, t)
        n = ctx.conn.execute("SELECT COUNT(*) FROM quarters WHERE ticker=?", (t,)).fetchone()[0]
        if not n:
            raise ValueError(f"no built data for {t}: run `terminal run {t}` first")
        payload = company_data(ctx, include_adjustment_rank=prices)
        next_print = (payload["position"] or {}).get("next_print")
        if not prices:  # for anything public: Tiingo's free terms forbid redistribution
            payload["prices"], payload["price_source"] = [], None
            payload["valuation"] = {k: {"date": []} for k in payload["valuation"]}
            payload["snapshot"] = {"reported": None}
            payload["technicals"] = None  # every value derives from Tiingo bars
        if not (prices and private):  # personal data never leaves the PC
            payload["position"] = None
        path = data_dir / f"{t}.js"
        path.write_text(
            "window.TERMINAL_DATA = window.TERMINAL_DATA || {};\n"
            + _js(f"window.TERMINAL_DATA[{json.dumps(t)}]", payload),
            encoding="utf-8",
        )
        written[t] = path.stat().st_size
        rows.append(summary_row(payload, next_print))
    # The home page reads only this (a few KB), never the full company files (~50 MB).
    (data_dir / "summary.js").write_text(_js("window.TERMINAL_SUMMARY", summary(rows)), "utf-8")
    manifest = {
        "tickers": tickers,
        "generated": datetime.now(UTC).isoformat(timespec="seconds"),
        "prices": prices,
        "private": prices and private,
    }
    (data_dir / "manifest.js").write_text(_js("window.TERMINAL_MANIFEST", manifest), "utf-8")
    remove_stale_exports(data_dir, tickers)
    # A folder can be reused for both kinds of build, so a private build removes the files.
    for name, text in (("robots.txt", ROBOTS_TXT), ("_headers", NOINDEX_HEADERS)):
        if manifest["private"]:
            (out / name).unlink(missing_ok=True)
        else:
            (out / name).write_text(text, encoding="utf-8")
    return written
