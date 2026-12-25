"""Phase 3 checks: owner EPS consistency, buyback average price against the traded range,
and the Phase 3 golden values."""

from __future__ import annotations

import sqlite3

from terminal.checks.rules import (
    EPS_TOL,
    CheckResult,
    _tolerance,
    derived_numerators,
    eps_numerators,
)
from terminal.company import Company
from terminal.metrics import framework as fw
from terminal.metrics.series import Store
from terminal.normalize.concepts import candidates_for
from terminal.prices.store import adjusted
from terminal.sec.facts import PERIODIC_FORMS


def owner_eps_rebuild(
    conn: sqlite3.Connection,
    ticker: str,
    rounding: dict[str, dict] | None = None,
    in_diluted_eps: dict[str, float] | None = None,
) -> list[CheckResult]:
    """Where a one-off is removed, owner net income / diluted shares must equal owner EPS
    (the two are computed along different paths: per-share subtraction vs dollars).

    Owner EPS starts from the filed EPS and owner net income from filed net income, so the
    two differ by whatever eps_rebuild allows: where company.yaml says net income or diluted
    shares are filed rounded, the same rounding is allowed here (decision 180: Martin
    Marietta's 2024 net income in whole millions over 62.0M shares, filed to 0.1M).

    `in_diluted_eps`: the one-offs inside a tagged numerator's claim (decision 156), which
    owner EPS puts back, so they are not taken off here (GE's 2023 preferred redemption)."""
    store = Store(conn, ticker)
    rounding = rounding or {}
    in_diluted_eps = in_diluted_eps or {}
    oni = {p.fiscal_period: p for p in store.series("owner_net_income")}
    sh = {p.fiscal_period: p.value for p in store.series("diluted_shares")}
    ni = {p.fiscal_period: p.value for p in store.series("net_income")}
    nums = eps_numerators(conn, ticker)  # preferred claims come first, as in eps_rebuild
    # A quarter with no tagged EPS divides a derived numerator (decision 205): take the
    # same claim off here, or Broadcom's Q4 FY2021 preferred dividends count as a miss.
    derived = {p.fiscal_period for p in store.series("eps_diluted") if p.status == "derived"}
    dnums = derived_numerators(conn, ticker) if derived else {}
    out = []
    for p in store.series("owner_eps"):
        if p.value is None or not any(r.startswith("adj:") for r in p.refs):
            continue
        n, s = oni.get(p.fiscal_period), sh.get(p.fiscal_period)
        if n is None or n.value is None or not s:
            continue
        key = (p.start.isoformat(), p.end.isoformat())
        num = nums.get(key)
        if num is None and p.fiscal_period in derived:
            num = dnums.get(key)
        claim = 0.0
        if num is not None and ni.get(p.fiscal_period):
            claim = ni[p.fiscal_period] - num - in_diluted_eps.get(p.fiscal_period, 0.0)
        rebuilt = (n.value - claim) / s
        t = _tolerance(rounding, "net_income", p.fiscal_period)
        extra = t["usd"] / s if t else 0.0
        ts = _tolerance(rounding, "diluted_shares", p.fiscal_period)
        extra_sh = abs(rebuilt) * ts["usd"] / s if ts else 0.0
        ok = abs(rebuilt - p.value) <= EPS_TOL + extra + extra_sh
        tol = (
            f"${EPS_TOL:.2f} (EPS is rounded)"
            + (f" + ${extra:.3f} (net income rounding)" if extra else "")
            + (f" + ${extra_sh:.3f} (share rounding)" if extra_sh else "")
        )
        out.append(
            CheckResult(
                "owner_eps_rebuild",
                "owner_eps",
                p.fiscal_period,
                p.value,
                rebuilt,
                "pass" if ok else "fail",
                f"owner net income / diluted shares vs owner EPS, {tol}",
            )
        )
    return out


TAX_RATE_TOL = 0.005 + 1e-9  # filings show the rate to the whole percent (10-Q) or 0.1%


TAX_RATE_CONCEPT = "EffectiveIncomeTaxRateContinuingOperations"


def _own_filing_rate(
    conn: sqlite3.Connection, ticker: str, start: str, end: str, accession: str, overrides
) -> tuple[float, float, float] | None:
    """Income tax, pre-tax income and their ratio as tagged in one filing (`accession`) for
    one period: the figures a stated rate in that filing describes. None when the filing
    tags either one for the period not at all (each metric's first candidate concept with a
    value wins, as in the build)."""
    vals = []
    for metric in ("income_tax", "pretax_income"):
        v = None
        for concept in candidates_for(metric, overrides or {}):
            r = conn.execute(
                """SELECT value FROM facts WHERE ticker=? AND concept=? AND start=? AND
                   "end"=? AND accession=? ORDER BY id LIMIT 1""",  # the filing's currency
                (ticker, concept, start, end, accession),
            ).fetchone()
            if r is not None:
                v = r["value"]
                break
        if v is None:
            return None
        vals.append(v)
    tax, pre = vals
    if pre <= 0:
        return None
    return tax, pre, tax / pre


def tax_rate_tieout(
    conn: sqlite3.Connection, ticker: str, bases=None, exclusions=None, overrides=None
) -> list[CheckResult]:
    """Our effective tax rate (income tax / pre-tax income) against the rate the company
    states in the same filing (EffectiveIncomeTaxRateContinuingOperations) for the same
    period. It feeds after-tax SBC, so a mismatch fails. A restated quarter whose latest
    stated rate comes from a filing before the restatement is skipped, not failed.

    A stated rate that company.yaml `fact_exclusions` lists as mis-tagged is passed over
    for the latest other filing's rate for that period (decision 155: S&P Global's Q2 and
    Q3 2021 10-Qs tag the 2021 year-to-date rate on the 2020 quarter).

    A stated rate that misses our rate but ties to income tax / pre-tax income as tagged in
    its own filing describes figures a later filing revised: flagged, not failed (decision
    174: Qualcomm's Q1 FY2019 10-Q revised FY2017-FY2018 royalty revenue, so the Q2 and Q3
    FY2018 rates, filed once, describe the figures as first reported)."""
    store = Store(conn, ticker)
    skip = {
        (str(e.start) if e.start else None, str(e.end), e.value)
        for e in (exclusions or [])
        if e.concept == TAX_RATE_CONCEPT
    }
    filed: dict[tuple, tuple] = {}
    for r in conn.execute(
        f"""SELECT start, "end", value, filed, accession FROM facts WHERE ticker=? AND concept=?
           AND start IS NOT NULL AND form IN ({",".join("?" * len(PERIODIC_FORMS))})
           ORDER BY filed, accession, id""",  # the order is_latest ranks by
        (ticker, TAX_RATE_CONCEPT, *PERIODIC_FORMS),
    ):
        if (r["start"], r["end"], r["value"]) not in skip:
            filed[(r["start"], r["end"])] = (r["value"], r["filed"], r["accession"])
    first_filing = {r.id: r.first_filing.isoformat() for r in (bases.restatements if bases else [])}
    out, flags = [], []
    for pt in ("Q", "FY"):
        for p in store.series("tax_rate", "reported", pt):
            hit = filed.get((p.start.isoformat(), p.end.isoformat()))
            if p.value is None or hit is None:
                continue
            f, filed_on, acc = hit
            ff = first_filing.get(p.basis)
            if ff is not None and filed_on < ff:
                flags.append(
                    CheckResult(
                        "tax_rate_tieout",
                        "tax_rate",
                        p.fiscal_period,
                        f,
                        p.value,
                        "flag",
                        f"skipped: restated basis ({p.basis}); the latest stated rate is "
                        f"from {filed_on}, before the restatement ({ff})",
                    )
                )
                continue
            ok = abs(p.value - f) <= TAX_RATE_TOL
            own = (
                None
                if ok
                else _own_filing_rate(
                    conn, ticker, p.start.isoformat(), p.end.isoformat(), acc, overrides
                )
            )
            if own is not None and abs(own[2] - f) <= TAX_RATE_TOL:
                flags.append(
                    CheckResult(
                        "tax_rate_tieout",
                        "tax_rate",
                        p.fiscal_period,
                        f,
                        p.value,
                        "flag",
                        f"stated rate ties to its own filing ({acc}: income tax "
                        f"{own[0] / 1e6:,.0f}M / pre-tax {own[1] / 1e6:,.0f}M = {own[2]:.1%}); "
                        "a later filing revised those figures (decision 174)",
                    )
                )
                continue
            out.append(
                CheckResult(
                    "tax_rate_tieout",
                    "tax_rate",
                    p.fiscal_period,
                    f,
                    p.value,
                    "pass" if ok else "fail",
                    "income tax / pre-tax income vs the effective rate stated in the filing "
                    "(within its rounding, 0.5 points)",
                )
            )
    return out + flags


def buyback_price_range(conn: sqlite3.Connection, ticker: str) -> list[CheckResult]:
    """Average buyback price (cash paid / shares repurchased) should sit inside the quarter's
    split-adjusted closing range. Cash timing can push it a little outside: flag only."""
    px = adjusted(conn, ticker)
    if not px:
        return []
    periods = {
        r["fiscal_period"]: (r["start"], r["end"])
        for r in conn.execute(
            """SELECT fiscal_period, start, "end" FROM periods WHERE ticker=? AND
               period_type='Q'""",
            (ticker,),
        )
    }
    out = []
    for b in fw.buybacks(conn, ticker):
        if b["avg_price"] is None or b["period"] not in periods:
            continue
        s, e = periods[b["period"]]
        closes = [v for d, v in px if s <= d.isoformat() <= e]
        if len(closes) < 20:
            continue
        lo, hi = min(closes), max(closes)
        ok = lo * 0.9 <= b["avg_price"] <= hi * 1.1
        out.append(
            CheckResult(
                "buyback_price",
                "buyback_shares",
                b["period"],
                None,
                b["avg_price"],
                "pass" if ok else "flag",
                f"average buyback price vs closes {lo:,.2f} to {hi:,.2f} (10% margin)",
            )
        )
    return out


def golden_phase3(
    conn: sqlite3.Connection, company: Company, gold: dict, rules: dict
) -> list[CheckResult]:
    g = (gold or {}).get("phase3")
    if not g:
        return []
    t = company.config.ticker
    out: list[CheckResult] = []

    def cmp(metric, period, spec, actual, scale=1.0):
        if actual is None:
            out.append(
                CheckResult("golden", metric, period, spec["value"], None, "fail", "value missing")
            )
            return
        a = actual / scale
        ok = abs(a - spec["value"]) <= spec["tol"] + 1e-12
        out.append(
            CheckResult(
                "golden",
                metric,
                period,
                spec["value"],
                a,
                "pass" if ok else "fail",
                f"phase 3, tolerance {spec['tol']}",
            )
        )

    bb = {b["period"]: b for b in fw.buybacks(conn, t)}
    for fp, spec in (g.get("buybacks") or {}).items():
        b = bb.get(fp, {})
        if "dollars_busd" in spec:
            cmp("buybacks", fp, spec["dollars_busd"], b.get("dollars"), 1e9)
        for k in ("avg_price", "pct_fcf", "diluted_shares_yoy"):
            if k in spec:
                cmp(f"buyback_{k}" if k != "diluted_shares_yoy" else k, fp, spec[k], b.get(k))
    tt = g.get("trend_tripwire")
    if tt:
        res = fw.trend_tripwire(conn, t, rules)
        got = dict(res.get("readings", []))
        for fp, v in tt["readings"].items():
            cmp(f"{res['metric']}_yoy_pct", fp, {"value": v, "tol": tt["tol"]}, got.get(fp))
        out.append(
            CheckResult(
                "golden",
                "trend_tripwire",
                None,
                None,
                None,
                "pass" if res["status"] == tt["status"] else "fail",
                f"expected {tt['status']}, got {res['status']}",
            )
        )
    for year, spec in (g.get("owner_eps_fy") or {}).items():
        oy = fw.owner_eps_year(conn, company, int(year))
        if oy.owner_eps is None and spec.get("pending"):
            out.append(
                CheckResult(
                    "golden",
                    "owner_eps",
                    f"{year}FY",
                    spec["value"],
                    None,
                    "flag",
                    f"awaiting input: {spec['pending']}; missing {', '.join(oy.missing)}",
                )
            )
            continue
        cmp("owner_eps", f"{year}FY", spec, oy.owner_eps)
    fni = g.get("fcf_to_net_income")
    if fni:
        gate = next(
            x for x in fw.quality_gates(conn, company, rules) if x.id == "fcf_to_net_income"
        )
        lo, hi = fni["range"]
        inside = gate.value is not None and lo <= gate.value <= hi
        if fni.get("pending"):
            out.append(
                CheckResult(
                    "golden",
                    "fcf_to_net_income",
                    None,
                    None,
                    gate.value,
                    "flag",
                    f"awaiting input: {fni['pending']}; spec {lo} to "
                    f"{hi}x, {gate.basis} gives "
                    f"{gate.value:.3f}x; {gate.detail}",
                )
            )
        else:
            out.append(
                CheckResult(
                    "golden",
                    "fcf_to_net_income",
                    None,
                    None,
                    gate.value,
                    "pass" if inside else "fail",
                    f"spec {lo} to {hi}x",
                )
            )
    return out


def golden_phase4(gold: dict, val: dict | None) -> list[CheckResult]:
    """Phase 4 golden values against the valuation engine's output."""
    g = (gold or {}).get("phase4")
    if not g or val is None:
        return []
    base = next((s for s in val["scenarios"] if s["id"] == "base"), {})
    stress = {s["id"]: s for s in val["stress"]}
    rev = {(r["required_return"], r["multiple"]): r["implied_eps_cagr"] for r in val["reverse_dcf"]}
    actual = {
        "base_irr_20x": (base.get("irr_grid") or {}).get("20"),
        "re_rating_irr_18x": base.get("re_rating_irr"),
        "reverse_dcf_10pct_20x": rev.get((0.10, 20.0)),
        "stress_eps_flat_18x": (stress.get("eps_flat", {}).get("irr") or {}).get("18"),
        "base_fy31_owner_eps": base.get("fy_end_owner_eps")
        if base.get("eps_source") == "drivers"
        else None,
    }
    for m in ("18", "20"):
        actual[f"entry_15pct.{m}"] = (base.get("entry_for_target") or {}).get(m)
        actual[f"trim_line.{m}"] = (val["lines"].get(m) or {}).get("trim")
        actual[f"sell_most_line.{m}"] = (val["lines"].get(m) or {}).get("sell_most")
    specs = {}
    for k, v in g.items():
        if "value" in v:
            specs[k] = v
        else:
            specs.update({f"{k}.{m}": s for m, s in v.items()})
    out = []
    for k, spec in specs.items():
        a = actual.get(k)
        if (
            a is None
            and k.split(".")[0] in ("trim_line", "sell_most_line")
            and val["treasury"] is None
        ):
            out.append(
                CheckResult(
                    "golden",
                    k,
                    "phase4",
                    spec["value"],
                    None,
                    "flag",
                    f"not checked: {val['treasury_source']}",
                )
            )
            continue
        ok = a is not None and abs(a - spec["value"]) <= spec["tol"] + 1e-12
        if spec.get("pending") and not ok:
            got = "—" if a is None else f"{a:.4f}"
            out.append(
                CheckResult(
                    "golden",
                    k,
                    "phase4",
                    spec["value"],
                    a,
                    "flag",
                    f"awaiting input: {spec['pending']} (engine: {got})",
                )
            )
            continue
        out.append(
            CheckResult(
                "golden",
                k,
                "phase4",
                spec["value"],
                a,
                "pass" if ok else "fail",
                f"phase 4, tolerance {spec['tol']}",
            )
        )
    return out
