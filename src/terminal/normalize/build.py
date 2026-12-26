"""Build normalized quarterly and annual series from the fact store.

Input: latest-filed facts (with their original-filed values), company.yaml,
adjustments.yaml. Output: rows in `quarters` for both views (reported, clean), and rows in
`restatements`. Nothing is interpolated: a value that cannot be built is NULL with a reason.
"""

from __future__ import annotations

import json
import re
import sqlite3
from collections.abc import Callable
from dataclasses import dataclass, field, replace
from datetime import UTC, date, datetime
from functools import partial

from terminal.company import Acquisition, Company, ConceptSum, Restatement, Split
from terminal.judgment.adjustments import Adjustment
from terminal.metrics import basis as basis_mod
from terminal.normalize.concepts import (
    FILED_METRICS,
    PER_SHARE,
    UNITS,
    MetricDef,
    candidates_for,
    fact_unit,
)
from terminal.normalize.periods import FiscalYear, Quarter, build_calendar, month_quarter_ends
from terminal.normalize.shares import basis_date, last_from_fy_and_ytd, split_factor

ANCHORS = ("revenue", "operating_cash_flow")
# Fiscal-year values that are the sum of the four quarters, not a filed annual figure:
# per-share values (convention a) and the after-SBC amounts, whose tax rate is each
# quarter's own.
FY_FROM_QUARTERS = (
    "fcf_per_share",
    "fcf_ex_sbc_per_share",
    "owner_eps",
    "sbc_after_tax",
    "sbc_after_tax_per_share",
    "owner_net_income_sbc",
    "owner_eps_sbc",
    "amortization_after_tax",
    "amortization_after_tax_per_share",
    "owner_net_income_full",
    "owner_eps_full",
)


@dataclass(frozen=True)
class Fact:
    concept: str
    unit: str
    start: date | None
    end: date
    value: float
    accession: str
    filed: date
    form: str | None
    original_value: float
    original_accession: str
    original_filed: date

    def ref(self) -> str:
        span = f"{self.start}..{self.end}" if self.start else f"@{self.end}"
        return f"{self.concept}[{span}]#{self.accession}"


@dataclass
class V:
    value: float | None
    status: str | None = None
    concept: str | None = None
    formula: str | None = None
    refs: list[str] = field(default_factory=list)
    null_reason: str | None = None
    alt: float | None = None  # independent derivation of the same quarter, for checks
    # Does the same identity hold among the as-originally-filed values? Lets the check tell
    # a later reclassification (each vintage consistent) from a real de-cumulation error.
    # 1 = holds among original values; 2 = an input was restated by a later filing;
    # 0 = neither (a real de-cumulation error).
    alt_original_ok: int | None = None

    @staticmethod
    def null(reason: str) -> V:
        return V(None, null_reason=reason)


def _sum_parts(parts: list[V]) -> V:
    """A metric filed as separate lines (company.yaml concept_sums): their sum, blank when a
    part is. The YTD cross-check holds for the sum when it holds for every part."""
    missing = [p for p in parts if p.value is None]
    if missing:
        return V.null("; ".join(f"part missing: {p.null_reason}" for p in missing))
    alts = [p.alt for p in parts]
    oks = [p.alt_original_ok for p in parts]
    return V(
        sum(p.value for p in parts),
        "filed" if all(p.status == "filed" for p in parts) else "derived",
        " + ".join(p.concept or "" for p in parts),
        " + ".join(p.formula or p.concept or "" for p in parts),
        [r for p in parts for r in p.refs],
        alt=sum(alts) if None not in alts else None,
        alt_original_ok=min(oks) if None not in oks and None not in alts else None,
    )


def _concept_groups(parts: ConceptSum) -> list[list[str]]:
    return [parts.concepts] + ([parts.or_concepts] if parts.or_concepts else [])


def _first_full_sum(parts: ConceptSum, line: Callable[[str], V]) -> V:
    """The first group of lines that are all filed for the period, added up (decision 122:
    `or_concepts` is the same total in an earlier presentation). Then the first group whose
    missing lines are all ones printed only when there is an amount (`if_printed`). Blank,
    with the first group's reason, when neither is there."""
    groups = [{c: line(c) for c in group} for group in _concept_groups(parts)]
    sums = [_sum_parts(list(g.values())) for g in groups]
    for g in groups:
        filed = {c: v for c, v in g.items() if v.value is not None}
        if filed and set(g) - set(filed) <= set(parts.if_printed):
            sums.append(_sum_parts(list(filed.values())))
    return next((s for s in sums if s.value is not None), sums[0])


def _d(s: str | None) -> date | None:
    return date.fromisoformat(s) if s else None


# Net income available to common stockholders, as US GAAP filers tag it; the first concept
# with a value for the quarter wins (the order of checks.rules.EPS_NUMERATORS). Basic is the
# diluted numerator where only basic is tagged: Broadcom FY2020-FY2022 (decision 150).
COMMON_NUMERATORS = (
    "NetIncomeLossAvailableToCommonStockholdersDiluted",
    "NetIncomeLossAvailableToCommonStockholdersBasic",
)


class FactIndex:
    def __init__(self, conn: sqlite3.Connection, ticker: str, exclusions: list | None = None):
        # company.yaml fact_exclusions: proven mis-tags, matched on concept, period and the
        # exact filed value. `excluded` records which matched (for the check report). A
        # period can list one exclusion per vintage (first filed and re-filed values).
        excl: dict[tuple, list] = {}
        for e in exclusions or []:
            excl.setdefault((e.concept, e.start, e.end), []).append(e)
        self.excluded: list[tuple] = []
        rows = conn.execute(
            """SELECT l.concept, l.unit, l.start, l."end", l.value, l.accession, l.filed,
                      l.form, o.value AS ov, o.accession AS oa, o.filed AS of
               FROM facts l JOIN facts o
                 ON o.ticker = l.ticker AND o.concept = l.concept AND o.unit = l.unit
                AND IFNULL(o.start,'') = IFNULL(l.start,'') AND o."end" = l."end"
                AND o.is_original = 1
               WHERE l.ticker = ? AND l.is_latest = 1""",
            (ticker,),
        ).fetchall()
        self._by_key: dict[tuple, Fact] = {}
        self._by_concept: dict[str, list[Fact]] = {}
        self.filed_dates: dict[str, date] = {
            r[0]: date.fromisoformat(r[1])
            for r in conn.execute(
                "SELECT accession, MIN(filed) FROM facts WHERE ticker=? GROUP BY accession",
                (ticker,),
            )
        }
        for r in rows:
            f = Fact(
                r["concept"],
                r["unit"],
                _d(r["start"]),
                _d(r["end"]),
                r["value"],
                r["accession"],
                _d(r["filed"]),
                r["form"],
                r["ov"],
                r["oa"],
                _d(r["of"]),
            )
            es = excl.get((f.concept, f.start, f.end), [])
            e = next((x for x in es if x.first_filed), None)
            if e is not None:
                if e.value == f.value and f.value != f.original_value:
                    # leave out the re-filed vintage only: back to the fact as first filed
                    self.excluded.append((e, f))
                    f = replace(
                        f,
                        value=f.original_value,
                        accession=f.original_accession,
                        filed=f.original_filed,
                    )
            elif e := next((x for x in es if x.last_filed), None):
                if e.value == f.original_value != f.value:
                    self.excluded.append((e, f))
                    f = replace(
                        f,
                        original_value=f.value,
                        original_accession=f.accession,
                        original_filed=f.filed,
                    )
            elif e := next((x for x in es if x.as_filed_in), None):
                value, filed = self._as_filed(conn, ticker, f, e.as_filed_in)
                if e.value == f.value != value:
                    self.excluded.append((e, f))
                    f = replace(f, value=value, accession=e.as_filed_in, filed=filed)
            elif hits := [x for x in es if x.value in (f.value, f.original_value)]:
                self.excluded += [(x, f) for x in hits]
                continue
            self._by_key[(f.concept, f.unit, f.start, f.end)] = f
            self._by_concept.setdefault(f.concept, []).append(f)
        # Balance-sheet values by date (no start date), for debt lines (decision 203), and
        # flows by period, for cash-flow lines with no tag (decision 210).
        self._instants: dict[date, list[Fact]] = {}
        self._durations: dict[tuple[date, date], list[Fact]] = {}
        for f in self._by_key.values():
            if f.start is None:
                self._instants.setdefault(f.end, []).append(f)
            else:
                self._durations.setdefault((f.start, f.end), []).append(f)

    @staticmethod
    def _as_filed(
        conn: sqlite3.Connection, ticker: str, f: Fact, accession: str
    ) -> tuple[float, date]:
        """The fact's value and filing date in one filing (company.yaml `as_filed_in`)."""
        row = conn.execute(
            """SELECT value, filed FROM facts WHERE ticker = ? AND concept = ? AND unit = ?
               AND IFNULL(start, '') = ? AND "end" = ? AND accession = ?""",
            (ticker, f.concept, f.unit, str(f.start or ""), str(f.end), accession),
        ).fetchone()
        if row is None:
            raise ValueError(f"fact_exclusions: {f.concept} to {f.end} is not in {accession}")
        return row[0], date.fromisoformat(row[1])

    def get(self, concept: str, unit: str, start: date | None, end: date) -> Fact | None:
        return self._by_key.get((concept, unit, start, end))

    def of_concept(self, concept: str) -> list[Fact]:
        return self._by_concept.get(concept, [])

    def instants_at(self, end: date) -> list[Fact]:
        """Every balance-sheet value dated `end` (no start date), whatever its concept."""
        return self._instants.get(end, [])

    def durations_over(self, start: date, end: date) -> list[Fact]:
        """Every flow value over exactly `start`..`end`, whatever its concept."""
        return self._durations.get((start, end), [])

    def balance_date_before(self, end: date) -> date | None:
        """The latest balance-sheet date (an `Assets` value) before `end`, if any."""
        dates = [
            d
            for d, fs in self._instants.items()
            if d < end and any(f.concept == "Assets" for f in fs)
        ]
        return max(dates, default=None)


@dataclass(frozen=True)
class PeriodInfo:
    period_type: str  # Q | FY
    start: date
    end: date
    filing_accn: str | None
    filed: date | None
    basis: str  # as_first_filed | a restatement id
    acquisitions: dict[str, str]  # acquisition id -> none | partial | full
    # the earlier basis a TTM window may be summed with, marked mixed (decision 215)
    ttm_across: str | None = None


@dataclass
class BuildResult:
    years: list[FiscalYear]
    quarters: list[Quarter]
    values: dict[tuple[str, str, str], V]  # (view, fiscal_period, metric) -> V
    periods: dict[str, PeriodInfo]
    restatements: list[dict]


class Builder:
    def __init__(self, idx: FactIndex, company: Company):
        self.idx = idx
        self.company = company
        self.cfg = company.config
        self.splits: list[Split] = self.cfg.splits
        bases = self.cfg.bases
        self.restatement_list: list[Restatement] = bases.restatements if bases else []
        self.acquisitions: list[Acquisition] = bases.acquisitions if bases else []
        # Only a company with a software line of its own has the metric (decision 324).
        self.metrics = {
            m: d
            for m, d in FILED_METRICS.items()
            if m != "software_spending" or m in self.cfg.concept_overrides
        }
        # With no bases block the build is exactly as before: latest values everywhere.
        self.has_bases = bool(self.restatement_list)

    def cands(self, metric: str) -> tuple[str, ...]:
        """The metric's candidate concepts in the company's taxonomy (decision 109)."""
        return candidates_for(metric, self.cfg.concept_overrides, self.cfg.taxonomy)

    def unit(self, mdef: MetricDef) -> str:
        """The unit the metric's facts carry: the filing currency (NT$ for TSMC). The build
        stays in that currency; pipeline.build translates to US$ before writing."""
        return fact_unit(mdef.unit, self.cfg.currency)

    # ---- basis and footprint -------------------------------------------------------
    def restatement_for(self, fiscal_period: str) -> Restatement | None:
        return basis_mod.restatement_for(self.cfg.bases, fiscal_period)

    def ttm_across(self, rest: Restatement | None) -> str | None:
        """The basis of the quarter before `rest` starts, when `rest.ttm_across` lets a TTM
        window sum quarters on both (decision 215); None otherwise."""
        if rest is None or not rest.ttm_across:
            return None
        y, q = int(rest.quarterly_from[:4]), int(rest.quarterly_from[5:])
        before = f"{y - 1}Q4" if q == 1 else f"{y}Q{q - 1}"
        return basis_mod.period_basis(self.cfg.bases, before)

    def footprint(self, start: date, end: date) -> dict[str, str]:
        """Acquisition footprint over a period: none before the close, partial for the
        period containing it, full after it."""
        out = {}
        for a in self.acquisitions:
            out[a.id] = "none" if end < a.closed else "partial" if start < a.closed else "full"
        return out

    def _usable(
        self, f: Fact | None, restatement: Restatement | None, metric: str | None = None
    ) -> bool:
        """A restated period may only use facts last filed on/after the restatement's first
        filing or in one of its `recast_filings`; an earlier vintage is on the old basis and is
        ignored, unless the restatement left the line as it was (`unchanged_lines`)."""
        if f is None:
            return False
        return (
            restatement is None
            or f.filed >= restatement.first_filing
            or f.accession in restatement.recast_filings
            or metric in restatement.unchanged_lines
        )

    def _continuing_da(self, filed: dict[str, V], fp: str, rest: Restatement | None) -> None:
        """Take the sold business's D&A out of the cash flow line (`discontinued_da`), so that
        EBITDA adds back the D&A of the business whose operating income it starts from."""
        sold = rest.discontinued_da.get(fp) if rest else None
        whole = filed["depreciation_amortization"]
        if sold is None or whole.value is None:
            return
        if sold.usd is None:
            filed["depreciation_amortization"] = V.null(sold.source)
            return
        filed["depreciation_amortization"] = V(
            whole.value - sold.usd,
            "derived",
            whole.concept,
            f"{whole.concept} [{whole.formula or 'as filed'}] less discontinued operations "
            f"{sold.usd / 1e6:,.3f}M ({sold.source})",
            whole.refs,
        )

    # ---- helpers -------------------------------------------------------------------
    def _adjusted(
        self, mdef: MetricDef, f: Fact, restatement: Restatement | None = None
    ) -> tuple[float, str | None]:
        # In a company with a bases block, as_first_filed periods use the value and filing
        # date as originally filed; restated periods use the latest value and filing date.
        # With no bases block, latest values are used everywhere (as before).
        as_first = restatement is None and self.has_bases
        value = f.original_value if as_first else f.value
        filed = basis_date(value, f.original_filed if as_first else f.filed, f)
        k = split_factor(filed, self.splits)
        if k == 1.0 or not (mdef.share_count or mdef.per_share):
            return value, None
        if mdef.share_count:
            return value * k, f"x{k:g} (filed {filed} before split)"
        return value / k, f"/{k:g} (filed {filed} before split)"

    def _filed(self, mdef: MetricDef, f: Fact, restatement: Restatement | None = None) -> V:
        val, note = self._adjusted(mdef, f, restatement)
        return V(val, "filed", f.concept, note, [f.ref()])

    def _debt_line_absent(self, mdef: MetricDef, cands: tuple[str, ...], end: date) -> V:
        """No candidate for a debt line at `end` (decision 203): zero when the balance sheet
        is tagged that day and holds no debt of this kind that day (for long-term debt, nor at
        the balance sheet before); else blank, naming what is tagged so an override can pick it."""
        missing = f"no instant value at {end} for {', '.join(cands)}"
        if self.cfg.taxonomy != "us-gaap":
            return V.null(missing)
        if self.cfg.debt_tagged_by_dimension:
            return V.null(f"{missing}; {self.cfg.debt_tagged_by_dimension}")
        # A debt tag filed as zero (a credit line with nothing drawn) is not debt (decision 210).
        facts = [f for f in self.idx.instants_at(end) if f.concept == "Assets" or f.value]
        if not any(f.concept == "Assets" for f in facts):
            return V.null(missing)
        current = mdef.name == "short_term_debt"
        other = debt_concepts((f.concept for f in facts), current)
        if current and other == [COMBINED_DEBT]:
            rest = self._current_from_combined(facts, end)
            if rest is not None:
                return rest
        if other:
            return V.null(f"{missing}; the balance sheet tags {', '.join(other[:3])}")
        # Long-term debt tagged on the balance sheet before and gone now: more often the line
        # moved into a dimension (BAM's long-term debt by consolidated entity) than the debt
        # was repaid. Current debt comes and goes as notes fall due within a year, so its
        # earlier tag says nothing about today (decision 209).
        prev = None if current else self.idx.balance_date_before(end)
        before = (
            debt_concepts((f.concept for f in self.idx.instants_at(prev) if f.value), current)
            if prev
            else []
        )
        if before:
            return V.null(f"{missing}; {before[0]} is tagged at {prev}, not at {end}")
        return V(
            0.0,
            "derived",
            None,
            f"none on the balance sheet at {end}: no debt concept of this kind (decision 203)",
        )

    def _current_from_combined(self, facts: list[Fact], end: date) -> V | None:
        """Current debt as total debt less long-term debt, both tagged at `end`, where the
        balance sheet tags no current line (decision 212: Mastercard tags its long-term and
        short-term total, $6,357M at June 30, 2018, beside long-term debt, $5,858M). None
        when long-term debt is not tagged that day or exceeds the total."""
        unit = next(f.unit for f in facts if f.concept == COMBINED_DEBT)
        by = {f.concept: f.value for f in facts if f.unit == unit}
        lt = next((c for c in self.cands("long_term_debt") if by.get(c) is not None), None)
        if lt is None or by[lt] > by[COMBINED_DEBT]:
            return None
        return V(
            by[COMBINED_DEBT] - by[lt],
            "derived",
            None,
            f"{COMBINED_DEBT} less {lt} at {end} (decision 212)",
        )

    def calendar(self) -> list[FiscalYear]:
        durations = []
        for m in ANCHORS:
            for c in self.cands(m):
                durations += [
                    (f.start, f.end, f.form) for f in self.idx.of_concept(c) if f.start is not None
                ]
        years = build_calendar(durations)
        for fy in years:
            if fy.label in self.cfg.annual_only and fy.end is not None:
                # the calendar quarters of the year, as for a 20-F year (decision 118)
                ends = month_quarter_ends(fy.start, fy.end)
                if not ends:
                    raise ValueError(f"annual_only {fy.label}: not a year of whole months")
                fy.ytd_ends = ends
        return years

    # ---- filed metrics per quarter -------------------------------------------------
    def quarter_value(
        self,
        mdef: MetricDef,
        fy: FiscalYear,
        q: Quarter,
        prev_end: date | None,
        filing_accn: str | None,
        restatement: Restatement | None = None,
        next_q: Quarter | None = None,
        cands: tuple[str, ...] | None = None,
    ) -> V:
        parts = self.cfg.concept_sums.get(mdef.name)
        if parts and cands is None:
            return _first_full_sum(
                parts,
                lambda c: self.quarter_value(
                    mdef, fy, q, prev_end, filing_accn, restatement, next_q, (c,)
                ),
            )
        cands = cands or self.cands(mdef.name)
        unit = self.unit(mdef)

        def get(concept: str, start: date | None, end: date) -> Fact | None:
            f = self.idx.get(concept, unit, start, end)
            return f if self._usable(f, restatement, mdef.name) else None

        unchanged = restatement is not None and mdef.name in restatement.unchanged_lines
        basis_reason = f"no value on the {restatement.id} basis" if restatement else None
        if mdef.statement == "cover":
            return self._cover(mdef, cands, filing_accn)
        if mdef.kind == "instant":
            for c in cands:
                f = get(c, None, q.end)
                if f:
                    return self._filed(mdef, f, restatement)
            if basis_reason and not (
                restatement.balance_first_filed and mdef.name in BALANCE_FIRST_FILED
            ):
                return V.null(basis_reason)
            if basis_reason:
                for c in cands:
                    f = self.idx.get(c, unit, None, q.end)
                    if f:
                        v = self._filed(mdef, f)
                        return V(
                            v.value,
                            "filed",
                            f.concept,
                            f"as first filed: no balance sheet on the {restatement.id} basis "
                            "(decision 229)",
                            v.refs,
                        )
            if mdef.name in DEBT_LINES and mdef.name not in self.cfg.concept_sums:
                return self._debt_line_absent(mdef, cands, q.end)
            return V.null(f"no instant value at {q.end} for {', '.join(cands)}")

        reasons = []
        for c in cands:
            tagged = get(c, q.start, q.end)
            if mdef.additive:
                ytd = get(c, fy.start, q.end)
                prev = get(c, fy.start, prev_end) if prev_end else None
                derived: V | None = None
                if q.q > 1 and ytd and prev:
                    # Share counts (e.g. shares repurchased) put both YTD values on the
                    # current split basis first: the 9M can predate a split the FY postdates.
                    a, na = self._adjusted(mdef, ytd, restatement)
                    b, nb = self._adjusted(mdef, prev, restatement)
                    notes = "; ".join(n for n in (na, nb) if n)
                    derived = V(
                        a - b,
                        "derived",
                        c,
                        f"YTD({fy.start}..{q.end}) - YTD({fy.start}..{prev_end})"
                        + (f" [{notes}]" if notes else ""),
                        [ytd.ref(), prev.ref()],
                    )
                if tagged:
                    v = self._filed(mdef, tagged, restatement)
                    v.alt = derived.value if derived else None
                    if derived:
                        orig_ok = (
                            abs(tagged.original_value - (ytd.original_value - prev.original_value))
                            < 0.5
                        )
                        restated = any(f.value != f.original_value for f in (tagged, ytd, prev))
                        v.alt_original_ok = 1 if orig_ok else (2 if restated else 0)
                    return v
                if derived:
                    return derived
                first = self._first_paid(mdef, cands, ytd, fy, q, prev_end, get, restatement)
                if first:
                    return first
                # Q1 has no earlier YTD to subtract from; the half-year minus the Q2
                # three-month gives it (not per share, where the two are not additive).
                # First used on a new basis, where only the restated half-year and Q2 are
                # filed; decision 213 uses it for any Q1 the company tags only inside its
                # half-year (ROAD's D&A, Oct-Dec 2023: $44.1M - $23.1M = $21.0M).
                if q.q == 1 and next_q is not None and not mdef.per_share:
                    h1, q2 = get(c, fy.start, next_q.end), get(c, next_q.start, next_q.end)
                    if h1 and q2:
                        a, _ = self._adjusted(mdef, h1, restatement)
                        b, _ = self._adjusted(mdef, q2, restatement)
                        return V(
                            a - b,
                            "derived",
                            c,
                            f"YTD({fy.start}..{next_q.end}) - Q2 3-month",
                            [h1.ref(), q2.ref()],
                        )
                # A Q2 with no usable half-year (BAM's 2024 capex: the half-year filed cannot be
                # right and is excluded): nine months less Q1 less Q3, each as filed.
                if q.q == 2 and next_q is not None and not mdef.per_share:
                    parts = (
                        get(c, fy.start, next_q.end),
                        prev,
                        get(c, next_q.start, next_q.end),
                    )
                    if all(parts):
                        nine, q1, q3 = (self._adjusted(mdef, f, restatement)[0] for f in parts)
                        return V(
                            nine - q1 - q3,
                            "derived",
                            c,
                            f"YTD({fy.start}..{next_q.end}) - Q1 - Q3 3-month",
                            [f.ref() for f in parts],
                        )
                reasons.append(f"{c}: no 3-month value and YTD pair incomplete")
            else:
                if tagged:
                    return self._filed(mdef, tagged, restatement)
                last = q.q == q.per_year
                if mdef.share_count and last and fy.end is not None and prev_end:
                    fyf = get(c, fy.start, fy.end)
                    nine = get(c, fy.start, prev_end)
                    if fyf and nine:
                        a, na = self._adjusted(mdef, fyf, restatement)
                        b, nb = self._adjusted(mdef, nine, restatement)
                        notes = "; ".join(n for n in (na, nb) if n)
                        n = q.per_year
                        formula = ("4 x FY - 3 x 9M" if n == 4 else f"{n} x FY - {n - 1} x H1") + (
                            f" [{notes}]" if notes else ""
                        )
                        return V(
                            last_from_fy_and_ytd(a, b, n),
                            "derived",
                            c,
                            formula,
                            [fyf.ref(), nine.ref()],
                        )
                reasons.append(f"{c}: no 3-month value")
        if mdef.additive and q.q > 1 and prev_end and mdef.name in self.cfg.same_line_concepts:
            # One line, two tags (decision 102): the YTD pair may come from different candidates.
            ytd = next((f for c in cands if (f := get(c, fy.start, q.end))), None)
            prev = next((f for c in cands if (f := get(c, fy.start, prev_end))), None)
            if ytd and prev:
                a, _ = self._adjusted(mdef, ytd, restatement)
                b, _ = self._adjusted(mdef, prev, restatement)
                return V(
                    a - b,
                    "derived",
                    ytd.concept,
                    f"YTD({fy.start}..{q.end}) {ytd.concept} - YTD({fy.start}..{prev_end}) "
                    f"{prev.concept} (same line, company.yaml same_line_concepts)",
                    [ytd.ref(), prev.ref()],
                )
        if (
            self._zero_words(mdef, fy.start) is not None
            and (not basis_reason or unchanged)
            and self.cfg.taxonomy == "us-gaap"
            and not any(get(c, fy.start, q.end) or get(c, q.start, q.end) for c in cands)
        ):
            why = self._flow_not_none(mdef, fy.start, q.end)
            if why is None:
                return V(
                    0.0,
                    "derived",
                    None,
                    f"none on the cash flow statement for {fy.start}..{q.end} (decision 210)",
                )
            reasons.append(why)
        if basis_reason and not reasons:
            return V.null(basis_reason)
        return V.null("; ".join(reasons) or basis_reason or "no candidate concept")

    def _annual_only(self, fy: FiscalYear, q: Quarter, mdef: MetricDef) -> V | None:
        """A blank for a quarter of an `annual_only` year (decision 270), None otherwise. The
        year-end balance sheet is read as usual: it is the fiscal year's own."""
        why = self.cfg.annual_only.get(fy.label)
        if why is None or (mdef.kind == "instant" and q.end == fy.end):
            return None
        if mdef.name in self.cfg.annual_only_unchanged:
            return None
        return V.null(f"FY{fy.label} is built from its annual figures only: {why}")

    def _zero_words(self, mdef: MetricDef, start: date) -> re.Pattern[str] | None:
        """What a concept of `mdef`'s kind is called, where a period from `start` with none tagged
        can be zero (decision 210; stock pay only for a company that grants none, decision 212;
        software only from the day a person says the line ended, decision 324)."""
        if mdef.name == "software_spending":
            ended = self.cfg.software.none_since if self.cfg.software else None
            return _SOFTWARE_PAID if ended and start >= ended else None
        if mdef.name == "sbc" and self.cfg.no_stock_pay:
            return _STOCK_PAY
        return ZERO_FLOWS.get(mdef.name)

    def _flow_not_none(self, mdef: MetricDef, start: date, end: date) -> str | None:
        """Why the cash flow statement for `start`..`end` does not show `mdef` as none paid
        (decision 210), or None when it does: the statement is tagged (operating cash flow)
        and nothing else of this kind (a dividend declared, shares repurchased in the equity
        statement, a filer's own payment tag) has a value for the period. Wider than the cash
        flow statement on purpose: a blank is safer than a false zero."""
        words = self._zero_words(mdef, start)
        facts = self.idx.durations_over(start, end)
        if not any(f.concept in OPERATING_CASH_FLOW for f in facts):
            return f"no cash flow statement tagged for {start}..{end}"
        other = sorted(
            {
                f.concept
                for f in facts
                if f.value and words.search(f.concept) and not _RECEIVED.search(f.concept)
            }
        )
        if other:
            return f"the filings tag {', '.join(other[:3])} for {start}..{end}"
        return None

    def _first_paid(
        self,
        mdef: MetricDef,
        cands: tuple[str, ...],
        ytd: Fact | None,
        fy: FiscalYear,
        q: Quarter,
        prev_end: date | None,
        get: Callable[[str, date | None, date], Fact | None],
        restatement: Restatement | None,
    ) -> V | None:
        """A quarter whose year-to-date has the flow and the earlier year-to-date has none
        (GOOGL's first dividend, Q2 2024): the quarter is the year-to-date (decision 210)."""
        if (
            self._zero_words(mdef, fy.start) is None
            or self.cfg.taxonomy != "us-gaap"
            or ytd is None
            or q.q == 1
            or prev_end is None
            or (restatement is not None and mdef.name not in restatement.unchanged_lines)
            or any(get(c, fy.start, prev_end) for c in cands)
            or self._flow_not_none(mdef, fy.start, prev_end) is not None
        ):
            return None
        a, note = self._adjusted(mdef, ytd, restatement)
        return V(
            a,
            "derived",
            ytd.concept,
            f"YTD({fy.start}..{q.end}); none on the cash flow statement for "
            f"{fy.start}..{prev_end} (decision 210)" + (f" [{note}]" if note else ""),
            [ytd.ref()],
        )

    def _cover(self, mdef: MetricDef, cands: tuple[str, ...], accn: str | None) -> V:
        if not accn:
            return V.null("filing for this period not identified")
        for c in cands:
            hits = [
                f
                for f in self.idx.of_concept(c)
                if f.accession == accn or f.original_accession == accn
            ]
            if len(hits) == 1:
                return self._filed(mdef, hits[0])
            if len(hits) > 1:
                return V.null(f"{len(hits)} cover-page values in {accn} (share classes?)")
        return V.null(f"no cover-page shares in filing {accn}")

    def _market_cap_shares(self, filed: dict[str, V]) -> None:
        """company.yaml market_cap_shares (decision 117): shares_outstanding becomes the
        period's diluted weighted-average shares, which the company states as converted,
        where the cover page counts each class apart. The fiscal year's value is Q4's."""
        mcs = self.cfg.market_cap_shares
        if mcs is None:
            return
        d = filed["diluted_shares"]
        if d.value is None:
            filed["shares_outstanding"] = V.null(f"diluted_shares missing ({d.null_reason})")
            return
        filed["shares_outstanding"] = V(
            d.value,
            "derived",
            d.concept,
            f"diluted_shares (company.yaml market_cap_shares: {mcs.reason})",
            d.refs,
        )

    def common_numerator(
        self, fy: FiscalYear, q: Quarter, prev_end: date | None, rest: Restatement | None
    ) -> V | None:
        """Net income available to common stockholders for quarter q, as filed: the
        three-month figure, or year to date less the previous year to date in the same
        concept (both vintages of one concept, so a diluted add-back never meets a basic
        one). None where no concept gives one."""
        money = fact_unit("USD", self.cfg.currency)

        def get(c: str, start: date | None, end: date) -> Fact | None:
            f = self.idx.get(c, money, start, end)
            return f if self._usable(f, rest) else None

        for c in COMMON_NUMERATORS:
            f = get(c, q.start, q.end)
            if f:
                return V(f.value, "filed", c, c, [f.ref()])
            ytd = get(c, fy.start, q.end)
            prev = get(c, fy.start, prev_end) if q.q > 1 and prev_end else None
            if ytd and prev:
                return V(
                    ytd.value - prev.value,
                    "derived",
                    c,
                    f"YTD({fy.start}..{q.end}) - YTD({fy.start}..{prev_end})",
                    [ytd.ref(), prev.ref()],
                )
        return None

    def _eps_to_common(
        self,
        filed: dict[str, V],
        fy: FiscalYear,
        q: Quarter,
        prev_end: date | None,
        rest: Restatement | None,
    ) -> None:
        """A quarter with no tagged diluted EPS (most fourth quarters) gets net income /
        diluted shares in derive. Where something comes before common stockholders, such as
        Broadcom's preferred dividends while the preferred was anti-dilutive, the numerator
        is what is left for common stockholders instead (decision 205): Q4 FY2021 $6,437M -
        $4,523M = $1,914M, not net income $1,989M."""
        eps, ni, sh = filed["eps_diluted"], filed["net_income"], filed["diluted_shares"]
        if eps.value is not None or ni.value is None or not sh.value:
            return
        num = self.common_numerator(fy, q, prev_end, rest)
        if num is None or num.value is None or abs(num.value - ni.value) < 0.5:
            return
        filed["eps_diluted"] = V(
            num.value / sh.value,
            "derived",
            num.concept,
            f"{num.concept} [{num.formula}] / diluted_shares (no tagged EPS; decision 205)",
            num.refs + sh.refs,
        )

    def _operating_income_from_costs(self, filed: dict[str, V], line: Callable[[str], V]) -> None:
        """company.yaml operating_income_from_costs (decision 310): where no operating income is
        tagged, revenue less cost of revenue less the operating cost lines. `line` gives one
        concept's value for the period. `alt` is the same figure from the other end, pre-tax
        income with the non-operating lines taken back out; without it nothing vouches that
        every cost line was counted, so the period stays blank."""
        rule = self.cfg.operating_income_from_costs
        if rule is None or filed["operating_income"].value is not None:
            return
        plus = {"revenue": filed["revenue"]}
        less = {"cost_of_revenue": filed["cost_of_revenue"]} if rule.cost_of_revenue else {}
        less |= {c: line(c) for c in rule.costs}
        less |= {c: v for c in rule.if_printed if (v := line(c)).value is not None}
        check_plus = {"pretax_income": filed["pretax_income"]}
        check_plus |= {c: line(c) for c in rule.nonoperating_costs}
        check_less = {c: line(c) for c in rule.nonoperating_income}
        parts = plus | less | check_plus | check_less
        if missing := [c for c, v in parts.items() if v.value is None]:
            filed["operating_income"] = V.null(f"input missing: {', '.join(missing)}")
            return
        total = lambda vs: sum(v.value for v in vs.values())  # noqa: E731
        filed["operating_income"] = V(
            total(plus) - total(less),
            "derived",
            None,
            f"revenue - {' - '.join(less)} (no operating income is printed; decision 310)",
            [r for v in (plus | less).values() for r in v.refs],
            alt=total(check_plus) - total(check_less),
        )

    def filing_for(self, fy: FiscalYear, q: Quarter) -> str | None:
        """Accession of the 10-Q/10-K that first reported the period ending q.end: the
        earliest original filing among the anchors (year-to-date cash flow, revenue and net
        income, and the quarter's own revenue and net income). Cash flow alone is not
        enough: SNPS's FY2017-18 10-Qs lack the operating-cash-flow tag, so its first
        sighting was a year-later comparative and point-in-time multiples began in 2019."""
        found = []
        for metric in ("operating_cash_flow", "revenue", "net_income"):
            money = fact_unit("USD", self.cfg.currency)
            for c in self.cands(metric):
                for start in (fy.start, q.start):
                    f = self.idx.get(c, money, start, q.end)
                    if f:
                        found.append((f.original_filed, f.original_accession))
        return min(found)[1] if found else None

    def filed_on(self, accn: str | None) -> date | None:
        return self.idx.filed_dates.get(accn) if accn else None

    def fy_value(
        self,
        mdef: MetricDef,
        fy: FiscalYear,
        last_q_value: V | None,
        restatement: Restatement | None = None,
        cands: tuple[str, ...] | None = None,
    ) -> V:
        if mdef.kind == "instant":
            return last_q_value or V.null("no Q4 value")
        parts = self.cfg.concept_sums.get(mdef.name)
        if parts and cands is None:
            return _first_full_sum(
                parts, lambda c: self.fy_value(mdef, fy, None, restatement, (c,))
            )
        cands = cands or self.cands(mdef.name)
        for c in cands:
            f = self.idx.get(c, self.unit(mdef), fy.start, fy.end)
            if self._usable(f, restatement, mdef.name):
                return self._filed(mdef, f, restatement)
        can_be_zero = self._zero_words(mdef, fy.start) is not None
        if restatement and not (can_be_zero and mdef.name in restatement.unchanged_lines):
            return V.null(f"no value on the {restatement.id} basis")
        missing = f"no 12-month value for {', '.join(cands)}"
        if can_be_zero and self.cfg.taxonomy == "us-gaap":
            why = self._flow_not_none(mdef, fy.start, fy.end)
            if why is None:
                return V(
                    0.0,
                    "derived",
                    None,
                    f"none on the cash flow statement for {fy.start}..{fy.end} (decision 210)",
                )
            return V.null(f"{missing}; {why}")
        return V.null(missing)

    def _quarter_line(self, fy, q, prev_end, accn, rest, next_q, concept: str) -> V:
        """One statement line for a quarter, built as operating income itself would be."""
        mdef = FILED_METRICS["operating_income"]
        return self.quarter_value(mdef, fy, q, prev_end, accn, rest, next_q, (concept,))

    def _year_line(self, fy: FiscalYear, rest: Restatement | None, concept: str) -> V:
        return self.fy_value(FILED_METRICS["operating_income"], fy, None, rest, (concept,))

    # ---- build ---------------------------------------------------------------------
    def build(self) -> BuildResult:
        years = [fy for fy in self.calendar() if fy.label >= self.cfg.history_start_year]
        values: dict[tuple[str, str, str], V] = {}
        periods: dict[str, PeriodInfo] = {}
        quarters: list[Quarter] = []
        for fy in years:
            qs = fy.quarters()
            reported_q: dict[str, dict[str, V]] = {}
            for i, q in enumerate(qs):
                prev_end = qs[i - 1].end if i else None
                next_q = qs[i + 1] if i + 1 < len(qs) else None
                accn = self.filing_for(fy, q)
                rest = self.restatement_for(q.label)
                filed = {
                    m: self._annual_only(fy, q, d)
                    or self.quarter_value(d, fy, q, prev_end, accn, rest, next_q)
                    for m, d in self.metrics.items()
                }
                self._market_cap_shares(filed)
                self._eps_to_common(filed, fy, q, prev_end, rest)
                self._operating_income_from_costs(
                    filed, partial(self._quarter_line, fy, q, prev_end, accn, rest, next_q)
                )
                self._continuing_da(filed, q.label, rest)
                reported_q[q.label] = filed
                periods[q.label] = PeriodInfo(
                    "Q",
                    q.start,
                    q.end,
                    accn,
                    self.filed_on(accn),
                    rest.id if rest else "as_first_filed",
                    self.footprint(q.start, q.end),
                    self.ttm_across(rest),
                )
                quarters.append(q)
            fy_rest = self.restatement_for(fy.fiscal_period) if fy.end is not None else None
            ngr = self.cfg.non_gaap_tax_rates.get(fy.label)
            amort_rate = (
                V(ngr.rate, "filed", None, f"non-GAAP tax rate FY{fy.label}", [ngr.source])
                if ngr
                else None
            )
            halves = self._build_halves(fy, amort_rate, values, periods)
            for view in self.views():
                per_q = {}
                for q in qs:
                    out = derive(reported_q[q.label], self._adjs(q.label), view, amort_rate)
                    per_q[q.label] = out
                    for m, v in out.items():
                        values[(view, q.label, m)] = v
                if fy.end is not None and len(qs) == 4:
                    fp = fy.fiscal_period
                    a = self.filing_for(fy, qs[-1])
                    periods[fp] = PeriodInfo(
                        "FY",
                        fy.start,
                        fy.end,
                        a,
                        self.filed_on(a),
                        fy_rest.id if fy_rest else "as_first_filed",
                        self.footprint(fy.start, fy.end),
                    )
                    filed_fy = {
                        m: self.fy_value(d, fy, reported_q[qs[-1].label][m], fy_rest)
                        for m, d in self.metrics.items()
                    }
                    self._operating_income_from_costs(
                        filed_fy, partial(self._year_line, fy, fy_rest)
                    )
                    self._continuing_da(filed_fy, fp, fy_rest)
                    out = derive(filed_fy, self._adjs_fy(fy.label), view, amort_rate)
                    # per-share values (convention a) and the after-SBC amounts, whose
                    # tax rate is each quarter's own, are the sum of the four quarters.
                    # When the fiscal year's basis differs from its quarters' (a restated
                    # annual over first-filed quarters), the sum would cross the break:
                    # keep the year's own filed/derived value, or say why there is none.
                    same_basis = all(periods[q.label].basis == periods[fp].basis for q in qs)
                    for m in FY_FROM_QUARTERS:
                        if len(halves) == 2:  # a half-year filer (decision 215)
                            out[m] = sum_quarters([values[(view, h, m)] for h in halves], m, "half")
                        elif same_basis:
                            out[m] = sum_quarters([per_q[q.label][m] for q in qs], m)
                        elif out[m].value is None:
                            out[m] = V.null("basis break")
                    for m, v in out.items():
                        values[(view, fp, m)] = v
        return BuildResult(years, quarters, values, periods, self.restatements(years))

    def _build_halves(
        self,
        fy: FiscalYear,
        amort_rate: V | None,
        values: dict[tuple[str, str, str], V],
        periods: dict[str, PeriodInfo],
    ) -> list[str]:
        """Half years as periods of their own, for a company that files full statements
        only for the half and the year (company.yaml `half_years`, decision 215): H1 is the
        six-month figure, H2 the year less H1, per share included (convention a), shares
        2 x FY - H1. A half takes the one-offs of its two quarters. Returns the half labels
        built, so the year can sum its per-share values over them."""
        if not self.cfg.half_years:
            return []
        if self.cfg.bases and self.cfg.bases.restatements:
            raise ValueError("half_years with a restatement is not supported (decision 215)")
        hs = fy.halves()
        for i, h in enumerate(hs):
            prev_end = hs[0].end if i else None
            accn = self.filing_for(fy, h)
            filed = {
                m: self.quarter_value(d, fy, h, prev_end, accn) for m, d in self.metrics.items()
            }
            self._market_cap_shares(filed)
            self._eps_to_common(filed, fy, h, prev_end, None)
            periods[h.label] = PeriodInfo(
                "H",
                h.start,
                h.end,
                accn,
                self.filed_on(accn),
                "as_first_filed",
                self.footprint(h.start, h.end),
            )
            quarters_in = [f"{fy.label}Q{2 * h.q - 1}", f"{fy.label}Q{2 * h.q}"]
            adjs = [a for a in self.company.adjustments if a.period in quarters_in]
            for view in self.views():
                for m, v in derive(filed, adjs, view, amort_rate).items():
                    values[(view, h.label, m)] = v
        return [h.label for h in hs]

    def views(self) -> list[str]:
        """reported; clean (every adjustment); and one view per adjustment, `x:<id>`, with
        only that adjustment applied. Adjustments are additive, so the site turns items on
        and off by subtracting each one's effect (reported - x:<id>)."""
        return ["reported", "clean"] + [item_view(a.id) for a in self.company.adjustments]

    def _adjs(self, fiscal_period: str) -> list[Adjustment]:
        return [a for a in self.company.adjustments if a.period == fiscal_period]

    def _adjs_fy(self, fy_label: int) -> list[Adjustment]:
        return [a for a in self.company.adjustments if a.period.startswith(f"{fy_label}Q")]

    def restatements(self, years: list[FiscalYear]) -> list[dict]:
        if not years:
            return []
        first = years[0].start
        out = []
        for m, d in self.metrics.items():
            for c in self.cands(m):
                for f in self.idx.of_concept(c):
                    if f.unit != self.unit(d) or f.end < first or f.value == f.original_value:
                        continue
                    kind = "restatement"
                    if (d.share_count or d.per_share) and f.original_value:
                        k = split_factor(f.original_filed, self.splits) / split_factor(
                            f.filed, self.splits
                        )
                        expect = f.original_value * k if d.share_count else f.original_value / k
                        # Per-share values are re-rounded to cents after a split.
                        tol = abs(expect) * 0.001 + (0.005 if d.per_share else 0.0)
                        if k != 1.0 and abs(f.value - expect) <= tol:
                            kind = "split"
                    out.append(
                        {
                            "concept": c,
                            "unit": f.unit,
                            "start": f.start.isoformat() if f.start else None,
                            "end": f.end.isoformat(),
                            "original_value": f.original_value,
                            "original_accn": f.original_accession,
                            "latest_value": f.value,
                            "latest_accn": f.accession,
                            "kind": kind,
                            "metric": m,
                        }
                    )
        return out


# ---- derived metrics and the clean view ----------------------------------------------
def _op(a: V, b: V, fn, formula: str, name_a: str, name_b: str) -> V:
    if a.value is None or b.value is None:
        missing = [n for n, v in ((name_a, a), (name_b, b)) if v.value is None]
        return V.null(f"input missing: {', '.join(missing)}")
    return V(fn(a.value, b.value), "derived", None, formula, a.refs + b.refs)


# Decision 203: a debt line the balance sheet does not print. Companies tag no zero for a
# line they do not have (Intuitive Surgical has no debt; Cadence most quarters no current
# debt), so total debt was blank. A line counts as absent only when the balance sheet at
# that date is there (total assets tagged) and carries no other debt-like value of the same
# kind: a debt concept the candidates miss keeps the line blank and is named instead.
DEBT_LINES = ("long_term_debt", "short_term_debt")
# Balance-sheet lines a restatement with `balance_first_filed` takes as first filed where no
# balance sheet on its basis was filed (decision 229).
BALANCE_FIRST_FILED = ("cash", *DEBT_LINES)
# Cash-flow lines a company tags only when it pays them: no tag in a period whose cash flow
# statement is tagged means none paid (decision 210). The words find another tag of the
# same kind, which keeps the line blank (a dividend to noncontrolling interests, say).
ZERO_FLOWS = {
    "dividends": re.compile(r"Dividend"),
    "buybacks": re.compile(r"Repurchase|TreasuryStock"),
}
# Stock pay is zero only for a company that says it grants none (company.yaml no_stock_pay,
# decision 212: Berkshire), and then not where any stock-pay concept has a value.
_STOCK_PAY = re.compile(r"ShareBased|StockBased|EquityBased|StockOption|RestrictedStock")
_SOFTWARE_PAID = re.compile(
    r"(?:Payment|Capitaliz|Develop)\w*Software|Software\w*(?:Addition|Cost)"
)
# Money coming in, not paid out: dividend income, a dividend from an equity-method investee
# (ROAD, BRK-B) or treasury shares reissued (ROAD) do not say a payment was made (decision 211).
_RECEIVED = re.compile(r"Income|Receiv|Proceeds|Revenue|Investment|Reissued")
OPERATING_CASH_FLOW = (
    "NetCashProvidedByUsedInOperatingActivities",
    "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations",
)

_DEBT_WORDS = re.compile(
    r"Debt|Borrowing|NotesPayable|CommercialPaper|LinesOfCredit|LineOfCredit|LoansPayable"
    r"|ConvertibleNotes|SeniorNotes|BondsIssued"
)
_NOT_DEBT = re.compile(
    r"Securit|Investment|Receivable|FairValue|Interest|Maturit|Instrument|Issuance|Proceeds"
    r"|Repayment|Payment|Covenant|Ratio|Percent|Rate|Discount|Premium|Unamortized|Weighted"
    r"|Capacity|Remaining|Increase|Decrease|Gain|Loss|Expense|Amortization|Extinguishment"
    r"|OtherThan"
)
# Long-term and short-term debt together: a current-debt tag by its name (decision 212).
COMBINED_DEBT = "DebtLongtermAndShorttermCombinedAmount"
_CURRENT = re.compile(r"(?<!Non)[Cc]urrent|CommercialPaper|ShortTerm|Shortterm")


def debt_concepts(concepts, current: bool) -> list[str]:
    """The debt-like balance-sheet concepts among `concepts`: current ones (due within a year,
    commercial paper, short-term borrowings) or the rest (long-term and total debt)."""
    out = []
    for c in concepts:
        if ":" in c or not _DEBT_WORDS.search(c) or _NOT_DEBT.search(c):
            continue
        if bool(_CURRENT.search(c)) == current:
            out.append(c)
    return sorted(set(out))


def item_view(adjustment_id: str) -> str:
    """The stored view with only this adjustment applied."""
    return f"x:{adjustment_id}"


def in_view(a: Adjustment, view: str) -> bool:
    """Whether a view removes this adjustment from the lines it is excluded from: clean
    removes all, `x:<id>` only that one, reported none. (Owner EPS removes one-offs in
    every view: that is its definition, see _owner.)"""
    return view == "clean" or view == item_view(a.id)


def _apply(v: V, metric: str, adjs: list[Adjustment], view: str) -> V:
    if view == "reported" or v.value is None:
        return v
    total = 0.0
    ids = []
    for a in (a for a in adjs if in_view(a, view)):
        e = a.effect_usd(metric)
        if e is not None:
            total += e
            ids.append(a.id)
    if not ids:
        return v
    return V(
        v.value - total,
        "derived",
        v.concept,
        f"reported - adj[{', '.join(ids)}] ({total / 1e6:,.3f}M)",
        v.refs + [f"adj:{i}" for i in ids],
    )


def _free_cash_flow(out: dict[str, V]) -> V:
    """Operating cash flow less capex, less software where the company prints it as a line of
    its own (decision 324). A period with no software amount has no free cash flow either, so
    one series never holds both kinds. A company without such a line has no entry in `out`."""
    fcf = _op(
        out["operating_cash_flow"],
        out["capex"],
        lambda x, y: x - y,
        "operating_cash_flow - capex",
        "operating_cash_flow",
        "capex",
    )
    software = out.get("software_spending")
    if software is None or fcf.value is None:
        return fcf
    return _op(
        fcf,
        software,
        lambda x, y: x - y,
        "operating_cash_flow - capex - software_spending",
        "operating_cash_flow - capex",
        "software_spending",
    )


def derive(
    filed: dict[str, V], adjs: list[Adjustment], view: str, amort_rate: V | None = None
) -> dict[str, V]:
    out = {m: _apply(v, m, adjs, view) for m, v in filed.items()}
    sub = lambda x, y: x - y  # noqa: E731
    add = lambda x, y: x + y  # noqa: E731
    div = lambda x, y: x / y  # noqa: E731
    out["fcf"] = _apply(_free_cash_flow(out), "fcf", adjs, view)
    out["fcf_ex_sbc"] = _apply(
        _op(out["fcf"], out["sbc"], sub, "fcf - sbc", "fcf", "sbc"), "fcf_ex_sbc", adjs, view
    )
    out["total_debt"] = _op(
        out["long_term_debt"],
        out["short_term_debt"],
        add,
        "long_term_debt + short_term_debt",
        "long_term_debt",
        "short_term_debt",
    )
    for m, base in (("fcf_per_share", "fcf"), ("fcf_ex_sbc_per_share", "fcf_ex_sbc")):
        out[m] = _apply(
            _op(
                out[base],
                out["diluted_shares"],
                div,
                f"{base} / diluted_shares",
                base,
                "diluted_shares",
            ),
            m,
            adjs,
            view,
        )
    # D&A: the company's own D&A tag; failing that, depreciation + amortization of acquired
    # intangibles, both filed (Microsoft tags no total D&A, only its own "depreciation,
    # amortization, and other" line, which is not D&A alone; decision 95).
    if out["depreciation_amortization"].value is None:
        alt = _op(
            out["depreciation"],
            out["intangible_amortization"],
            add,
            "depreciation + intangible_amortization",
            "depreciation",
            "intangible_amortization",
        )
        if alt.value is not None:
            out["depreciation_amortization"] = alt
    out["ebitda"] = _op(
        out["operating_income"],
        out["depreciation_amortization"],
        add,
        "operating_income + depreciation_amortization",
        "operating_income",
        "depreciation_amortization",
    )
    out["gross_profit"] = _op(
        out["revenue"],
        out["cost_of_revenue"],
        sub,
        "revenue - cost_of_revenue",
        "revenue",
        "cost_of_revenue",
    )
    out["total_costs"] = _op(
        out["revenue"],
        out["operating_income"],
        sub,
        "revenue - operating_income",
        "revenue",
        "operating_income",
    )
    out["net_cash"] = _op(
        out["cash"], out["total_debt"], sub, "cash - total_debt", "cash", "total_debt"
    )
    if out["eps_diluted"].value is None:
        eps = _op(
            out["net_income"],
            out["diluted_shares"],
            div,
            "net_income / diluted_shares (no tagged EPS)",
            "net_income",
            "diluted_shares",
        )
        if eps.value is not None:
            out["eps_diluted"] = eps  # from the (already adjusted) net income
    elif view != "reported":
        out["eps_diluted"] = _apply_eps(out["eps_diluted"], out["diluted_shares"], adjs, view)
    # Owner EPS removes one-offs from the figures as filed, in every view (its definition);
    # starting from the adjusted net income / EPS would remove them twice.
    _owner(out, adjs, _as_filed(filed, out))
    _owner_sbc(out, filed, amort_rate)
    return out


def _as_filed(filed: dict[str, V], out: dict[str, V]) -> dict[str, V]:
    """Net income and diluted EPS before any adjustment (EPS falls back to net income /
    diluted shares when no EPS is tagged, as in derive)."""
    ni, eps, sh = filed["net_income"], filed["eps_diluted"], out["diluted_shares"]
    if eps.value is None:
        eps = _op(
            ni,
            sh,
            lambda x, y: x / y,
            "net_income / diluted_shares (no tagged EPS)",
            "net_income",
            "diluted_shares",
        )
    return {"net_income": ni, "eps_diluted": eps}


def _apply_eps(eps: V, shares: V, adjs: list[Adjustment], view: str) -> V:
    """Diluted EPS minus the after-tax one-offs listed for eps_diluted, per diluted share."""
    if eps.value is None:
        return eps
    total, ids = 0.0, []
    for a in (a for a in adjs if in_view(a, view)):
        try:
            e = a.eps_effect_usd()
        except ValueError as err:
            return V.null(str(err))
        if e is not None:
            total += e
            ids.append(a.id)
    if not ids:
        return eps
    if not shares.value:
        return V.null("input missing: diluted_shares (to adjust EPS)")
    return V(
        eps.value - total / shares.value,
        "derived",
        eps.concept,
        f"reported - adj[{', '.join(ids)}] after tax ({total / 1e6:,.3f}M) / diluted_shares",
        eps.refs + shares.refs + [f"adj:{i}" for i in ids],
    )


def _owner_sbc(out: dict[str, V], filed: dict[str, V], amort_rate: V | None = None) -> None:
    """Owner EPS after SBC (framework Nov 14 definition, SBC part): owner EPS minus SBC
    after tax per diluted share. The tax rate is the period's own effective rate as
    reported: provision for income taxes / income before income taxes, from the filing
    (the same in both views; a one-off's tax effect stays in the rate)."""
    tax, pre = filed["income_tax"], filed["pretax_income"]
    if tax.value is None or pre.value is None:
        out["tax_rate"] = V.null(
            "input missing: "
            + ", ".join(
                n for n, v in (("income_tax", tax), ("pretax_income", pre)) if v.value is None
            )
        )
    elif pre.value <= 0:
        out["tax_rate"] = V.null("pre-tax income is zero or negative: no meaningful rate")
    else:
        out["tax_rate"] = V(
            tax.value / pre.value,
            "derived",
            None,
            "income_tax / pretax_income (as reported)",
            tax.refs + pre.refs,
        )
    rate = out["tax_rate"]
    if rate.value is None or out["sbc"].value is None:
        why = rate.null_reason if rate.value is None else "input missing: sbc"
        for m in (
            "sbc_after_tax",
            "sbc_after_tax_per_share",
            "owner_net_income_sbc",
            "owner_eps_sbc",
            "amortization_after_tax",
            "amortization_after_tax_per_share",
            "owner_net_income_full",
            "owner_eps_full",
        ):
            out[m] = V.null(why)
        return
    sbc = out["sbc"]
    out["sbc_after_tax"] = V(
        sbc.value * (1 - rate.value),
        "derived",
        None,
        "sbc x (1 - tax_rate)",
        sbc.refs + rate.refs,
    )
    sat = out["sbc_after_tax"]
    out["sbc_after_tax_per_share"] = _op(
        sat,
        out["diluted_shares"],
        lambda x, y: x / y,
        "sbc_after_tax / diluted_shares",
        "sbc_after_tax",
        "diluted_shares",
    )
    out["owner_net_income_sbc"] = _op(
        out["owner_net_income"],
        sat,
        lambda x, y: x - y,
        "owner_net_income - sbc_after_tax",
        "owner_net_income",
        "sbc_after_tax",
    )
    out["owner_eps_sbc"] = _op(
        out["owner_eps"],
        out["sbc_after_tax_per_share"],
        lambda x, y: x - y,
        "owner_eps - sbc_after_tax_per_share",
        "owner_eps",
        "sbc_after_tax_per_share",
    )
    _owner_full(out, amort_rate)


def _owner_full(out: dict[str, V], amort_rate: V | None = None) -> None:
    """Owner EPS, framework Nov 14 definition: owner EPS (GAAP, so SBC is already expensed)
    plus the after-tax amortization of acquired intangibles (added back: it is not a cash
    cost of running the business), at the company's non-GAAP tax rate for the year when
    company.yaml gives one, else the period's own effective rate as filed (decision 100).
    A company that tags no amortization gets no value, with the reason (never a zero)."""
    am, rate = out["intangible_amortization"], amort_rate or out["tax_rate"]
    names = (
        "amortization_after_tax",
        "amortization_after_tax_per_share",
        "owner_net_income_full",
        "owner_eps_full",
    )
    if am.value is None or rate.value is None:
        why = (
            am.null_reason or "input missing: intangible_amortization"
            if am.value is None
            else rate.null_reason
        )
        for m in names:
            out[m] = V.null(why or "input missing")
        return
    out["amortization_after_tax"] = V(
        am.value * (1 - rate.value),
        "derived",
        None,
        "intangible_amortization x (1 - tax_rate)",
        am.refs + rate.refs,
    )
    aat = out["amortization_after_tax"]
    out["amortization_after_tax_per_share"] = _op(
        aat,
        out["diluted_shares"],
        lambda x, y: x / y,
        "amortization_after_tax / diluted_shares",
        "amortization_after_tax",
        "diluted_shares",
    )
    # On owner EPS (GAAP, SBC already expensed), not on the after-SBC line: subtracting SBC
    # again is the double count framework 4.2.2 forbids (decision 100).
    out["owner_net_income_full"] = _op(
        out["owner_net_income"],
        aat,
        lambda x, y: x + y,
        "owner_net_income + amortization_after_tax",
        "owner_net_income",
        "amortization_after_tax",
    )
    out["owner_eps_full"] = _op(
        out["owner_eps"],
        out["amortization_after_tax_per_share"],
        lambda x, y: x + y,
        "owner_eps + amortization_after_tax_per_share",
        "owner_eps",
        "amortization_after_tax_per_share",
    )


def _owner(out: dict[str, V], adjs: list[Adjustment], filed: dict[str, V]) -> None:
    """Owner net income and owner EPS: the filed values minus the after-tax one-offs that
    adjustments.yaml lists for owner_eps. The same in every view (owner EPS is clean by
    definition), so it starts from `filed` (net income and EPS before any adjustment)."""
    total, ids, in_eps = 0.0, [], 0.0
    for a in adjs:
        try:
            e = a.owner_effect_usd()
        except ValueError as err:
            out["owner_net_income"] = V.null(str(err))
            out["owner_eps"] = V.null(str(err))
            return
        if e is not None:
            total += e
            ids.append(a.id)
            in_eps += a.diluted_eps_part_usd()  # already out of the filed EPS (decision 156)
    ni, eps, sh = filed["net_income"], filed["eps_diluted"], out["diluted_shares"]
    tag = f"adj[{', '.join(ids)}] after tax ({total / 1e6:,.3f}M)" if ids else "no one-offs"
    refs = [f"adj:{i}" for i in ids]
    if ni.value is None:
        out["owner_net_income"] = V.null("input missing: net_income")
    else:
        out["owner_net_income"] = V(
            ni.value - total, "derived", None, f"net_income - {tag}", ni.refs + refs
        )
    if eps.value is None or (ids and not sh.value):
        out["owner_eps"] = V.null("input missing: eps_diluted or diluted_shares")
    elif not ids:
        out["owner_eps"] = V(eps.value, "derived", None, "eps_diluted (no one-offs)", eps.refs)
    else:
        part = f" (less {in_eps / 1e6:,.3f}M already out of diluted EPS)" if in_eps else ""
        out["owner_eps"] = V(
            eps.value - (total - in_eps) / sh.value,
            "derived",
            None,
            f"eps_diluted - {tag}{part} / diluted_shares",
            eps.refs + sh.refs + refs,
        )


def sum_quarters(vals: list[V], metric: str, part: str = "quarter") -> V:
    """A fiscal year from its parts: four quarters, or two halves (decision 215)."""
    if any(v.value is None for v in vals):
        return V.null(f"a {part} of {metric} is missing")
    return V(
        sum(v.value for v in vals),
        "derived",
        None,
        f"sum of {part}ly per-share values (convention a)"
        if metric in PER_SHARE
        else f"sum of the {'four quarters' if part == 'quarter' else 'two halves'}",
        [r for v in vals for r in v.refs],
    )


# ---- persistence ---------------------------------------------------------------------
def _source_class(v: V) -> str | None:
    """M for numbers that come from the company's filings; L once my own adjustment is
    applied."""
    if v.status is None:
        return None
    return "L" if any(r.startswith("adj:") for r in v.refs) else "M"


def write(conn: sqlite3.Connection, ticker: str, result: BuildResult) -> int:
    conn.execute("DELETE FROM quarters WHERE ticker=?", (ticker,))
    conn.execute("DELETE FROM periods WHERE ticker=?", (ticker,))
    conn.executemany(
        """INSERT INTO periods (ticker, fiscal_period, period_type, start, "end", filing_accn,
           filed, basis, acquisitions, ttm_across) VALUES (?,?,?,?,?,?,?,?,?,?)""",
        [
            (
                ticker,
                fp,
                p.period_type,
                p.start.isoformat(),
                p.end.isoformat(),
                p.filing_accn,
                p.filed.isoformat() if p.filed else None,
                p.basis,
                json.dumps(p.acquisitions, sort_keys=True),
                p.ttm_across,
            )
            for fp, p in result.periods.items()
        ],
    )
    rows = []
    for (view, fp, metric), v in result.values.items():
        p = result.periods[fp]
        rows.append(
            (
                ticker,
                metric,
                view,
                p.period_type,
                fp,
                p.start.isoformat(),
                p.end.isoformat(),
                v.value,
                UNITS[metric],
                v.status,
                _source_class(v),
                v.concept,
                v.formula,
                json.dumps(v.refs),
                v.null_reason,
                v.alt,
                v.alt_original_ok,
            )
        )
    conn.executemany(
        """INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start,
           "end", value, unit, status, source_class, concept, formula, input_refs,
           null_reason, alt_value, alt_original_ok)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        rows,
    )
    now = datetime.now(UTC).isoformat(timespec="seconds")
    conn.executemany(
        """INSERT OR IGNORE INTO restatements (ticker, concept, unit, start, "end",
           original_value, original_accn, latest_value, latest_accn, kind, logged_at)
           VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
        [
            (
                ticker,
                r["concept"],
                r["unit"],
                r["start"],
                r["end"],
                r["original_value"],
                r["original_accn"],
                r["latest_value"],
                r["latest_accn"],
                r["kind"],
                now,
            )
            for r in result.restatements
        ],
    )
    conn.commit()
    return len(rows)


def write_reported_currency(
    conn: sqlite3.Connection, ticker: str, result: BuildResult | None, currency: str
) -> int:
    """The untranslated build's reported quarters and halves (decision 260), for the
    Operations charts. `result` None (a US$ filer) clears the ticker's rows."""
    conn.execute("DELETE FROM quarters_reported_currency WHERE ticker=?", (ticker,))
    rows = (
        []
        if result is None
        else [
            (ticker, metric, fp, result.periods[fp].end.isoformat(), v.value, v.status, currency)
            for (view, fp, metric), v in result.values.items()
            if view == "reported"
            and result.periods[fp].period_type in ("Q", "H")
            and v.value is not None
        ]
    )
    conn.executemany(
        """INSERT INTO quarters_reported_currency (ticker, metric, fiscal_period, "end",
           value, status, currency) VALUES (?,?,?,?,?,?,?)""",
        rows,
    )
    conn.commit()
    return len(rows)


def load_manual_inputs(conn: sqlite3.Connection, company: Company) -> int:
    t = company.config.ticker
    conn.execute("DELETE FROM manual_inputs WHERE ticker=?", (t,))
    conn.executemany(
        """INSERT INTO manual_inputs (ticker, metric, fiscal_period, value, unit, status,
           source_class, source, source_date) VALUES (?,?,?,?,?,?,?,?,?)""",
        [
            (
                t,
                k.metric,
                k.period,
                k.value_in_base_units(),
                "USD" if k.unit == "USD_millions" else k.unit,
                k.status,
                k.source_class,
                k.source,
                k.source_date.isoformat(),
            )
            for k in company.manual_kpis
        ],
    )
    conn.execute("DELETE FROM splits WHERE ticker=?", (t,))
    conn.executemany(
        "INSERT INTO splits (ticker, effective, ratio, source) VALUES (?,?,?,?)",
        [(t, s.effective.isoformat(), s.ratio, s.source) for s in company.config.splits],
    )
    conn.commit()
    return len(company.manual_kpis)
