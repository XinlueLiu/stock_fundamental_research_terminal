"""Technical map (framework 7.3): a supplement that times adds inside the fundamentally set
buy zone. It never triggers a sale and never moves the zone.

Input: daily OHLCV from the price provider (Tiingo), split-adjusted here with the
company.yaml splits (prices divided, volume multiplied by the same factor). Every value is
[derived] from those bars; formulas are in the docstrings. The buy zone comes from the
Phase 4 engine (15% entry prices of the base case) and the thesis tranches, never from
anything computed here.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from terminal.prices.provider import Bar

RANGES = ("1M", "6M", "1Y", "2Y", "3Y", "5Y")
RANGE_MONTHS = {"1M": 1, "6M": 6, "1Y": 12, "2Y": 24, "3Y": 36, "5Y": 60}

STATEMENT = (
    "Technicals are a supplement only (framework 7.3). Fundamentals set the buy zone; "
    "technicals may time adds inside it. A break of support is not a sell signal; nothing "
    "above the zone triggers an add; technicals never move the zone."
)

DEFAULTS = {
    "moving_averages": [20, 50, 100, 200],
    "rsi": 14,
    "macd": [12, 26, 9],
    "atr": 14,
    "gap_min": 0.02,
    "pivot_bars": {"1M": 2, "6M": 3, "1Y": 5, "2Y": 7, "3Y": 8, "5Y": 10},
    "level_tolerance_atr": 0.5,
    "levels_each_side": 4,
    "profile_bins": 24,
    "zone_lookback_days": 365,
    "drawdowns": 5,
    "earnings_follow_sessions": 20,
    "earnings_recovery_sessions": 60,
}


@dataclass(frozen=True)
class Row:
    date: date
    open: float
    high: float
    low: float
    close: float
    volume: float | None


# ---- split adjustment -----------------------------------------------------------------------
def adjusted_ohlcv(bars: list[Bar], splits: list[tuple[date, float]]) -> list[Row]:
    """Same rule as prices.provider.adjusted_closes: a bar on or before a split's effective
    date is on the old basis and is divided by the ratio; volume is multiplied by it. A
    missing open/high/low falls back to the close (it never happens with Tiingo)."""
    out = []
    for b in sorted(bars, key=lambda b: b.date):
        f = 1.0
        for eff, ratio in splits:
            if b.date <= eff:
                f *= ratio
        c = b.close / f
        o = b.open / f if b.open is not None else c
        hi = b.high / f if b.high is not None else max(o, c)
        lo = b.low / f if b.low is not None else min(o, c)
        v = b.volume * f if b.volume is not None else None
        out.append(Row(b.date, o, hi, lo, c, v))
    return out


# ---- indicators -----------------------------------------------------------------------------
def sma(xs: list[float], n: int) -> list[float | None]:
    """Simple moving average of the last n values (None until n values exist)."""
    out: list[float | None] = [None] * len(xs)
    s = 0.0
    for i, x in enumerate(xs):
        s += x
        if i >= n:
            s -= xs[i - n]
        if i >= n - 1:
            out[i] = s / n
    return out


def ema(xs: list[float | None], n: int) -> list[float | None]:
    """Exponential moving average, alpha = 2/(n+1), seeded with the SMA of the first n
    available values. Leading None values are skipped."""
    out: list[float | None] = [None] * len(xs)
    start = next((i for i, x in enumerate(xs) if x is not None), None)
    if start is None or len(xs) - start < n:
        return out
    a = 2 / (n + 1)
    prev = sum(xs[start : start + n]) / n  # type: ignore[arg-type]
    out[start + n - 1] = prev
    for i in range(start + n, len(xs)):
        prev = a * xs[i] + (1 - a) * prev  # type: ignore[operator]
        out[i] = prev
    return out


def rsi(closes: list[float], n: int = 14) -> list[float | None]:
    """Wilder's RSI: average gain and loss over n days (first value a simple mean, then
    avg = (prev*(n-1) + today)/n); RSI = 100 - 100/(1 + gain/loss); 100 when no losses."""
    out: list[float | None] = [None] * len(closes)
    if len(closes) <= n:
        return out
    ch = [closes[i] - closes[i - 1] for i in range(1, len(closes))]
    g = sum(max(c, 0) for c in ch[:n]) / n
    lo = sum(max(-c, 0) for c in ch[:n]) / n

    def val(g, lo):
        return 100.0 if lo == 0 else 100 - 100 / (1 + g / lo)

    out[n] = val(g, lo)
    for i in range(n, len(ch)):
        g = (g * (n - 1) + max(ch[i], 0)) / n
        lo = (lo * (n - 1) + max(-ch[i], 0)) / n
        out[i + 1] = val(g, lo)
    return out


def macd(closes: list[float], fast=12, slow=26, signal=9):
    """MACD = EMA(fast) - EMA(slow); signal = EMA(signal) of MACD; histogram = MACD - signal."""
    ef, es = ema(closes, fast), ema(closes, slow)
    line = [f - s if f is not None and s is not None else None for f, s in zip(ef, es, strict=True)]
    sig = ema(line, signal)
    hist = [
        m - s if m is not None and s is not None else None for m, s in zip(line, sig, strict=True)
    ]
    return line, sig, hist


def atr(rows: list[Row], n: int = 14) -> list[float | None]:
    """Wilder's average true range. True range = max(high - low, |high - prior close|,
    |low - prior close|); first ATR is the mean of the first n true ranges."""
    out: list[float | None] = [None] * len(rows)
    tr = [
        max(r.high - r.low, abs(r.high - p.close), abs(r.low - p.close))
        for p, r in zip(rows, rows[1:], strict=False)
    ]
    if len(tr) < n:
        return out
    a = sum(tr[:n]) / n
    out[n] = a
    for i in range(n, len(tr)):
        a = (a * (n - 1) + tr[i]) / n
        out[i + 1] = a
    return out


# ---- gaps, pivots, levels, volume profile ----------------------------------------------------
def gaps(rows: list[Row], min_pct: float) -> list[dict]:
    """A gap is a session whose range does not overlap the prior session's: up when
    low > prior high, down when high < prior low. Size = gap / prior close. Filled when a
    later session trades back to the prior high (up) or prior low (down)."""
    out = []
    for i in range(1, len(rows)):
        p, r = rows[i - 1], rows[i]
        if r.low > p.high:
            kind, edge, size = "up", p.high, (r.low - p.high) / p.close
        elif r.high < p.low:
            kind, edge, size = "down", p.low, (p.low - r.high) / p.close
        else:
            continue
        if size < min_pct:
            continue
        filled = None
        for x in rows[i + 1 :]:
            if (kind == "up" and x.low <= edge) or (kind == "down" and x.high >= edge):
                filled = x.date
                break
        out.append(
            {
                "date": r.date,
                "kind": kind,
                "size": size,
                "from": p.close,
                "edge": edge,
                "open": r.open,
                "filled": filled,
            }
        )
    return out


def pivots(rows: list[Row], k: int) -> list[tuple[str, date, float]]:
    """Swing highs and lows: a high (low) that is the highest (lowest) of the k sessions on
    each side. The last k sessions cannot be confirmed yet and are left out."""
    out = []
    for i in range(k, len(rows) - k):
        win = rows[i - k : i + k + 1]
        if rows[i].high == max(x.high for x in win):
            out.append(("high", rows[i].date, rows[i].high))
        if rows[i].low == min(x.low for x in win):
            out.append(("low", rows[i].date, rows[i].low))
    return out


def volume_profile(rows: list[Row], bins: int) -> dict | None:
    """Volume by price: each session's volume goes to the bin holding its typical price
    (high + low + close) / 3. Point of control = the bin with the most volume; value area
    = the smallest set of bins around it holding 70% of the volume."""
    rs = [r for r in rows if r.volume]
    if len(rs) < 2:
        return None
    lo, hi = min(r.low for r in rs), max(r.high for r in rs)
    if hi <= lo:
        return None
    w = (hi - lo) / bins
    vol = [0.0] * bins
    for r in rs:
        tp = (r.high + r.low + r.close) / 3
        vol[min(int((tp - lo) / w), bins - 1)] += r.volume  # type: ignore[operator]
    poc = max(range(bins), key=lambda i: vol[i])
    total, a, b, got = sum(vol), poc, poc, vol[poc]
    while got < 0.7 * total:
        up = vol[b + 1] if b + 1 < bins else -1
        dn = vol[a - 1] if a > 0 else -1
        if up >= dn:
            b += 1
            got += up
        else:
            a -= 1
            got += dn
    return {
        "bins": [
            {"low": lo + i * w, "high": lo + (i + 1) * w, "volume": vol[i]} for i in range(bins)
        ],
        "poc": {"low": lo + poc * w, "high": lo + (poc + 1) * w},
        "value_area": {"low": lo + a * w, "high": lo + (b + 1) * w},
    }


def levels(rows: list[Row], k: int, tol: float, each_side: int, profile: dict | None) -> list[dict]:
    """Support and resistance from clustered swing points. Swing highs and lows whose prices
    lie within `tol` of the cluster's running mean form one level; the level is their mean
    and its strength is the number of touches. A level below the last close is support,
    above it resistance. The evidence names the swing dates and whether the level sits in
    the range's point of control or value area."""
    if not rows:
        return []
    pts = sorted(pivots(rows, k), key=lambda p: p[2])
    clusters: list[list[tuple[str, date, float]]] = []
    for p in pts:
        if clusters and abs(p[2] - sum(x[2] for x in clusters[-1]) / len(clusters[-1])) <= tol:
            clusters[-1].append(p)
        else:
            clusters.append([p])
    last = rows[-1].close
    out = []
    for c in clusters:
        price = sum(x[2] for x in c) / len(c)
        highs = sum(x[0] == "high" for x in c)
        ev = [
            f"{len(c)} swing point{'s' if len(c) > 1 else ''} ({highs} high, {len(c) - highs} low)"
        ]
        ev.append("last " + max(x[1] for x in c).isoformat())
        node = None
        if profile:
            if profile["poc"]["low"] <= price <= profile["poc"]["high"]:
                node = "point of control"
            elif profile["value_area"]["low"] <= price <= profile["value_area"]["high"]:
                node = "value area"
        if node:
            ev.append(f"in the volume {node}")
        out.append(
            {
                "price": price,
                "kind": "support" if price < last else "resistance",
                "touches": len(c),
                "dates": sorted(x[1] for x in c),
                "volume_node": node,
                "evidence": "; ".join(ev),
            }
        )
    sup = sorted((x for x in out if x["kind"] == "support"), key=lambda x: -x["price"])
    res = sorted((x for x in out if x["kind"] == "resistance"), key=lambda x: x["price"])
    # nearest levels first, but keep the strongest: rank by touches, then nearness
    pick = []
    for side in (sup, res):
        best = sorted(side[: each_side * 3], key=lambda x: (-x["touches"], abs(x["price"] - last)))
        pick += sorted(best[:each_side], key=lambda x: abs(x["price"] - last))
    return sorted(pick, key=lambda x: -x["price"])


# ---- drawdowns and earnings behaviour ------------------------------------------------------
def drawdowns(rows: list[Row], top: int) -> list[dict]:
    """Peak-to-trough falls in the close. An episode runs from a closing high to the next
    close above it (the recovery); its depth is the lowest close / peak - 1. The deepest
    `top` episodes, deepest first. An episode still running has recovered = None."""
    eps = []
    peak_i, trough_i = 0, 0
    for i in range(1, len(rows)):
        if rows[i].close > rows[peak_i].close:
            if trough_i != peak_i:
                eps.append((peak_i, trough_i, i))
            peak_i = trough_i = i
        elif rows[i].close < rows[trough_i].close:
            trough_i = i
    if trough_i != peak_i:
        eps.append((peak_i, trough_i, None))
    out = [
        {
            "peak": rows[p].date,
            "peak_close": rows[p].close,
            "trough": rows[t].date,
            "trough_close": rows[t].close,
            "depth": rows[t].close / rows[p].close - 1,
            "recovered": rows[r].date if r is not None else None,
            "sessions_down": t - p,
        }
        for p, t, r in eps
    ]
    return sorted(out, key=lambda x: x["depth"])[:top]


def earnings_reactions(
    rows: list[Row], releases: list[date], follow: int, recovery: int
) -> list[dict]:
    """Move around each earnings release (8-K Item 2.02 filing date, or a 6-K release's date):
    last close before that date to the first close after it, so it captures a release before
    the open or after the close. Then the change over the next `follow` sessions, and for a
    drop whether the close got back above the pre-release close within `recovery` sessions."""
    out = []
    idx = {r.date: i for i, r in enumerate(rows)}
    dates = [r.date for r in rows]
    for d in releases:
        before = [i for i, x in enumerate(dates) if x < d]
        after = [i for i, x in enumerate(dates) if x > d]
        if not before or not after:
            continue
        b, a = before[-1], after[0]
        move = rows[a].close / rows[b].close - 1
        f = a + follow
        rec = None
        if move < 0:
            for j in range(a + 1, min(len(rows), a + recovery + 1)):
                if rows[j].close >= rows[b].close:
                    rec = rows[j].date
                    break
        out.append(
            {
                "release": d,
                "pre_close": rows[b].close,
                "post_date": rows[a].date,
                "post_close": rows[a].close,
                "move": move,
                "follow": rows[f].close / rows[a].close - 1 if f < len(rows) else None,
                "recovered": rec if move < 0 else None,
                "on_day": d in idx,
            }
        )
    return out


# ---- trend state -----------------------------------------------------------------------------
def _slope(xs: list[float | None], back: int) -> float | None:
    if len(xs) <= back or xs[-1] is None or xs[-1 - back] is None:
        return None
    return xs[-1] / xs[-1 - back] - 1  # type: ignore[operator]


def trend(closes: list[float], mas: dict[int, list[float | None]]) -> list[dict]:
    """Short (20-day), medium (50-day) and long (200-day) trend: up when the close is above
    the average and the average is rising (vs 5, 10, 20 sessions back), down when below and
    falling, otherwise mixed."""
    out = []
    for name, n, back in (("short", 20, 5), ("medium", 50, 10), ("long", 200, 20)):
        ma = mas.get(n)
        if not ma or ma[-1] is None:
            out.append({"horizon": name, "ma": n, "state": None})
            continue
        sl = _slope(ma, back)
        above = closes[-1] > ma[-1]
        state = (
            "up" if above and (sl or 0) > 0 else "down" if not above and (sl or 0) < 0 else "mixed"
        )
        out.append(
            {
                "horizon": name,
                "ma": n,
                "value": ma[-1],
                "close_vs_ma": closes[-1] / ma[-1] - 1,
                "slope": sl,
                "slope_sessions": back,
                "state": state,
            }
        )
    return out


def last_cross(dates: list[date], fast: list, slow: list) -> dict | None:
    """Most recent cross of the fast over / under the slow average (golden / death cross)."""
    for i in range(len(dates) - 1, 0, -1):
        a0, b0, a1, b1 = fast[i - 1], slow[i - 1], fast[i], slow[i]
        if None in (a0, b0, a1, b1):
            return None
        if (a0 - b0) * (a1 - b1) < 0 or (a0 == b0 and a1 != b1):
            return {"date": dates[i], "kind": "golden" if a1 > b1 else "death"}
    return None


# ---- buy zone -------------------------------------------------------------------------------
def buy_zone(valuation: dict | None, tranches: list, releases: list[date], today: date) -> dict:
    """The fundamentally set zone: the base case's 15% (target-return) entry price at each
    line multiple, from the Phase 4 engine, plus any buy-tranche price gates in thesis.yaml.
    Bands expire at the next earnings report (dead-anchor rule): the zone is flagged expired
    when an earnings release was filed after the scenarios' as-of date."""
    from terminal.valuation.scenarios import price_for_return

    out: dict = {"entries": [], "tranches": [], "top": None, "as_of": None, "expired": None}
    if valuation:
        base = next((s for s in valuation["scenarios"] if s["id"] == "base"), None)
        r, n = valuation["rules"]["target_return"], valuation["horizon"]
        if base and base.get("fy_end_owner_eps"):
            presentation = valuation.get("presentation_basis")
            measure = presentation["per_share"] if presentation else "owner EPS"
            multiple_suffix = f" {presentation['multiple']}" if presentation else ""
            # The fixed-cash band uses the whole-share exit; keep legacy payout bands unchanged.
            stakes = (
                valuation.get("non_core_per_share", 0)
                if valuation.get("dividend_per_share") is not None
                else 0
            )
            for m in valuation["rules"]["line_multiples"]:
                out["entries"].append(
                    {
                        "multiple": m,
                        "price": price_for_return(
                            m * base["fy_end_owner_eps"] + stakes, r, n, base.get("dividends")
                        ),
                        "label": f"{r:.0%} entry at {m:g}x{multiple_suffix} "
                        f"(base FY{valuation['end_year']} {measure} "
                        f"{base['fy_end_owner_eps']:.2f})",
                    }
                )
        as_of = valuation.get("as_of")
        as_of = date.fromisoformat(str(as_of)) if as_of else None
        out["as_of"] = as_of
        if as_of:
            later = [d for d in releases if as_of < d <= today]
            out["expired"] = later[0] if later else None
    for t in tranches or []:
        gate = getattr(t, "price_gate", None) if not isinstance(t, dict) else t.get("price_gate")
        action = getattr(t, "action", None) if not isinstance(t, dict) else t.get("action")
        tid = getattr(t, "id", None) if not isinstance(t, dict) else t.get("id")
        if gate is not None and action in ("buy", "add"):
            out["tranches"].append({"id": tid, "price": gate})
    prices = [e["price"] for e in out["entries"]] + [t["price"] for t in out["tranches"]]
    out["top"] = max(prices) if prices else None
    return out


def zone_reach(rows: list[Row], top: float | None, days: int) -> dict | None:
    """How often the low traded at or below the top of the zone over the last `days`."""
    if top is None or not rows:
        return None
    since = rows[-1].date - timedelta(days=days)
    win = [r for r in rows if r.date > since]
    hits = [r for r in win if r.low <= top]
    return {
        "sessions": len(win),
        "hits": len(hits),
        "first": hits[0].date if hits else None,
        "last": hits[-1].date if hits else None,
        "low": min(r.low for r in win) if win else None,
        "distance": top / rows[-1].close - 1,  # change needed from the last close
    }


# ---- the technical map file (framework 7.3, file naming 11.3) ----------------------------------
def map_filename(ticker: str, today: date) -> str:
    return f"{ticker}-Technical-Map-{today.strftime('%b%d-%Y')}.md"


def render_map(ticker: str, name: str, t: dict, today: date, mw_checks: list | None = None) -> str:
    def p(v):
        return "—" if v is None else f"${v:,.2f}"

    def pct(v, sign=True):
        return "—" if v is None else (f"{v:+.1%}" if sign else f"{v:.1%}")

    z, c = t["zone"], t["config"]
    L = [
        f"# {name} ({ticker}): technical map, {today:%b %d, %Y}",
        "",
        f"Daily bars to {t['as_of']} from Tiingo, split-adjusted with company.yaml. Last close "
        f"{p(t['close'])}. Every number here is [mine][derived] from those bars; the buy zone "
        "is [mine][derived] from scenarios.yaml (Phase 4). Settings: config/framework.yaml "
        "`technicals`.",
        "",
        f"> {STATEMENT}",
        "",
        "## Bottom line",
        "",
    ]
    if z["top"] is not None:
        where = (
            "inside the buy zone"
            if t["close"] <= z["top"]
            else f"{pct(z['top'] / t['close'] - 1)} above the zone top"
        )
        exp = (
            f" **The zone is expired**: an earnings release was filed {z['expired']}, after "
            f"the scenarios' as-of {z['as_of']}; re-derive it before using these levels."
            if z["expired"]
            else f" Zone from scenarios as of {z['as_of']}; it expires at the next release."
        )
        L.append(f"Last close {p(t['close'])} is {where} (zone top {p(z['top'])}).{exp}")
    else:
        L.append("No buy zone is set (no base case or buy tranche), so no level is in a zone.")
    tr = ", ".join(f"{x['horizon']} {x['state'] or 'n/a'}" for x in t["trend"])
    L += [
        f"Trend: {tr}. RSI {t['rsi']:.1f}; MACD histogram "
        f"{'positive' if (t['macd']['hist'] or 0) >= 0 else 'negative'}; ATR {p(t['atr'])} "
        f"({pct(t['atr_pct'], False)} of price).",
        "",
        "## Trend and state",
        "",
        "| Horizon | Average | Value | Close vs average | Slope | State |",
        "|---|---|---|---|---|---|",
    ]
    for x in t["trend"]:
        L.append(
            f"| {x['horizon']} | {x['ma']}-day | {p(x.get('value'))} | {pct(x.get('close_vs_ma'))} "
            f"| {pct(x.get('slope'))} over {x.get('slope_sessions', '—')} | {x['state'] or '—'} |"
        )
    cr = t["cross_50_200"]
    L += [
        "",
        f"50/200-day: {cr['kind']} cross on {cr['date']}." if cr else "50/200-day: no cross.",
        "",
        "## Buy zone",
        "",
        "| Line | Price | vs last close |",
        "|---|---|---|",
    ]
    for e in z["entries"]:
        L.append(f"| {e['label']} | {p(e['price'])} | {pct(e['price'] / t['close'] - 1)} |")
    for x in z["tranches"]:
        L.append(
            f"| Tranche {x['id']} price gate | {p(x['price'])} | "
            f"{pct(x['price'] / t['close'] - 1)} |"
        )
    zr = t["zone_reach"]
    if zr:
        L += [
            "",
            f"Last {c['zone_lookback_days']} days: the low reached the zone top on {zr['hits']} "
            f"of {zr['sessions']} sessions"
            + (f" (first {zr['first']}, last {zr['last']})" if zr["hits"] else "")
            + f"; lowest low {p(zr['low'])}.",
        ]
    L += ["", "## Levels", ""]
    for rng, r in t["ranges"].items():
        L += [
            f"### {rng} (from {r['start']}; {pct(r['change'])}; "
            f"range {p(r['low'])} to {p(r['high'])})",
            "",
            "| Level | Kind | Touches | vs close | In zone | Evidence |",
            "|---|---|---|---|---|---|",
        ]
        for x in r["levels"]:
            L.append(
                f"| {p(x['price'])} | {x['kind']} | {x['touches']} | "
                f"{pct(x['price'] / t['close'] - 1)} | {'yes' if x['in_zone'] else 'no'} | "
                f"{x['evidence']} |"
            )
        if r["profile"]:
            poc, va = r["profile"]["poc"], r["profile"]["value_area"]
            L.append(
                f"\nVolume point of control {p(poc['low'])} to {p(poc['high'])}; "
                f"value area {p(va['low'])} to {p(va['high'])}.\n"
            )
    L += [
        "## Largest drawdowns",
        "",
        "| Peak | Trough | Depth | Recovered |",
        "|---|---|---|---|",
    ]
    for d in t["drawdowns"]:
        L.append(
            f"| {d['peak']} ({p(d['peak_close'])}) | {d['trough']} ({p(d['trough_close'])}) | "
            f"{pct(d['depth'])} | {d['recovered'] or 'not yet'} |"
        )
    er = t["earnings"]
    avg = sum(abs(e["move"]) for e in er) / len(er) if er else None
    L += [
        "",
        "## Earnings behaviour",
        "",
        "Close before the release date (8-K Item 2.02 filing date; 6-K release date) to the "
        f"first close after it. Average absolute move {pct(avg, False)} over {len(er)} releases.",
        "",
        f"| Release | Move | Next {c['earnings_follow_sessions']} sessions | Drop recovered |",
        "|---|---|---|---|",
    ]
    for e in reversed(er[-12:]):
        rec = (
            (
                str(e["recovered"])
                if e["recovered"]
                else f"not within {c['earnings_recovery_sessions']}"
            )
            if e["move"] < 0
            else ""
        )
        L.append(f"| {e['release']} | {pct(e['move'])} | {pct(e['follow'])} | {rec} |")
    og = t["open_gaps"]
    L += ["", f"## Open gaps ({c['gap_min']:.0%} or more, last 5 years)", ""]
    L += [f"- {g['date']}: gap {g['kind']} {g['size']:.1%}, edge {p(g['edge'])}" for g in og] or [
        "None."
    ]
    L += [
        "",
        "## Timing rules inside the zone",
        "",
        "Not written yet (framework 7.3: what counts as confirmation; how to handle an earnings "
        "gap into the zone; what does not trigger an add). The terminal applies none.",
        "",
        "## Not verified",
        "",
        "- Prices: Tiingo only, unless the MarketWatch cross-check below agrees.",
        "- The buy zone carries every assumption in scenarios.yaml (see the Scenarios tab's "
        "not-verified notes).",
        "- Swing points in the last few sessions of each range are not yet confirmed.",
    ]
    if mw_checks:
        L += ["", "MarketWatch cross-check (data/technical):", ""]
        L += [f"- [{r.status}] {r.detail}" for r in mw_checks]
    L += [
        "",
        "## Sources",
        "",
        "- Tiingo end-of-day prices (personal use only; not for publication).",
        "- SEC EDGAR filing index (8-K Item 2.02 dates; 6-K releases read from Exhibit 99.1).",
        "- companies/<T>/scenarios.yaml and thesis.yaml (buy zone).",
        "",
    ]
    return "\n".join(L)


# ---- everything --------------------------------------------------------------------------------
def range_start(last: date, rng: str) -> date:
    m = RANGE_MONTHS[rng]
    y, mo = divmod(last.month - 1 - m, 12)
    import calendar

    yy, mm = last.year + y, mo + 1
    return date(yy, mm, min(last.day, calendar.monthrange(yy, mm)[1]))


def compute(
    bars: list[Bar],
    splits: list[tuple[date, float]],
    cfg: dict | None,
    valuation: dict | None,
    tranches: list,
    releases: list[date],
    today: date,
) -> dict | None:
    c = {**DEFAULTS, **(cfg or {})}
    # a config that names only some ranges keeps the defaults for the others
    c["pivot_bars"] = {**DEFAULTS["pivot_bars"], **(c.get("pivot_bars") or {})}
    rows = adjusted_ohlcv(bars, splits)
    if len(rows) < 2:
        return None
    closes = [r.close for r in rows]
    dates = [r.date for r in rows]
    mas = {n: sma(closes, n) for n in c["moving_averages"]}
    f, s, g = c["macd"]
    m_line, m_sig, m_hist = macd(closes, f, s, g)
    rs = rsi(closes, c["rsi"])
    at = atr(rows, c["atr"])
    zone = buy_zone(valuation, tranches, releases, today)
    ranges = {}
    tol = (at[-1] or 0) * c["level_tolerance_atr"] or closes[-1] * 0.01
    for rng in RANGES:
        start = range_start(dates[-1], rng)
        win = [r for r in rows if r.date > start]
        prof = volume_profile(win, c["profile_bins"])
        lv = levels(win, c["pivot_bars"][rng], tol, c["levels_each_side"], prof)
        for x in lv:
            x["in_zone"] = zone["top"] is not None and x["price"] <= zone["top"]
        ranges[rng] = {
            "start": start,
            "high": max(r.high for r in win),
            "low": min(r.low for r in win),
            "change": win[-1].close / rows[len(rows) - len(win) - 1].close - 1
            if len(win) < len(rows)
            else None,
            "profile": prof,
            "levels": lv,
            "pivot_bars": c["pivot_bars"][rng],
        }
    five = range_start(dates[-1], "5Y")
    warm = max(c["moving_averages"] + [s + g])
    first = max(0, next(i for i, d in enumerate(dates) if d > five) - warm)
    series = {
        "date": [d.isoformat() for d in dates[first:]],
        "open": [r.open for r in rows[first:]],
        "high": [r.high for r in rows[first:]],
        "low": [r.low for r in rows[first:]],
        "close": closes[first:],
        "volume": [r.volume for r in rows[first:]],
        **{f"ma{n}": v[first:] for n, v in mas.items()},
        "rsi": rs[first:],
        "macd": m_line[first:],
        "signal": m_sig[first:],
        "hist": m_hist[first:],
        "atr": at[first:],
    }
    gp = [x for x in gaps(rows, c["gap_min"]) if x["date"] > five]
    return {
        "as_of": dates[-1],
        "close": closes[-1],
        "config": c,
        "series": series,
        "trend": trend(closes, mas),
        "cross_50_200": last_cross(dates, mas.get(50, []), mas.get(200, []))
        if 50 in mas and 200 in mas
        else None,
        "rsi": rs[-1],
        "macd": {"line": m_line[-1], "signal": m_sig[-1], "hist": m_hist[-1]},
        "atr": at[-1],
        "atr_pct": at[-1] / closes[-1] if at[-1] else None,
        "ranges": ranges,
        "gaps": gp,
        "open_gaps": [x for x in gp if x["filled"] is None],
        "drawdowns": drawdowns(rows, c["drawdowns"]),
        "drawdown_1y": (
            drawdowns([r for r in rows if r.date > range_start(dates[-1], "1Y")], 1) or [None]
        )[0],
        "earnings": earnings_reactions(
            rows, releases, c["earnings_follow_sessions"], c["earnings_recovery_sessions"]
        ),
        "zone": zone,
        "zone_reach": zone_reach(rows, zone["top"], c["zone_lookback_days"]),
        "statement": STATEMENT,
    }
