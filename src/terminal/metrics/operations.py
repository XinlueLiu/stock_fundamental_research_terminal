"""The Operations tab, per company: the `charts:` list in companies/<T>/kpis.yaml, resolved
into ready-to-draw series. The site only draws them; every number and every growth rate,
ratio or difference is computed here.

A trace names its numbers with a reference:
  kpi:<id>      an operating KPI read from the company's own XBRL (kpis.yaml `metrics`)
  manual:<id>   a value entered by hand in manual_kpis.yaml, with its source and date
  core:<id>     a built series (fcf, sbc, buybacks, net_income, ...), reported, quarterly
                (and half-yearly for a half-year filer); a foreign filer's in its own
                currency, before translation to US$ (decision 260)
  text:<id>     a figure stated in a filing's text (kpis.yaml `text_metrics`), quoted
A list of references merges them, the first with a value for a period winning (e.g. the
XBRL figure, then the same figure transcribed from a recast 8-K for earlier quarters). A
trace may combine them: `ratio: [a, b]` (a / b), `diff: [a, b]` (a - b), `sum: [a, ...]`.
`transform: yoy` turns the result into growth vs the same quarter a year earlier, in %.
`transform: ttm` adds up the last four quarters (a flow), only where all four are there.
`scale` multiplies the result (e.g. 100 for a fraction shown in %).
`company: <T>` reads the whole trace from another company in the terminal (a peer chart):
its own series, growth and bases, each quarter placed on this company's quarter that ends in
the same calendar month (AWS's Sep 2026 quarter on Microsoft's FY2027 Q1).

A half-year filer (company.yaml `half_years`, decision 215) has half years (2025H1) beside
its quarters; a chart names one or the other through its references, and growth compares a
half with the same half a year earlier."""

from __future__ import annotations

import json
import re
import sqlite3
from dataclasses import dataclass

from terminal.metrics import basis, textkpis
from terminal.metrics import kpis as kpi_mod


@dataclass(frozen=True)
class Pt:
    end: str
    value: float
    src: str  # filed | derived | mgmt | ... : the label shown in the hover
    key: basis.BasisKey | None = None  # comparability key (decision 99)


def _prev_year(fp: str) -> str:
    return f"{int(fp[:4]) - 1}{fp[4:]}"


def _prev_quarter(fp: str) -> str:
    fy, q = int(fp[:4]), int(fp[5])
    return f"{fy - 1}Q4" if q == 1 else f"{fy}Q{q - 1}"


def _is_quarter(fp: str) -> bool:
    return re.fullmatch(r"\d{4}Q[1-4]", fp or "") is not None


def _next_quarter(fp: str) -> str:
    fy, q = int(fp[:4]), int(fp[5])
    return f"{fy + 1}Q1" if q == 4 else f"{fy}Q{q + 1}"


def _plus_months(iso: str, n: int) -> str:
    """A quarter end n months later (month ends: Jun 30 + 3 = Sep 30)."""
    import calendar

    y, m = int(iso[:4]), int(iso[5:7]) + n
    y, m = y + (m - 1) // 12, (m - 1) % 12 + 1
    return f"{y:04d}-{m:02d}-{calendar.monthrange(y, m)[1]:02d}"


class Pool:
    """Every series a chart can name, as fiscal period -> Pt."""

    def __init__(self, conn: sqlite3.Connection, ticker: str, currency: str | None = None):
        self.conn, self.ticker = conn, ticker
        # core: reads a foreign filer's quarters as reported, not translated (decision 260).
        stored = conn.execute(
            "SELECT currency FROM quarters_reported_currency WHERE ticker=? LIMIT 1", (ticker,)
        ).fetchone()
        if currency not in (None, "USD") and stored is None:
            # Never fall back to the US$ quarters under a reported-currency axis.
            raise RuntimeError(
                f"{ticker} reports in {currency}: no reported-currency quarters stored; "
                f"run `terminal build {ticker}`"
            )
        self.currency = stored[0] if stored else "USD"
        rows = conn.execute(
            """SELECT fiscal_period, start, "end", basis, acquisitions FROM periods
               WHERE ticker=? AND period_type IN ('Q', 'H')""",
            (ticker,),
        ).fetchall()
        self.ends = {r[0]: r[2] for r in rows}
        self.starts = {r[0]: r[1] for r in rows}
        self.keys = {
            r[0]: basis.key(r[3] or "as_first_filed", json.loads(r[4] or "{}")) for r in rows
        }
        self.reported = set(self.ends)
        # Guidance speaks for the quarter after the last one reported: give it its place.
        quarters = [fp for fp in self.ends if _is_quarter(fp)]
        if quarters:
            last = max(quarters, key=lambda fp: self.ends[fp])
            self.ends[_next_quarter(last)] = _plus_months(self.ends[last], 3)
            self._extend_to_reported_manual()
        self._kpis = kpi_mod.series(conn, ticker)
        self._text = textkpis.series(conn, ticker)
        self._peers: dict[str, Pool] = {}

    def _extend_to_reported_manual(self) -> None:
        """Quarters past the filed calendar that a reported manual figure covers: a 40-F or
        20-F filer whose 6-K quarters are not typed has no periods after its last annual
        report, while its releases' figures are in manual_kpis.yaml (BN, decision 116).
        Estimates do not extend it."""
        latest = [
            r[0]
            for r in self.conn.execute(
                "SELECT fiscal_period FROM manual_inputs WHERE ticker=? AND status IN "
                "('filed', 'derived', 'stated')",
                (self.ticker,),
            )
            if _is_quarter(r[0])
        ]
        if not latest:
            return  # nothing past the calendar to place
        target = max(latest)
        filed = max(
            (fp for fp in self.reported if _is_quarter(fp)), key=lambda fp: self.ends[fp]
        )  # the caller runs this only when a quarter is reported
        # No restatement can be known past the filings: each added quarter keeps the basis
        # of the last filed one, so growth runs across it (decision 99).
        key = self.keys.get(filed)
        last = filed
        while last < target:
            nxt = _next_quarter(last)
            self.ends.setdefault(nxt, _plus_months(self.ends[last], 3))
            if key is not None:
                self.keys.setdefault(nxt, key)
            last = nxt

    def raw_has_period(self, fp: str) -> bool:
        """A quarter already reported (not the guidance slot after the last one)."""
        return fp in self.reported

    def raw(self, ref: str | list[str]) -> dict[str, Pt]:
        if isinstance(ref, list):  # merged: earlier references win
            out: dict[str, Pt] = {}
            for r in reversed(ref):
                out |= self.raw(r)
            return out
        kind, _, name = ref.partition(":")
        if kind == "text":
            return {
                fp: Pt(self.ends.get(fp, ""), v[0], "filed", self.keys.get(fp))
                for fp, v in self._text.get(name, {}).items()
                if fp in self.ends
            }
        if kind == "kpi":
            return {
                r["fiscal_period"]: Pt(
                    r["end"],
                    r["value"],
                    "derived" if r["basis"] == "derived" else "filed",
                    self.keys.get(r["fiscal_period"]),
                )
                for r in self._kpis.get(name, [])
                if r["value"] is not None
            }
        if kind == "manual":
            rows = self.conn.execute(
                "SELECT fiscal_period, value, status, source_class FROM manual_inputs "
                "WHERE ticker=? AND metric=?",
                (self.ticker, name),
            ).fetchall()
            # [mgmt] for management statements not in a filing; [filed] when the source is one
            return {
                r[0]: Pt(
                    self.ends.get(r[0], ""),
                    r[1],
                    "mgmt" if r[3] == "M" and r[2] != "filed" else r[2],
                    self.keys.get(r[0]),
                )
                for r in rows
                if r[0] in self.ends
            }
        if kind == "core":
            sql = (
                """SELECT fiscal_period, "end", value, status FROM quarters WHERE ticker=? AND
                   metric=? AND view='reported' AND period_type IN ('Q', 'H')
                   AND value IS NOT NULL"""
                if self.currency == "USD"
                else """SELECT fiscal_period, "end", value, status
                        FROM quarters_reported_currency WHERE ticker=? AND metric=?"""
            )
            rows = self.conn.execute(sql, (self.ticker, name)).fetchall()
            return {r[0]: Pt(r[1], r[2], r[3] or "filed", self.keys.get(r[0])) for r in rows}
        raise ValueError(f"unknown series reference {ref!r} (use kpi:, manual:, core: or text:)")

    def _peer_points(self, t: dict) -> dict[str, Pt]:
        """A `company:` trace: computed in the peer's own pool, so its growth follows its
        own quarters and basis breaks; the peer's quarters this calendar has no quarter
        ending in the same month for are left out."""
        other = t["company"]
        if other not in self._peers:
            self._peers[other] = Pool(self.conn, other)
        here = {self.ends[fp][:7]: fp for fp in self.ends if _is_quarter(fp)}
        return {
            here[p.end[:7]]: p
            for fp, p in self._peers[other].trace_points(t).items()
            if _is_quarter(fp) and p.end[:7] in here
        }

    def trace_points(self, t: dict) -> dict[str, Pt]:
        if "company" in t and t["company"] != self.ticker:
            return self._peer_points(t)
        if "series" in t:
            pts = self.raw(t["series"])
        else:
            op = next(k for k in ("ratio", "diff", "sum") if k in t)
            # a part may itself be a trace (e.g. a diff inside a ratio, decision 163)
            parts = [self.trace_points(r) if isinstance(r, dict) else self.raw(r) for r in t[op]]
            pts = {}
            for fp in set.intersection(*(set(p) for p in parts)):
                vs = [p[fp].value for p in parts]
                if op == "ratio" and not vs[1]:
                    continue
                v = vs[0] / vs[1] if op == "ratio" else vs[0] - vs[1] if op == "diff" else sum(vs)
                keys = {p[fp].key for p in parts}
                pts[fp] = Pt(
                    parts[0][fp].end,
                    v,
                    _combined_src(p[fp].src for p in parts),
                    next(iter(keys)) if len(keys) == 1 else None,
                )
        if t.get("transform") == "ttm":
            pts = _twelve_months(pts)
        if t.get("transform") == "yoy":
            # Growth across a restatement or acquisition is drawn as reported and tagged
            # `across` for the hover (decision 243). `unaffected_by`: acquisitions the series
            # contains none of by its filed definition (SNPS EDA: Ansys is its own product
            # group), so their footprint does not count as a break.
            skip = set(t.get("unaffected_by", []))

            def k(fp):
                key = self.keys.get(fp)
                return (
                    None if key is None else (key[0], tuple(x for x in key[1] if x[0] not in skip))
                )

            pts = {
                fp: Pt(
                    p.end,
                    (p.value / pts[_prev_year(fp)].value - 1) * 100,
                    "across"
                    if k(fp) is None or k(fp) != k(_prev_year(fp))
                    else _combined_src([p.src, "derived"]),
                    p.key,
                )
                for fp, p in pts.items()
                if _prev_year(fp) in pts and pts[_prev_year(fp)].value > 0
            }
        scale = t.get("scale", 1)
        return {fp: Pt(p.end, p.value * scale, p.src, p.key) for fp, p in pts.items()}


def _twelve_months(pts: dict[str, Pt]) -> dict[str, Pt]:
    """Each quarter plus the three before it, where all four are there."""
    out = {}
    for fp, p in pts.items():
        if not _is_quarter(fp):
            continue
        span = [fp]
        while len(span) < 4:
            span.append(_prev_quarter(span[-1]))
        if all(q in pts for q in span):
            four = [pts[q] for q in span]
            key = p.key if len({x.key for x in four}) == 1 else None
            out[fp] = Pt(p.end, sum(x.value for x in four), "derived", key)
    return out


def _gaps(pool: Pool, pts: dict[str, Pt]) -> list[dict]:
    """Quarters after a figure was first given in which it was not (a metric the company
    stopped disclosing), up to the last quarter reported."""
    if not pts:
        return []
    reported = sorted(
        (fp for fp in pool.ends if pool.raw_has_period(fp)), key=lambda fp: pool.ends[fp]
    )
    first = min(pts, key=lambda fp: pts[fp].end)
    return [
        {"p": fp, "end": pool.ends[fp]}
        for fp in reported
        if pool.ends[fp] > pts[first].end and fp not in pts
    ]


def _combined_src(srcs) -> str:
    s = set(srcs)
    return "mgmt" if "mgmt" in s else "derived" if s - {"filed"} or len(s) > 1 else "filed"


# Chart keys passed through to the site as they are (layout and labels, no numbers).
PASS = ("id", "title", "sub", "stack", "y", "y2", "refs", "range", "focus")
# `bridge: q4` asks the site for a dashed Q3 -> Q1 connector over a never-stated Q4.
TRACE_PASS = ("name", "kind", "color", "axis", "dash", "fill", "bridge")


def _usd_b(v: float) -> str:
    return f"${v / 1e9:,.1f}B"


def _day(iso: str) -> str:
    from datetime import date

    d = date.fromisoformat(iso)
    return f"{d:%b} {d.day}, {d.year}"


def _short(iso: str) -> str:
    from datetime import date

    d = date.fromisoformat(iso)
    return f"{d:%b} '{d:%y}"


def _days_series(pool: Pool, t: dict) -> dict[str, tuple[str, float, int]]:
    """days_of [a, b]: a / b x the days in the quarter (a balance as days of the quarter's
    flow), per quarter where both exist: fp -> (end, days, days in the quarter)."""
    from datetime import date

    a, b = (pool.raw(r) for r in t["days_of"])
    out = {}
    for fp in set(a) & set(b):
        if b[fp].value and fp in pool.starts:
            n = (date.fromisoformat(pool.ends[fp]) - date.fromisoformat(pool.starts[fp])).days + 1
            out[fp] = (a[fp].end, a[fp].value / b[fp].value * n, n)
    return out


def _tile(pool: Pool, t: dict) -> dict | None:
    """One tile: the latest value large, one line of context, and the trend (the last four
    quarters, oldest first) so a developing theme shows its direction, not only its level.
    A series is shown in $ billions; `share_of`: its % of another series that quarter.
    `days_of` [a, b]: a balance in days of the quarter's flow, against `limit_quarters`."""
    if "days_of" in t:
        ser = _days_series(pool, t)
        if not ser:
            return None
        order = sorted(ser, key=lambda fp: ser[fp][0])
        fp = order[-1]
        end, d, n = ser[fp]
        lim = t.get("limit_quarters", 1)
        ok = d <= lim * n
        return {
            "label": t["label"],
            "value": f"{d:,.0f} days of billing",
            "status": "up" if ok else "down",
            "sub": f"tripwire: {lim:g} quarter ({lim * n:,.0f} days) " + ("✓" if ok else "✗"),
            "trend": [
                {"when": _short(ser[p][0]), "value": f"{ser[p][1]:,.0f} d"} for p in order[-4:]
            ],
            "period": fp,
            "as_of": _day(end),
        }
    pts = pool.raw(t["series"])
    if not pts:
        return None
    order = sorted(pts, key=lambda fp: pts[fp].end)
    fp = order[-1]
    out = {
        "label": t["label"],
        "value": _usd_b(pts[fp].value),
        "status": "",
        "sub": "",
        "trend": [{"when": _short(pts[p].end), "value": _usd_b(pts[p].value)} for p in order[-4:]],
        "period": fp,
        "as_of": _day(pts[fp].end),
    }
    if "share_of" in t:
        base = pool.raw(t["share_of"]).get(fp)
        if base and base.value:
            out["sub"] = f"{pts[fp].value / base.value * 100:.0f}% of revenue"
    return out


def _as_tiles(pool: Pool, c: dict) -> bool:
    """A chart with `tiles` shows them instead while its `tiles_until` series has fewer
    quarters than `quarters` (too little history for a chart to say anything)."""
    rule = c.get("tiles_until")
    return bool(c.get("tiles") and rule and len(pool.raw(rule["series"])) < rule["quarters"])


def _measure(c: dict, t: dict) -> str:
    """How a trace's values read in its focus band (decision 241): `amount` levels get a
    CAGR row, a `%` axis or growth transform (not `ttm`) gets latest + points change (`pct`), an `x`
    axis gets latest + multiple change (`multiple`), and any other ratio on an amount axis
    stays in the axis's own unit (`ratio`)."""
    ax = (c.get("y2") if t.get("axis") == "y2" else c.get("y")) or {}
    suffix = str(ax.get("suffix") or "").strip()
    if suffix == "%":
        return "pct"
    if suffix == "x":
        return "multiple"
    if t.get("transform", "ttm") != "ttm":  # a sum of four quarters is still an amount
        return "pct"
    if "ratio" in t:
        return "ratio"
    return "amount"


def charts(
    conn: sqlite3.Connection,
    ticker: str,
    cfg: kpi_mod.KpiConfig | None,
    currency: str | None = None,
) -> list[dict]:
    """Each chart with its traces as points sorted by period end; charts whose traces have
    no points at all are left out (a metric the company does not report yet). `currency`:
    the company's filing currency, so a foreign filer never draws US$ quarters."""
    if cfg is None or not cfg.charts:
        return []
    pool, out = Pool(conn, ticker, currency), []
    for c in cfg.charts:
        if _as_tiles(pool, c):
            tiles = [x for x in (_tile(pool, t) for t in c["tiles"]) if x]
            if tiles:
                out.append(
                    {k: c[k] for k in ("id", "title") if k in c}
                    | {
                        "sub": c.get("tiles_sub", ""),
                        "tiles": tiles,
                        "term": bool(c.get("explain")),
                    }
                )
            continue
        traces = []
        for t in c.get("traces", []):
            pts = pool.trace_points(t)
            gaps = _gaps(pool, pts) if t.get("mark_gaps") else []
            traces.append(
                {k: t[k] for k in TRACE_PASS if k in t}
                | {"measure": _measure(c, t), "gaps": gaps}
                | {
                    "points": [
                        {"p": fp, "end": p.end, "v": p.value, "src": p.src, "k": p.key}
                        for fp, p in sorted(pts.items(), key=lambda kv: kv[1].end)
                    ]
                }
            )
        if any(t["points"] for t in traces):
            out.append(
                {k: c[k] for k in PASS if k in c}
                | {"traces": traces, "term": bool(c.get("explain"))}
            )
    return out


def glossary(cfg: kpi_mod.KpiConfig | None) -> dict[str, dict]:
    """Term boxes for the charts' titles (`explain:`), keyed op:<chart id>, plus the
    company's own wording for shared terms (`glossary:` in kpis.yaml, e.g. margins)."""
    if cfg is None:
        return {}
    out = {
        f"op:{c['id']}": {"term": c["title"], **c["explain"]}
        for c in cfg.charts
        if c.get("explain")
    }
    return out | dict(cfg.glossary)
