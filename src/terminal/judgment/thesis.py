"""Thesis evaluation: company tripwires and premises, the decision log, and the
not-verified list built from [est] and [cf] inputs."""

from __future__ import annotations

import operator
import sqlite3
from dataclasses import dataclass
from pathlib import Path

import yaml

from terminal.company import Company, Decision, Tripwire
from terminal.metrics import basis
from terminal.metrics.series import Store, ttm

OPS = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge}


@dataclass
class TripwireReading:
    id: str
    text: str
    metric: str
    comparison: str
    threshold: float
    reading: float | None
    period: str | None
    status: str  # fired | first sign | ok | no data
    next_read: str | None
    needs: str | None = None  # what a first sign still needs before it is fired


def _reading(conn: sqlite3.Connection, ticker: str, metric: str, view: str):
    if metric.startswith("manual:"):
        # the company's own figure, typed from its release, where a built series shares the
        # name on another definition (TCEHY net cash: Tencent counts term deposits, the
        # built series is cash less debt) or a `_yoy` name has no built base series
        return _manual(conn, ticker, metric.removeprefix("manual:"))
    store = Store(conn, ticker)
    if metric.endswith("_yoy"):
        pts = [p for p in store.series(metric[:-4], view) if p.value is not None]
        if len(pts) < 5 or pts[-5].value <= 0 or not basis.comparable(pts[-1].key, pts[-5].key):
            return None, None
        return (pts[-1].value / pts[-5].value - 1) * 100, pts[-1].fiscal_period
    if metric.endswith("_ttm"):
        pts = [p for p in ttm(store, metric[:-4], view) if p.value is not None]
    else:
        pts = [p for p in store.series(metric, view) if p.value is not None]
    if pts:
        return pts[-1].value, pts[-1].fiscal_period
    return _manual(conn, ticker, metric)


def _manual(conn: sqlite3.Connection, ticker: str, metric: str):
    row = conn.execute(
        """SELECT value, fiscal_period FROM manual_inputs WHERE ticker=? AND metric=?
           ORDER BY fiscal_period DESC, source_date DESC LIMIT 1""",
        (ticker, metric),
    ).fetchone()
    return (row["value"], row["fiscal_period"]) if row else (None, None)


def _status(t: Tripwire, value: float | None) -> str:
    """The one place a status is decided: every reader that acts on a tripwire tests for
    "fired", so a first sign never counts as one."""
    if value is None:
        return "no data"
    if not OPS[t.comparison](value, t.threshold):
        return "ok"
    return "first sign" if t.needs else "fired"


def tripwires(conn: sqlite3.Connection, company: Company) -> list[TripwireReading]:
    out = []
    for t in company.thesis.tripwires:
        if t.comparison not in OPS:
            raise ValueError(f"tripwire {t.id}: comparison must be one of {sorted(OPS)}")
        val, fp = _reading(conn, company.config.ticker, t.metric, t.view)
        out.append(
            TripwireReading(
                t.id,
                t.text,
                t.metric,
                t.comparison,
                t.threshold,
                val,
                fp,
                _status(t, val),
                t.next_read,
                t.needs,
            )
        )
    return out


def premises(company: Company, readings: list[TripwireReading]) -> list[dict]:
    fired = {r.id for r in readings if r.status == "fired"}
    return [
        {
            "id": p.id,
            "text": p.text,
            "status": p.status,
            "evidence": p.evidence,
            "last_reviewed": p.last_reviewed,
            "contradiction": sorted(fired & set(p.contradicted_by)),
        }
        for p in company.thesis.premises
    ]


# ---- decision log --------------------------------------------------------------------
def load_decisions(conn: sqlite3.Connection, company: Company) -> int:
    """decisions.yaml is the record (git-tracked); the table is a copy for queries."""
    t = company.config.ticker
    conn.execute("DELETE FROM decisions_log WHERE ticker=?", (t,))
    conn.executemany(
        "INSERT INTO decisions_log (ticker, date, decision, price, reason) VALUES (?,?,?,?,?)",
        [(t, d.date.isoformat(), d.decision, d.price, d.reason) for d in company.decisions],
    )
    conn.commit()
    return len(company.decisions)


def append_decision(company_dir: Path, d: Decision) -> Path:
    path = company_dir / "decisions.yaml"
    entry = {
        "date": d.date.isoformat(),
        "decision": d.decision,
        "price": d.price,
        "reason": d.reason,
    }
    for k in ("buy_zone", "wrong_if"):
        if getattr(d, k):
            entry[k] = getattr(d, k)
    text = (
        path.read_text(encoding="utf-8")
        if path.is_file()
        else (
            "# Dated decisions with price and reason, for later grading. Newest last.\n"
            '# Add with `terminal decide TICKER --decision hold --price 63.95 --reason "..."`.\n'
        )
    )
    # An empty log is written as `[]`; drop it before appending list items.
    text = "\n".join(line for line in text.splitlines() if line.strip() != "[]") + "\n"
    text += yaml.safe_dump([entry], sort_keys=False, allow_unicode=True)
    path.write_text(text, encoding="utf-8")
    return path


# ---- tripwire export for the daily newsletter prompt (framework 7.7) ---------------------
ESCALATION = (
    'Escalation: one breach is "noted; one quarter is noise". The same tripwire breached '
    'in two consecutive quarters, or two different tripwires in one quarter, is "thesis '
    'review required". A single-event tripwire (marked single-event) triggers a review at '
    'once. Never say "sell"; focus on business developments, not price moves.'
)


def newsletter_block(company: Company, readings: list[TripwireReading]) -> str:
    """Tripwires and their latest baselines, labelled by fiscal period, no calendar dates
    (they go stale in a standing prompt)."""
    c = company.config
    lines = [f"{c.name} ({c.ticker}), tier {c.tier}:"]
    if not readings:
        lines.append("  no tripwires written yet (companies/<T>/thesis.yaml `tripwires`)")
    for r in readings:
        single = " [single-event]" if "single-event" in (r.text or "").lower() else ""
        base = (
            f"latest {r.reading:,.2f} ({r.period})" if r.reading is not None else "no reading yet"
        )
        needs = f"; a first sign only, it also needs {r.needs}" if r.needs else ""
        lines.append(
            f"  - {r.text}{single}: breach when {r.metric} {r.comparison} {r.threshold:g}"
            f"{needs}; {base}"
        )
    return "\n".join(lines)


# ---- not-verified list -----------------------------------------------------------------
def _tagged(text: str | None, tags: list[str], tag: str) -> bool:
    return tag in tags or f"{tag}]" in (text or "") or f"[{tag}" in (text or "")


def not_verified(conn: sqlite3.Connection, company: Company) -> list[dict]:
    """Every input that is an estimate or carried forward, with how to settle it."""
    t = company.config.ticker
    out = []
    for e in company.config.fact_exclusions:
        out.append(
            {
                "kind": "exclusion",
                "item": f"{e.concept} {e.start or ''}..{e.end}",
                "where": "company.yaml: fact_exclusions",
                "value": f"filed {e.value:,.0f} left out ({', '.join(e.accessions) or 'filings'})",
                "settle": "re-check if a later filing restates the period",
            }
        )
    for a in company.adjustments:
        kinds = [k for k in ("est", "cf") if _tagged(a.provenance, a.tags, k)]
        if kinds:
            out.append(
                {
                    "kind": "/".join(kinds),
                    "item": f"{a.item} ({a.period})",
                    "where": f"adjustments.yaml: {a.id}",
                    "value": f"${a.amount_pretax_musd:,.0f}M pretax"
                    + (
                        f", tax rate {a.tax_rate:.0%}"
                        if a.tax_rate is not None
                        else ", no tax rate"
                    ),
                    "settle": a.settle or "confirm against the next 10-Q / 10-K",
                }
            )
    filed = {
        r["fiscal_period"]
        for r in conn.execute(
            "SELECT fiscal_period FROM periods WHERE ticker=? AND filed IS NOT NULL", (t,)
        )
    }
    for k in company.manual_kpis:
        if k.status in ("est", "cf"):
            expired = k.period in filed
            out.append(
                {
                    "kind": k.status + (" (expired: period now filed)" if expired else ""),
                    "item": f"{k.metric} {k.period}",
                    "where": "manual_kpis.yaml",
                    "value": f"{k.value:g} {k.unit} [{k.source_class}] {k.source} "
                    f"({k.source_date})",
                    "settle": k.settle
                    or ("replace with the filed value" if expired else "settles at the next print"),
                }
            )
    rows = conn.execute(
        """SELECT concept, COUNT(*) n, MIN(start) s, MAX("end") e FROM restatements
           WHERE ticker=? AND kind='restatement' GROUP BY concept ORDER BY concept""",
        (t,),
    ).fetchall()
    for r in rows:
        out.append(
            {
                "kind": "restated",
                "item": r["concept"],
                "where": "restatements table",
                "value": f"{r['n']} periods, {r['s'] or ''}..{r['e']}; latest filing used",
                "settle": "read the later filing's note on the reclassification",
            }
        )
    return out
