"""Portfolio view: holdings across every covered company and the manual holdings, weights by
tier and correlation group, and fund look-through (e.g. what VOO adds to each name)."""

from __future__ import annotations

import sqlite3
from collections import defaultdict
from datetime import date

from terminal.company import Company
from terminal.portfolio import tax
from terminal.portfolio.models import LotsFile, PortfolioFile
from terminal.prices.store import adjusted


def splits_of(conn: sqlite3.Connection, ticker: str) -> list[tuple[date, float]]:
    return [
        (date.fromisoformat(r["effective"]), r["ratio"])
        for r in conn.execute("SELECT effective, ratio FROM splits WHERE ticker=?", (ticker,))
    ]


def last_close(conn: sqlite3.Connection, ticker: str) -> tuple[float | None, str | None]:
    px = adjusted(conn, ticker)
    return (px[-1][1], px[-1][0].isoformat()) if px else (None, None)


def portfolio(
    conn: sqlite3.Connection,
    companies: dict[str, Company],
    pf: PortfolioFile | None,
    lf: LotsFile | None,
    today: date,
) -> dict | None:
    if pf is None and lf is None:
        return None
    pf = pf or PortfolioFile()
    lf = lf or LotsFile()
    holdings = []
    notes = []
    for t in sorted({x.ticker for x in lf.lots}):
        c = companies.get(t)
        price, px_date = last_close(conn, t)
        pos = tax.position(lf, pf.accounts, t, splits_of(conn, t), price, today)
        if pos["shares"] <= 1e-9:
            continue
        if price is None:
            notes.append(f"{t}: no price, value unknown")
        holdings.append(
            {
                "ticker": t,
                "kind": "stock",
                "value": pos["value"],
                "price_date": px_date,
                "shares": pos["shares"],
                "cost": pos["cost"],
                "pl_pct": pos["pl_pct"],
                "tier": c.config.tier if c else None,
                "correlation_group": c.config.correlation_group if c else None,
                "covered": c is not None,
            }
        )
    for o in pf.other_holdings:
        holdings.append(
            {
                "ticker": o.ticker,
                "kind": o.kind,
                "value": o.value_usd,
                "price_date": o.as_of.isoformat(),
                "shares": None,
                "cost": None,
                "pl_pct": None,
                "tier": o.tier,
                "correlation_group": o.correlation_group,
                "covered": False,
            }
        )
    total = sum(h["value"] or 0 for h in holdings)
    for h in holdings:
        h["weight"] = (h["value"] or 0) / total if total else None
    tiers: dict = defaultdict(float)
    groups: dict = defaultdict(float)
    for h in holdings:
        tiers[str(h["tier"]) if h["tier"] is not None else "untiered"] += h["weight"] or 0
        groups[h["correlation_group"] or "ungrouped"] += h["weight"] or 0
    # look-through: direct weight + fund weight x the fund's holding of that name
    fund_w = {h["ticker"]: h["weight"] or 0 for h in holdings}
    exposure: dict = defaultdict(lambda: {"direct": 0.0, "via": {}})
    for h in holdings:
        if h["kind"] == "stock":
            exposure[h["ticker"]]["direct"] = h["weight"] or 0
    for lt in pf.lookthrough:
        w = fund_w.get(lt.fund, 0.0)
        for t, f in lt.weights.items():
            exposure[t]["via"][lt.fund] = w * f
    look = sorted(
        (
            {
                "ticker": t,
                "direct": e["direct"],
                "via": e["via"],
                "total": e["direct"] + sum(e["via"].values()),
            }
            for t, e in exposure.items()
        ),
        key=lambda x: -x["total"],
    )
    overlaps = [
        {"ticker": t, "with": o.ticker, "degree": o.degree, "note": o.note}
        for t, c in companies.items()
        for o in c.config.overlaps
    ]
    return {
        "as_of": today.isoformat(),
        "total": total,
        "holdings": sorted(holdings, key=lambda h: -(h["value"] or 0)),
        "by_tier": dict(tiers),
        "by_group": dict(groups),
        "lookthrough": look,
        "lookthrough_sources": [
            {"fund": x.fund, "as_of": x.as_of.isoformat(), "source": x.source}
            for x in pf.lookthrough
        ],
        "overlaps": overlaps,
        "notes": notes,
    }
