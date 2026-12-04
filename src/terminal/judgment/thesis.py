"""Thesis evaluation: company tripwires and premises, the decision log, and the
not-verified list built from [est] and [cf] inputs."""

from __future__ import annotations

import operator
import sqlite3
from dataclasses import dataclass
from pathlib import Path

import yaml

from terminal.company import Company, Decision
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
    status: str  # fired | ok | no data
    next_read: str | None


def _reading(conn: sqlite3.Connection, ticker: str, metric: str, view: str):
    store = Store(conn, ticker)
    if metric.endswith("_yoy"):
        pts = [p for p in store.series(metric[:-4], view) if p.value is not None]
        if len(pts) < 5 or pts[-5].value <= 0:
            return None, None
        return (pts[-1].value / pts[-5].value - 1) * 100, pts[-1].fiscal_period
    if metric.endswith("_ttm"):
        pts = [p for p in ttm(store, metric[:-4], view) if p.value is not None]
    else:
        pts = [p for p in store.series(metric, view) if p.value is not None]
    if pts:
        return pts[-1].value, pts[-1].fiscal_period
    row = conn.execute(
        """SELECT value, fiscal_period FROM manual_inputs WHERE ticker=? AND metric=?
           ORDER BY fiscal_period DESC, source_date DESC LIMIT 1""",
        (ticker, metric),
    ).fetchone()
    return (row["value"], row["fiscal_period"]) if row else (None, None)


def tripwires(conn: sqlite3.Connection, company: Company) -> list[TripwireReading]:
    out = []
    for t in company.thesis.tripwires:
        if t.comparison not in OPS:
            raise ValueError(f"tripwire {t.id}: comparison must be one of {sorted(OPS)}")
        val, fp = _reading(conn, company.config.ticker, t.metric, t.view)
        status = (
            "no data" if val is None else ("fired" if OPS[t.comparison](val, t.threshold) else "ok")
        )
        out.append(
            TripwireReading(
                t.id, t.text, t.metric, t.comparison, t.threshold, val, fp, status, t.next_read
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


# ---- not-verified list -----------------------------------------------------------------
def _tagged(text: str | None, tags: list[str], tag: str) -> bool:
    return tag in tags or f"{tag}]" in (text or "") or f"[{tag}" in (text or "")


def not_verified(conn: sqlite3.Connection, company: Company) -> list[dict]:
    """Every input that is an estimate or carried forward, with how to settle it."""
    t = company.config.ticker
    out = []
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
