"""The Operations tab, per company: the `charts:` list in companies/<T>/kpis.yaml, resolved
into ready-to-draw series. The site only draws them; every number and every growth rate,
ratio or difference is computed here.

A trace names its numbers with a reference:
  kpi:<id>      an operating KPI read from the company's own XBRL (kpis.yaml `metrics`)
  manual:<id>   a value entered by hand in manual_kpis.yaml, with its source and date
  core:<id>     a built series (fcf, sbc, buybacks, net_income, ...), reported, quarterly
  text:<id>     a figure stated in a filing's text (kpis.yaml `text_metrics`), quoted
A list of references merges them, the first with a value for a period winning (e.g. the
XBRL figure, then the same figure transcribed from a recast 8-K for earlier quarters). A
trace may combine them: `ratio: [a, b]` (a / b), `diff: [a, b]` (a - b), `sum: [a, ...]`.
`transform: yoy` turns the result into growth vs the same quarter a year earlier, in %.
`scale` multiplies the result (e.g. 100 for a fraction shown in %)."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass

from terminal.metrics import kpis as kpi_mod
from terminal.metrics import textkpis


@dataclass(frozen=True)
class Pt:
    end: str
    value: float
    src: str  # filed | derived | mgmt | ... : the label shown in the hover


def _prev_year(fp: str) -> str:
    return f"{int(fp[:4]) - 1}{fp[4:]}"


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

    def __init__(self, conn: sqlite3.Connection, ticker: str):
        self.conn, self.ticker = conn, ticker
        self.ends = {
            r[0]: r[1]
            for r in conn.execute(
                """SELECT fiscal_period, "end" FROM periods WHERE ticker=? AND period_type='Q'""",
                (ticker,),
            )
        }
        self.reported = set(self.ends)
        # Guidance speaks for the quarter after the last one reported: give it its place.
        if self.ends:
            last = max(self.ends, key=lambda fp: self.ends[fp])
            self.ends[_next_quarter(last)] = _plus_months(self.ends[last], 3)
        self._kpis = kpi_mod.series(conn, ticker)
        self._text = textkpis.series(conn, ticker)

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
                fp: Pt(self.ends.get(fp, ""), v[0], "filed")
                for fp, v in self._text.get(name, {}).items()
                if fp in self.ends
            }
        if kind == "kpi":
            return {
                r["fiscal_period"]: Pt(
                    r["end"], r["value"], "derived" if r["basis"] == "derived" else "filed"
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
                )
                for r in rows
                if r[0] in self.ends
            }
        if kind == "core":
            rows = self.conn.execute(
                """SELECT fiscal_period, "end", value, status FROM quarters WHERE ticker=? AND
                   metric=? AND view='reported' AND period_type='Q' AND value IS NOT NULL""",
                (self.ticker, name),
            ).fetchall()
            return {r[0]: Pt(r[1], r[2], r[3] or "filed") for r in rows}
        raise ValueError(f"unknown series reference {ref!r} (use kpi:, manual:, core: or text:)")

    def trace_points(self, t: dict) -> dict[str, Pt]:
        if "series" in t:
            pts = self.raw(t["series"])
        else:
            op = next(k for k in ("ratio", "diff", "sum") if k in t)
            parts = [self.raw(r) for r in t[op]]
            pts = {}
            for fp in set.intersection(*(set(p) for p in parts)):
                vs = [p[fp].value for p in parts]
                if op == "ratio" and not vs[1]:
                    continue
                v = vs[0] / vs[1] if op == "ratio" else vs[0] - vs[1] if op == "diff" else sum(vs)
                pts[fp] = Pt(parts[0][fp].end, v, _combined_src(p[fp].src for p in parts))
        if t.get("transform") == "yoy":
            pts = {
                fp: Pt(
                    p.end,
                    (p.value / pts[_prev_year(fp)].value - 1) * 100,
                    _combined_src([p.src, "derived"]),
                )
                for fp, p in pts.items()
                if _prev_year(fp) in pts and pts[_prev_year(fp)].value > 0
            }
        scale = t.get("scale", 1)
        return {fp: Pt(p.end, p.value * scale, p.src) for fp, p in pts.items()}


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
PASS = ("id", "title", "sub", "stack", "stack_total", "y", "y2", "refs", "range")
TRACE_PASS = ("name", "kind", "color", "axis", "dash", "fill")


def charts(conn: sqlite3.Connection, ticker: str, cfg: kpi_mod.KpiConfig | None) -> list[dict]:
    """Each chart with its traces as points sorted by period end; charts whose traces have
    no points at all are left out (a metric the company does not report yet)."""
    if cfg is None or not cfg.charts:
        return []
    pool, out = Pool(conn, ticker), []
    for c in cfg.charts:
        traces = []
        for t in c.get("traces", []):
            pts = pool.trace_points(t)
            gaps = _gaps(pool, pts) if t.get("mark_gaps") else []
            traces.append(
                {k: t[k] for k in TRACE_PASS if k in t}
                | {"gaps": gaps}
                | {
                    "points": [
                        {"p": fp, "end": p.end, "v": p.value, "src": p.src}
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
