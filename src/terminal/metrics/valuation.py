"""Valuation snapshot and historical multiples, point in time.

On any date, the fundamentals used are those of the latest quarter whose filing was public
on that date (periods.filed), so a historical multiple never uses numbers filed later.
Prices are split-adjusted to the current share basis, and share counts are on the same
basis, so market cap = adjusted close x cover-page shares.
"""

from __future__ import annotations

import bisect
import sqlite3
from dataclasses import dataclass, field
from datetime import date

from terminal.metrics import basis
from terminal.metrics.series import Store, ttm
from terminal.prices.store import adjusted, load_treasury

TTM_METRICS = [
    "revenue",
    "operating_income",
    "net_income",
    "ebitda",
    "fcf",
    "fcf_ex_sbc",
    "sbc",
    "eps_diluted",
    "buybacks",
]
INSTANTS = ["cash", "total_debt", "net_cash", "stockholders_equity", "shares_outstanding"]


@dataclass
class QuarterBasis:
    fiscal_period: str
    filed: date
    values: dict[str, float | None] = field(default_factory=dict)
    key: tuple | None = None  # comparability key (metrics/basis.py)
    mixed_ttm: bool = False  # a TTM input sums quarters on two bases (decision 215)
    # metrics whose `<m>_yoy_q` compares across a restatement or acquisition: shown as
    # reported and marked on Overview, as on the Financials charts (decision 243)
    yoy_crossed: set[str] = field(default_factory=set)


def quarter_bases(
    conn: sqlite3.Connection, ticker: str, clean: bool | str = False
) -> list[QuarterBasis]:
    """`clean` is True/False (clean / reported), or a stored view name such as `x:<id>`."""
    view = clean if isinstance(clean, str) else ("clean" if clean else "reported")
    store = Store(conn, ticker)
    keys = basis.period_keys(conn, ticker)
    n = store.per_year  # quarters, or halves for a half-year filer (decision 215)
    filed = {
        r["fiscal_period"]: date.fromisoformat(r["filed"])
        for r in conn.execute(
            "SELECT fiscal_period, filed FROM periods WHERE ticker=? AND period_type=? "
            "AND filed IS NOT NULL",
            (ticker, store.cadence),
        )
    }
    out: dict[str, QuarterBasis] = {
        fp: QuarterBasis(fp, f, key=keys.get(fp)) for fp, f in filed.items()
    }
    for m in TTM_METRICS:
        for p in ttm(store, m, view):
            if p.fiscal_period in out:
                out[p.fiscal_period].values[f"ttm_{m}"] = p.value
                if p.value is not None and p.basis == "mixed":
                    out[p.fiscal_period].mixed_ttm = True
    for m in INSTANTS + ["revenue", "net_income"]:
        for p in store.series(m, view):
            if p.fiscal_period in out:
                out[p.fiscal_period].values[m] = p.value
    for m in ("revenue", "net_income"):
        pts = store.series(m, view)
        for i, p in enumerate(pts):
            if (
                p.fiscal_period in out
                and i >= n
                and pts[i - n].value
                and p.value is not None
                and pts[i - n].value > 0
            ):
                out[p.fiscal_period].values[f"{m}_yoy_q"] = p.value / pts[i - n].value - 1
                if not basis.comparable(p.key, pts[i - n].key):
                    out[p.fiscal_period].yoy_crossed.add(m)
    return sorted(out.values(), key=lambda b: b.filed)


def _div(a, b):
    return None if a is None or b in (None, 0) else a / b


def multiples(price: float, b: dict[str, float | None], treasury: float | None) -> dict:
    sh = b.get("shares_outstanding")
    mcap = price * sh if sh else None
    debt, cash = b.get("total_debt"), b.get("cash")
    ev = None if mcap is None or debt is None or cash is None else mcap + debt - cash
    out = {
        "price": price,
        "market_cap": mcap,
        "enterprise_value": ev,
        "pe_ttm": _div(price, b.get("ttm_eps_diluted"))
        if (b.get("ttm_eps_diluted") or 0) > 0
        else None,
        "ps_ttm": _div(mcap, b.get("ttm_revenue")),
        "ev_ebitda_ttm": _div(ev, b.get("ttm_ebitda")) if (b.get("ttm_ebitda") or 0) > 0 else None,
        "pb": _div(mcap, b.get("stockholders_equity")),
        "p_fcf_ttm": _div(mcap, b.get("ttm_fcf")) if (b.get("ttm_fcf") or 0) > 0 else None,
        "fcf_yield": _div(b.get("ttm_fcf"), mcap),
        "sbc_adj_fcf_yield": _div(b.get("ttm_fcf_ex_sbc"), mcap),
        "sbc_pct_fcf": _div(b.get("ttm_sbc"), b.get("ttm_fcf")),
        "net_margin": _div(b.get("ttm_net_income"), b.get("ttm_revenue")),
        "operating_margin": _div(b.get("ttm_operating_income"), b.get("ttm_revenue")),
        "revenue_yoy_q": b.get("revenue_yoy_q"),
        "earnings_yoy_q": b.get("net_income_yoy_q"),
        "cash": cash,
        "total_debt": debt,
        "net_cash": b.get("net_cash"),
        "treasury_10y": None if treasury is None else treasury / 100,
    }
    y, t = out["sbc_adj_fcf_yield"], out["treasury_10y"]
    out["sbc_adj_fcf_yield_minus_10y"] = None if y is None or t is None else y - t
    return out


def _asof(items: list[tuple[date, object]], d: date):
    keys = [k for k, _ in items]
    i = bisect.bisect_right(keys, d) - 1
    return items[i][1] if i >= 0 else None


def snapshot(
    conn: sqlite3.Connection, ticker: str, clean: bool = False, on: date | None = None
) -> dict | None:
    prices = adjusted(conn, ticker)
    if not prices:
        return None
    bases = quarter_bases(conn, ticker, clean)
    tre = load_treasury(conn)
    d = on or prices[-1][0]
    price = _asof(prices, d)
    basis = _asof([(b.filed, b) for b in bases], d)
    if price is None or basis is None:
        return None
    out = multiples(price, basis.values, _asof(tre, d))
    out["date"] = d
    out["basis_quarter"] = basis.fiscal_period
    out["basis_filed"] = basis.filed
    out["ttm_mixed"] = basis.mixed_ttm
    out["revenue_yoy_q_x"] = "revenue" in basis.yoy_crossed
    out["earnings_yoy_q_x"] = "net_income" in basis.yoy_crossed
    return out


def history(
    conn: sqlite3.Connection, ticker: str, clean: bool = False, start: date | None = None
) -> list[dict]:
    """Daily point-in-time multiples over the price history, from `start` when given."""
    prices = adjusted(conn, ticker)
    bases = [(b.filed, b) for b in quarter_bases(conn, ticker, clean)]
    tre = load_treasury(conn)
    out = []
    for d, px in prices:
        b = _asof(bases, d)
        if b is None or (start and d < start):
            continue
        m = multiples(px, b.values, _asof(tre, d))
        m["date"] = d
        m["basis_quarter"] = b.fiscal_period
        out.append(m)
    return out


def qualtrim_reconciliation(conn: sqlite3.Connection, ticker: str) -> dict:
    """TTM FCF ex-SBC per share at the latest quarter, both conventions, both views."""
    store = Store(conn, ticker)
    out = {}
    for view in ("reported", "clean"):
        for conv in ("a", "b"):
            pts = ttm(store, "fcf_ex_sbc_per_share", view, conv)
            last = next((p for p in reversed(pts) if p.value is not None), None)
            out[(view, conv)] = (last.fiscal_period, last.value) if last else (None, None)
    return out
