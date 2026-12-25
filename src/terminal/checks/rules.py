"""Checkers. Each returns CheckResult rows; `fail` holds the value (and everything built
from it) back from reports, `flag` goes to the review list without holding anything.

Tolerances follow docs/CHECKS.md.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

import yaml

from terminal.judgment.adjustments import DEPENDS_ON
from terminal.metrics.series import Store, ttm
from terminal.normalize.concepts import FILED_METRICS, UNITS, candidates_for
from terminal.normalize.fx import is_translated

USD_1M = 1_000_000.0
EPS_TOL = 0.01


@dataclass
class CheckResult:
    check: str
    metric: str | None
    period: str | None
    expected: float | None
    actual: float | None
    status: str  # pass | fail | flag
    detail: str = ""
    view: str = "reported"


def _q(conn, ticker, view="reported", ptype=None):
    sql = """SELECT q.metric, q.fiscal_period, q.period_type, q.value, q.status, q.alt_value,
                    q.alt_original_ok, q.start, q."end", q.concept, q.formula, p.basis
             FROM quarters q LEFT JOIN periods p
               ON p.ticker = q.ticker AND p.fiscal_period = q.fiscal_period
             WHERE q.ticker=? AND q.view=?"""
    args = [ticker, view]
    if ptype:
        sql += " AND q.period_type=?"
        args.append(ptype)
    return {(r["fiscal_period"], r["metric"]): r for r in conn.execute(sql, args)}


# The built metrics quarter_sum checks besides the filed ones, as the filed metrics they are
# computed from (normalize/build.py): their rounding is the sum of their parts'.
DERIVED_PARTS = {
    "fcf": ("operating_cash_flow", "capex"),
    "fcf_ex_sbc": ("operating_cash_flow", "capex", "sbc"),
    "ebitda": ("operating_income", "depreciation_amortization"),
    "gross_profit": ("revenue", "cost_of_revenue"),
    "total_costs": ("revenue", "operating_income"),
}


def rounding_tolerance(
    rounding: dict[str, dict], metric: str, period: str, figures: int = 1
) -> dict | None:
    """A metric's company.yaml tolerance, if it covers `period`: one with `periods` (e.g.
    ["2015FY"]) holds only there, so a one-off gap in old filings doesn't loosen the rest.

    An entry gives either `usd` (a fixed tolerance) or `unit_usd`, the unit the company
    rounds the figure to (1e6: whole millions), or `unit_usd_from` where the unit changed
    over the years (decision 168); the tolerance is then half a unit for each
    rounded figure the check compares (`figures`). The `default` entry covers every dollar
    metric that has none of its own (a company that files all its figures in whole
    millions); share counts and per-share figures keep their own checks."""
    r = rounding.get(metric)
    if r is None and UNITS.get(metric) == "USD":
        r = rounding.get("default")
    if r is None or (r.get("periods") and period not in r["periods"]):
        return None
    if "unit_usd_from" in r:
        unit = _unit_in_force(r["unit_usd_from"], period)
        return None if unit is None else {**r, "usd": unit / 2 * figures}
    if "unit_usd" in r:
        return {**r, "usd": r["unit_usd"] / 2 * figures}
    return r


def _unit_in_force(steps: dict, period: str) -> float | None:
    """`unit_usd_from` maps the first fiscal period a company filed at a precision to that
    unit ({"2015Q1": 1000, "2019Q4": 100000, "2024Q1": 1000000}: MLM, decision 168). A
    quarter's checks compare year-to-date figures filed earlier in the same year, so the
    coarsest unit in force from Q1 to that quarter applies (the fiscal year: Q1 to Q4).
    Before the first step, or for a period that isn't a quarter or year, there is none."""

    def key(p: str) -> tuple[int, int] | None:
        if len(p) == 6 and p[:4].isdigit() and p[4:] in ("Q1", "Q2", "Q3", "Q4", "FY"):
            return int(p[:4]), 4 if p[4:] == "FY" else int(p[5])
        return None

    k = key(period)
    starts = sorted((key(str(p)), float(u)) for p, u in steps.items())
    if k is None or not starts or any(s is None for s, _ in starts):
        return None
    units = []
    for q in range(1, k[1] + 1):
        before = [u for s, u in starts if s <= (k[0], q)]
        if before:
            units.append(before[-1])
    return max(units) if units else None


def sum_tolerance(rounding: dict[str, dict], metric: str, period: str) -> dict | None:
    """quarter_sum's tolerance: four quarters and the year are five rounded figures; a built
    metric without its own entry adds its parts' tolerances (gross profit = revenue - cost)."""
    if metric in rounding or metric not in DERIVED_PARTS:
        return rounding_tolerance(rounding, metric, period, figures=5)
    parts = [rounding_tolerance(rounding, p, period, figures=5) for p in DERIVED_PARTS[metric]]
    if any(p is None for p in parts):
        return None
    reasons = sorted({p["reason"] for p in parts})
    return {
        "usd": sum(p["usd"] for p in parts),
        "reason": "sum of its parts: " + "; ".join(reasons),
    }


def quarter_sum(
    conn: sqlite3.Connection, ticker: str, rounding: dict[str, dict] | None = None
) -> list[CheckResult]:
    """Quarters add up to the fiscal year within $1M, or within a metric's `rounding`
    tolerance from company.yaml where the company states the figure rounded (MSFT gives
    intangible amortization in tenths of a billion)."""
    rows = _q(conn, ticker)
    rounding = rounding or {}
    fys = sorted({fp for fp, _ in rows if fp.endswith("FY")})
    out = []
    metrics = [m for m, d in FILED_METRICS.items() if d.kind == "duration" and d.additive]
    for fy in fys:
        y = fy[:4]
        for m in metrics + ["fcf", "fcf_ex_sbc", "ebitda", "gross_profit", "total_costs"]:
            total = rows.get((fy, m))
            qs = [rows.get((f"{y}Q{i}", m)) for i in range(1, 5)]
            if all(r is None or r["value"] is None for r in [total, *qs]):
                continue  # not reported by this company (e.g. no dividends)
            qb = sorted({q["basis"] or "as_first_filed" for q in qs if q is not None})
            fb = total["basis"] or "as_first_filed" if total is not None else None
            if total is not None and (len(qb) > 1 or (qb and fb not in qb)):
                out.append(
                    CheckResult(
                        "quarter_sum",
                        m,
                        fy,
                        None,
                        None,
                        "flag",
                        f"skipped: basis break (FY {fb}, quarters {', '.join(qb)})",
                    )
                )
                continue
            if (
                total is None
                or total["value"] is None
                or any(q is None or q["value"] is None for q in qs)
            ):
                out.append(
                    CheckResult(
                        "quarter_sum",
                        m,
                        fy,
                        None,
                        None,
                        "flag",
                        "FY or a quarter missing; not checked",
                    )
                )
                continue
            s = sum(q["value"] for q in qs)
            r = sum_tolerance(rounding, m, fy)
            tol = r["usd"] if r else USD_1M
            ok = abs(s - total["value"]) <= tol
            why = f"tolerance ${tol / 1e6:,.1f}M: {r['reason']}" if r else "tolerance $1M"
            out.append(
                CheckResult(
                    "quarter_sum",
                    m,
                    fy,
                    total["value"],
                    s,
                    "pass" if ok else "fail",
                    f"Q1+Q2+Q3+Q4 vs fiscal-year value, {why}",
                )
            )
    return out


def restatement_bridge(
    conn: sqlite3.Connection, ticker: str, bases, tol: float = USD_1M
) -> list[CheckResult]:
    """For each company.yaml bridge line: the first-filed fiscal-year value minus the
    restated one should equal the divested business's own figure (e.g. SIG revenue in the
    discontinued-operations note). Pass/fail, citing the note."""
    out = []
    for r in bases.restatements if bases else []:
        for b in r.bridge:
            p = conn.execute(
                """SELECT start, "end" FROM periods
                   WHERE ticker=? AND fiscal_period=? AND period_type='FY'""",
                (ticker, b.period),
            ).fetchone()
            restated = conn.execute(
                """SELECT value FROM quarters WHERE ticker=? AND metric=? AND view='reported'
                   AND fiscal_period=? AND period_type='FY'""",
                (ticker, b.metric, b.period),
            ).fetchone()
            first = None
            if p:
                cands = candidates_for(b.metric, {})
                for c in cands:
                    row = conn.execute(
                        """SELECT value FROM facts
                           WHERE ticker=? AND concept=? AND start=? AND "end"=?
                             AND is_original=1""",
                        (ticker, c, p["start"], p["end"]),
                    ).fetchone()
                    if row:
                        first = row["value"]
                        break
            if first is None or restated is None or restated["value"] is None:
                out.append(
                    CheckResult(
                        "restatement_bridge",
                        b.metric,
                        b.period,
                        None,
                        None,
                        "fail",
                        f"first-filed or restated value missing; expected {b.usd / 1e6:,.3f}M "
                        f"from {b.source}",
                    )
                )
                continue
            diff = first - restated["value"]
            ok = abs(diff - b.usd) <= tol
            out.append(
                CheckResult(
                    "restatement_bridge",
                    b.metric,
                    b.period,
                    b.usd,
                    diff,
                    "pass" if ok else "fail",
                    f"first filed {first / 1e6:,.3f}M - restated "
                    f"{restated['value'] / 1e6:,.3f}M = {diff / 1e6:,.3f}M; {b.source}; "
                    f"tolerance ${tol / 1e6:,.0f}M",
                )
            )
    return out


def decumulation(
    conn: sqlite3.Connection, ticker: str, rounding: dict[str, dict] | None = None
) -> list[CheckResult]:
    rounding = rounding or {}
    out = []
    for (fp, m), r in sorted(_q(conn, ticker, ptype="Q").items()):
        if r["alt_value"] is None or r["value"] is None:
            continue
        # a figure the company files rounded (company.yaml): two year-to-date totals and the
        # tagged quarter are three rounded figures
        rt = rounding_tolerance(rounding, m, fp, figures=3)
        ok = abs(r["alt_value"] - r["value"]) < (rt["usd"] if rt else 0.5)  # else exact, in dollars
        # An operating income with no concept of its own is worked out from the cost lines
        # (decision 310); every other row here is a tagged quarter.
        what = (
            "rebuilt from pre-tax income vs revenue less the operating cost lines, "
            if m == "operating_income" and r["concept"] is None
            else "YTD-derived quarter vs tagged 3-month value, "
        )
        detail = what + (
            f"tolerance ${rt['usd'] / 1e6:,.1f}M: {rt['reason']}" if rt else "exact"
        )
        status = "pass" if ok else "fail"
        if not ok and r["alt_original_ok"] == 2:
            # Not consistent in either vintage, but an input was restated by a later filing
            # (logged as a restatement). Reported, not held: the tagged quarters still sum to
            # the fiscal year (quarter_sum check).
            status = "flag"
            detail = (
                "mismatch traces to a restated input (later reclassification); tagged "
                "3-month value kept"
            )
        elif not ok and r["alt_original_ok"] == 1:
            # Latest values come from different filings that classify costs differently,
            # but the identity holds exactly inside the original filings: a reclassification,
            # not a de-cumulation error. The restatement flags list the changed facts.
            status = "pass"
            detail = (
                "latest values mix filing vintages (reclassified later); identity holds "
                "exactly among the original filings"
            )
        out.append(
            CheckResult(
                "decumulation",
                m,
                fp,
                r["value"],
                r["alt_value"],
                status,
                detail,
            )
        )
    return out


def company_reported(conn: sqlite3.Connection, ticker: str) -> list[CheckResult]:
    rows = _q(conn, ticker, ptype="Q")
    out = []
    for r in conn.execute(
        """SELECT fiscal_period, value, source FROM manual_inputs
               WHERE ticker=? AND metric='company_reported_fcf'""",
        (ticker,),
    ):
        mine = rows.get((r["fiscal_period"], "fcf"))
        if mine is None or mine["value"] is None:
            out.append(
                CheckResult(
                    "company_reported_fcf",
                    "fcf",
                    r["fiscal_period"],
                    r["value"],
                    None,
                    "fail",
                    "no computed FCF to compare",
                )
            )
            continue
        ok = abs(mine["value"] - r["value"]) <= USD_1M
        out.append(
            CheckResult(
                "company_reported_fcf",
                "fcf",
                r["fiscal_period"],
                r["value"],
                mine["value"],
                "pass" if ok else "fail",
                f"computed FCF vs {r['source']}, tolerance $1M",
            )
        )
    return out


# Diluted EPS divides what is left for common stockholders, not net income, when preferred
# dividends (or another claim) come first: Alphabet's 2026 convertible preferred, Q3 2026
# $26,170M against net income $26,468M (decision 113). The filed figure for the exact period
# is used where there is one; a quarter with none (a fourth quarter) keeps net income.
# An IFRS filer tags the same figure as profit attributable to ordinary equity holders of
# the parent: Brookfield's preferred share dividends come out of profit attributable to
# shareholders before its diluted EPS (decision 118). The first concept filed for a period
# wins, in this order.
EPS_NUMERATOR = "NetIncomeLossAvailableToCommonStockholdersDiluted"
EPS_NUMERATORS = (
    EPS_NUMERATOR,
    "ProfitLossAttributableToOrdinaryEquityHoldersOfParentEntityIncludingDilutiveEffects",
    "ProfitLossAttributableToOrdinaryEquityHoldersOfParentEntity",
    # Basic is the diluted numerator where a company tags only basic: Broadcom while its
    # mandatory convertible preferred (anti-dilutive) was outstanding, FY2020-FY2022
    # (decision 150). A company whose diluted numerator differs tags the diluted line,
    # which ranks first.
    "NetIncomeLossAvailableToCommonStockholdersBasic",
)


def eps_numerators(
    conn: sqlite3.Connection, ticker: str, exclusions: list | None = None
) -> dict[tuple[str, str], float]:
    """(start, end) -> net income available to common stockholders, diluted, as filed.
    Only US dollar facts: a 20-F filer's net income is translated (decision 109) and its
    filing-currency figure would not divide against it. `exclusions`: company.yaml
    fact_exclusions, honored as the build honors them."""
    rank = {c: i for i, c in enumerate(EPS_NUMERATORS)}
    best: dict[tuple[str, str], tuple[int, float]] = {}
    for concept, start, end, value in _numerator_facts(conn, ticker, exclusions):
        k, i = (start, end), rank[concept]
        if k not in best or i < best[k][0]:
            best[k] = (i, value)
    out = {k: v for k, (_, v) in best.items()}
    # No numerator tagged, but the earnings allocated to participating securities are:
    # net income less them (decision 169).
    for k, v in participating_numerators(conn, ticker).items():
        out.setdefault(k, v)
    return out


def _numerator_facts(
    conn: sqlite3.Connection, ticker: str, exclusions: list | None
) -> list[tuple[str, str, str, float]]:
    """(concept, start, end, value) of the latest USD numerator facts. Where company.yaml
    leaves a numerator out, they come through the build's FactIndex, so the check divides
    the figure the build reads (decision 270: BN's 2019 40-F tags 2018's profit on 2017)."""
    ex = [e for e in exclusions or [] if e.concept in EPS_NUMERATORS]
    if ex:
        from terminal.normalize.build import FactIndex  # build imports nothing from checks

        idx = FactIndex(conn, ticker, ex)
        return [
            (c, f.start.isoformat(), f.end.isoformat(), f.value)
            for c in EPS_NUMERATORS
            for f in idx.of_concept(c)
            if f.unit == "USD" and f.start is not None
        ]
    rows = conn.execute(
        f"""SELECT concept, start, "end", value FROM facts WHERE ticker=? AND is_latest=1
            AND unit='USD' AND start IS NOT NULL
            AND concept IN ({",".join("?" * len(EPS_NUMERATORS))})""",
        (ticker, *EPS_NUMERATORS),
    )
    return [tuple(r) for r in rows]


def derived_numerators(conn: sqlite3.Connection, ticker: str) -> dict[tuple[str, str], float]:
    """(start, end) -> net income available to common stockholders for a period no fact
    covers, as year to date less the previous year to date in the same concept (both from
    one fiscal-year start). This is the numerator the build divides by diluted shares where
    a quarter has no tagged EPS (decision 205: Broadcom Q4 FY2021 $6,437M - $4,523M =
    $1,914M), so owner_eps_rebuild can take the same claim off net income (decision 208).
    Diluted first, then basic, as in the build."""
    out: dict[tuple[str, str], float] = {}
    for c in (EPS_NUMERATOR, "NetIncomeLossAvailableToCommonStockholdersBasic"):
        by_start: dict[str, dict[str, float]] = {}
        for r in conn.execute(
            """SELECT start, "end", value FROM facts WHERE ticker=? AND is_latest=1
                AND unit='USD' AND start IS NOT NULL AND concept=?""",
            (ticker, c),
        ):
            by_start.setdefault(r["start"], {})[r["end"]] = r["value"]
        for ends in by_start.values():
            for e, v in ends.items():
                for pe, pv in ends.items():
                    if pe < e:
                        qs = (date.fromisoformat(pe) + timedelta(days=1)).isoformat()
                        out.setdefault((qs, e), v - pv)
    return out


# Two-class method: unvested awards that earn dividends take a share of earnings before
# common stockholders. Martin Marietta tags only that share (ParticipatingSecurities...,
# 2016 $1,775K) and its own mlm: concept for the remainder, which companyfacts does not
# carry, so the diluted numerator is NetIncomeLoss less it: 2016 $425,386K - $1,775K =
# $423,611K / 63,861K shares = $6.633 against $6.63 filed (10-K 0001193125-17-056282, EPS
# note). Diluted first: it is the diluted numerator's own deduction (decision 169).
PARTICIPATING_DEDUCTIONS = (
    "ParticipatingSecuritiesDistributedAndUndistributedEarningsLossDiluted",
    "ParticipatingSecuritiesDistributedAndUndistributedEarningsLossBasic",
)


def participating_numerators(conn: sqlite3.Connection, ticker: str) -> dict[tuple[str, str], float]:
    """(start, end) -> NetIncomeLoss less the earnings allocated to participating
    securities, both as filed in US dollars, where the allocation is tagged."""
    concepts = ("NetIncomeLoss", *PARTICIPATING_DEDUCTIONS)
    got: dict[tuple[str, str], dict[str, float]] = {}
    for r in conn.execute(
        f"""SELECT concept, start, "end", value FROM facts WHERE ticker=? AND is_latest=1
            AND unit='USD' AND start IS NOT NULL
            AND concept IN ({",".join("?" * len(concepts))})""",
        (ticker, *concepts),
    ):
        got.setdefault((r["start"], r["end"]), {})[r["concept"]] = r["value"]
    out = {}
    for k, c in got.items():
        cut = next((c[d] for d in PARTICIPATING_DEDUCTIONS if d in c), None)
        if cut is not None and c.get("NetIncomeLoss") is not None:
            out[k] = c["NetIncomeLoss"] - cut
    return out


# IFRS filers tag no numerator for common shareholders; they tag what comes off profit
# attributable to the parent before it (decision 170: GFL's preferred share dividends,
# C$80.3M in 2024 and C$50.4M in 2025). Read in the filing currency against the same
# period's profit attributable to owners of the parent, so the share left for ordinary
# shareholders needs no exchange rate.
IFRS_NUMERATOR_DEDUCTIONS = ("AdjustmentToProfitLossForPreferenceShareDividends",)
# ...and what the diluted numerator adds back for instruments assumed converted: GFL's Q2
# 2025 "Effect of dilutive instruments", C$4.5M (264.4 + 4.5 = 268.9 / 383.2M = $0.70;
# decision 235). Its 40-F tags the year's figure (0 in 2024 and 2025) under this concept.
IFRS_NUMERATOR_ADDITIONS = (
    "IncreaseDecreaseToProfitLossToReflectDilutiveEffectResultingFromAssumedConversionOfPotentialOrdinaryShares",
)
IFRS_PROFIT_TO_PARENT = "ProfitLossAttributableToOwnersOfParent"


def ifrs_common_shares(
    conn: sqlite3.Connection, ticker: str, deductions: bool = True
) -> dict[tuple[str, str], float]:
    """(start, end) -> profit for ordinary shareholders, diluted / profit attributable to the
    parent, both as filed in the same currency, where a deduction before common or a dilution
    effect is filed. Tencent takes subsidiaries' share schemes off profit before diluted EPS
    (2025: RMB1,572M). `deductions=False` keeps that effect only."""
    concepts = (IFRS_PROFIT_TO_PARENT, *IFRS_NUMERATOR_DEDUCTIONS, *IFRS_NUMERATOR_ADDITIONS)
    rows: dict[tuple[str, str, str], dict[str, float]] = {}
    for r in conn.execute(
        f"""SELECT concept, unit, start, "end", value FROM facts WHERE ticker=? AND is_latest=1
            AND start IS NOT NULL AND concept IN ({",".join("?" * len(concepts))})""",
        (ticker, *concepts),
    ):
        rows.setdefault((r["unit"], r["start"], r["end"]), {})[r["concept"]] = r["value"]
    out = {}
    for (_, start, end), c in rows.items():
        profit = c.get(IFRS_PROFIT_TO_PARENT)
        cut = sum(c.get(d) or 0.0 for d in IFRS_NUMERATOR_DEDUCTIONS) if deductions else 0.0
        back = sum(c.get(a) or 0.0 for a in IFRS_NUMERATOR_ADDITIONS)
        if profit and (cut or back):
            out[(start, end)] = (profit - cut + back) / profit
    return out


def leading_numerators(conn: sqlite3.Connection, ticker: str) -> dict[tuple[str, str], float]:
    """(start, end) -> net income available to common stockholders for the first part of a
    filed period, as the period less its filed later part in the same concept: a first
    quarter that is tagged only inside the half-year (decision 213: Brookfield Asset
    Management's Q1 2024, $936M for the half-year less $495M for Q2 = $441M, the figure its
    Q1 2025 10-Q prints for the year before). Diluted first, then basic, as in the build."""
    out: dict[tuple[str, str], float] = {}
    for c in (EPS_NUMERATOR, "NetIncomeLossAvailableToCommonStockholdersBasic"):
        by_end: dict[str, dict[str, float]] = {}
        for r in conn.execute(
            """SELECT start, "end", value FROM facts WHERE ticker=? AND is_latest=1
                AND unit='USD' AND start IS NOT NULL AND concept=?""",
            (ticker, c),
        ):
            by_end.setdefault(r["end"], {})[r["start"]] = r["value"]
        for starts in by_end.values():
            for s, v in starts.items():
                for ls, lv in starts.items():
                    if ls > s:
                        le = (date.fromisoformat(ls) - timedelta(days=1)).isoformat()
                        out.setdefault((s, le), v - lv)
    return out


def eps_rebuild(
    conn: sqlite3.Connection,
    ticker: str,
    in_diluted_eps: dict[str, float] | None = None,
    rounding: dict[str, dict] | None = None,
    exclusions: list | None = None,
) -> list[CheckResult]:
    """Net income / diluted shares against the reported diluted EPS, within $0.01.

    `in_diluted_eps`: fiscal period -> USD the company took out of net income for its
    diluted EPS numerator and states only in words (adjustments.yaml in_diluted_eps_musd,
    decision 156); used where no numerator is tagged. Where company.yaml says how net
    income is rounded (`rounding_tolerances`, decision 119), the rounding of the numerator
    per share is added (decision 160): Constellation prints net income in whole US$
    millions over 21.19M shares, so half a million moves EPS by $0.024. Where it also says
    how diluted shares are rounded (a `diluted_shares` entry, in shares), their rounding is
    added too, as EPS x half a unit / shares (decision 173): Constellation Energy files
    diluted shares in whole millions, FY2024 315M for about 315.3M. A first quarter whose
    numerator is tagged only inside the half-year takes the half-year less Q2 (decision 213)."""
    rows = _q(conn, ticker)
    rounding = rounding or {}
    nums = eps_numerators(conn, ticker, exclusions)
    leading = leading_numerators(conn, ticker)
    common_share = ifrs_common_shares(conn, ticker)
    in_diluted_eps = in_diluted_eps or {}
    out = []
    for (fp, m), r in sorted(rows.items()):
        # a filed EPS, or one translated from a filed EPS (a 20-F filer, decision 109)
        filed = r["status"] == "filed" or is_translated(r["formula"])
        if m != "eps_diluted" or not filed or r["value"] is None:
            continue
        ni, sh = rows.get((fp, "net_income")), rows.get((fp, "diluted_shares"))
        if not ni or not sh or ni["value"] is None or not sh["value"]:
            continue
        num = nums.get((r["start"], r["end"]))
        what = "net income" if num is None else "net income to common stockholders (filed)"
        if num is None and (r["start"], r["end"]) in leading:
            num = leading[(r["start"], r["end"])]
            what = "net income to common stockholders (filed longer period less its later part)"
        if num is None and (r["start"], r["end"]) in common_share:
            num = ni["value"] * common_share[(r["start"], r["end"])]
            what = "net income less preference share dividends and dilution effect (filed currency)"
        if num is None and in_diluted_eps.get(fp):
            num = ni["value"] - in_diluted_eps[fp]
            what = "net income less the part out of diluted EPS (adjustments.yaml)"
        rebuilt = (ni["value"] if num is None else num) / sh["value"]
        t = rounding_tolerance(rounding, "net_income", fp)
        extra = t["usd"] / sh["value"] if t else 0.0
        ts = rounding_tolerance(rounding, "diluted_shares", fp)
        extra_sh = abs(rebuilt) * ts["usd"] / sh["value"] if ts else 0.0
        ok = abs(rebuilt - r["value"]) <= EPS_TOL + extra + extra_sh
        tol = (
            f"${EPS_TOL:.2f}"
            + (f" + ${extra:.3f} (net income rounding)" if extra else "")
            + (f" + ${extra_sh:.3f} (share rounding)" if extra_sh else "")
        )
        out.append(
            CheckResult(
                "eps_rebuild",
                "eps_diluted",
                fp,
                r["value"],
                rebuilt,
                "pass" if ok else "fail",
                f"{what} / diluted shares vs reported diluted EPS, {tol}",
            )
        )
    return out


def split_continuity(conn: sqlite3.Connection, ticker: str, bases=None) -> list[CheckResult]:
    out = []
    steps = bases.share_steps if bases else []
    store = Store(conn, ticker)
    for m in ("diluted_shares", "shares_outstanding"):
        pts = [p for p in store.series(m) if p.value]
        for a, b in zip(pts, pts[1:], strict=False):
            ratio = b.value / a.value
            ok = 0.8 <= ratio <= 1.25
            status = "pass" if ok else "fail"
            detail = f"quarter-on-quarter ratio {ratio:.4f}; a split step would be near 10x"
            # A share-funded acquisition declared in company.yaml `bases` and closed between
            # the two points steps the count up without a split (decision 154: S&P Global's
            # shares went from 241.1M to 339.9M with the all-stock IHS Markit merger in
            # 2022Q1). Flagged for review, not held.
            moved = sorted(
                k
                for k in set(a.footprint) | set(b.footprint)
                if a.footprint.get(k) != b.footprint.get(k)
            )
            # A declared share step that is not an acquisition (decision 166: KKR's
            # reorganization exchanged the KKR Holdings units into 266.8M shares of common
            # stock on May 31, 2022) is flagged the same way, by its date. A weighted average
            # holds only part of a step dated inside its own quarter; the rest arrives in the
            # next one (CP: 262.6M shares on Dec 14, 2021 moved mostly in 2022Q1).
            since = a.start if m == "diluted_shares" else a.end
            stepped = [s.id for s in steps if since < s.date <= b.end]
            if not ok and moved:
                status = "flag"
                detail += f"; acquisition break ({', '.join(moved)}), not a split"
            elif not ok and stepped:
                status = "flag"
                detail += f"; declared share step ({', '.join(stepped)}), not a split"
            out.append(
                CheckResult(
                    "split_continuity", m, b.fiscal_period, a.value, b.value, status, detail
                )
            )
    for r in conn.execute(
        """SELECT * FROM restatements WHERE ticker=? AND kind='split'""", (ticker,)
    ):
        out.append(
            CheckResult(
                "split_continuity",
                r["concept"],
                f"{r['start'] or ''}..{r['end']}",
                r["original_value"],
                r["latest_value"],
                "pass",
                f"restated {r['latest_accn']} = original {r['original_accn']} x split ratio "
                "(0.1%; per-share re-rounded to cents)",
            )
        )
    return out


def coarser_precision(original: float, latest: float, max_power: int = 6) -> int | None:
    """The power of ten a later filing rounded `original` to, when `latest` is just
    `original` printed coarser (Martin Marietta's FY2019 10-K gives 2017 net income
    $713.3M for the FY2017 10-K's $713,342K): the smallest 10^j, finer than or equal to
    whole millions (`max_power`), with round(original, -j) == latest and `original` not
    already a multiple of 10^j, keeping at least two figures (10^j at most a tenth of the
    value). None when the change is more than that (decision 181)."""
    if latest == original or latest == 0:
        return None
    for j in range(1, max_power + 1):
        unit = 10**j
        if unit * 10 > abs(original):
            return None
        if original % unit == 0:
            continue  # the original was already this coarse: no rounding to explain
        if abs(round(original / unit) * unit - latest) < 0.5:
            return j
    return None


def restatements(conn: sqlite3.Connection, ticker: str) -> list[CheckResult]:
    """A later filing's different value for the same period: flagged for review. One that
    is only the same figure printed at a coarser precision (thousands, then millions) is
    passed with that said, not flagged: it changes nothing (decision 181)."""
    out = []
    for r in conn.execute(
        """SELECT * FROM restatements WHERE ticker=?
                                 AND kind='restatement'""",
        (ticker,),
    ):
        j = coarser_precision(r["original_value"], r["latest_value"])
        detail = f"{r['original_accn']} -> {r['latest_accn']}; latest is used"
        if j is not None:
            detail = f"same figure rounded to {10**j:,}: {detail}"
        out.append(
            CheckResult(
                "restatement",
                r["concept"],
                f"{r['start'] or ''}..{r['end']}",
                r["original_value"],
                r["latest_value"],
                "flag" if j is None else "pass",
                detail,
            )
        )
    return out


def load_golden(path: Path) -> dict | None:
    if not path.is_file():
        return None
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def golden(conn: sqlite3.Connection, ticker: str, gold: dict) -> list[CheckResult]:
    tol = gold["tolerance"]
    rep, cln = _q(conn, ticker), _q(conn, ticker, "clean")
    store = Store(conn, ticker)
    ttm_rep = {p.fiscal_period: p.value for p in ttm(store, "fcf_ex_sbc_per_share")}
    ttm_cln = {p.fiscal_period: p.value for p in ttm(store, "fcf_ex_sbc_per_share", "clean")}
    filings = {
        r["fiscal_period"]: r["filing_accn"]
        for r in conn.execute(
            "SELECT fiscal_period, filing_accn FROM periods WHERE ticker=?", (ticker,)
        )
    }
    out = []

    def cmp(metric, fp, expected, actual, scale, t, view="reported"):
        if actual is None:
            out.append(
                CheckResult("golden", metric, fp, expected, None, "fail", "value missing", view)
            )
            return
        a = actual / scale
        ok = abs(a - expected) <= t + 1e-9
        out.append(
            CheckResult(
                "golden", metric, fp, expected, a, "pass" if ok else "fail", f"tolerance {t}", view
            )
        )

    def val(rows, fp, m):
        r = rows.get((fp, m))
        return None if r is None else r["value"]

    for fp, g in gold.get("quarters", {}).items():
        for m in ("operating_cash_flow", "capex", "fcf", "sbc", "fcf_ex_sbc"):
            if m in g:
                cmp(m, fp, g[m], val(rep, fp, m), 1e6, tol["money_musd"])
        if "diluted_shares" in g:
            cmp(
                "diluted_shares",
                fp,
                g["diluted_shares"],
                val(rep, fp, "diluted_shares"),
                1e6,
                tol["shares_m"],
            )
        if "fcf_ex_sbc_per_share" in g:
            cmp(
                "fcf_ex_sbc_per_share",
                fp,
                g["fcf_ex_sbc_per_share"],
                val(rep, fp, "fcf_ex_sbc_per_share"),
                1,
                tol["per_share"],
            )
        if "fcf_ex_sbc_per_share_clean" in g:
            cmp(
                "fcf_ex_sbc_per_share",
                fp,
                g["fcf_ex_sbc_per_share_clean"],
                val(cln, fp, "fcf_ex_sbc_per_share"),
                1,
                tol["per_share"],
                "clean",
            )
        if "ttm_fcf_ex_sbc_per_share" in g:
            cmp(
                "ttm_fcf_ex_sbc_per_share",
                fp,
                g["ttm_fcf_ex_sbc_per_share"],
                ttm_rep.get(fp),
                1,
                tol["per_share"],
            )
        if "ttm_fcf_ex_sbc_per_share_clean" in g:
            cmp(
                "ttm_fcf_ex_sbc_per_share",
                fp,
                g["ttm_fcf_ex_sbc_per_share_clean"],
                ttm_cln.get(fp),
                1,
                tol["per_share"],
                "clean",
            )
        if "filing" in g:
            got = filings.get(fp)
            out.append(
                CheckResult(
                    "golden",
                    "filing",
                    fp,
                    None,
                    None,
                    "pass" if got == g["filing"] else "fail",
                    f"expected {g['filing']}, built from {got}",
                )
            )
    for fp, g in gold.get("annual", {}).items():
        for m, v in g.items():
            cmp(m, fp, v, val(rep, fp, m), 1e6, tol["money_musd"])
    return out


def run_all(
    conn: sqlite3.Connection,
    ticker: str,
    gold: dict | None,
    rounding: dict[str, dict] | None = None,
    bases=None,
    in_diluted_eps: dict[str, float] | None = None,
    exclusions: list | None = None,
) -> list[CheckResult]:
    results = (
        quarter_sum(conn, ticker, rounding)
        + decumulation(conn, ticker, rounding)
        + company_reported(conn, ticker)
        + eps_rebuild(conn, ticker, in_diluted_eps, rounding, exclusions)
        + split_continuity(conn, ticker, bases)
        + restatements(conn, ticker)
        + restatement_bridge(conn, ticker, bases)
    )
    if gold:
        results += golden(conn, ticker, gold)
    return results


# ---- the gate --------------------------------------------------------------------------
def dependents(metric: str) -> set[str]:
    out = {metric}
    changed = True
    while changed:
        changed = False
        for child, parents in DEPENDS_ON.items():
            if child not in out and out & set(parents):
                out.add(child)
                changed = True
    return out


def held(results: Iterable[CheckResult]) -> dict[tuple[str, str], str]:
    """(fiscal_period, metric) -> reason, for every failed value and its dependents."""
    out: dict[tuple[str, str], str] = {}
    for r in results:
        if r.status != "fail" or not r.metric or not r.period:
            continue
        base = r.metric.removeprefix("ttm_")
        for m in dependents(base):
            out.setdefault((r.period, m), f"{r.check} failed on {r.metric} {r.period}")
    return out
