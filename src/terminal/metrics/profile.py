"""Company profile from filings, plus computed beta and Piotroski F-score.

- Identity (SIC industry, exchange, state of incorporation, address, filer category): the
  EDGAR submissions document.
- Officers, CEO included: the latest title each insider gave on their own Form 4.
- Headcount: the sentence in the latest 10-K (Item 1, human capital).
- Website and description: company.yaml `profile`, entered by you [L].
- Beta: monthly price returns against the benchmark in framework.yaml.
- Piotroski F-score: the nine tests of Piotroski (2000) on the last two fiscal years.
"""

from __future__ import annotations

import json
import sqlite3
from datetime import date
from pathlib import Path

from terminal.company import Company
from terminal.metrics import basis
from terminal.prices.store import adjusted
from terminal.sec import form4
from terminal.sec.filings import parse_headcount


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


def headcount(conn: sqlite3.Connection, ticker: str) -> dict | None:
    r = conn.execute(
        """SELECT value, text, accession, filed FROM filing_text_facts
           WHERE ticker=? AND key='headcount' ORDER BY filed DESC LIMIT 1""",
        (ticker,),
    ).fetchone()
    if not r:
        return None
    # The as-of date and qualifier come from the stored quote itself, by the same parser.
    hc = parse_headcount(r["text"])
    return dict(r) | {
        "as_of": hc.as_of if hc else None,
        "qualifier": hc.qualifier if hc else None,
        "source": f"[filed] 10-K {r['accession']}",
    }


def headcount_reason(conn: sqlite3.Connection, company: Company) -> str | None:
    """Why the headcount is blank, or None when it is there."""
    t = company.config.ticker
    if headcount(conn, t):
        return None
    if not company.config.sec_filer:
        return "not an SEC filer"
    if not conn.execute("SELECT 1 FROM filings WHERE ticker=? AND form='10-K'", (t,)).fetchone():
        return "files no 10-K (foreign issuer)"
    return "the latest 10-K states no single as-of headcount"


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
        return {
            "score": None,
            "year": year,
            "reason": "needs three year-end balance sheets",
            "tests": [],
        }
    y, p, pp = year, year - 1, year - 2
    keys = basis.period_keys(conn, ticker)
    if keys and not basis.comparable(keys.get(f"{y}FY"), keys.get(f"{p}FY")):
        return {
            "score": None,
            "year": year,
            "reason": f"basis break between FY{p} and FY{y}",
            "tests": [],
        }

    def g(d, k):
        return d.get(k)

    def roa(k, prev):
        return g(ni, k) / g(ta, prev) if g(ni, k) is not None and g(ta, prev) else None

    def ratio(num, den, k):
        return g(num, k) / g(den, k) if g(num, k) is not None and g(den, k) else None

    tests = []

    def t(name, ok, detail):
        tests.append({"test": name, "pass": None if ok is None else bool(ok), "detail": detail})

    r_y, r_p = roa(y, p), roa(p, pp)
    cfo = g(ocf, y) / g(ta, p) if g(ocf, y) is not None and g(ta, p) else None
    t(
        "ROA > 0",
        None if r_y is None else r_y > 0,
        f"NI / opening assets = {r_y:.4f}" if r_y is not None else "n/a",
    )
    t(
        "CFO > 0",
        None if cfo is None else cfo > 0,
        f"OCF / opening assets = {cfo:.4f}" if cfo is not None else "n/a",
    )
    t(
        "ROA up",
        None if None in (r_y, r_p) else r_y > r_p,
        f"{r_y:.4f} vs {r_p:.4f}" if None not in (r_y, r_p) else "n/a",
    )
    t(
        "CFO > net income (accruals)",
        None if None in (g(ocf, y), g(ni, y)) else g(ocf, y) > g(ni, y),
        "OCF vs NI",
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
    )
    cr_y, cr_p = ratio(ca, cl, y), ratio(ca, cl, p)
    t(
        "Current ratio up",
        None if None in (cr_y, cr_p) else cr_y > cr_p,
        f"{cr_y:.3f} vs {cr_p:.3f}" if None not in (cr_y, cr_p) else "n/a",
    )
    t(
        "No dilution",
        None if None in (g(sh, y), g(sh, p)) else g(sh, y) <= g(sh, p),
        "diluted weighted-average shares, split-adjusted",
    )
    gm_y, gm_p = ratio(gp, rev, y), ratio(gp, rev, p)
    t(
        "Gross margin up",
        None if None in (gm_y, gm_p) else gm_y > gm_p,
        f"{gm_y:.4f} vs {gm_p:.4f}" if None not in (gm_y, gm_p) else "n/a",
    )
    at_y = g(rev, y) / g(ta, p) if g(rev, y) is not None and g(ta, p) else None
    at_p = g(rev, p) / g(ta, pp) if g(rev, p) is not None and g(ta, pp) else None
    t(
        "Asset turnover up",
        None if None in (at_y, at_p) else at_y > at_p,
        f"{at_y:.4f} vs {at_p:.4f}" if None not in (at_y, at_p) else "n/a",
    )
    known = [x for x in tests if x["pass"] is not None]
    return {
        "year": y,
        "score": sum(x["pass"] for x in known) if len(known) == 9 else None,
        "partial": sum(x["pass"] for x in known),
        "tested": len(known),
        "tests": tests,
        "reason": None if len(known) == 9 else f"{9 - len(known)} tests lack data",
    }


def view(conn: sqlite3.Connection, company: Company, cache_dir: Path, rules: dict) -> dict:
    t = company.config.ticker
    offs = form4.officers(conn, t)
    bench = rules.get("benchmark") or {}
    return {
        **identity(load_submissions(cache_dir, company.config.cik)),
        "name": company.config.name,
        "cik": company.config.cik,
        "manual": company.config.profile,
        "ceo": ceo(offs),
        "officers": [o for o in offs if o["role"] and o["role"] != "Director"][:12],
        "directors": [o["insider"] for o in offs if "Director" in (o["role"] or "")],
        "headcount": headcount(conn, t),
        "headcount_reason": headcount_reason(conn, company),
        "beta": beta(conn, t, bench.get("ticker", "SPY"), bench.get("beta_months", 60)),
        "piotroski": piotroski(conn, t),
    }
