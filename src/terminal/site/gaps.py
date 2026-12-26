"""Gap report: every blank or thin spot on a company's dashboard, tab by tab, with the
reason the data gives for it (decision 200).

It reads the built site file (`data/site/data/<T>.js`, written by `terminal site`), so it
checks exactly what the browser shows, and follows each blank back through the export: a
blank multiple names the input that is missing in its basis quarter, and that input's own
null reason (a quarter missing, a basis break, a metric with no concept). Nothing here
computes a number; it only reads what the export already holds.
"""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from terminal.normalize.concepts import OPT_IN

VIEWS = ("quarterly", "ttm", "annual")
TABS = (
    "build",
    "overview",
    "financials",
    "operations",
    "valuation",
    "scenarios",
    "framework",
    "technicals",
    "company",
)

# The Financials charts (app.js FIN, TOGGLES, costsCard, the cash/debt and margin cards).
# `core` metrics are ones every operating company reports; a blank one is a gap. The rest
# are shown when the company has them (a non-payer has no dividends) and are listed as info.
FIN_CORE = (
    "revenue",
    "operating_income",
    "net_income",
    "eps_diluted",
    "ebitda",
    "fcf",
    "fcf_per_share",
    "fcf_ex_sbc",
    "sbc",
    "diluted_shares",
    "owner_eps",
    "cash",
    "total_debt",
)
FIN_OPTIONAL = (
    "buybacks",
    "dividends",
    "gross_profit",
    "cost_of_revenue",
    "marketing",
    "tech_dev",
    "g_and_a",
    "sga",
    "personnel",
    "fulfillment",
    "total_costs",
    "owner_eps_full",
    "sbc_after_tax_per_share",
    "fcf_ex_sbc_per_share",
)

# Overview metrics panel (app.js renderOverview): field -> the basis inputs it divides.
# "mcap"/"ev" stand for market cap and enterprise value, themselves built from inputs.
SNAPSHOT_INPUTS: dict[str, tuple[str, ...]] = {
    "market_cap": ("shares_outstanding",),
    "enterprise_value": ("shares_outstanding", "total_debt", "cash"),
    "pe_ttm": ("ttm_eps_diluted",),
    "ps_ttm": ("shares_outstanding", "ttm_revenue"),
    "ev_ebitda_ttm": ("shares_outstanding", "total_debt", "cash", "ttm_ebitda"),
    "pb": ("shares_outstanding", "stockholders_equity"),
    "fcf_yield": ("shares_outstanding", "ttm_fcf"),
    "sbc_adj_fcf_yield": ("shares_outstanding", "ttm_fcf_ex_sbc"),
    "sbc_pct_fcf": ("ttm_sbc", "ttm_fcf"),
    "operating_margin": ("ttm_operating_income", "ttm_revenue"),
    "net_margin": ("ttm_net_income", "ttm_revenue"),
    "revenue_yoy_q": ("revenue",),
    "earnings_yoy_q": ("net_income",),
    "cash": ("cash",),
    "total_debt": ("total_debt",),
    "net_cash": ("net_cash",),
    "treasury_10y": (),
    "sbc_adj_fcf_yield_minus_10y": ("shares_outstanding", "ttm_fcf_ex_sbc"),
}
# A multiple whose denominator must be positive (valuation.multiples): blank on a loss.
POSITIVE = {"pe_ttm": "ttm_eps_diluted", "ev_ebitda_ttm": "ttm_ebitda", "p_fcf_ttm": "ttm_fcf"}
VALUATION_CHARTS = ("pe_ttm", "p_fcf_ttm", "ps_ttm", "ev_ebitda_ttm", "sbc_adj_fcf_yield")
VALUATION_INPUTS = SNAPSHOT_INPUTS | {"p_fcf_ttm": ("shares_outstanding", "ttm_fcf")}


@dataclass
class Gap:
    tab: str
    item: str
    kind: str  # blank (nothing shown) | partial (some periods) | info (optional, empty)
    #   | stale (a company file changed after the site was written)
    detail: str
    reasons: list[str] = field(default_factory=list)


def load_payload(path: Path) -> dict:
    """The company data the site renders, from `data/site/data/<T>.js`."""
    text = path.read_text(encoding="utf-8")
    body = text.split("] = ", 1)[1].rstrip().rstrip(";")
    return json.loads(body)


def _num(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _rows(d: dict, metric: str, view: str) -> list[dict]:
    return (d.get("series", {}).get(metric) or {}).get(f"reported.{view}") or []


def _why(rows: list[dict]) -> list[str]:
    """The null and held-back reasons of a series' empty points, most common first."""
    c = Counter(
        r.get("held") or r.get("null") or "no reason given" for r in rows if not _num(r["v"])
    )
    return [f"{k} ({n})" for k, n in c.most_common(4)]


HOLES_LISTED = 6


def _holes(rows: list[dict]) -> list[dict]:
    """The empty points after a series' first filled one (decision 202): a single missing
    quarter, inside the history or the latest, which a count of filled points hides. Points
    before the first value are the history's start, not holes."""
    first = next((i for i, r in enumerate(rows) if _num(r["v"])), None)
    return [] if first is None else [r for r in rows[first:] if not _num(r["v"])]


def _row_at(d: dict, metric: str, view: str, period: str) -> dict | None:
    return next((r for r in _rows(d, metric, view) if r["p"] == period), None)


def input_reason(d: dict, name: str, period: str) -> str:
    """Why a valuation input (`ttm_revenue`, `cash`, ...) is missing at a basis quarter:
    the series' own null or held reason there, or that the metric was never built."""
    view, metric = ("ttm", name[4:]) if name.startswith("ttm_") else ("quarterly", name)
    if metric not in d.get("series", {}):
        return f"{metric}: not built (no concept found for it; see `terminal onboard`)"
    r = _row_at(d, metric, view, period)
    if r is None:
        return f"{metric}: no {view} point for {period}"
    if _num(r["v"]):
        return f"{metric}: {r['v']:,.4g}"
    return f"{metric} ({view}, {period}): {r.get('held') or r.get('null') or 'no reason given'}"


def _yoy_reason(d: dict, metric: str, period: str) -> str:
    rows = _rows(d, metric, "quarterly")
    i = next((j for j, r in enumerate(rows) if r["p"] == period), None)
    if i is None or not _num(rows[i]["v"]):
        return input_reason(d, metric, period)
    if i < 4 or not _num(rows[i - 4]["v"]):
        return f"{metric}: no value a year before {period}"
    # a basis break no longer blanks it: shown as reported, marked * (decision 243)
    if rows[i - 4]["v"] <= 0:
        return f"{metric}: the year-earlier value is not positive"
    return f"{metric}: present; blank for another reason"


def why_blank(d: dict, field_: str, period: str, inputs: dict[str, tuple[str, ...]]) -> list[str]:
    """The missing inputs behind one blank multiple or metric at a basis quarter."""
    if field_ in ("revenue_yoy_q", "earnings_yoy_q"):
        return [_yoy_reason(d, inputs[field_][0], period)]
    if field_ == "treasury_10y":
        return ["no 10-year Treasury rate on or before that date (`terminal treasury`)"]
    base = (d.get("valuation_bases") or {}).get(period) or {}
    out = [input_reason(d, n, period) for n in inputs.get(field_, ()) if not _num(base.get(n))]
    pos = POSITIVE.get(field_)
    if not out and pos and _num(base.get(pos)) and base[pos] <= 0:
        out.append(f"{pos} is {base[pos]:,.4g}: a multiple of a loss is left blank")
    return out or ["inputs present; blank for another reason"]


def overview(d: dict) -> list[Gap]:
    out = []
    if not d.get("prices"):
        out.append(Gap("overview", "price chart", "blank", "no prices (`terminal prices`)"))
    s = (d.get("snapshot") or {}).get("reported")
    if not s:
        why = "no prices" if not d.get("prices") else "no filed quarter on or before the last close"
        out.append(Gap("overview", "metrics panel", "blank", why))
        return out
    p = s["basis_quarter"]
    for f in SNAPSHOT_INPUTS:
        if not _num(s.get(f)):
            out.append(Gap("overview", f, "blank", f"at {p}", why_blank(d, f, p, SNAPSHOT_INPUTS)))
    return out


def financials(d: dict) -> list[Gap]:
    out = []
    for m in FIN_CORE + FIN_OPTIONAL:
        core = m in FIN_CORE
        if m not in d.get("series", {}):
            if m in OPT_IN:
                continue  # not a gap: only some companies' files name it
            out.append(Gap("financials", m, "blank" if core else "info", "not built (no concept)"))
            continue
        empty = []
        for v in VIEWS:
            rows = _rows(d, m, v)
            n = sum(_num(r["v"]) for r in rows)
            if not n:
                empty.append(v)
            elif v == "quarterly" and n < len(rows) / 2:
                out.append(
                    Gap("financials", m, "partial", f"quarterly: {n} of {len(rows)}", _why(rows))
                )
            elif v == "quarterly" and core and (holes := _holes(rows)):
                listed = ", ".join(r["p"] for r in holes[:HOLES_LISTED])
                more = f" and {len(holes) - HOLES_LISTED} more" if len(holes) > HOLES_LISTED else ""
                out.append(
                    Gap(
                        "financials", m, "partial", f"quarters missing: {listed}{more}", _why(holes)
                    )
                )
        if empty:
            reasons = _why([r for v in empty for r in _rows(d, m, v)])
            kind = "blank" if core else "info"
            out.append(Gap("financials", m, kind, "empty: " + ", ".join(empty), reasons))
    return out


def unexplained_blanks(d: dict) -> list[str]:
    """Core metrics whose Financials card is empty in every view with no `blank_reasons` text
    in company.yaml (decision 310)."""
    return [
        m
        for m in FIN_CORE
        if not any(_num(r["v"]) for v in VIEWS for r in _rows(d, m, v))
        and m not in d.get("blank_reasons", {})
    ]


def operations(d: dict, configured: list[str] | None = None) -> list[Gap]:
    """`configured`: the chart ids in kpis.yaml. The export leaves out a chart none of whose
    traces has a point, so only the list shows which charts went missing."""
    ops = d.get("operations") or []
    shown = {c.get("id") for c in ops}
    dropped = [c for c in configured or [] if c not in shown]
    out = [
        Gap("operations", c, "blank", "in kpis.yaml, left off the site: no trace has a point")
        for c in dropped
    ]
    if not ops:
        if not configured:
            out.append(Gap("operations", "tab", "blank", "no `charts` in companies/<T>/kpis.yaml"))
        return out
    for c in ops:
        if c.get("tiles") is not None:
            continue  # a tile card is drawn while the history is short (decision 96)
        for t in c.get("traces") or []:
            if not any(_num(p.get("v")) for p in t.get("points", [])):
                out.append(Gap("operations", c["id"], "partial", f"trace '{t.get('name')}' empty"))
    return out


def chart_refs(chart: dict) -> list[str]:
    """Every series reference a kpis.yaml chart reads (`manual:fre`, `kpi:...`, ...)."""
    out: list[str] = []

    def walk(x):
        if isinstance(x, str) and ":" in x:
            out.append(x)
        elif isinstance(x, list):
            for y in x:
                walk(y)
        elif isinstance(x, dict):
            for k in ("series", "ratio", "diff", "sum"):
                if k in x:
                    walk(x[k])

    for t in chart.get("traces") or []:
        walk(t)
    return list(dict.fromkeys(out))


def dropped_reasons(conn, ticker: str, chart: dict) -> list[str]:
    """For a chart left off the site: how many points each of its references has, and for a
    manual reference how many rows manual_inputs holds (rows outside the built quarter
    calendar are dropped by the Operations pool)."""
    from terminal.metrics.operations import Pool

    pool = Pool(conn, ticker)
    out = []
    if not pool.ends:
        out.append("no built quarters (periods table empty for this company)")
    for ref in chart_refs(chart):
        n = len(pool.raw(ref))
        kind, _, name = ref.partition(":")
        note = ""
        if kind == "manual":
            rows = conn.execute(
                "SELECT COUNT(*) FROM manual_inputs WHERE ticker=? AND metric=?", (ticker, name)
            ).fetchone()[0]
            note = f", {rows} rows in manual_inputs"
        out.append(f"{ref}: {n} points{note}")
    return out


def stale_site(site_file: Path, company_dir: Path) -> Gap | None:
    """A company file changed (edited or pulled) after the site was written: what the site
    shows may predate it. The build reads every file in companies/<T>/ at `terminal run`."""
    built = site_file.stat().st_mtime
    newer = sorted(
        f.name for f in company_dir.rglob("*") if f.is_file() and f.stat().st_mtime > built
    )
    if not newer:
        return None
    t = company_dir.name
    return Gap(
        "build",
        "site",
        "stale",
        f"changed after the site was written: {', '.join(newer[:4])}"
        + (f" (+{len(newer) - 4})" if len(newer) > 4 else "")
        + f"; rerun `terminal run {t}` and `terminal site`",
    )


def stale_manual(conn, ticker: str, keys: set[tuple[str, str]]) -> Gap | None:
    """manual_kpis.yaml as the last `terminal run` loaded it into manual_inputs: rows added
    to the file (edited or pulled) since then are not in the database, so the Operations
    charts that read them stay empty until the next run. `keys`: the file's (metric,
    period) pairs."""
    have = {
        (r[0], r[1])
        for r in conn.execute(
            "SELECT metric, fiscal_period FROM manual_inputs WHERE ticker=?", (ticker,)
        )
    }
    new = keys - have
    if not new:
        return None
    return Gap(
        "operations",
        "build",
        "blank",
        f"{len(new)} of {len(keys)} manual_kpis.yaml rows are not in the database: "
        f"rerun `terminal run {ticker}`",
    )


def valuation_tab(d: dict) -> list[Gap]:
    vh = (d.get("valuation") or {}).get("reported") or {}
    dates = vh.get("date") or []
    if not dates:
        why = "no prices" if not d.get("prices") else "no filed quarter before the last close"
        return [Gap("valuation", "tab", "blank", why)]
    out = []
    last = vh["basis"][-1]
    for f in VALUATION_CHARTS:
        vals = vh.get(f) or []
        n = sum(_num(v) for v in vals)
        if not n:
            out.append(
                Gap(
                    "valuation",
                    f,
                    "blank",
                    f"no day has a value (last basis {last})",
                    why_blank(d, f, last, VALUATION_INPUTS),
                )
            )
        elif n < len(dates) / 2:
            out.append(Gap("valuation", f, "partial", f"{n} of {len(dates)} days"))
    return out


def scenarios(d: dict) -> list[Gap]:
    v = d.get("scenarios")
    if not v:
        return [Gap("scenarios", "tab", "blank", "no companies/<T>/scenarios.yaml")]
    out = []
    if not _num(v.get("eps0")):
        out.append(Gap("scenarios", "owner EPS now", "blank", f"FY{v.get('base_year')}"))
    if not (v.get("today") or v.get("entry_price")):
        out.append(Gap("scenarios", "price", "blank", "no close and no entry_price"))
    for s in v.get("scenarios") or []:
        exit_known = _num(s.get("applied_multiple")) or _num(s.get("exit_price"))
        if not (_num(s.get("fy_end_owner_eps")) and exit_known):
            out.append(
                Gap(
                    "scenarios",
                    s.get("label", "?"),
                    "blank",
                    "case tile not drawn",
                    [str(s.get("note") or "FY+5 owner EPS or exit multiple missing")],
                )
            )
    for m in v.get("missing_cases") or []:
        out.append(Gap("scenarios", m["label"], "blank", "placeholder tile", [m["note"]]))
    return out


def framework(d: dict) -> list[Gap]:
    f = d.get("framework") or {}
    out = []
    for g in f.get("gates") or []:
        if g.get("status") == "n/a" or not _num(g.get("value")):
            out.append(
                Gap(
                    "framework",
                    g.get("id", "?"),
                    "blank",
                    "gate n/a",
                    [str(g.get("detail") or g.get("basis") or "")],
                )
            )
    if not any(_num(y.get("owner_eps")) for y in f.get("owner_years") or []):
        out.append(Gap("framework", "owner EPS bridge", "blank", "no fiscal year with owner EPS"))
    bb = f.get("buybacks") or []
    if not bb or not any(_num(b.get("dollars")) for b in bb):
        out.append(Gap("framework", "buybacks", "info", "no buyback dollars"))
    if not (f.get("trend") or {}).get("readings"):
        out.append(Gap("framework", "growth trend", "blank", "no YoY readings"))
    return out


def technicals(d: dict) -> list[Gap]:
    return [] if d.get("technicals") else [Gap("technicals", "tab", "blank", "no prices")]


def company(d: dict) -> list[Gap]:
    c = d.get("company") or {}
    p = c.get("profile") or {}
    out = []
    for k in ("industry", "address"):
        if not p.get(k):
            out.append(Gap("company", k, "info", "not in EDGAR submissions"))
    for k, sub, why in (("beta", "value", "reason"), ("piotroski", "score", "reason")):
        x = p.get(k) or {}
        if k == "piotroski" and _num(x.get("partial_score")):
            # "N of M tests": shown, with the tests the statements cannot support.
            out.append(Gap("company", k, "partial", str(x.get("summary"))))
        elif not _num(x.get(sub)):
            out.append(Gap("company", k, "blank", str(x.get(why) or "no data")))
    if not ((ins := c.get("insiders") or {}).get("trades")):
        why = ins.get("reason") or "no Form 4 trades"
        out.append(Gap("company", "insider trades", "info", why))
    return out


def company_gaps(d: dict, charts: list[str] | None = None) -> list[Gap]:
    return [
        *overview(d),
        *financials(d),
        *operations(d, charts),
        *valuation_tab(d),
        *scenarios(d),
        *framework(d),
        *technicals(d),
        *company(d),
    ]


def summary_row(ticker: str, gaps: list[Gap]) -> dict[str, str]:
    """Blank / partial counts per tab, for the all-companies table."""
    row = {"ticker": ticker}
    row["build"] = "stale" if any(g.kind == "stale" for g in gaps) else "ok"
    for t in TABS[1:]:
        b = sum(g.tab == t and g.kind == "blank" for g in gaps)
        p = sum(g.tab == t and g.kind == "partial" for g in gaps)
        row[t] = "ok" if not (b or p) else f"{b}b" + (f"+{p}p" if p else "")
    return row


def markdown(ticker: str, gaps: list[Gap], info: bool = False) -> str:
    lines = [f"## {ticker}", ""]
    shown = [g for g in gaps if info or g.kind != "info"]
    if not shown:
        return "\n".join([*lines, "No blanks.", ""])
    for t in TABS:
        gs = [g for g in shown if g.tab == t]
        if not gs:
            continue
        lines.append(f"### {t}")
        for g in gs:
            why = f" <- {'; '.join(g.reasons)}" if g.reasons else ""
            lines.append(f"- [{g.kind}] {g.item}: {g.detail}{why}")
        lines.append("")
    return "\n".join(lines)


def report(rows: list[dict[str, str]], parts: list[str], missing: list[str]) -> str:
    """The whole report: one summary line per company, then each company's details."""
    head = ["ticker", *TABS]
    table = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    table += ["| " + " | ".join(r[k] for k in head) + " |" for r in rows]
    note = (
        "b = blank items, p = partly filled; build stale = a company file changed after "
        "the site was written. Reasons follow `<-`."
    )
    text = "\n".join(["# Dashboard gaps", "", note, "", *table, "", *parts])
    if missing:
        text += f"\nNot on the site (run `terminal site`): {', '.join(missing)}\n"
    return text
