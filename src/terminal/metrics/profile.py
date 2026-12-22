"""Company profile from filings, plus computed beta and Piotroski F-score.

- Identity (SIC industry, exchange, state of incorporation, address, filer category): the
  EDGAR submissions document.
- Officers, CEO included: the latest title each insider gave on their own Form 4.
- Headcount: the sentence in the latest annual report (10-K Item 1, human capital; 20-F
  Item 6.D; a 40-F's annual information form).
- Website and description: company.yaml `profile`, entered by you [L]. Its cited CEO, HQ,
  exchanges, industry, incorporation and headcount fill only what the filings leave blank.
- Beta: monthly price returns against the benchmark in framework.yaml.
- Piotroski F-score: the nine tests of Piotroski (2000) on the last two fiscal years.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import date, datetime
from pathlib import Path

from terminal.company import Company, ManualProfile
from terminal.metrics import basis
from terminal.prices.store import adjusted
from terminal.sec import form4
from terminal.sec.filings import ANNUAL_FORMS, parse_headcount


def identity(submissions: dict | None) -> dict:
    if not submissions:
        return {}
    a = (submissions.get("addresses") or {}).get("business") or {}
    return {
        "edgar_name": submissions.get("name"),
        "sic": submissions.get("sic"),
        "industry": submissions.get("sicDescription"),
        "exchanges": submissions.get("exchanges") or [],
        "state_of_incorporation": submissions.get("stateOfIncorporation"),
        "filer_category": submissions.get("category"),
        "address": ", ".join(
            x
            for x in (a.get("street1"), a.get("city"), a.get("stateOrCountry"), a.get("zipCode"))
            if x
        ),
        "phone": submissions.get("phone"),
        "source": "[filed] EDGAR submissions",
    }


def load_submissions(cache_dir: Path, cik: str | None) -> dict | None:
    from terminal.sec.filings import submissions_key

    if cik is None:  # no SEC filer (decision 121)
        return None
    p = cache_dir / submissions_key(cik)
    return json.loads(p.read_text()) if p.is_file() else None


def ceo(officers: list[dict]) -> list[dict]:
    def is_ceo(role: str) -> bool:
        r = role.lower()
        return "chief executive" in r or any(w.strip(" ,;") in ("ceo", "co-ceo") for w in r.split())

    return [o for o in officers if is_ceo(o["role"] or "")]


def iso_as_of(stated: str) -> str:
    """A headcount's as-of date in ISO form, as the site shows dates ("December 31, 2025"
    2025-12-31); words that are not a day ("the end of 2025", "fiscal 2026 year-end") are
    kept as the filing states them, never given an invented day."""
    try:
        return datetime.strptime(stated, "%B %d, %Y").date().isoformat()
    except ValueError:
        return stated


def headcount(conn: sqlite3.Connection, ticker: str) -> dict | None:
    r = conn.execute(
        """SELECT t.value, t.text, t.accession, t.filed, f.form FROM filing_text_facts t
           LEFT JOIN filings f ON f.ticker=t.ticker AND f.accession=t.accession
           WHERE t.ticker=? AND t.key='headcount' ORDER BY t.filed DESC LIMIT 1""",
        (ticker,),
    ).fetchone()
    if not r:
        return None
    # The as-of date and qualifier come from the stored quote itself, by the same parser.
    hc = parse_headcount(r["text"])
    return dict(r) | {
        "as_of": iso_as_of(hc.as_of) if hc else None,
        "as_of_filed": hc.as_of if hc else None,
        "qualifier": hc.qualifier if hc else None,
        "source": f"[filed] {r['form'] or 'annual report'} {r['accession']}",
    }


def headcount_reason(conn: sqlite3.Connection, company: Company) -> str | None:
    """Why the headcount is blank, or None when it is there."""
    t = company.config.ticker
    if headcount(conn, t):
        return None
    if not company.config.sec_filer:
        return "not an SEC filer"
    annual = conn.execute(
        f"""SELECT form FROM filings WHERE ticker=? AND form IN
            ({",".join("?" * len(ANNUAL_FORMS))}) ORDER BY filed DESC LIMIT 1""",
        (t, *ANNUAL_FORMS),
    ).fetchone()
    if not annual:
        return "no 10-K, 20-F or 40-F on EDGAR"
    return f"the latest {annual['form']} states no single as-of headcount"


# ---- beta -----------------------------------------------------------------------------------
def _monthly(px: list[tuple[date, float]]) -> dict[str, float]:
    out: dict[str, float] = {}
    for d, c in px:
        out[d.strftime("%Y-%m")] = c  # last close in the month wins
    return out


def beta(conn: sqlite3.Connection, ticker: str, bench: str, months: int = 60) -> dict:
    a, b = _monthly(adjusted(conn, ticker)), _monthly(adjusted(conn, bench))
    if not a or not b:
        missing = bench if a else ticker
        return {"value": None, "reason": f"no prices for {missing}", "benchmark": bench}
    keys = sorted(set(a) & set(b))
    # drop the current (partial) month so every return is month-end to month-end
    last_a = max(d for d, _ in adjusted(conn, ticker))
    keys = [k for k in keys if k < last_a.strftime("%Y-%m")][-(months + 1) :]
    ra = [a[k2] / a[k1] - 1 for k1, k2 in zip(keys, keys[1:], strict=False)]
    rb = [b[k2] / b[k1] - 1 for k1, k2 in zip(keys, keys[1:], strict=False)]
    n = len(ra)
    if n < 24:
        return {"value": None, "reason": f"{n} monthly returns, need 24", "benchmark": bench}
    ma, mb = sum(ra) / n, sum(rb) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb, strict=True)) / (n - 1)
    var = sum((y - mb) ** 2 for y in rb) / (n - 1)
    return {
        "value": cov / var if var else None,
        "months": n,
        "from": keys[0],
        "to": keys[-1],
        "benchmark": bench,
        "formula": "cov(monthly returns, benchmark) / var(benchmark); price only, no dividends",
    }


# ---- Piotroski F-score ---------------------------------------------------------------------
# Input names for the n/a details.
NI, OCF, REV = "net income", "operating cash flow", "revenue"
GP, SH = "gross profit", "diluted shares"
TA, CA, CL, LTD = "total assets", "current assets", "current liabilities", "long-term debt"


def _fy(conn, ticker: str, metric: str) -> dict[int, float]:
    return {
        int(r["fiscal_period"][:4]): r["value"]
        for r in conn.execute(
            """SELECT fiscal_period, value FROM quarters WHERE ticker=? AND metric=?
               AND view='reported' AND period_type='FY' AND value IS NOT NULL""",
            (ticker, metric),
        )
    }


def _q4_instant(conn, ticker: str, metric: str) -> dict[int, float]:
    """Year-end balance: the instant value at the fiscal Q4 end."""
    return {
        int(r["fiscal_period"][:4]): r["value"]
        for r in conn.execute(
            """SELECT fiscal_period, value FROM quarters WHERE ticker=? AND metric=?
               AND view='reported' AND fiscal_period LIKE '%Q4' AND value IS NOT NULL""",
            (ticker, metric),
        )
    }


def _years(d: dict[int, float]) -> str:
    return ", ".join(f"FY{k}" for k in sorted(d)) or "none"


def _lacks(needs: list[tuple[str, dict[int, float], int]]) -> str:
    """A test's n/a detail: each input it needed and the fiscal years that input lacks."""
    miss: dict[str, list[int]] = {}
    for name, d, k in needs:
        if d.get(k) is None:
            miss.setdefault(name, []).append(k)
    if not miss:  # inputs present but a zero denominator
        return "n/a"
    return "n/a: no " + "; no ".join(
        f"{n} for " + ", ".join(f"FY{k}" for k in sorted(set(ys))) for n, ys in miss.items()
    )


# How the statements lack an input that is absent in every year on file.
_ABSENT = {
    GP: "no gross profit line",
    CA: "no current/non-current split",
    CL: "no current/non-current split",
    LTD: "no long-term debt line",
}


def _structural(needs: list[tuple[str, dict[int, float], int]]) -> str | None:
    """Why a test is structurally not applicable: every input it lacks is absent from the
    company's figures in every year on file. None when any lacking input
    exists in some year (a one-year gap, not a statement that lacks the line)."""
    lacking = [(name, d) for name, d, k in needs if d.get(k) is None]
    if not lacking or any(d for _, d in lacking):
        return None
    whys = dict.fromkeys(_ABSENT.get(n, f"no {n} in any year on file") for n, _ in lacking)
    return "; ".join(whys)


# Short test names for the "N of M tests" summary.
_SHORT = {"Leverage down": "leverage", "Current ratio up": "current ratio"}
_SHORT |= {"Gross margin up": "gross margin", "Asset turnover up": "asset turnover"}
_SHORT |= {"No dilution": "dilution", "CFO > net income (accruals)": "accruals"}


def _break_detail(a: basis.BasisKey | None, b: basis.BasisKey | None, p: int, y: int) -> str:
    """What differs between two years' comparability keys: the basis, or an acquisition's
    footprint (`lone_star` partial in FY2025, full in FY2026)."""
    if a is None or b is None:
        return ""
    if a[0] != b[0]:
        return f" ({a[0]} in FY{p}, {b[0]} in FY{y})"
    fa, fb = dict(a[1]), dict(b[1])
    diff = [
        f"{i} {fa.get(i, 'none')} in FY{p}, {fb.get(i, 'none')} in FY{y}"
        for i in sorted(set(fa) | set(fb))
        if fa.get(i, "none") != fb.get(i, "none")
    ]
    return f" ({'; '.join(diff)})" if diff else ""


def piotroski(conn: sqlite3.Connection, ticker: str, year: int | None = None) -> dict:
    ni, ocf, rev = (_fy(conn, ticker, m) for m in ("net_income", "operating_cash_flow", "revenue"))
    gp, sh = _fy(conn, ticker, "gross_profit"), _fy(conn, ticker, "diluted_shares")
    ta, ca, cl, ltd = (
        _q4_instant(conn, ticker, m)
        for m in ("total_assets", "current_assets", "current_liabilities", "long_term_debt")
    )
    years = sorted(set(ni) & set(ta))
    year = year or (years[-1] if years else None)
    if year is None or year - 2 not in ta:
        # Name the year-ends on file, so the gap says which balance sheet to add.
        return {
            "score": None,
            "year": year,
            "reason": "needs three year-end balance sheets"
            + (f" (FY{year - 2} to FY{year}); total assets on file: {_years(ta)}" if year else ""),
            "tests": [],
        }
    y, p, pp = year, year - 1, year - 2
    keys = basis.period_keys(conn, ticker)
    if keys and not basis.comparable(keys.get(f"{y}FY"), keys.get(f"{p}FY")):
        return {
            "score": None,
            "year": year,
            "reason": f"basis break between FY{p} and FY{y}"
            + _break_detail(keys.get(f"{p}FY"), keys.get(f"{y}FY"), p, y),
            "tests": [],
        }

    def g(d, k):
        return d.get(k)

    def roa(k, prev):
        return g(ni, k) / g(ta, prev) if g(ni, k) is not None and g(ta, prev) else None

    def ratio(num, den, k):
        return g(num, k) / g(den, k) if g(num, k) is not None and g(den, k) else None

    tests = []

    def t(name, ok, detail, needs):
        """One test; when it cannot be decided, the detail names the inputs it lacks, and
        `na` says why when the statements never carry them."""
        na = _structural(needs) if ok is None else None
        if ok is None:
            detail = f"n/a: {na} (none in any year on file)" if na else _lacks(needs)
        tests.append(
            {"test": name, "pass": None if ok is None else bool(ok), "detail": detail, "na": na}
        )

    r_y, r_p = roa(y, p), roa(p, pp)
    cfo = g(ocf, y) / g(ta, p) if g(ocf, y) is not None and g(ta, p) else None
    t(
        "ROA > 0",
        None if r_y is None else r_y > 0,
        f"NI / opening assets = {r_y:.4f}" if r_y is not None else "n/a",
        [(NI, ni, y), (TA, ta, p)],
    )
    t(
        "CFO > 0",
        None if cfo is None else cfo > 0,
        f"OCF / opening assets = {cfo:.4f}" if cfo is not None else "n/a",
        [(OCF, ocf, y), (TA, ta, p)],
    )
    t(
        "ROA up",
        None if None in (r_y, r_p) else r_y > r_p,
        f"{r_y:.4f} vs {r_p:.4f}" if None not in (r_y, r_p) else "n/a",
        [(NI, ni, y), (NI, ni, p), (TA, ta, p), (TA, ta, pp)],
    )
    t(
        "CFO > net income (accruals)",
        None if None in (g(ocf, y), g(ni, y)) else g(ocf, y) > g(ni, y),
        "OCF vs NI",
        [(OCF, ocf, y), (NI, ni, y)],
    )
    lev_y = (
        g(ltd, y) / ((g(ta, y) + g(ta, p)) / 2)
        if None not in (g(ltd, y), g(ta, y), g(ta, p))
        else None
    )
    lev_p = (
        g(ltd, p) / ((g(ta, p) + g(ta, pp)) / 2)
        if None not in (g(ltd, p), g(ta, p), g(ta, pp))
        else None
    )
    t(
        "Leverage down",
        None if None in (lev_y, lev_p) else lev_y < lev_p,
        f"LT debt / avg assets {lev_y:.4f} vs {lev_p:.4f}" if None not in (lev_y, lev_p) else "n/a",
        [(LTD, ltd, y), (LTD, ltd, p), (TA, ta, y), (TA, ta, p), (TA, ta, pp)],
    )
    cr_y, cr_p = ratio(ca, cl, y), ratio(ca, cl, p)
    t(
        "Current ratio up",
        None if None in (cr_y, cr_p) else cr_y > cr_p,
        f"{cr_y:.3f} vs {cr_p:.3f}" if None not in (cr_y, cr_p) else "n/a",
        [(CA, ca, y), (CA, ca, p), (CL, cl, y), (CL, cl, p)],
    )
    t(
        "No dilution",
        None if None in (g(sh, y), g(sh, p)) else g(sh, y) <= g(sh, p),
        "diluted weighted-average shares, split-adjusted",
        [(SH, sh, y), (SH, sh, p)],
    )
    gm_y, gm_p = ratio(gp, rev, y), ratio(gp, rev, p)
    t(
        "Gross margin up",
        None if None in (gm_y, gm_p) else gm_y > gm_p,
        f"{gm_y:.4f} vs {gm_p:.4f}" if None not in (gm_y, gm_p) else "n/a",
        [(GP, gp, y), (GP, gp, p), (REV, rev, y), (REV, rev, p)],
    )
    at_y = g(rev, y) / g(ta, p) if g(rev, y) is not None and g(ta, p) else None
    at_p = g(rev, p) / g(ta, pp) if g(rev, p) is not None and g(ta, pp) else None
    t(
        "Asset turnover up",
        None if None in (at_y, at_p) else at_y > at_p,
        f"{at_y:.4f} vs {at_p:.4f}" if None not in (at_y, at_p) else "n/a",
        [(REV, rev, y), (REV, rev, p), (TA, ta, p), (TA, ta, pp)],
    )
    return _scored(y, tests)


def _scored(y: int, tests: list[dict]) -> dict:
    """The F-score of nine tests; "N of M tests" when every undecided test is structurally
    not applicable (`score` stays None, so nothing reads it as out of 9); else blank."""
    known = [x for x in tests if x["pass"] is not None]
    missing = [x for x in tests if x["pass"] is None]
    passed = sum(x["pass"] for x in known)
    partial = bool(missing) and all(x["na"] for x in missing)
    na = [{"test": x["test"], "why": x["na"]} for x in missing if partial]
    notes = "".join(f"; {_SHORT.get(x['test'], x['test'])} n/a: {x['why']}" for x in na)
    summary = (
        f"{passed} / 9 (FY{y})"
        if not missing
        else f"{passed} of {len(known)} tests (FY{y}{notes})"
        if partial
        else None
    )
    return {
        "year": y,
        "score": passed if not missing else None,
        "partial_score": passed if partial else None,
        "tested": len(known),
        "not_applicable": na,
        "summary": summary,
        "tests": tests,
        "reason": None
        if not missing or partial
        else f"{len(missing)} of 9 tests lack data: {', '.join(x['test'] for x in missing)}",
    }


# ---- manual fallback -------------------------------------------------------------------------
# company.yaml profile field -> the view key it stands in for (the EDGAR submissions value).
MANUAL_KEYS = {
    "industry": "industry",
    "exchanges": "exchanges",
    "hq": "address",
    "incorporated": "state_of_incorporation",
}


def with_manual(p: dict, manual: ManualProfile) -> dict:
    """Fill what EDGAR left blank from the cited company.yaml profile. EDGAR and Form 4
    values always win; each filled key gets its citation in `sources` (key -> label, url),
    so a key without one is from the filings."""
    src: dict[str, dict] = {}

    def cite(key: str, c, label: str | None = None) -> None:
        src[key] = {"label": label or f"[L] {c.source}, {c.as_of.isoformat()}", "url": c.url}

    for field, key in MANUAL_KEYS.items():
        m = getattr(manual, field)
        if m and not p.get(key):  # EDGAR's "" (ASML's state) counts as blank
            p[key] = m.value
            cite(key, m)
    if manual.ceo and not p["ceo"]:
        c = manual.ceo
        p["ceo"] = [{"insider": c.name, "insider_filed": None, "role": c.role, "filed": None}]
        cite("ceo", manual.ceo)
    if (h := manual.headcount) and not p["headcount"]:
        label = f"[L] {h.source}"  # as_of is the count's own date, shown beside the value
        hc = {"value": h.value, "as_of": h.as_of.isoformat(), "as_of_filed": None}
        hc |= {"qualifier": None, "source": label}
        p |= {"headcount": hc, "headcount_reason": None}
        cite("headcount", h, label)
    return p | {"sources": src}


def view(conn: sqlite3.Connection, company: Company, cache_dir: Path, rules: dict) -> dict:
    t = company.config.ticker
    offs = form4.officers(conn, t, company.config.insider_names)
    bench = rules.get("benchmark") or {}
    filed = {
        **identity(load_submissions(cache_dir, company.config.cik)),
        "name": company.config.name,
        "cik": company.config.cik,
        "manual": company.config.profile.model_dump(mode="json", exclude_none=True),
        "ceo": ceo(offs),
        "officers": [o for o in offs if o["role"] and o["role"] != "Director"][:12],
        "directors": [o["insider"] for o in offs if "Director" in (o["role"] or "")],
        "headcount": headcount(conn, t),
        "headcount_reason": headcount_reason(conn, company),
        "beta": beta(conn, t, bench.get("ticker", "SPY"), bench.get("beta_months", 60)),
        "piotroski": piotroski(conn, t),
    }
    return with_manual(filed, company.config.profile)
