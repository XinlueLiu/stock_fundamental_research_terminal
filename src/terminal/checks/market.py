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
    matched, dist = _distributions(company, events, first)
    out += dist
    claimed |= matched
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


def _distributions(
    company: Company, events: list[tuple[date, float]], first: date
) -> tuple[set[date], list[CheckResult]]:
    """company.yaml `price_distributions`: feed events that are spin-offs, not splits. Each
    passes when the feed has it (same date and factor) and flags when it matches nothing."""
    matched: set[date] = set()
    out: list[CheckResult] = []
    for x in company.config.price_distributions:
        if x.ex_date < first:
            continue
        hit = [f for e, f in events if e == x.ex_date and abs(f / x.factor - 1) <= SPLIT_RATIO_TOL]
        if hit:
            matched.add(x.ex_date)
        why = (
            "a distribution, not a split: prices are not adjusted for it (price only, as for "
            "dividends)"
            if hit
            else "matches no feed event on that date"
        )
        out.append(
            CheckResult(
                "price_splits",
                "split_factor",
                x.ex_date.isoformat(),
                x.factor,
                hit[0] if hit else None,
                "pass" if hit else "flag",
                f"company.yaml distribution vs price feed: {why} ({x.source})",
            )
        )
    return matched, out


MW_PRICE_TOL = 0.005 + 1e-9  # MarketWatch shows prices to the cent: half a cent of rounding


def marketwatch_checks(
    conn: sqlite3.Connection, company: Company, data_dir, volume_tol: float = 0.005
) -> list[CheckResult]:
    """Tiingo's daily bars (split-adjusted with company.yaml) against the MarketWatch CSVs
    Lue downloaded into data/technical/<ticker>/. Prices must agree within MarketWatch's
    display rounding (half a cent); volume within `volume_tol` (relative; venues report
    consolidated volume slightly differently). Disagreements are flags: MarketWatch is a
    [news]-class source, so one disagreement is a lead to check, not a verdict."""
    from terminal.metrics.technicals import adjusted_ohlcv
    from terminal.prices import marketwatch as mw

    t = company.config.ticker
    path = mw.folder(data_dir, t)
    rows, problems = mw.load(path)
    if not rows:
        return []
    check = "verify_prices_marketwatch"
    out: list[CheckResult] = []
    for p in problems[:20]:
        out.append(CheckResult(check, "file", None, None, None, "flag", f"duplicate date: {p}"))
    bars = load_bars(conn, t)
    if not bars:
        return [CheckResult(check, "close", None, None, None, "flag", "no Tiingo prices loaded")]
    ours = {
        r.date: r
        for r in adjusted_ohlcv(bars, [(x.effective, x.ratio) for x in company.config.splits])
    }
    # MarketWatch writes a placeholder row on some market holidays (e.g. 2024-01-01): volume
    # 0 and open = high = low = close = the prior close. Listed, not compared.
    placeholders = sorted(
        d
        for d, r in rows.items()
        if d not in ours and not r.volume and r.open == r.high == r.low == r.close
    )
    lo, hi = min(rows), max(rows)
    both = sorted(set(rows) & set(ours))
    only_mw = sorted(
        d for d in rows if d not in ours and d not in placeholders and min(ours) <= d <= max(ours)
    )
    only_ti = sorted(d for d in ours if d not in rows and lo <= d <= hi)
    cover = not only_mw and not only_ti
    out.append(
        CheckResult(
            check,
            "dates",
            None,
            len(rows),
            len(both),
            "pass" if cover else "flag",
            f"{len(rows)} MarketWatch rows {lo} to {hi}, {len(both)} sessions also in Tiingo"
            + (
                f"; {len(placeholders)} MarketWatch holiday placeholder rows (volume 0, flat "
                f"price) not compared: {', '.join(map(str, placeholders[:5]))}"
                if placeholders
                else ""
            )
            + (
                ""
                if cover
                else f"; only in MarketWatch: {len(only_mw)} {[str(d) for d in only_mw[:5]]}"
                f"; only in Tiingo: {len(only_ti)} {[str(d) for d in only_ti[:5]]}"
            ),
        )
    )
    for field in ("open", "high", "low", "close", "volume"):
        diffs = []
        for d in both:
            a, b = getattr(rows[d], field), getattr(ours[d], field)
            if a is None or b is None:
                continue
            if field == "volume":
                off = abs(b / a - 1) if a else (0.0 if not b else 1.0)
                bad = off > volume_tol
            else:
                off = abs(a - b)
                bad = off > MW_PRICE_TOL
            if bad:
                diffs.append((off, d, a, b))
        diffs.sort(reverse=True)
        tol = f"{volume_tol:.1%} relative" if field == "volume" else "half a cent"
        worst = "; ".join(
            f"{d} MarketWatch {a:,.2f} vs Tiingo {b:,.4f}" for _, d, a, b in diffs[:3]
        )
        # Tiingo keeps sub-cent prints (1229.9499); MarketWatch rounds them to the cent
        # before showing them, so a difference just over half a cent is that rounding.
        subcent = sum(off < 0.01 for off, *_ in diffs) if field != "volume" else 0
        out.append(
            CheckResult(
                check,
                field,
                None,
                0,
                len(diffs),
                "pass" if not diffs else "flag",
                f"{field}: {len(both) - len(diffs)} of {len(both)} sessions agree within {tol}"
                + (
                    f"; {subcent} of the {len(diffs)} differ by under a cent (Tiingo sub-cent "
                    "prints that MarketWatch rounds)"
                    if subcent
                    else ""
                )
                + (f"; largest differences: {worst}" if diffs else ""),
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
