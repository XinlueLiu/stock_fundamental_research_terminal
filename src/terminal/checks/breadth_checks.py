"""Phase 5 checks: insider trades, estimate snapshots, lots, input staleness, and the
Phase 5 golden values."""

from __future__ import annotations

import sqlite3
from datetime import date

from terminal.checks.rules import CheckResult
from terminal.company import Company
from terminal.prices.store import adjusted
from terminal.sec.form4 import OPEN_MARKET

INSIDER_PRICE_TOL = 0.10  # a Form 4 price is the day's weighted average; closes can differ


def comparable(trade: dict, adr_ratio: float | None) -> bool:
    """Whether a Form 4 price can be held against the quoted close. For a US filer it
    always can, and so can an ADR issuer's line in the depositary shares. An ADR issuer's
    insiders mostly report ordinary shares bought on the home exchange (TSMC:
    Taiwan-listed common, often through the employee stock purchase plan), and the ADR
    trades at a premium to those that moves by itself (19% on 2026-10-07: NT$2,524 a
    share x 5 at 31.795 = $397 against a $472 ADR), so an ordinary-share price says
    nothing about the ADR close."""
    title = (trade.get("security") or "").lower()
    return not adr_ratio or "depositary" in title or "ads" in title.split() or "adr" in title


def insider_checks(
    conn: sqlite3.Connection, ticker: str, trades: list[dict], adr_ratio: float | None = None
) -> list[CheckResult]:
    out = []
    bad = [
        t
        for t in trades
        if t["shares"] is None or t["shares"] < 0 or (t["price"] is not None and t["price"] < 0)
    ]
    for t in bad[:20]:
        out.append(
            CheckResult(
                "insider_values",
                t["code"],
                t["date"],
                None,
                t["shares"],
                "fail",
                f"{t['accession']} line {t['line']}: shares {t['shares']}, price {t['price']}",
            )
        )
    if not bad:
        out.append(
            CheckResult(
                "insider_values",
                None,
                None,
                None,
                len(trades),
                "pass",
                f"{len(trades)} Form 4 lines, shares and prices non-negative",
            )
        )
    closes = {d.isoformat(): c for d, c in adjusted(conn, ticker)}
    if not closes:
        return out
    om = [t for t in trades if t["code"] in OPEN_MARKET and not t["derivative"] and t["price"]]
    home = [t for t in om if not comparable(t, adr_ratio)]
    om = [t for t in om if comparable(t, adr_ratio)]
    off = []
    n = 0
    for t in om:
        c = closes.get(t["date"])
        if c is None:
            continue
        n += 1
        if abs(t["price_adj"] / c - 1) > INSIDER_PRICE_TOL:
            off.append((t, c))
    for t, c in off[:20]:
        out.append(
            CheckResult(
                "insider_price",
                t["code"],
                t["date"],
                c,
                t["price_adj"],
                "flag",
                f"{t['insider']} {t['accession']}: Form 4 price "
                f"{t['price_adj']:.2f} vs close {c:.2f} "
                "(split-adjusted)",
            )
        )
    if not off:
        out.append(
            CheckResult(
                "insider_price",
                None,
                None,
                None,
                n,
                "pass",
                f"{n} open-market lines within {INSIDER_PRICE_TOL:.0%} of the "
                "day's split-adjusted close"
                + (
                    f"; {len(home)} lines in home-market ordinary shares not compared "
                    "(the ADR trades at a premium to them)"
                    if home
                    else ""
                ),
            )
        )
    return out


def estimate_checks(company: Company, est_view: dict) -> list[CheckResult]:
    out = []
    for s in company.estimates:
        for v in s.values:
            ok = (
                (v.low is None or v.low <= v.mean)
                and (v.high is None or v.mean <= v.high)
                and (v.analysts is None or v.analysts >= 1)
            )
            out.append(
                CheckResult(
                    "estimate_values",
                    v.metric,
                    v.period,
                    None,
                    v.mean,
                    "pass" if ok else "fail",
                    f"snapshot {s.date}: low {v.low} <= mean {v.mean} <= high {v.high}, "
                    f"analysts {v.analysts}",
                )
            )
    if est_view.get("stale"):
        out.append(
            CheckResult(
                "estimate_staleness",
                None,
                est_view["latest_snapshot"],
                est_view["max_age_days"],
                est_view["age_days"],
                "flag",
                "latest consensus snapshot is older than the limit",
            )
        )
    for c in est_view.get("cut_chains") or []:
        out.append(
            CheckResult(
                "estimate_cut_chain",
                c,
                None,
                None,
                None,
                "flag",
                "consecutive cuts: dead-anchor warning",
            )
        )
    return out


def lot_checks(lf, pf, tickers: list[str], splits_of, today: date) -> list[CheckResult]:
    from terminal.portfolio import tax

    if lf is None:
        return []
    out = []
    accts = {a.id for a in (pf.accounts if pf else [])}
    for x in lf.lots:
        if x.date > today or x.shares <= 0 or x.cost_per_share < 0:
            out.append(
                CheckResult(
                    "lots",
                    x.ticker,
                    x.date.isoformat(),
                    None,
                    x.shares,
                    "fail",
                    f"lot {x.id}: date, shares or cost invalid",
                )
            )
        if x.account not in accts:
            out.append(
                CheckResult(
                    "lots",
                    x.ticker,
                    None,
                    None,
                    None,
                    "flag",
                    f"lot {x.id}: account {x.account!r} not in portfolio.yaml",
                )
            )
    for t in sorted({x.ticker for x in lf.lots} | {s.ticker for s in lf.sales}):
        try:
            tax.open_lots(lf, t, splits_of(t))
        except ValueError as e:
            out.append(CheckResult("lots", t, None, None, None, "fail", str(e)))
        else:
            out.append(
                CheckResult(
                    "lots", t, None, None, None, "pass", "every sale is covered by its lots"
                )
            )
    return out


def staleness(conn: sqlite3.Connection, company: Company) -> list[CheckResult]:
    """[est] manual inputs whose period has since been filed should be replaced."""
    t = company.config.ticker
    filed = {
        r[0]
        for r in conn.execute(
            "SELECT fiscal_period FROM periods WHERE ticker=? AND filed IS NOT NULL", (t,)
        )
    }
    out = []
    for k in company.manual_kpis:
        if k.status == "est" and k.period in filed:
            out.append(
                CheckResult(
                    "staleness",
                    k.metric,
                    k.period,
                    None,
                    k.value,
                    "flag",
                    "estimate for a period that is now filed: replace it",
                )
            )
    return out


NEEDS = {"next_print": "run `terminal filings`"}


def golden_phase5(gold: dict, company: Company, comp: dict, pos: dict) -> list[CheckResult]:
    g = (gold or {}).get("phase5")
    if not g:
        return []
    est = {(r["metric"], r["period"]): r for r in comp["estimates"]["rows"]}
    rev = est.get(("revenue", "2027FY"))
    card = pos.get("card") or {}
    debates = pos.get("debates") or []
    actual = {
        "next_print": (pos.get("next_print") or {}).get("date"),
        "correlation_group": company.config.correlation_group,
        "doubt_mode_cap": card.get("mode_cap") if card.get("mode") == "doubt" else None,
        "position_pl_pct": (pos.get("tax") or {}).get("pl_pct"),
        "last_clean_trim": (pos.get("wash_sale") or {}).get("last_clean_sale"),
        "fy27_revenue_first": rev["first_mean"] / 1e9 if rev else None,
        "fy27_revenue_latest": rev["mean"] / 1e9 if rev else None,
        "resolvable_debates": sum(1 for d in debates if d["resolvable"]) if debates else None,
    }
    out = []
    for k, spec in g.items():
        a, want, tol = actual.get(k), spec["value"], spec.get("tol", 0)
        if isinstance(want, date) or (isinstance(want, str) and want[:4].isdigit() and "-" in want):
            want_d = want if isinstance(want, date) else date.fromisoformat(want)
            ok = a is not None and abs((date.fromisoformat(a) - want_d).days) <= tol
            exp_v, act_v = None, None
        elif isinstance(want, str):
            ok = a == want
            exp_v, act_v = None, None
        else:
            ok = a is not None and abs(a - want) <= tol + 1e-12
            exp_v, act_v = want, a
        if a is None and not spec.get("pending"):
            out.append(
                CheckResult(
                    "golden",
                    k,
                    "phase5",
                    exp_v,
                    None,
                    "flag",
                    f"not checked: no data yet ({NEEDS.get(k, 'input missing')})",
                )
            )
            continue
        if spec.get("pending") and not ok:
            out.append(
                CheckResult(
                    "golden",
                    k,
                    "phase5",
                    exp_v,
                    act_v,
                    "flag",
                    f"awaiting input: {spec['pending']} (now: {a})",
                )
            )
            continue
        out.append(
            CheckResult(
                "golden",
                k,
                "phase5",
                exp_v,
                act_v,
                "pass" if ok else "fail",
                f"phase 5: want {want} (tolerance {tol}), got {a}",
            )
        )
    return out
