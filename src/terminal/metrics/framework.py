"""Phase 3 analytics: owner EPS, quality gates, spread rule, buyback analytics and the
trend tripwire. Rules and thresholds come from config/framework.yaml; company judgment
(one-offs, consensus snapshots) from the company files. Every result keeps its inputs so
the dashboard and the check report can show where a number came from.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import yaml

from terminal.company import Company
from terminal.metrics import basis as basis_mod
from terminal.metrics.series import Store, ttm

CONSENSUS_EPS = "consensus_eps_diluted"  # manual_kpis metric for a quarter or FY estimate


def load_framework(path: Path) -> dict:
    if not path.is_file():
        raise FileNotFoundError(f"{path} not found (framework rules)")
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def _latest(points):
    pts = [p for p in points if p.value is not None]
    return pts[-1] if pts else None


def _div(a, b):
    return None if a is None or b in (None, 0) else a / b


def _fy_span(conn: sqlite3.Connection, ticker: str, year: int):
    r = conn.execute(
        """SELECT start, "end" FROM periods
           WHERE ticker=? AND fiscal_period=? AND period_type='FY'""",
        (ticker, f"{year}FY"),
    ).fetchone()
    if not r:
        return None
    return date.fromisoformat(r[0]), date.fromisoformat(r[1])


# ---- owner EPS ---------------------------------------------------------------------------
@dataclass
class OwnerQuarter:
    fiscal_period: str
    eps: float | None  # GAAP diluted EPS (filed) or the consensus estimate
    one_offs: float  # after-tax one-offs per share removed (positive = removed a gain)
    owner_eps: float | None
    status: str  # filed | est
    source: str
    note: str = ""
    # Nov 14 definition, SBC part: after-tax SBC per share at the quarter's own effective
    # tax rate; None for estimated quarters (no SBC estimate is made)
    tax_rate: float | None = None
    sbc_after_tax_ps: float | None = None
    owner_eps_sbc: float | None = None  # SBC deducted twice: reference only (decision 100)
    owner_eps_full: float | None = None  # plus after-tax amortization (Nov 14 definition)


@dataclass
class OwnerYear:
    year: int
    quarters: list[OwnerQuarter]
    reported_eps: float | None
    owner_eps: float | None
    missing: list[str] = field(default_factory=list)
    owner_eps_sbc: float | None = None  # sum of quarters; None while a quarter has no SBC
    owner_eps_full: float | None = None  # sum of quarters; None while one has no amortization
    basis: str = "as_first_filed"  # basis of the quarters summed (mixed if they differ)

    @property
    def estimated(self) -> bool:
        return any(q.status == "est" for q in self.quarters)


def _manual(conn, ticker, metric, period):
    return conn.execute(
        """SELECT value, status, source_class, source, source_date FROM manual_inputs
           WHERE ticker=? AND metric=? AND fiscal_period=? ORDER BY source_date DESC""",
        (ticker, metric, period),
    ).fetchone()


def owner_eps_year(conn: sqlite3.Connection, company: Company, year: int) -> OwnerYear:
    """Fiscal-year owner EPS on convention (a): the sum of quarterly values. Quarters not yet
    filed use the latest consensus EPS snapshot from manual_kpis [C, est], minus the
    after-tax one-offs logged for that quarter, on the last filed diluted share count
    [cf]. Without a snapshot the year stays open (None) and says which quarter is missing.
    """
    t = company.config.ticker
    store = Store(conn, t)
    eps = {p.fiscal_period: p for p in store.series("eps_diluted")}
    own = {p.fiscal_period: p for p in store.series("owner_eps")}
    sbc_ps = {p.fiscal_period: p.value for p in store.series("sbc_after_tax_per_share")}
    rate = {p.fiscal_period: p.value for p in store.series("tax_rate")}
    own_sbc = {p.fiscal_period: p.value for p in store.series("owner_eps_sbc")}
    own_full = {p.fiscal_period: p.value for p in store.series("owner_eps_full")}
    shares = _latest(store.series("diluted_shares"))
    qs: list[OwnerQuarter] = []
    missing = []
    for fp in _parts(year, store.cadence):
        if fp in own and own[fp].value is not None:
            e = eps[fp].value
            qs.append(
                OwnerQuarter(
                    fp,
                    e,
                    e - own[fp].value,
                    own[fp].value,
                    "filed",
                    own[fp].formula or "",
                    tax_rate=rate.get(fp),
                    sbc_after_tax_ps=sbc_ps.get(fp),
                    owner_eps_sbc=own_sbc.get(fp),
                    owner_eps_full=own_full.get(fp),
                )
            )
            continue
        snap = _manual(conn, t, CONSENSUS_EPS, fp)
        if snap is None:
            missing.append(fp)
            continue
        adjs = [a for a in company.adjustments if a.period in _quarters_of(fp)]
        per_share = 0.0
        notes = []
        for a in adjs:
            e = a.owner_effect_usd()
            if e is not None and shares is not None:
                per_share += e / shares.value
                notes.append(
                    f"{a.id} {e / 1e6:,.0f}M after tax / {shares.value / 1e6:,.0f}M sh [cf]"
                )
        qs.append(
            OwnerQuarter(
                fp,
                snap["value"],
                per_share,
                snap["value"] - per_share,
                "est",
                f"[{snap['status']}, {snap['source_class']}] {snap['source']} "
                f"({snap['source_date']})",
                "; ".join(notes),
            )
        )
    if missing:
        return OwnerYear(year, qs, None, None, missing, basis=_year_basis(own, year))
    return OwnerYear(
        year,
        qs,
        sum(q.eps for q in qs),
        sum(q.owner_eps for q in qs),
        owner_eps_sbc=sum(q.owner_eps_sbc for q in qs)
        if all(q.owner_eps_sbc is not None for q in qs)
        else None,
        owner_eps_full=sum(q.owner_eps_full for q in qs)
        if qs and all(q.owner_eps_full is not None for q in qs)
        else None,
        basis=_year_basis(own, year),
    )


def _parts(year: int, cadence: str) -> list[str]:
    """The interim periods a fiscal year sums: four quarters, or two halves for a half-year
    filer (decision 215)."""
    if cadence == "H":
        return [f"{year}H1", f"{year}H2"]
    return [f"{year}Q{i}" for i in range(1, 5)]


def _quarters_of(fp: str) -> list[str]:
    """The quarter labels inside an interim period: itself, or a half's two quarters
    (one-offs are logged by quarter, also for a half-year filer)."""
    if fp[4] == "H":
        h = int(fp[5])
        return [f"{fp[:4]}Q{2 * h - 1}", f"{fp[:4]}Q{2 * h}"]
    return [fp]


def _year_basis(own: dict, year: int) -> str:
    """The basis of the quarters a fiscal year sums. Quarters not yet filed (estimated
    from consensus) do not decide it; a year with no filed quarter stays as first filed."""
    seen = {own[fp].basis for fp in _parts(year, "H" if f"{year}H1" in own else "Q") if fp in own}
    if not seen:
        return "as_first_filed"
    return next(iter(seen)) if len(seen) == 1 else "mixed"


# ---- quality gates ----------------------------------------------------------------------
@dataclass
class Gate:
    id: str
    label: str
    value: float | None
    threshold: float | None
    comparison: str  # "<=" | ">=" | ""
    status: str  # pass | fail | report | n/a
    basis: str
    detail: str = ""


def _gate(gid, label, value, threshold, cmp, basis, detail="") -> Gate:
    if value is None:
        return Gate(gid, label, None, threshold, cmp, "n/a", basis, detail)
    if threshold is None:
        return Gate(gid, label, value, None, "", "report", basis, detail)
    ok = value <= threshold if cmp == "<=" else value >= threshold
    return Gate(gid, label, value, threshold, cmp, "pass" if ok else "fail", basis, detail)


def ttm_at(store: Store, metric: str, view: str, fp: str | None = None):
    pts = ttm(store, metric, view)
    if fp is None:
        return _latest(pts)
    return next((p for p in pts if p.fiscal_period == fp), None)


def quality_gates(
    conn: sqlite3.Connection,
    company: Company,
    rules: dict,
    price: float | None = None,
) -> list[Gate]:
    g = rules.get("quality_gates", {})
    t = company.config.ticker
    store = Store(conn, t)
    fcf = ttm_at(store, "fcf", "clean")
    fp = fcf.fiscal_period if fcf else None
    sbc = ttm_at(store, "sbc", "reported", fp)
    oni = ttm_at(store, "owner_net_income", "reported", fp)
    ni = ttm_at(store, "net_income", "reported", fp)
    fcf_rep = ttm_at(store, "fcf", "reported", fp)
    oi = ttm_at(store, "operating_income", "reported", fp)
    bb = ttm_at(store, "buybacks", "reported", fp)
    owner_eps = ttm_at(store, "owner_eps", "reported", fp)
    nc = next((p for p in store.series("net_cash") if p.fiscal_period == fp), None)
    v = lambda p: None if p is None else p.value  # noqa: E731
    basis = f"TTM to {fp}" if fp else "no TTM data"
    out = [
        _gate(
            "sbc_pct_fcf",
            "SBC as % of FCF",
            _div(v(sbc), v(fcf)) if (v(fcf) or 0) > 0 else None,
            g.get("sbc_pct_fcf_max"),
            "<=",
            basis + ", clean FCF",
        ),
        _gate(
            "fcf_to_net_income",
            "FCF / net income",
            _div(v(fcf), v(oni)) if (v(oni) or 0) > 0 else None,
            g.get("fcf_to_net_income_min"),
            ">=",
            basis + ", clean FCF / owner net income",
            "as reported (fee in both): "
            + (f"{v(fcf_rep) / v(ni):.2f}x" if v(fcf_rep) is not None and v(ni) else "—"),
        ),
    ]
    # Return on capital (framework Phase 1, moat evidence), report only: TTM operating
    # income after tax at the TTM effective rate, over debt + equity - cash at quarter end.
    tax = ttm_at(store, "income_tax", "reported", fp)
    pre = ttm_at(store, "pretax_income", "reported", fp)
    eq = next((p for p in store.series("stockholders_equity") if p.fiscal_period == fp), None)
    td = next((p for p in store.series("total_debt") if p.fiscal_period == fp), None)
    cash = next((p for p in store.series("cash") if p.fiscal_period == fp), None)
    roc, rdetail = None, "needs TTM operating income, tax, equity, debt and cash"
    if None not in (v(oi), v(tax), v(pre), v(eq), v(td), v(cash)) and v(pre) > 0:
        rate = v(tax) / v(pre)
        cap = v(td) + v(eq) - v(cash)
        if cap > 0:
            roc = v(oi) * (1 - rate) / cap
            rdetail = (
                f"{v(oi) / 1e9:.2f}B x (1 - {rate:.1%}) / ({v(td) / 1e9:.2f}B debt + "
                f"{v(eq) / 1e9:.2f}B equity - {v(cash) / 1e9:.2f}B cash) [derived]"
            )
    out.append(
        _gate(
            "return_on_capital",
            "Return on capital",
            roc,
            g.get("return_on_capital_min"),
            ">=",
            basis + ", operating income after tax / invested capital",
            rdetail,
        )
    )
    # Liquidity screen (framework Phase 1): average daily value traded on the listing.
    liq = liquidity(conn, t, g.get("liquidity_sessions", 63))
    out.append(
        _gate(
            "liquidity",
            "Average daily value traded",
            liq["value"],
            g.get("liquidity_min_usd"),
            ">=",
            liq["basis"],
        )
    )
    if "pe_to_forward_growth_max" not in g:  # replaced by the Nov 14 gate (valuation)
        return out + _tail_gates(g, store, fp, basis, nc, oi, bb, fcf, v)
    # P/E at most N x forward growth: P/E on TTM owner EPS; growth = consensus next FY EPS
    # over the current FY owner EPS, in percent.
    pe = _div(price, v(owner_eps)) if price and (v(owner_eps) or 0) > 0 else None
    growth, gdetail = None, ""
    if fp:
        y = int(fp[:4])
        cur = owner_eps_year(conn, company, y)
        nxt = _manual(conn, t, CONSENSUS_EPS, f"{y + 1}FY")
        acq = company.config.bases.acquisitions if company.config.bases else []
        cur_span = _fy_span(conn, t, y)
        next_span = _fy_span(conn, t, y + 1)
        if next_span is None and cur_span:
            next_span = (
                cur_span[0].replace(year=cur_span[0].year + 1),
                cur_span[1].replace(year=cur_span[1].year + 1),
            )
        cur_fp = basis_mod.footprint_for(acq, *cur_span) if cur_span else {}
        next_fp = basis_mod.footprint_for(acq, *next_span) if next_span else {}
        next_basis = basis_mod.period_basis(company.config.bases, f"{y + 1}FY")
        if cur.basis != next_basis:
            gdetail = f"not computed across a restatement ({cur.basis} to {next_basis})"
        elif cur_fp != next_fp:
            gdetail = "not computed across an acquisition (different footprint)"
        elif cur.owner_eps and nxt and cur.owner_eps > 0:
            growth = (nxt["value"] / cur.owner_eps - 1) * 100
            gdetail = (
                f"P/E {pe:.1f}x; FY{y + 1} consensus {nxt['value']:.2f} vs FY{y} owner "
                f"{cur.owner_eps:.2f} = {growth:.1f}% growth"
                if pe
                else ""
            )
        else:
            missing = (f"consensus EPS for {', '.join(cur.missing)}" if cur.missing else "") or (
                "" if nxt else f"{CONSENSUS_EPS} for {y + 1}FY in manual_kpis.yaml"
            )
            gdetail = f"needs {missing}" if missing else ""
        if price is None:
            gdetail = "needs a price"
    out.append(
        _gate(
            "pe_to_forward_growth",
            "P/E / forward EPS growth (%)",
            _div(pe, growth) if pe and growth and growth > 0 else None,
            g.get("pe_to_forward_growth_max"),
            "<=",
            "TTM owner EPS; consensus next FY",
            gdetail,
        )
    )
    return out + _tail_gates(g, store, fp, basis, nc, oi, bb, fcf, v)


def liquidity(conn: sqlite3.Connection, ticker: str, sessions: int = 63) -> dict:
    """Average daily value traded over the last `sessions` sessions: mean of close x volume.
    Raw close x raw volume equals the split-adjusted product, so no adjustment is needed."""
    from terminal.prices.store import load_bars

    bars = [b for b in load_bars(conn, ticker) if b.volume][-sessions:]
    if not bars:
        return {"value": None, "basis": "needs daily volume: run terminal prices"}
    val = sum(b.close * b.volume for b in bars) / len(bars)
    return {
        "value": val,
        "basis": f"mean of close x volume, {len(bars)} sessions to {bars[-1].date} (Tiingo)",
    }


def _tail_gates(g, store, fp, basis, nc, oi, bb, fcf, v) -> list[Gate]:
    out = []
    out.append(
        _gate(
            "net_debt_to_operating_income",
            "Net debt / operating income",
            _div(-v(nc), v(oi)) if v(nc) is not None and (v(oi) or 0) > 0 else None,
            g.get("net_debt_to_operating_income_max"),
            "<=",
            basis,
            "negative means net cash",
        )
    )
    out.append(
        _gate(
            "buybacks_pct_fcf",
            "Buybacks as % of FCF",
            _div(v(bb), v(fcf)) if (v(fcf) or 0) > 0 else None,
            g.get("buybacks_pct_fcf_max"),
            "<=",
            basis + ", clean FCF",
        )
    )
    return out


# ---- spread rule -------------------------------------------------------------------------
def spread_rule(history: list[dict], company: Company, rules: dict) -> dict:
    """Real FCF yield minus the 10-year Treasury, in percentage points, from the clean
    point-in-time history (valuation.history(clean=True))."""
    pts = [
        (h["date"], h["sbc_adj_fcf_yield_minus_10y"] * 100)
        for h in history
        if h.get("sbc_adj_fcf_yield_minus_10y") is not None
    ]
    tiers = (rules.get("spread_rule") or {}).get("tiers") or {}
    lines = tiers.get(company.config.tier) or {}
    out = {
        "series": pts,
        "entry": lines.get("entry"),
        "add": lines.get("add"),
        "tier": company.config.tier,
        "current": pts[-1][1] if pts else None,
        "date": pts[-1][0] if pts else None,
        "average": sum(v for _, v in pts) / len(pts) if pts else None,
        "since": pts[0][0] if pts else None,
    }
    cur, e, a = out["current"], out["entry"], out["add"]
    if cur is None:
        out["status"] = "no data"
    elif e is None:
        out["status"] = f"no lines for tier {company.config.tier}"
    elif a is not None and cur >= a:
        out["status"] = "at or above the add line"
    elif cur >= e:
        out["status"] = "at or above the entry line"
    else:
        out["status"] = "below the entry line"
    return out


# ---- buybacks ----------------------------------------------------------------------------
def buybacks(conn: sqlite3.Connection, ticker: str) -> list[dict]:
    store = Store(conn, ticker)

    def by(metric, view="reported"):
        return {p.fiscal_period: p.value for p in store.series(metric, view)}

    dollars, sh = by("buybacks"), by("buyback_shares")
    fcf, fcf_c, dil = by("fcf"), by("fcf", "clean"), by("diluted_shares")
    shares_pts = store.series("diluted_shares")
    fps = [p.fiscal_period for p in shares_pts]
    keys = {p.fiscal_period: p.key for p in shares_pts}
    out = []
    for i, fp in enumerate(fps):
        d, n = dollars.get(fp), sh.get(fp)
        prev = dil.get(fps[i - 4]) if i >= 4 else None
        yoy_ok = i >= 4 and basis_mod.comparable(keys[fp], keys[fps[i - 4]])
        out.append(
            {
                "period": fp,
                "dollars": d,
                "shares_repurchased": n,
                "avg_price": _div(d, n) if d and n else None,
                "pct_fcf": _div(d, fcf.get(fp)) if (fcf.get(fp) or 0) > 0 else None,
                "pct_fcf_clean": _div(d, fcf_c.get(fp)) if (fcf_c.get(fp) or 0) > 0 else None,
                "diluted_shares": dil.get(fp),
                "diluted_shares_yoy": (
                    (dil[fp] / prev - 1) if yoy_ok and prev and dil.get(fp) else None
                ),
            }
        )
    return out


# ---- trend tripwire A --------------------------------------------------------------------
def trend_tripwire(conn: sqlite3.Connection, ticker: str, rules: dict) -> dict:
    cfg = rules.get("trend_tripwire") or {}
    metric, n, need = (
        cfg.get("metric", "revenue"),
        cfg.get("quarters", 3),
        cfg.get("min_total_points", 5.0),
    )
    store = Store(conn, ticker)
    pts = [p for p in store.series(metric) if p.value is not None]
    yoy = [
        (b.fiscal_period, (b.value / a.value - 1) * 100)
        for a, b in zip(pts, pts[store.per_year :], strict=False)
        if a.value > 0 and basis_mod.comparable(a.key, b.key)
    ]
    window = yoy[-(n + 1) :]
    if len(window) < n + 1:
        return {"metric": metric, "readings": window, "status": "not enough quarters"}
    decel = all(b[1] < a[1] for a, b in zip(window, window[1:], strict=False))
    total = window[0][1] - window[-1][1]
    met = decel and total >= need
    return {
        "metric": metric,
        "readings": window,
        "decelerating": decel,
        "total_points": total,
        "threshold": need,
        "quarters": n,
        "status": "met" if met else "not met",
    }


def latest_quarter(conn: sqlite3.Connection, ticker: str) -> str | None:
    p = _latest(Store(conn, ticker).series("revenue"))
    return p.fiscal_period if p else None
