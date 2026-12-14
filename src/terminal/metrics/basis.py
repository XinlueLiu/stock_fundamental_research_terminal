"""Comparability keys for periods (docs/DECISIONS.md 99).

A point is comparable with another only when both are on the same accounting basis and
carry the same acquisition footprint. The key is (basis id, ((acquisition id, footprint), ...)).
The build persists the basis and footprint per period in `periods`; a TTM window combines
its four quarters and is NULL when their bases differ, unless the restatement lets a window
span it (`ttm_across`, decision 215): then the sum is kept and marked basis "mixed".
"""

from __future__ import annotations

import json
import sqlite3

from terminal.company import Bases, Restatement

BasisKey = tuple[str, tuple[tuple[str, str], ...]]


def restatement_for(bases: Bases | None, fiscal_period: str) -> Restatement | None:
    """The restatement that covers a fiscal period, or None. A fiscal year uses
    annual_from; a quarter uses quarterly_from. With several restatements the latest one
    that covers the period wins."""
    if not bases:
        return None
    year, tail = int(fiscal_period[:4]), fiscal_period[4:]
    if tail == "FY":
        covering = [r for r in bases.restatements if year >= r.annual_from]
        return max(covering, key=lambda r: r.annual_from, default=None)
    q = int(tail[1:])

    def start(r: Restatement) -> tuple[int, int]:
        return int(r.quarterly_from[:4]), int(r.quarterly_from[5:])

    covering = [r for r in bases.restatements if (year, q) >= start(r)]
    return max(covering, key=start, default=None)


def period_basis(bases: Bases | None, fiscal_period: str) -> str:
    r = restatement_for(bases, fiscal_period)
    return r.id if r else "as_first_filed"


def key(basis: str, footprint: dict[str, str] | None = None) -> BasisKey:
    return basis, tuple(sorted((footprint or {}).items()))


def combine(parts: list[tuple[str, dict[str, str]]]) -> BasisKey | None:
    """One key for a span made of periods: None when their bases differ. Footprints
    combine to none when every part is none, full when every part is full, else partial
    (the span crosses the closing date)."""
    if not parts or len({p[0] for p in parts}) != 1:
        return None
    ids = set().union(*(set(p[1]) for p in parts))
    footprint = {}
    for i in ids:
        vals = [p[1].get(i, "none") for p in parts]
        if all(v == "none" for v in vals):
            footprint[i] = "none"
        elif all(v == "full" for v in vals):
            footprint[i] = "full"
        else:
            footprint[i] = "partial"
    return key(parts[0][0], footprint)


def mixed_window(parts: list[tuple[str, str | None]]) -> str | None:
    """Whether a TTM window of (basis, ttm_across) quarters may be summed across a basis
    change (decision 215): exactly two bases, all quarters on the earlier one first, and
    every later quarter naming the earlier basis in `ttm_across` (company.yaml
    `restatements[].ttm_across`). Returns "<earlier> then <later>" for the formula, or None.
    """
    ids = [b for b, _ in parts]
    if len(set(ids)) != 2:
        return None
    first, later = ids[0], ids[-1]
    cut = ids.index(later)
    if any(b != first for b in ids[:cut]) or any(b != later for b in ids[cut:]):
        return None
    if any(across != first for _, across in parts[cut:]):
        return None
    return f"{first} then {later}"


def period_keys(conn: sqlite3.Connection, ticker: str) -> dict[str, BasisKey]:
    """fiscal period -> key, as the build persisted it."""
    return {
        r["fiscal_period"]: key(
            r["basis"] or "as_first_filed", json.loads(r["acquisitions"] or "{}")
        )
        for r in conn.execute(
            "SELECT fiscal_period, basis, acquisitions FROM periods WHERE ticker=?", (ticker,)
        )
    }


def comparable(a: BasisKey | None, b: BasisKey | None) -> bool:
    return a is not None and b is not None and a == b


def footprint_for(acquisitions, start, end) -> dict[str, str]:
    """Acquisition footprint over a span, from company.yaml acquisitions."""
    return {
        a.id: "none" if end < a.closed else "partial" if start < a.closed else "full"
        for a in (acquisitions or [])
    }
