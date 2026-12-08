"""Read normalized series back from the store and build the three views:
quarterly, TTM and annual. Per-share TTM supports both conventions:

(a) default: the sum of the last four quarterly per-share values, each on that quarter's
    weighted diluted shares;
(b) Qualtrim's: the TTM total divided by the latest cover-page shares outstanding.
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass, field
from datetime import date, timedelta

from terminal.metrics import basis
from terminal.normalize.concepts import ADDITIVE, INSTANT, PER_SHARE

# per-share metric -> (TTM base metric) for convention (b)
CONVENTION_B_BASE = {
    "fcf_per_share": "fcf",
    "fcf_ex_sbc_per_share": "fcf_ex_sbc",
    "eps_diluted": "net_income",
    "owner_eps": "owner_net_income",
    "sbc_after_tax_per_share": "sbc_after_tax",
    "owner_eps_sbc": "owner_net_income_sbc",
    "amortization_after_tax_per_share": "amortization_after_tax",
    "owner_eps_full": "owner_net_income_full",
}


@dataclass
class Point:
    fiscal_period: str
    start: date
    end: date
    value: float | None
    status: str | None = None
    formula: str | None = None
    refs: list[str] = field(default_factory=list)
    null_reason: str | None = None
    held: str | None = None  # set when a failed check holds the value back
    basis: str = "as_first_filed"
    footprint: dict[str, str] = field(default_factory=dict)

    @property
    def key(self):
        return (self.basis, tuple(sorted(self.footprint.items())))


class Store:
    def __init__(self, conn: sqlite3.Connection, ticker: str):
        self.conn = conn
        self.ticker = ticker

    def series(self, metric: str, view: str = "reported", period_type: str = "Q") -> list[Point]:
        rows = self.conn.execute(
            """SELECT q.fiscal_period, q.start, q."end", q.value, q.status, q.formula,
                      q.input_refs, q.null_reason, p.basis, p.acquisitions
               FROM quarters q LEFT JOIN periods p
                 ON p.ticker = q.ticker AND p.fiscal_period = q.fiscal_period
               WHERE q.ticker=? AND q.metric=? AND q.view=? AND q.period_type=?
               ORDER BY q."end" """,
            (self.ticker, metric, view, period_type),
        ).fetchall()
        return [
            Point(
                r["fiscal_period"],
                date.fromisoformat(r["start"]),
                date.fromisoformat(r["end"]),
                r["value"],
                r["status"],
                r["formula"],
                json.loads(r["input_refs"] or "[]"),
                r["null_reason"],
                basis=r["basis"] or "as_first_filed",
                footprint=json.loads(r["acquisitions"] or "{}"),
            )
            for r in rows
        ]

    def metrics(self) -> list[str]:
        return [
            r[0]
            for r in self.conn.execute(
                "SELECT DISTINCT metric FROM quarters WHERE ticker=? ORDER BY metric",
                (self.ticker,),
            )
        ]


def _consecutive(points: list[Point]) -> bool:
    return all(
        b.start == a.end + timedelta(days=1) for a, b in zip(points, points[1:], strict=False)
    )


def ttm(store: Store, metric: str, view: str = "reported", convention: str = "a") -> list[Point]:
    q = store.series(metric, view)
    out: list[Point] = []
    if metric in INSTANT or (metric not in ADDITIVE and metric not in PER_SHARE):
        return [
            Point(
                p.fiscal_period,
                p.start,
                p.end,
                p.value,
                p.status,
                "point value at quarter end"
                if metric in INSTANT
                else "latest quarter (not additive)",
                p.refs,
                p.null_reason,
                basis=p.basis,
                footprint=p.footprint,
            )
            for p in q
        ]
    if metric in PER_SHARE and convention == "b":
        base = ttm(store, CONVENTION_B_BASE[metric], view)
        shares = {p.fiscal_period: p for p in store.series("shares_outstanding", view)}
        for b in base:
            s = shares.get(b.fiscal_period)
            if b.value is None or s is None or not s.value:
                out.append(
                    Point(
                        b.fiscal_period,
                        b.start,
                        b.end,
                        None,
                        null_reason="TTM base or cover-page shares missing",
                        basis=b.basis,
                        footprint=b.footprint,
                    )
                )
                continue
            out.append(
                Point(
                    b.fiscal_period,
                    b.start,
                    b.end,
                    b.value / s.value,
                    "derived",
                    f"TTM {CONVENTION_B_BASE[metric]} / cover-page shares (convention b)",
                    b.refs + s.refs,
                    basis=b.basis,
                    footprint=b.footprint,
                )
            )
        return out
    for i in range(3, len(q)):
        win = q[i - 3 : i + 1]
        p = q[i]
        combined = basis.combine([(w.basis, w.footprint) for w in win])
        if not _consecutive(win):
            out.append(
                Point(
                    p.fiscal_period,
                    win[0].start,
                    p.end,
                    None,
                    null_reason="four quarters are not consecutive",
                    basis=p.basis,
                    footprint=p.footprint,
                )
            )
        elif combined is None:
            out.append(
                Point(
                    p.fiscal_period,
                    win[0].start,
                    p.end,
                    None,
                    null_reason="basis break",
                    basis="mixed",
                )
            )
        elif any(w.value is None for w in win):
            out.append(
                Point(
                    p.fiscal_period,
                    win[0].start,
                    p.end,
                    None,
                    null_reason="a quarter in the window is missing",
                    basis=combined[0],
                    footprint=dict(combined[1]),
                )
            )
        else:
            f = (
                "sum of 4 quarterly per-share values (convention a)"
                if metric in PER_SHARE
                else "sum of 4 quarters"
            )
            out.append(
                Point(
                    p.fiscal_period,
                    win[0].start,
                    p.end,
                    sum(w.value for w in win),
                    "derived",
                    f,
                    [r for w in win for r in w.refs],
                    basis=combined[0],
                    footprint=dict(combined[1]),
                )
            )
    return out


def view_series(
    store: Store, metric: str, view_kind: str, clean: bool | str, convention: str = "a"
) -> list[Point]:
    """`clean` is True/False (clean / reported), or a stored view name such as `x:<id>`."""
    view = clean if isinstance(clean, str) else ("clean" if clean else "reported")
    if view_kind == "quarterly":
        return store.series(metric, view, "Q")
    if view_kind == "annual":
        return store.series(metric, view, "FY")
    if view_kind == "ttm":
        return ttm(store, metric, view, convention)
    raise ValueError(f"unknown view {view_kind}")
