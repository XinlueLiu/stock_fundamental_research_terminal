"""Tax layer: open lots, unrealized P/L and wash-sale windows.

Wash-sale rule (IRC section 1091, IRS Publication 550): a loss on a sale is disallowed when
substantially identical stock is bought within 30 days before or after the sale, in any
account you control, including an IRA or Roth IRA. In a taxable account the disallowed loss
moves into the new lot's basis; when the replacement is bought in an IRA or Roth, the loss
is lost for good (Rev. Rul. 2008-5). So a loss sale is clean only if no buy falls in the
61-day window around it.

What this does not track: options and other substantially identical securities, a
spouse's accounts, and dividend reinvestment unless you log each reinvestment as a lot.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta

from terminal.portfolio.models import Account, LotsFile

WINDOW = 30


def _k(splits: list[tuple[date, float]], d: date) -> float:
    k = 1.0
    for eff, ratio in splits:
        if d <= eff:
            k *= ratio
    return k


def open_lots(lf: LotsFile, ticker: str, splits: list[tuple[date, float]]) -> tuple[list, list]:
    """Remaining shares per lot (current share basis) after every sale, and realized
    results per sale. Sales name their lots, or else take the oldest lots in the same
    account first (FIFO)."""
    lots = sorted((x for x in lf.lots if x.ticker == ticker), key=lambda x: (x.date, x.id))
    remaining = {x.id: x.shares * _k(splits, x.date) for x in lots}
    by_id = {x.id: x for x in lots}
    realized = []
    for s in sorted((x for x in lf.sales if x.ticker == ticker), key=lambda x: x.date):
        k = _k(splits, s.date)
        need = s.shares * k
        picks = (
            [(p.lot, p.shares * k) for p in s.lots]
            if s.lots
            else [(x.id, None) for x in lots if x.account == s.account and x.date <= s.date]
        )
        basis = 0.0
        used = []
        for lot_id, want in picks:
            if need <= 1e-9:
                break
            if lot_id not in by_id:
                raise ValueError(f"sale {s.id}: unknown lot {lot_id}")
            take = min(remaining[lot_id], need if want is None else want)
            if take <= 0:
                continue
            lot = by_id[lot_id]
            cps = (lot.cost_per_share + lot.fees / lot.shares) / _k(splits, lot.date)
            basis += take * cps
            remaining[lot_id] -= take
            need -= take
            used.append({"lot": lot_id, "shares": take, "acquired": lot.date.isoformat()})
        if need > 1e-6:
            raise ValueError(f"sale {s.id}: sells {need:.4f} more shares than the lots hold")
        proceeds = s.shares * s.price - s.fees
        realized.append(
            {
                "id": s.id,
                "account": s.account,
                "date": s.date.isoformat(),
                "shares": s.shares * k,
                "price": s.price / k,
                "proceeds": proceeds,
                "basis": basis,
                "gain": proceeds - basis,
                "lots": used,
            }
        )
    rows = [
        {
            "id": x.id,
            "account": x.account,
            "date": x.date.isoformat(),
            "shares": remaining[x.id],
            "cost_per_share": (x.cost_per_share + x.fees / x.shares) / _k(splits, x.date),
        }
        for x in lots
        if remaining[x.id] > 1e-9
    ]
    return rows, realized


def position(
    lf: LotsFile, accounts: list[Account], ticker: str, splits, price: float | None, today: date
) -> dict:
    acct = {a.id: a for a in accounts}
    rows, realized = open_lots(lf, ticker, splits)
    for r in rows:
        a = acct.get(r["account"])
        r["account_type"] = a.type if a else "unknown"
        r["cost"] = r["shares"] * r["cost_per_share"]
        r["value"] = r["shares"] * price if price is not None else None
        r["pl"] = r["value"] - r["cost"] if r["value"] is not None else None
        r["pl_pct"] = r["pl"] / r["cost"] if r["pl"] is not None and r["cost"] else None
        held = (today - date.fromisoformat(r["date"])).days
        r["term"] = "long" if held > 365 else "short"
        r["long_term_on"] = (date.fromisoformat(r["date"]) + timedelta(days=366)).isoformat()
    shares = sum(r["shares"] for r in rows)
    cost = sum(r["cost"] for r in rows)
    value = shares * price if price is not None else None
    taxable_loss = [r for r in rows if r["account_type"] == "taxable" and (r["pl"] or 0) < 0]
    return {
        "ticker": ticker,
        "price": price,
        "shares": shares,
        "cost": cost,
        "value": value,
        "pl": value - cost if value is not None else None,
        "pl_pct": (value - cost) / cost if value is not None and cost else None,
        "lots": rows,
        "realized": realized,
        "harvestable_loss": sum(r["pl"] for r in taxable_loss),
        "unknown_accounts": sorted({r["account"] for r in rows if r["account"] not in acct}),
    }


def wash_sale(
    lf: LotsFile,
    accounts: list[Account],
    ticker: str,
    splits,
    planned_buys: list[date],
    today: date,
) -> dict:
    """The window in which a loss sale is clean, and past loss sales that were not."""
    acct = {a.id: a for a in accounts}
    buys = sorted(x.date for x in lf.lots if x.ticker == ticker)
    past = [d for d in buys if d <= today]
    last_buy = past[-1] if past else None
    future = sorted([d for d in buys if d > today] + [d for d in planned_buys if d > today])
    next_buy = future[0] if future else None
    earliest = last_buy + timedelta(days=WINDOW + 1) if last_buy else None
    latest = next_buy - timedelta(days=WINDOW + 1) if next_buy else None
    year_end = date(today.year, 12, 31)
    harvest_by = min(d for d in (latest, year_end) if d is not None)
    start = max(today, earliest) if earliest else today
    _, realized = open_lots(lf, ticker, splits)
    flagged = []
    for s in realized:
        if (
            s["gain"] >= 0
            or acct.get(s["account"], Account(id="?", type="taxable")).type != "taxable"
        ):
            continue
        d = date.fromisoformat(s["date"])
        sold_lots = {u["lot"] for u in s["lots"]}
        hits = [
            x
            for x in lf.lots
            if x.ticker == ticker and x.id not in sold_lots and abs((x.date - d).days) <= WINDOW
        ]
        if hits:
            flagged.append(
                {
                    "sale": s["id"],
                    "date": s["date"],
                    "loss": s["gain"],
                    "replacements": [
                        {
                            "lot": x.id,
                            "date": x.date.isoformat(),
                            "account": x.account,
                            "permanent": acct.get(x.account) is not None
                            and not acct[x.account].taxable,
                        }
                        for x in hits
                    ],
                }
            )
    return {
        "last_buy": last_buy.isoformat() if last_buy else None,
        "next_planned_buy": next_buy.isoformat() if next_buy else None,
        "earliest_clean_sale": earliest.isoformat() if earliest else None,
        "last_clean_sale": latest.isoformat() if latest else None,
        "harvest_by": harvest_by.isoformat(),
        "clean_today": (earliest is None or today >= earliest)
        and (latest is None or today <= latest),
        "window_open": start <= harvest_by,
        "window": [start.isoformat(), harvest_by.isoformat()] if start <= harvest_by else None,
        "wash_sales": flagged,
        "note": "Buys in every account count, Roth included; 30 days each side of the sale.",
    }


def by_account(rows: list[dict]) -> dict:
    out: dict = defaultdict(lambda: {"shares": 0.0, "cost": 0.0, "value": 0.0})
    for r in rows:
        a = out[r["account"]]
        a["shares"] += r["shares"]
        a["cost"] += r["cost"]
        a["value"] += r["value"] or 0.0
    return dict(out)
