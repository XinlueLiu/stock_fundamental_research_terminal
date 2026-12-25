"""Report generator: a Markdown research report with every computed number filled in and
the judgment sections left as prompts for you (and Claude) to write.

The skeleton follows the terminal's phases. Numbers come from the same views the site
uses, so a report never shows a value the checks held back.
"""

from __future__ import annotations

from datetime import date


def _pct(v, d=1, sign=True):
    return "—" if v is None else (f"{v * 100:+.{d}f}%" if sign else f"{v * 100:.{d}f}%")


def _usd(v, d=2):
    return "—" if v is None else f"${v:,.{d}f}"


def _bn(v):
    return "—" if v is None else f"${v / 1e9:,.2f}B"


def _write(label: str) -> str:
    return f"> **{label}:** _to write_\n"


def render(
    ticker: str,
    name: str,
    fw: dict,
    val: dict | None,
    comp: dict,
    pos: dict | None,
    checks: dict,
    today: date,
) -> str:
    L: list[str] = []
    a = L.append
    a(f"# {name} ({ticker}): research report, {today.isoformat()}\n")
    a(
        f"Checks: **{checks.get('status')}** (run {checks.get('run_id')}, {checks.get('fails', 0)} "
        f"fail, {checks.get('flags', 0)} flag). Values held back by a failing check are left out.\n"
    )
    price = fw.get("price")
    a(f"Price {_usd(price)} ({fw.get('price_date') or 'no price'}).\n")

    a("## Phase 1. Business and financials\n")
    p = comp.get("profile") or {}
    hc = p.get("headcount") or {}
    a(
        f"- Industry (SIC): {p.get('industry') or '—'}; "
        f"exchange: {', '.join(p.get('exchanges') or []) or '—'}"
    )
    a("- CEO: " + (", ".join(f"{c['insider']} ({c['role']})" for c in p.get("ceo") or []) or "—"))
    a(f"- Headcount: {hc.get('value'):,.0f} ({hc.get('source')})" if hc else "- Headcount: —")
    pio = p.get("piotroski") or {}
    a(
        "- Piotroski F-score: "
        + (pio.get("summary") or f"— (FY{pio.get('year')}: {pio.get('reason') or 'no data'})")
    )
    b = p.get("beta") or {}
    a(
        f"- Beta vs {b.get('benchmark')}: {b['value']:.2f} ({b.get('months')} months)"
        if b.get("value") is not None
        else f"- Beta: — ({b.get('reason')})"
    )
    a("")
    a(_write("Business overview, revenue streams, moat"))

    a("## Phase 2. Quality\n")
    for g in fw.get("gates") or []:
        g = g if isinstance(g, dict) else g.__dict__
        a(
            f"- {g.get('label')}: {g.get('status')}"
            + (f" ({g['detail']})" if g.get("detail") else "")
        )
    a("")
    a(_write("Is the quality real?"))

    a("## Phase 3. Judgment layer\n")
    for y in fw.get("owner_years") or []:
        y = y if isinstance(y, dict) else y.__dict__
        a(
            f"- FY{y['year']} owner EPS: {_usd(y.get('owner_eps'))} vs reported "
            f"{_usd(y.get('reported_eps'))}"
            + (" (open: " + ", ".join(y["missing"]) + ")" if y.get("missing") else "")
        )
    tr = fw.get("trend")
    if tr:
        tr = tr if isinstance(tr, dict) else tr.__dict__
        a(f"- Trend tripwire A: {tr.get('status')}")
    for t in fw.get("tripwires") or []:
        t = t if isinstance(t, dict) else t.__dict__
        a(
            f"- Tripwire {t['id']}: {t['status']} (reading {t.get('reading')}, "
            f"{t['comparison']} {t['threshold']})"
            + (f"; still needs {t['needs']}" if t["status"] == "first sign" else "")
        )
    for pr in fw.get("premises") or []:
        a(
            f"- Premise {pr['id']}: {pr['status']}"
            + (f", contradicted by {', '.join(pr['contradiction'])}" if pr["contradiction"] else "")
        )
    est = comp.get("estimates") or {}
    for r in est.get("rows") or []:
        a(
            f"- Consensus {r['metric']} {r['period']}: {r['mean']:,.2f} ({r['date']}), revision "
            f"{_pct(r['revision'])} since {r['first_date']}"
            + (" — cut chain" if r["cut_chain"] else "")
        )
    a("")
    a(_write("Key debates and what settles them"))

    a("## Phase 4. Valuation\n")
    if val:
        for s in val.get("scenarios") or []:
            stated = s.get("exit_price")
            exit_text = f"{_usd(stated)} a share" if stated else f"{s.get('applied_multiple')}x"
            a(
                f"- {s['label']}: FY{val['end_year']} owner EPS {_usd(s.get('fy_end_owner_eps'))}, "
                f"{exit_text}, IRR {_pct(s.get('irr'))}"
                + ("; excluded from weighting" if s.get("excluded_from_weighting") else "")
            )
        w = val.get("weighted_irr")
        why = val.get("probability_note") or "—"
        a(f"- Probability-weighted IRR: {_pct(w) if w is not None else why}")
        base = next((x for x in val.get("scenarios") or [] if x["id"] == "base"), {})
        entry = base.get("entry_for_target") or {}
        for m, ln in (val.get("lines") or {}).items():
            a(
                f"- {m}x: 15% entry {_usd(entry.get(m))}, trim {_usd(ln.get('trim'))}, "
                f"sell most {_usd(ln.get('sell_most'))}"
            )
    else:
        a("- No scenarios.yaml yet.")
    a("")
    a(_write("What is priced in, and is that reasonable?"))

    a("## Phase 5. Position and decision\n")
    ins = (comp.get("insiders") or {}).get("summary") or {}
    if ins:
        a(
            f"- Insiders, last {ins['window_days']} days: "
            f"{ins['buys']['transactions']} open-market buys "
            f"({_usd(ins['buys']['value_usd'], 0)}), {ins['sells']['transactions']} sales "
            f"({_usd(ins['sells']['value_usd'], 0)}; "
            f"{_pct(ins['sells']['plan_10b5_1_share'], 0, False)} under 10b5-1 plans)"
        )
    if pos:
        c = pos.get("card")
        if c:
            a(
                f"- Mode: {c['mode']}; cap {_pct(c['cap'], 1, False)}; "
                f"weight {_pct(c['weight'], 2, False)}"
                + (
                    f"; deadline {c['deadline']} ({c['deadline_date']})"
                    if c.get("deadline")
                    else ""
                )
            )
        if pos.get("tax"):
            t = pos["tax"]
            a(f"- Position P/L: {_pct(t['pl_pct'])} on cost {_usd(t['cost'], 0)}")
        if pos.get("wash_sale"):
            w = pos["wash_sale"]
            a(
                "- Clean loss-sale window: "
                + (f"{w['window'][0]} to {w['window'][1]}" if w["window"] else "closed")
            )
        for e in (pos.get("calendar") or [])[:8]:
            a(f"- {e['date']}: {e['event']}" + (f" [{e['status']}]" if e["status"] else ""))
    a("")
    a(_write("Decision, size and what would change it"))
    return "\n".join(L) + "\n"
