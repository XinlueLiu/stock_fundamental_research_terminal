"""Phase 6 verification: our numbers against independent sources.

Three kinds of check, each producing ordinary CheckResults (so they land in the check
report and the dated discrepancy report):

1. Filing tie-out (`verify_filing`): every quarterly value built from companyfacts is
   compared with the same concept in the archived XBRL instance of the filing that first
   reported it. This proves the companyfacts pipeline (YTD differences, restatement
   handling) reproduces what the 10-Q / 10-K itself says.
2. Internal identities (`verify_identity`): region revenue sums to total revenue; content
   obligations split into current + non-current liabilities + off-balance-sheet.
3. Third-party cross-checks (`verify_crosscheck`): values read from aggregator sites and
   stored, dated, under companies/<T>/crosscheck/. A match passes; a mismatch is a flag that
   shows both numbers (aggregators are never inputs, so they cannot fail the gate). Known
   differences in definition are stated with the flag.
"""

from __future__ import annotations

import math
import sqlite3
from pathlib import Path

import yaml

from terminal.checks.rules import CheckResult

# companyfacts concepts used by the builder, per metric, for the filing tie-out (flows are
# compared on the quarter the filing reports directly; balances at the quarter end).
TIEOUT = {
    "revenue": ("us-gaap:Revenues", "flow"),
    "operating_income": ("us-gaap:OperatingIncomeLoss", "flow"),
    "net_income": ("us-gaap:NetIncomeLoss", "flow"),
    "cost_of_revenue": ("us-gaap:CostOfRevenue", "flow"),
    "marketing": ("us-gaap:MarketingExpense", "flow"),
    "tech_dev": ("us-gaap:ResearchAndDevelopmentExpense", "flow"),
    "g_and_a": ("us-gaap:GeneralAndAdministrativeExpense", "flow"),
    "sga": ("us-gaap:SellingGeneralAndAdministrativeExpense", "flow"),
    "eps_diluted": ("us-gaap:EarningsPerShareDiluted", "flow"),
    "cash": ("us-gaap:CashAndCashEquivalentsAtCarryingValue", "instant"),
    "total_assets": ("us-gaap:Assets", "instant"),
    "stockholders_equity": ("us-gaap:StockholdersEquity", "instant"),
}
REL_TOL = 0.0005


def _quarters(conn, ticker, metric):
    return {
        r["fiscal_period"]: r
        for r in conn.execute(
            """SELECT q.fiscal_period, q.value, q.start, q."end", q.concept, p.filing_accn,
                      p.filed, p.basis
               FROM quarters q JOIN periods p
               ON p.ticker=q.ticker AND p.fiscal_period=q.fiscal_period
               WHERE q.ticker=? AND q.metric=? AND q.view='reported' AND q.period_type='Q'
               AND q.value IS NOT NULL""",
            (ticker, metric),
        )
    }


def _quarters_as_filed(conn, ticker, metric):
    """`_quarters` in the currency of the filing: a foreign filer's quarters are stored in US$,
    and its untranslated values apart (decision 260). A US$ filer has none of those."""
    local = dict(
        conn.execute(
            "SELECT fiscal_period, value FROM quarters_reported_currency "
            "WHERE ticker=? AND metric=?",
            (ticker, metric),
        ).fetchall()
    )
    return {
        fp: {**dict(r), "value": local.get(fp, r["value"])}
        for fp, r in _quarters(conn, ticker, metric).items()
    }


def filing_tieout(
    conn: sqlite3.Connection,
    cache_dir: Path,
    ticker: str,
    cik: str,
    splits=None,
    bases=None,
    exclusions=None,
    overrides=None,
) -> list[CheckResult]:
    """Each quarter's value vs the filing that first reported it. Per-share values and share
    counts are on the split-adjusted basis in our store, so a filing's EPS is divided by
    `splits(filed)`: the product of the split ratios effective after that filing date.

    A filer in another currency is compared in that currency, before translation to US$.

    A period on a restated basis whose first filing predates the restatement has no
    three-month value on that basis in any filing (the restating 10-Q reports the half-year
    and Q2, not Q1). Those quarters are flagged as skipped, not failed.

    A later filing is read under the concept the build used as well as the tie-out's own
    (decision 182): when a company moves a line to a new tag and restates the period only
    under it (Intuitive's Q3 2018 10-Q: CostOfGoodsAndServicesSold for Q3 2017, the first
    filing's CostOfRevenue), the restating filing is the one that holds our number.

    A metric with its own concepts in company.yaml (`overrides`: concept_overrides) is tied to
    those first: BAM's net income is the common stockholders' line, and its NetIncomeLoss is
    another figure, before non-controlling interests.

    A three-month value that company.yaml `fact_exclusions` leaves out (decision 112: a
    quarter superseded by a later year-to-date basis) is not what the build used; the
    quarter is tied instead to the filings' own year-to-date figures, the year-to-date
    value in this filing less the previous one in the filing that first reported the
    previous quarter (decision 184)."""
    from terminal.sec.archive import path_of
    from terminal.sec.xbrl import parse_instance, precision

    rows = list(
        conn.execute(
            "SELECT accession, doc, filed FROM archive WHERE ticker=? AND kind='xbrl' "
            "AND complete=1",
            (ticker,),
        )
    )
    inst = {r["accession"]: path_of(cache_dir, cik, r["accession"], r["doc"]) for r in rows}
    filed_of = {r["accession"]: r["filed"] for r in rows}
    first_filing = {r.id: r.first_filing.isoformat() for r in (bases.restatements if bases else [])}
    cache: dict[str, dict] = {}

    def facts(acc):
        if acc not in cache:
            p = inst.get(acc)
            idx: dict = {}
            if p and p.is_file():
                for f in parse_instance(p.read_bytes()):
                    if f.dims:
                        continue
                    k = (f.concept, f.start, f.end)
                    if k not in idx or precision(f) > precision(idx[k]):
                        idx[k] = f
            cache[acc] = idx
        return cache[acc]

    later = sorted(inst, key=lambda a: filed_of.get(a, ""))

    from datetime import date

    excluded = {
        (e.concept, e.start, e.end, e.value) for e in (exclusions or []) if e.start is not None
    }

    out, flags, n_pass, n_restated, n_skipped, missing = [], [], 0, 0, 0, 0
    n_ytd = 0
    for metric, (concept, kind) in TIEOUT.items():
        tol = {"rel_tol": REL_TOL, "abs_tol": 0.006 if metric == "eps_diluted" else 0.5}
        qrows = _quarters_as_filed(conn, ticker, metric)
        for fp, r in qrows.items():
            acc = r["filing_accn"]
            if acc not in inst:
                missing += 1
                continue
            s, e = date.fromisoformat(r["start"]), date.fromisoformat(r["end"])
            span = (None if kind == "instant" else s, e)
            key = (concept, *span)
            used = r["concept"]
            if used and ":" not in used:
                used = f"{concept.split(':')[0]}:{used}"
            restated_keys = ([(used, *span)] if used and used != concept else []) + [key]

            def value_in(a, keys=(key,), metric=metric):
                f = next((f for k in keys if (f := facts(a).get(k)) is not None), None)
                if f is None:
                    return None
                v = f.value
                if metric == "eps_diluted" and splits:
                    v = v / splits(date.fromisoformat(filed_of[a]))
                return v

            own = [c if ":" in c else f"us-gaap:{c}" for c in (overrides or {}).get(metric, [])]
            want = value_in(acc, [(c, *span) for c in own] + [key])
            if want is None:
                continue  # e.g. Q4 (the 10-K reports the year) or a concept the filing lacks
            local = concept.split(":", 1)[-1]
            if kind == "flow" and (local, s, e, want) in excluded:
                ytd = _ytd_quarter(qrows, fp, concept, e, facts)
                if ytd is not None and math.isclose(r["value"], ytd[0], **tol):
                    n_ytd += 1
                    continue
                want_detail = (
                    f"{concept} {fp} three-month value {want:,.4f} is excluded (company.yaml);"
                    + (
                        f" the filings' year-to-date figures give {ytd[0]:,.4f} ({ytd[1]})"
                        if ytd is not None
                        else " the year-to-date figures are not in the archive"
                    )
                    + f"; ours {r['value']:,.4f}"
                )
                out.append(
                    CheckResult(
                        "verify_filing",
                        metric,
                        fp,
                        ytd[0] if ytd is not None else want,
                        r["value"],
                        "fail",
                        want_detail,
                    )
                )
                continue
            if math.isclose(r["value"], want, **tol):
                n_pass += 1
                continue
            # ours follows the latest filing; a later 10-Q / 10-K may have restated it.
            # For a restated period only filings on/after the restatement are on that basis.
            ff = first_filing.get(r["basis"] or "as_first_filed")
            newer = [
                (a, v)
                for a in later
                if filed_of.get(a, "") > r["filed"]
                and (ff is None or filed_of.get(a, "") >= ff)
                and (v := value_in(a, restated_keys)) is not None
            ]
            if newer and math.isclose(r["value"], newer[-1][1], **tol):
                n_restated += 1
                continue
            if ff is not None and filed_of.get(acc, "") < ff:
                n_skipped += 1
                flags.append(
                    CheckResult(
                        "verify_filing",
                        metric,
                        fp,
                        want,
                        r["value"],
                        "flag",
                        f"skipped: restated basis ({r['basis']}), no filing on or after "
                        f"{ff} reports this three-month value",
                    )
                )
                continue
            out.append(
                CheckResult(
                    "verify_filing",
                    metric,
                    fp,
                    want,
                    r["value"],
                    "fail",
                    f"{concept} in {acc} = {want:,.4f}"
                    + (f", latest {newer[-1][0]} = {newer[-1][1]:,.4f}" if newer else "")
                    + f"; ours {r['value']:,.4f}",
                )
            )
    detail = f"{n_pass} quarterly values match the filing that first reported them"
    if n_restated:
        detail += (
            f"; {n_restated} match a later filing that restated or reclassified them "
            "(ours uses the latest numbers)"
        )
    if n_ytd:
        detail += (
            f"; {n_ytd} whose three-month value company.yaml excludes match the filings' "
            "year-to-date figures"
        )
    if n_skipped:
        detail += (
            f"; {n_skipped} restated quarters have no three-month value in a filing on "
            "that basis (skipped)"
        )
    if missing:
        detail += f"; {missing} periods predate the archive"
    out.append(
        CheckResult(
            "verify_filing",
            None,
            None,
            None,
            n_pass + n_restated + n_ytd,
            "pass" if not out else "fail",
            detail,
        )
    )
    return out + flags


def _ytd_quarter(qrows: dict, fp: str, concept: str, end, facts) -> tuple[float, str] | None:
    """A quarter from the filings' year-to-date figures: the year-to-date value to `end` in
    the filing that first reported `fp`, less the previous quarter's year-to-date value in
    the filing that first reported that quarter (for Q2, the Q1 three months). None when a
    figure is missing."""
    from datetime import date

    y, q = fp[:4], int(fp[-1])
    first, prev = qrows.get(f"{y}Q1"), qrows.get(f"{y}Q{q - 1}")
    if q < 2 or first is None or prev is None:
        return None
    fy_start, prev_end = date.fromisoformat(first["start"]), date.fromisoformat(prev["end"])
    a = facts(qrows[fp]["filing_accn"]).get((concept, fy_start, end))
    b = facts(prev["filing_accn"]).get((concept, fy_start, prev_end))
    if a is None or b is None:
        return None
    return (
        a.value - b.value,
        f"{qrows[fp]['filing_accn']} year to date {a.value:,.0f} less "
        f"{prev['filing_accn']} {b.value:,.0f}",
    )


def identities(conn: sqlite3.Connection, ticker: str) -> list[CheckResult]:
    k, rnd = {}, {}
    for r in conn.execute(
        "SELECT metric, fiscal_period, value, rounding FROM filing_kpis WHERE ticker=?",
        (ticker,),
    ):
        k[(r["metric"], r["fiscal_period"])] = r["value"]
        rnd[(r["metric"], r["fiscal_period"])] = r["rounding"]
    rev = {fp: r["value"] for fp, r in _quarters(conn, ticker, "revenue").items()}
    out = []
    regions = ("revenue_ucan", "revenue_emea", "revenue_latam", "revenue_apac")
    n = n_ok = n_rounded = 0
    for fp, total in sorted(rev.items()):
        parts = [k.get((m, fp)) for m in regions]
        if None in parts:
            continue
        n += 1
        dvd = k.get(("revenue_dvd", fp), 0.0)  # streaming regions + DVD (until 2023Q3)
        # DVD revenue is tagged in $ millions, and the 10-K's full year only to $0.1B, so a
        # fourth quarter (year minus nine months) is known only within that rounding
        slack = max(1e6, sum(rnd.get((m, fp), 0.0) for m in (*regions, "revenue_dvd")))
        if math.isclose(sum(parts) + dvd, total, rel_tol=REL_TOL, abs_tol=slack):
            n_ok += 1
            n_rounded += slack > 1e6
        else:
            out.append(
                CheckResult(
                    "verify_identity",
                    "revenue_regions",
                    fp,
                    total,
                    sum(parts) + dvd,
                    "fail",
                    "UCAN + EMEA + LATAM + APAC + DVD vs total revenue",
                )
            )
    if n:
        out.append(
            CheckResult(
                "verify_identity",
                "revenue_regions",
                None,
                None,
                n_ok,
                "pass" if n_ok == n else "fail",
                f"regions (+ DVD while it existed) sum to total revenue in {n_ok} of {n} quarters"
                + (
                    f" ({n_rounded} only within the rounding of DVD revenue, which the 10-K "
                    "tags to $0.1B)"
                    if n_rounded
                    else ""
                ),
            )
        )
    bad = 0
    m = 0
    for (metric, fp), tot in k.items():
        if metric != "content_obligations":
            continue
        parts = [
            k.get((x, fp))
            for x in (
                "content_liabilities_current",
                "content_liabilities_noncurrent",
                "content_obligations_off_bs",
            )
        ]
        if None in parts:
            continue
        m += 1
        # the split is disclosed rounded to $0.1B
        if abs(sum(parts) - tot) > 0.15e9:
            bad += 1
            out.append(
                CheckResult(
                    "verify_identity",
                    "content_obligations",
                    fp,
                    tot,
                    sum(parts),
                    "flag",
                    "current + non-current content liabilities + "
                    "off-balance-sheet obligations vs total",
                )
            )
    if m:
        out.append(
            CheckResult(
                "verify_identity",
                "content_obligations",
                None,
                None,
                m,
                "pass" if not bad else "flag",
                f"content obligations add up in {m - bad} of {m} quarters",
            )
        )
    return out


# ---- third-party cross-checks ------------------------------------------------------------
def load_crosschecks(company_dir: Path) -> list[dict]:
    d = company_dir / "crosscheck"
    out = []
    for p in sorted(d.glob("*.yaml")) if d.is_dir() else []:
        doc = yaml.safe_load(p.read_text()) or {}
        doc["file"] = p.name
        out.append(doc)
    return out


def _ours(conn, ticker, spec: str) -> dict[str, float]:
    """A series name like `quarters.revenue`, or a sum `quarters.a+quarters.b` (periods
    where every part has a value), or `a|b`: the first with a value for a period (e.g. the
    XBRL figure, then the recast 8-K transcription in manual_inputs for earlier quarters).
    `quarters_reported_currency.revenue` is the figure in the filing currency (NT$ for TSMC)."""
    if "|" in spec:
        out: dict = {}
        for alt in reversed(spec.split("|")):
            out |= _ours(conn, ticker, alt)
        return out
    parts = []
    for part in spec.split("+"):
        table, metric = part.strip().split(".", 1)
        if table == "quarters":
            vals = {fp: r["value"] for fp, r in _quarters(conn, ticker, metric).items()}
        elif table == "quarters_reported_currency":
            vals = {
                r["fiscal_period"]: r["value"]
                for r in conn.execute(
                    "SELECT fiscal_period, value FROM quarters_reported_currency"
                    " WHERE ticker=? AND metric=?",
                    (ticker, metric),
                )
            }
        elif table == "filing_kpis":
            vals = {
                r["fiscal_period"]: r["value"]
                for r in conn.execute(
                    "SELECT fiscal_period, value FROM filing_kpis WHERE ticker=? AND metric=?",
                    (ticker, metric),
                )
            }
        elif table == "manual_inputs":
            vals = {
                r[0]: r[1]
                for r in conn.execute(
                    "SELECT fiscal_period, value FROM manual_inputs WHERE ticker=? AND metric=?",
                    (ticker, metric),
                )
            }
        else:
            raise ValueError(f"unknown series {part!r}")
        parts.append(vals)
    common = set(parts[0]).intersection(*parts[1:])
    return {fp: sum(p[fp] for p in parts) for fp in common}


def compare(doc: dict, conn: sqlite3.Connection, ticker: str) -> list[dict]:
    """One row per (series, period): theirs, ours (in their unit), status."""
    dec = doc.get("display_decimals", 2)
    rows = []
    for name, s in (doc.get("series") or {}).items():
        scale = float(s.get("scale", 1))
        ours = _ours(conn, ticker, s["ours"])
        for fp, theirs in (s.get("values") or {}).items():
            fp = str(fp)
            o = ours.get(fp)
            if o is None:
                status = "no_data"
                mine = None
            else:
                mine = o / scale
                # their display is rounded to `dec` decimals; allow that rounding plus a hair
                ok = abs(mine - theirs) <= 0.5 * 10**-dec + 1e-9 or math.isclose(
                    mine, theirs, rel_tol=0.005
                )
                status = "match" if ok else ("definition" if s.get("definition") else "differs")
            rows.append(
                {
                    "series": name,
                    "period": fp,
                    "theirs": theirs,
                    "ours": mine,
                    "status": status,
                    "definition": s.get("definition"),
                    "note": s.get("note"),
                    "source": doc.get("source"),
                    "read_on": str(doc.get("read_on")),
                    "file": doc["file"],
                }
            )
    return rows


def crosscheck_results(rows: list[dict]) -> list[CheckResult]:
    out = []
    by: dict[tuple, list[dict]] = {}
    for r in rows:
        by.setdefault((r["file"], r["series"]), []).append(r)
    for (file, series), rs in by.items():
        n_match = sum(r["status"] == "match" for r in rs)
        off = [r for r in rs if r["status"] in ("differs", "definition")]
        nodata = [r["period"] for r in rs if r["status"] == "no_data"]
        for r in off:
            why = f" ({r['definition']})" if r["status"] == "definition" else ""
            out.append(
                CheckResult(
                    "verify_crosscheck",
                    series,
                    r["period"],
                    r["theirs"],
                    r["ours"],
                    "flag",
                    f"{file}: theirs {r['theirs']}, ours {r['ours']:.4f}{why}",
                )
            )
        detail = f"{file}: {n_match} of {len(rs)} periods match"
        if nodata:
            detail += f"; we have no value for {', '.join(nodata)}"
        out.append(
            CheckResult(
                "verify_crosscheck",
                series,
                None,
                None,
                n_match,
                "pass" if not off and not nodata else "flag",
                detail,
            )
        )
    return out


def render_report(ticker: str, today: str, v: dict) -> str:
    """The dated discrepancy report (Markdown)."""
    L = [f"# {ticker} verification report, {today}\n"]
    a = v["archive"]
    L.append(
        f"Filing archive: {a['filings'] or 0} filings archived"
        + (f", {a['first']} to {a['last']}." if a["filings"] else ".")
        + "\n"
    )
    res = v["results"]

    def section(title, check):
        rs = [r for r in res if r.check == check]
        L.append(f"## {title}\n")
        if not rs:
            L.append("Nothing to check yet.\n")
            return
        for r in rs:
            if r.period is None:
                L.append(f"- **{r.status}**: {r.metric + ': ' if r.metric else ''}{r.detail}")
        bad = [r for r in rs if r.period is not None]
        if bad:
            L.append("\n| status | series | period | source | ours | detail |")
            L.append("|---|---|---|---|---|---|")
            for r in bad:
                L.append(
                    f"| {r.status} | {r.metric} | {r.period} | {_n(r.expected)} | "
                    f"{_n(r.actual)} | {r.detail} |"
                )
        L.append("")

    section("1. Our numbers against the filings themselves", "verify_filing")
    section("2. Identities", "verify_identity")
    section("3. Third-party cross-checks", "verify_crosscheck")
    defs = {}
    for r in v["crosscheck"]:
        if r["definition"]:
            defs[(r["file"], r["series"])] = r["definition"]
    if defs:
        L.append("### Known differences in definition\n")
        for (f, s), d in defs.items():
            L.append(f"- **{s}** ({f}): {d}")
        L.append("")
    return "\n".join(L) + "\n"


def _n(x):
    if x is None:
        return "—"
    return f"{x:,.4f}" if abs(x) < 1e4 else f"{x:,.0f}"
