"""Position card, tranches, key debates and the checkpoint calendar (Phase 5).

Judgment comes from thesis.yaml; weights and lots from the private portfolio files; the
print calendar from the company's own earnings releases (8-K Item 2.02, or 6-K for a foreign
issuer).
"""

from __future__ import annotations

import re
import sqlite3
from datetime import date, timedelta

from terminal.company import Company

ACTIONS_48H = ("buy", "add", "trim", "sell")


# ---- print calendar from the earnings releases ---------------------------------------------
def dated_releases(conn: sqlite3.Connection, ticker: str) -> list[tuple[date, str]]:
    """(date, what it is) of every earnings release: each 8-K Item 2.02 at its filing date,
    and each 6-K release of a foreign issuer at its release date (sec/sixk.py)."""
    rows = conn.execute(
        "SELECT filed, items FROM filings WHERE ticker=? AND form='8-K' ORDER BY filed",
        (ticker,),
    )
    out = [
        (date.fromisoformat(r["filed"]), "8-K Item 2.02")
        for r in rows
        if "2.02" in (r["items"] or "")
    ]
    six = conn.execute("SELECT released FROM earnings_releases WHERE ticker=?", (ticker,))
    out += [(date.fromisoformat(r["released"]), "6-K") for r in six]
    return sorted(out)


def releases(conn: sqlite3.Connection, ticker: str) -> list[date]:
    return [d for d, _ in dated_releases(conn, ticker)]


def next_print(conn: sqlite3.Connection, ticker: str, today: date) -> dict | None:
    """Estimate the next earnings release as one year (52 weeks, so the same weekday) after
    the release for the same quarter a year earlier. [derived, est]"""
    rel = dated_releases(conn, ticker)
    cands = sorted(
        (d + timedelta(days=364), d, src) for d, src in rel if d + timedelta(days=364) > today
    )
    if not cands:
        return None
    nxt, base, src = cands[0]
    said = "filed" if src.startswith("8-K") else "release of"
    return {
        "date": nxt.isoformat(),
        "basis": f"52 weeks after the {src} {said} {base.isoformat()}",
        "source": src,
        "status": "est",
    }


def next_filing(conn: sqlite3.Connection, ticker: str, form: str, today: date) -> dict | None:
    rows = [
        date.fromisoformat(r["filed"])
        for r in conn.execute(
            "SELECT filed FROM filings WHERE ticker=? AND form=? ORDER BY filed", (ticker, form)
        )
    ]
    c = sorted(d + timedelta(days=364) for d in rows if d + timedelta(days=364) > today)
    return (
        {"date": c[0].isoformat(), "basis": f"52 weeks after the last {form}", "status": "est"}
        if c
        else None
    )


# ---- position card ------------------------------------------------------------------------
def card(
    company: Company, rules: dict, price: float | None, weight: float | None, today: date
) -> dict | None:
    th = company.thesis
    if th.position is None and not th.tranches:
        return None
    p = th.position
    tier = company.config.tier
    caps = (rules.get("position") or {}).get("tier_caps") or {}
    tier_cap = caps.get(tier) if tier is not None else None
    mode_cap = p.max_weight if p else None
    in_force = [c for c in (tier_cap, mode_cap) if c is not None]
    cap = min(in_force) if in_force else None
    wait = (rules.get("position") or {}).get("wait_hours", 48)
    tranches = []
    for t in th.tranches:
        if t.price_gate is None or price is None:
            price_ok = None
        elif t.action == "buy":
            price_ok = price <= t.price_gate
        else:
            price_ok = price >= t.price_gate
        date_ok = t.not_before is None or today >= t.not_before
        ready = (
            t.status == "planned" and price_ok is not False and t.evidence_met is True and date_ok
        )
        tranches.append(
            {
                **t.model_dump(mode="json"),
                "price_ok": price_ok,
                "date_ok": date_ok,
                "ready": ready,
                "over_cap": (
                    cap is not None
                    and weight is not None
                    and t.action == "buy"
                    and t.size is not None
                    and weight + t.size > cap + 1e-9
                ),
            }
        )
    decisions = [
        {
            "date": d.date.isoformat(),
            "decision": d.decision,
            "price": d.price,
            "earliest_execution": (d.date + timedelta(hours=wait)).isoformat(),
            "waiting": today < d.date + timedelta(hours=wait),
        }
        for d in company.decisions
        if d.decision.split()[0].lower() in ACTIONS_48H
    ]
    days_left = (p.deadline_date - today).days if p and p.deadline_date else None
    return {
        "mode": p.mode if p else "normal",
        "tier": tier,
        "tier_cap": tier_cap,
        "mode_cap": mode_cap,
        "cap": cap,
        "weight": weight,
        "headroom": cap - weight if cap is not None and weight is not None else None,
        "over_cap": cap is not None and weight is not None and weight > cap + 1e-9,
        "target_weight": p.target_weight if p else None,
        "deadline": p.deadline if p else None,
        "deadline_date": p.deadline_date.isoformat() if p and p.deadline_date else None,
        "days_left": days_left,
        "entered": p.entered.isoformat() if p and p.entered else None,
        "notes": p.notes if p else None,
        "tranches": tranches,
        "rule_48h": decisions,
        "wait_hours": wait,
    }


def debates(company: Company, today: date) -> list[dict]:
    return [
        {
            **d.model_dump(mode="json"),
            "past_due": d.status == "open" and d.by_date is not None and today > d.by_date,
        }
        for d in company.thesis.debates
    ]


# ---- checkpoint calendar --------------------------------------------------------------------
ISO = re.compile(r"(\d{4}-\d{2}-\d{2})")


def calendar(
    conn: sqlite3.Connection,
    company: Company,
    rules: dict,
    today: date,
    estimates: dict | None = None,
    wash: dict | None = None,
) -> list[dict]:
    """Prints, events and input expiry dates, soonest first. Past entries are dropped
    except overdue debates and expired inputs."""
    t = company.config.ticker
    out: list[dict] = []

    def add(d, event, kind, source, status=""):
        if d is not None:
            out.append(
                {
                    "date": d if isinstance(d, str) else d.isoformat(),
                    "event": event,
                    "kind": kind,
                    "source": source,
                    "status": status,
                }
            )

    np_ = next_print(conn, t, today)
    if np_:
        add(np_["date"], f"Earnings release ({np_['source']})", "print", np_["basis"], "est")
    for form in ("10-K", "10-Q"):
        nf = next_filing(conn, t, form, today)
        if nf:
            add(nf["date"], f"{form} filing", "print", nf["basis"], "est")
    for c in company.thesis.checkpoints:
        add(c.date, c.event, c.kind, "thesis.yaml")
    for d in company.thesis.debates:
        if d.by_date and d.status == "open":
            add(
                d.by_date,
                f"Debate due: {d.question}",
                "review",
                "thesis.yaml",
                "overdue" if today > d.by_date else "",
            )
    for tw in company.thesis.tripwires:
        m = ISO.search(tw.next_read or "")
        if m:
            add(m.group(1), f"Tripwire read: {tw.text}", "review", "thesis.yaml")
    p = company.thesis.position
    if p and p.deadline_date:
        add(
            p.deadline_date,
            f"{p.mode.title()} mode deadline ({p.deadline or ''})".strip(),
            "review",
            "thesis.yaml",
        )
    for tr in company.thesis.tranches:
        if tr.not_before and tr.status == "planned":
            add(tr.not_before, f"Tranche {tr.id} ({tr.action}) opens", "event", "thesis.yaml")
    if estimates and estimates.get("latest_snapshot"):
        exp = date.fromisoformat(estimates["latest_snapshot"]) + timedelta(
            days=estimates["max_age_days"]
        )
        add(
            exp,
            "Consensus snapshot goes stale: take a new one",
            "input",
            "estimates.yaml",
            "expired" if today > exp else "",
        )
    tenk = next_filing(conn, t, "10-K", today)
    for a in company.adjustments:
        if a.tax_rate is not None and ("est" in (a.provenance or "") or "est" in a.tags):
            add(
                tenk["date"] if tenk else None,
                f"Settle: {a.item} tax rate",
                "input",
                f"adjustments.yaml {a.id}",
                "est",
            )
    if wash:
        if wash.get("last_clean_sale"):
            add(
                wash["last_clean_sale"],
                "Last clean loss sale before the next planned buy",
                "tax",
                "lots.yaml + tranches",
            )
        if wash.get("earliest_clean_sale") and wash["earliest_clean_sale"] > today.isoformat():
            add(
                wash["earliest_clean_sale"],
                "First clean loss sale after the last buy",
                "tax",
                "lots.yaml",
            )
        if wash.get("harvest_by") != wash.get("last_clean_sale"):
            add(
                wash["harvest_by"],
                "Tax-loss harvest deadline (last trade date of the year)",
                "tax",
                "calendar",
            )
    keep = [
        e for e in out if e["date"] >= today.isoformat() or e["status"] in ("overdue", "expired")
    ]
    return sorted(keep, key=lambda e: e["date"])
