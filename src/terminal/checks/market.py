"""Checks on prices and Treasury yields."""

from __future__ import annotations

import sqlite3
from datetime import date, timedelta

from terminal.checks.rules import CheckResult
from terminal.company import Company
from terminal.prices.provider import adjusted_closes
from terminal.prices.store import load_bars, load_treasury

MAX_DAILY_MOVE = 0.40
# Feeds store split factors as floats (Tiingo reports NFLX 2015 as 7.00001), so ratios
# match within a relative 1e-4; a wrong ratio is off by far more.
SPLIT_RATIO_TOL = 1e-4


def price_checks(
    conn: sqlite3.Connection, company: Company, today: date | None = None
) -> list[CheckResult]:
    t = company.config.ticker
    bars = load_bars(conn, t)
    if not bars:
        return [CheckResult("prices", "close", None, None, None, "flag", "no prices loaded")]
    today = today or date.today()
    out: list[CheckResult] = []
    first, last = bars[0].date, bars[-1].date
    # Split events in the price feed must match company.yaml, both ways. Prices are adjusted
    # from company.yaml, so the feed is a cross-check here, not the source.
    events = [(b.date, b.split_factor) for b in bars if b.split_factor != 1.0]
    claimed: set[date] = set()
    for s in company.config.splits:
        if s.effective < first:
            continue
        after = [b.date for b in bars if b.date > s.effective]
        ex = after[0] if after else None  # first session on the new basis
        near = [e for e in events if 0 <= (e[0] - s.effective).days <= 7]
        claimed |= {d for d, _ in near}
        shown = ", ".join(f"{d} x{f:g}" for d, f in near) or "none"
        match = [e for e in near if e[0] == ex and abs(e[1] / s.ratio - 1) <= SPLIT_RATIO_TOL]
        extra = [e for e in near if e not in match]
        if match and not extra:
            status, why = "pass", f"feed split on the ex-date {ex}"
        elif match:
            status = "flag"
            why = (
                f"feed has the split on the ex-date {ex} but also other split events nearby "
                f"({shown}); prices use company.yaml, so the extras change nothing"
            )
        else:
            status = "fail"
            why = (
                f"no feed split of x{s.ratio:g} on the ex-date {ex}; feed events within 7 days: "
                f"{shown}"
            )
        out.append(
            CheckResult(
                "price_splits",
                "split_factor",
                s.effective.isoformat(),
                s.ratio,
                match[0][1] if match else (near[0][1] if near else None),
                status,
                f"company.yaml split vs price feed: {why}",
            )
        )
    for e, f in events:
        if e not in claimed:
            out.append(
                CheckResult(
                    "price_splits",
                    "split_factor",
                    e.isoformat(),
                    None,
                    f,
                    "fail",
                    "split in the price feed is missing from company.yaml",
                )
            )
    bad = [b for b in bars if b.close <= 0]
    out.append(
        CheckResult(
            "price_values",
            "close",
            None,
            0,
            len(bad),
            "pass" if not bad else "fail",
            "every close is positive",
        )
    )
    adj = adjusted_closes(bars, [(x.effective, x.ratio) for x in company.config.splits])
    jumps = [
        (d1, v1 / v0 - 1)
        for (d0, v0), (d1, v1) in zip(adj, adj[1:], strict=False)
        if abs(v1 / v0 - 1) > MAX_DAILY_MOVE
    ]
    for d, mv in jumps:
        out.append(
            CheckResult(
                "price_continuity",
                "adjusted_close",
                d.isoformat(),
                None,
                mv,
                "flag",
                f"split-adjusted move of {mv:+.1%} in one day; an unrecorded split shows up here",
            )
        )
    if not jumps:
        out.append(
            CheckResult(
                "price_continuity",
                "adjusted_close",
                None,
                None,
                None,
                "pass",
                f"no split-adjusted daily move over {MAX_DAILY_MOVE:.0%}",
            )
        )
    stale = (today - last).days > 5
    out.append(
        CheckResult(
            "price_staleness",
            "close",
            last.isoformat(),
            None,
            None,
            "flag" if stale else "pass",
            f"latest close {last}; flagged when older than 5 days",
        )
    )
    return out


def treasury_checks(conn: sqlite3.Connection, today: date | None = None) -> list[CheckResult]:
    rows = load_treasury(conn)
    if not rows:
        return [CheckResult("treasury", "DGS10", None, None, None, "flag", "no data loaded")]
    today = today or date.today()
    out = []
    bad = [d for d, v in rows if not 0 <= v <= 20]
    out.append(
        CheckResult(
            "treasury_values",
            "DGS10",
            None,
            0,
            len(bad),
            "pass" if not bad else "fail",
            "every yield within 0 to 20%",
        )
    )
    last = rows[-1][0]
    out.append(
        CheckResult(
            "treasury_staleness",
            "DGS10",
            last.isoformat(),
            None,
            None,
            "flag" if today - last > timedelta(days=7) else "pass",
            f"latest value {last}; flagged when older than 7 days",
        )
    )
    return out
