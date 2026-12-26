"""The rules behind `terminal consistency` a script can check, one function each (decision 315).

Every rule here comes from a mistake a company review found; the comment names it. Sizes are
chosen so that a person can read the result: they are limits on what is worth reading, not on
what is wrong.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterator
from datetime import date, timedelta
from itertools import combinations
from pathlib import Path

from terminal.checks.consistency import Data, Finding, Outcome, grouped
from terminal.checks.rules import EPS_TOL, eps_numerators, ifrs_common_shares, rounding_tolerance
from terminal.normalize.build import Fact, debt_concepts, split_factor
from terminal.normalize.concepts import FILED_METRICS
from terminal.sec.archive import docs_of, path_of
from terminal.sec.filings import html_text
from terminal.sec.statements import BALANCE, CASH_FLOW, Line, figure, text_of
from terminal.sec.xbrl import parse_instance


def _near(a: float, b: float, rel: float = 0.003, unit: float = 1e6) -> bool:
    """The same printed figure: within rounding to a million, or 0.3%."""
    return abs(abs(a) - abs(b)) <= max(unit, rel * abs(b))


# ---- R1: net income to common (BAM, BN: net income before what comes first) --------------------
WORKED_BACK = 2e-5  # EPS is rounded, so a real share count is almost never this close (TCEHY)


def net_income_gives_eps(d: Data) -> Outcome:
    """`terminal check` divides the filed numerator, so it passes while the card shows another
    net income. This divides the card's own."""
    numerators = eps_numerators(d.conn, d.ticker, d.cfg.fact_exclusions)
    diluted = ifrs_common_shares(d.conn, d.ticker, deductions=False)
    hits, n, worked_back = [], 0, []
    for p in d.quarters + d.years:
        ni, shares, eps = (
            d.rows.get((p, m)) for m in ("net_income", "diluted_shares", "eps_diluted")
        )
        if not (ni and shares and eps and shares["value"]) or None in (ni["value"], eps["value"]):
            continue
        n += 1
        if eps["value"] and _near(ni["value"] / eps["value"], shares["value"], WORKED_BACK, 0):
            worked_back.append(p)
        t = rounding_tolerance(d.cfg.rounding_tolerances, "net_income", p)
        s = rounding_tolerance(d.cfg.rounding_tolerances, "diluted_shares", p)
        room = EPS_TOL + (t["usd"] if t else 0) / shares["value"]
        room += abs(eps["value"]) * ((s["usd"] / shares["value"] if s else 0) + 0.002)
        profit = ni["value"] * diluted.get((ni["start"], ni["end"]), 1.0)
        if abs(profit / shares["value"] - eps["value"]) <= room:
            continue
        common = numerators.get((ni["start"], ni["end"]))
        source = "the filed net income to common" if common else "EPS x diluted shares"
        other = common if common else eps["value"] * shares["value"]
        why = "over diluted shares does not give the EPS shown"
        hits.append(Finding("R1", "net_income", (p,), why, ni["value"], other, source))
    if len(worked_back) >= 4 and len(worked_back) > n / 2:
        why = "is net income over EPS, worked backwards: look for the count in the full report"
        hits.append(Finding("R1", "diluted_shares", tuple(worked_back), why))
    return Outcome(f"{n} periods with net income, diluted shares and EPS", grouped(hits))


# ---- R2: one accounting basis, and the release (TSM: Q4 = one basis less the other) -------------
RELEASE_LINES = {
    "eps_diluted": re.compile(r"dilut|earnings per share|EPS", re.I),
    "net_income": re.compile(r"net (?:income|earnings|\(?loss)|profit", re.I),
    "revenue": re.compile(r"revenue|sales", re.I),
}
# not "fully diluted" shares: SNPS prints its guidance that way
DILUTED = re.compile(
    r"^(?!.*(?:fully|anti-?)[- ]?dilut|.*non-GAAP).*(?:dilut|share equivalents)", re.I
)
SHARES_APART = 0.01
UNITS = (1.0, 1e3, 1e6)
RELEASE_DAYS = 100  # a fourth quarter's release comes within this many days of the year end


def _release_rows(path: Path) -> list[tuple[str, list[float]]]:
    """(words, figures) of each table row of a release, figures as printed."""
    out = []
    for row in re.findall(r"<tr.*?</tr>", path.read_text(errors="replace"), re.S | re.I):
        cells = [text_of(c) for c in re.findall(r"<t[dh].*?</t[dh]>", row, re.S | re.I)]
        words = " ".join(c for c in cells if re.search(r"[A-Za-z]{3}", c))
        figures = [v for c in cells if not re.search(r"[A-Za-z]{3}", c) if (v := figure(c, 1.0))]
        if words and figures:
            out.append((words, [abs(v) for v in figures]))
    return out


def _releases(d: Data) -> list[tuple[str, Path]]:
    """(day filed, document) of every earnings release on disk: 8-K exhibits, and the 6-K
    releases of a foreign filer."""
    if d.cfg.cik is None:
        return []
    docs = [(r["filed"], r["accession"], r["doc"]) for r in docs_of(d.conn, d.ticker, "exhibit99")]
    sql = "SELECT filed, accession, doc FROM earnings_releases WHERE ticker=?"
    docs += [tuple(r) for r in d.conn.execute(sql, (d.ticker,))]
    paths = [(filed, path_of(d.paths.sec_cache, d.cfg.cik, a, doc)) for filed, a, doc in docs]
    return [(f, p) for f, p in paths if p.is_file() and p.suffix.lower().startswith(".htm")]


def _results_without_release(d: Data) -> int:
    """Results 8-Ks (item 2.02) with no press release saved, because the file name was not known as
    one (SPGI's "spgi3q2026-earningsrelease.htm"): nothing in them was compared."""
    sql = """SELECT count(*) FROM filings f WHERE ticker=? AND form='8-K' AND items LIKE '%2.02%'
             AND substr(filed, 1, 4) > ? AND NOT EXISTS (SELECT 1 FROM archive a WHERE
             a.ticker=f.ticker AND a.accession=f.accession AND a.kind='exhibit99')"""
    return d.conn.execute(sql, (d.ticker, str(d.cfg.history_start))).fetchone()[0]


def _printed(v: float, figures: list[float], per_share: bool, worked_out: bool) -> bool:
    """Whether a release prints `v`, in units, thousands or millions, to its own rounding. A
    quarter worked out from the year and nine months may be two units off, or a cent."""
    if per_share:
        room = max(0.011, 0.005 * abs(v)) if worked_out else 0.0051
        return any(abs(f - abs(v)) <= room for f in figures)
    units = 2.01 if worked_out else 1.01
    return any(
        abs(f * unit - abs(v)) <= unit * units * (1 if f == int(f) else 0.1)
        for f in figures
        for unit in UNITS
    )


def _closest(v: float, figures: list[float], per_share: bool) -> float:
    options = [f * u for f in figures for u in ((1.0,) if per_share else UNITS)]
    return min(options, key=lambda x: abs(x - abs(v)))


def _release_check(d: Data, p: str, metric: str, rows_by_day: list) -> Finding | bool | None:
    """True: printed; a Finding: not printed; None: no release row to compare."""
    v = d.value(p, metric)
    end = date.fromisoformat(d.span(p)[1])
    near = [
        (day, rows)
        for day, rows in rows_by_day
        # the quarter's own release, or a year later its prior-year column, where a restatement
        # shows the figure on today's basis
        if any(0 < (day - end).days - lag <= RELEASE_DAYS for lag in (0, 365))
    ]
    figures, per_share = [], metric == "eps_diluted"
    for day, rows in near:
        k = split_factor(day, d.cfg.splits) if per_share else 1.0
        figures += [f / k for w, fs in rows if RELEASE_LINES[metric].search(w) for f in fs]
    if not v or not figures:
        return None
    worked_out = d.rows[(p, metric)]["status"] != "filed"
    if _printed(v, figures, per_share, worked_out):
        return True
    near_it = _closest(v, figures, per_share)
    if abs(near_it / v - 1) > 0.5:
        return None  # those rows are about something else: the release prints no such line
    why = "is in no matching row of the quarter's release or of the next year's"
    return Finding("R2", metric, (p,), why, v, near_it, "the closest figure printed")


def _share_count_check(d: Data, p: str, rows_by_day: list) -> Finding | None:
    """A fourth quarter's average shares are worked out as four times the year less three times
    nine months, which holds only where dilution was alike in both (BN Q4 2024: 2,577M against
    2,384M). Found: a count in the quarter's release over 1% from ours that is no earlier
    period's column either."""
    v, end = d.value(p, "diluted_shares"), d.span(p)[1]
    if not v or d.rows[(p, "diluted_shares")]["status"] == "filed":
        return None
    known = [d.value(q, "diluted_shares") for q in d.quarters + d.years if d.span(q)[1] <= end]
    for day, rows in rows_by_day:
        if not 0 < (day - date.fromisoformat(end)).days <= RELEASE_DAYS:
            continue
        k = split_factor(day, d.cfg.splits)
        printed = [f * k * u for w, fs in rows if DILUTED.search(w) for f in fs for u in UNITS]
        for f in printed:
            if abs(f / v - 1) <= 0.1 and not any(x and _near(f, x, SHARES_APART) for x in known):
                why = "worked out from the year and nine months, is not the release's count"
                return Finding("R2", "diluted_shares", (p,), why, v, f, "the release")
    return None


def _mixed_years(d: Data) -> dict[str, list[str]]:
    """Metric -> years whose year and quarters come from different kinds of source: one typed
    from the company's reports, the other tagged in its SEC filings."""
    out: dict[str, list[str]] = {}
    for y in d.years:
        q1 = f"{y[:4]}Q1"
        for m in ("revenue", "net_income", "income_tax", "eps_diluted"):
            pair = [d.rows.get((p, m)) for p in (y, q1)]
            if None in pair or any(r["value"] is None or not r["concept"] for r in pair):
                continue
            kinds = {(r["concept"], r["start"], r["end"]) in d.typed for r in pair}
            if len(kinds) == 2:
                out.setdefault(m, []).append(y)
    return out


def _has_10q(d: Data, period: str) -> bool:
    sql = """SELECT 1 FROM facts WHERE ticker=? AND form='10-Q' AND "end"=? LIMIT 1"""
    return d.conn.execute(sql, (d.ticker, d.span(period)[1])).fetchone() is not None


_YTD_DIFF = re.compile(r"YTD\((\S+)\.\.(\S+)\) - YTD\((\S+)\.\.(\S+)\)")


def _moved_in_the_quarter(d: Data, whole: Fact, part: Fact) -> bool:
    """Whether the restatement took out a line that is nil in the shorter span, so the shorter
    figure is the same on both bases (SNPS fiscal 2024: $16.3M of building sales, now printed
    apart, all after the nine months)."""
    change = abs(whole.value - whole.original_value)
    for concept, unit, value in d.conn.execute(
        """SELECT concept, unit, value FROM facts
           WHERE ticker = ? AND accession = ? AND start = ? AND "end" = ? AND concept != ?""",
        (d.ticker, whole.accession, str(whole.start), str(whole.end), whole.concept),
    ):
        before = d.index.get(concept, unit, part.start, part.end)
        if abs(value) == change and before is not None and before.value == 0:
            return True
    return False


def _old_year_less_new_months(whole: Fact, part: Fact, value: float) -> bool:
    """Whether the quarter is the year as first filed less nine months first filed under this tag
    after the year, already restated (SPGI's operating cash flow of 2016, renamed in 2017)."""
    return (
        part.original_filed > whole.original_filed
        and abs(whole.value - whole.original_value) > 0.01 * abs(value)
        and _near(whole.original_value - part.value, value, 0)
    )


def _year_beside(d: Data, whole: Fact, part: Fact) -> float | None:
    """The longer span as the first filing on or after the shorter one's last filing has it: the
    last time both were on one basis (Mastercard's operating cash flow of 2016: $4,535M beside
    nine months of $3,543M, both restated in 2017; the year alone was restated again, $4,637M)."""
    row = d.conn.execute(
        """SELECT value FROM facts WHERE ticker = ? AND concept = ? AND unit = ? AND start = ?
           AND "end" = ? AND filed >= ? ORDER BY filed LIMIT 1""",
        (d.ticker, whole.concept, whole.unit, str(whole.start), str(whole.end), str(part.filed)),
    ).fetchone()
    return row[0] if row else None


def _quarters_mixing_bases(d: Data) -> list[Finding]:
    """A quarter worked out as one year-to-date figure less an earlier one, where a later filing
    changed the longer only: the whole change lands in that quarter (META's 2022 capex, re-filed net
    of equipment sold for the year alone). A fact held at its first value was read by a person. The
    reverse is not reported: a nine-month figure restated alone usually joins the year's basis."""
    settled = {(f.concept, f.start, f.end) for _, f in d.index.excluded}
    out = []
    for (p, m), r in d.rows.items():
        hit = _YTD_DIFF.fullmatch(r["formula"] or "")
        if not hit or not r["value"]:
            continue
        a, b, c, e = map(date.fromisoformat, hit.groups())
        whole, part = (d.index.get(r["concept"], r["unit"], *span) for span in ((a, b), (c, e)))
        if whole is None or part is None:
            continue
        if _old_year_less_new_months(whole, part, r["value"]):
            why = "a year as first filed less nine months filed later, already restated: two bases"
            source = f"both as last filed; {a} to {b} restated in {whole.accession}"
            out.append(Finding("R2", m, (p,), why, r["value"], whole.value - part.value, source))
            continue
        if not _near(whole.value - part.value, r["value"], 0):
            continue  # built from other figures than the latest filed
        if {(f.concept, f.start, f.end) for f in (whole, part)} & settled:
            continue
        if part.original_filed > whole.original_filed:
            continue  # first filed after the year, so already on its new basis (BAM's 2024)
        change = whole.value - whole.original_value
        if part.value == part.original_value and abs(change) > 0.01 * abs(r["value"]):
            if _moved_in_the_quarter(d, whole, part):
                continue
            why = "a restated year to date less an earlier one as first filed: two bases"
            source = f"both as first filed; {a} to {b} restated in {whole.accession}"
            out.append(Finding("R2", m, (p,), why, r["value"], r["value"] - change, source))
        elif (
            part.value != part.original_value
            and (year := _year_beside(d, whole, part)) is not None
            and abs(whole.value - year) > 0.01 * abs(r["value"])
        ):
            why = "a year restated again after its earlier quarters were last filed: two bases"
            source = f"{a} to {b} as filed beside {c} to {e}; restated in {whole.accession}"
            out.append(Finding("R2", m, (p,), why, r["value"], year - part.value, source))
    return out


def release_and_basis(d: Data) -> Outcome:
    periods = [p for p in d.quarters if p.endswith(("Q4", "H2"))]
    # A latest quarter read from its own 10-Q needs no release; a typed one, or a 6-K's, does.
    if d.quarters and d.quarters[-1] not in periods and not _has_10q(d, d.quarters[-1]):
        periods.append(d.quarters[-1])
    rows_by_day = [(date.fromisoformat(f), _release_rows(p)) for f, p in _releases(d)]
    hits, confirmed, seen = [], set(), 0
    for p in periods:
        for m in RELEASE_LINES:
            got = _release_check(d, p, m, rows_by_day)
            seen += got is not None
            if got is True:
                confirmed.add((p, m))
            elif got:
                hits.append(got)
        if (count := _share_count_check(d, p, rows_by_day)) is not None:
            hits.append(count)
    for m, years in _mixed_years(d).items():
        for y in years:
            if {(f"{y[:4]}Q4", x) for x in ("net_income", "eps_diluted")} & confirmed:
                continue  # one basis: the fourth quarter worked out is the one released
            why = (
                "the year and its quarters come from different sources (typed and tagged), and no "
                "release on disk confirms the fourth quarter"
            )
            hits.append(Finding("R2", f"{m} basis", (y,), why))
    hits += _quarters_mixing_bases(d)
    scope = f"{seen} fourth-quarter or latest figures against {len(rows_by_day)} releases"
    if unsaved := _results_without_release(d):
        scope += f"; {unsaved} results 8-Ks have no release on disk, read them on sec.gov"
    return Outcome(scope if seen else "not checked: no release on disk", grouped(hits))


# ---- R3: every borrowing line (BAM, TSM: the first tag found; a missing tag read as zero) -------
_BORROWING = re.compile(
    r"\bdebt\b|borrowing|notes? payable|commercial paper|term loan|\bloans?\b|line of credit"
    r"|credit (?:facility|agreement)|convertible|senior notes|\bnotes\b|\bbonds?\b",
    re.I,
)
_NOT_BORROWING = re.compile(
    r"interest|issuance cost|securit|receivable|preferred|stock|deferred|accrued|shares", re.I
)

SHORT_LOANS = {"ShortTermBorrowings", "CommercialPaper", "OtherShortTermBorrowings"}
SHORT_GAP = 0.01  # of all debt


def _borrowing_lines(lines: tuple[Line, ...], col: int) -> list[tuple[Line, float]]:
    """The borrowing lines on the liabilities side of a printed balance sheet."""
    after = next((i for i, x in enumerate(lines) if x.concept == "Assets"), -1)
    out = []
    for x in lines[after + 1 :]:
        words = re.sub(r"\([^)]*\bNotes?\b[^)]*\)", "", x.label)
        words = re.split(r",? (?:net of|less|excluding|including)\b", words)[0]
        if x.values[col] and _BORROWING.search(words) and not _NOT_BORROWING.search(words):
            out.append((x, x.values[col]))
    total = sum(v for _, v in out)  # a printed subtotal of the others is not another loan
    return [(x, v) for x, v in out if len(out) < 3 or not _near(2 * v, total)]


def _debt_on_page(d: Data) -> Iterator[Finding | None]:
    ends = {d.span(p)[1]: p for p in d.quarters}
    pages: dict[str, list] = {}
    for s in (s for s in d.statements if s.kind == BALANCE):
        for i, c in enumerate(s.columns):
            p = ends.get(c.end.isoformat())
            if p and d.on_basis(p, s.filed):
                pages.setdefault(p, []).append(_borrowing_lines(s.lines, i))
    for p, versions in pages.items():
        ours = d.value(p, "total_debt")
        sums = [sum(v for _, v in lines) for lines in versions]
        if ours is not None and any(_near(ours, s) for s in sums):
            yield None
            continue
        short = d.rows.get((p, "short_term_debt"))
        if short and short["value"] and _near(d.value(p, "long_term_debt") or 0.0, sums[-1]):
            yield None  # the page prints the long-term line only; the rest is tagged in a note
            continue
        lines, printed = versions[-1], sums[-1]
        if not lines:
            continue  # worded in a way this does not know: not checked, and not counted as such
        names = " + ".join(f"{x.label} [{x.concept}]" for x, _ in lines)
        why = "is blank" if ours is None else "is not the balance sheet's borrowing lines"
        yield Finding("R3", "total_debt", (p,), why, ours, printed, names)


def _due_within_a_year(d: Data) -> Iterator[Finding]:
    """Loans due within a year that only the debt note prints, because the balance sheet holds them
    in accrued expenses (AMZN): the first tag found took $0.4B of $7.2B. Commercial paper can be
    part of short-term borrowings, so of those two only the larger counts."""
    for p in d.quarters:
        ours, whole = d.value(p, "short_term_debt"), d.value(p, "total_debt")
        end = date.fromisoformat(d.span(p)[1])
        tags = {f.concept: f.value for f in d.index.instants_at(end) if f.value}
        parts = ["LongTermDebtCurrent"] if "LongTermDebtCurrent" in tags else []
        parts += sorted(SHORT_LOANS & set(tags), key=tags.get)[-1:]
        noted = sum(tags[c] for c in parts)
        if whole and noted - (ours or 0) > SHORT_GAP * whole:
            why = "leaves out a loan due within a year that the debt note tags"
            yield Finding("R3", "short_term_debt", (p,), why, ours, noted, " + ".join(parts))


def debt_is_every_borrowing_line(d: Data) -> Outcome:
    hits = list(_debt_on_page(d))
    if hits:
        found = grouped([h for h in hits if h] + list(_due_within_a_year(d)))
        return Outcome(f"{len(hits)} printed balance sheets", found)
    # No printed pages: fall back on borrowing-type tags, which also catches a note's total.
    n = 0
    for p in d.quarters:
        ours, end = d.value(p, "total_debt"), date.fromisoformat(d.span(p)[1])
        # what a bought company owed on the day it was bought is not our balance
        facts = [f for f in d.index.instants_at(end) if "Acqui" not in f.concept]
        tags = {f.concept: f.value for f in facts if f.value}
        names = debt_concepts(tags, True) + debt_concepts(tags, False)
        n += bool(names)
        big = max(names, key=tags.get, default=None)
        if big and tags[big] > (ours or 0) * 1.02:
            why = "is smaller than a borrowing tag at that date"
            hits.append(Finding("R3", "total_debt", (p,), why, ours, tags[big], big))
    return Outcome(f"tags only (no printed pages) at {n} dates", grouped(hits))


# ---- R4: cash and debt of the same entities (BAM, BN; decision 311) -----------------------------
_OTHERS = re.compile(
    r"restricted|consolidated (?:fund|entit)|FundBorrowing|variable interest|\bVIE|client|"
    r"customer (?:fund|deposit|bank)|held for customers|settlement asset|policyholder|"
    r"insurance invest|discontinued|financial services|separate account",
    re.I,
)
_CASH_OR_DEBT = re.compile(r"cash|borrowing|debt\b|notes payable|deposits?\b|funds held", re.I)
_NEITHER = re.compile(r"securit|noncontrolling|non-controlling|unrealized|receivable|tax", re.I)
SCOPE_SHARE = 0.05


def cash_and_debt_scope(d: Data) -> Outcome:
    """Lines at the latest quarter end whose words name somebody else's cash or debt. A person
    decides: is the owner of each in our cash, in our debt, or in neither?"""
    if not d.quarters:
        return Outcome("not checked: no quarters")
    p = d.quarters[-1]
    end = date.fromisoformat(d.span(p)[1])
    cash, debt = (d.value(p, m) or 0.0 for m in ("cash", "total_debt"))
    lines = {f.concept: ("", f.value) for f in d.index.instants_at(end)}
    for s in (s for s in d.statements if s.kind == BALANCE and s.columns[0].end == end):
        lines |= {x.concept: (x.label, x.values[0]) for x in s.lines if x.values[0]}
    used = {(d.rows.get((p, m)) or {"concept": None})["concept"] for m in ("cash", "total_debt")}
    hits = []
    for concept, (label, v) in sorted(lines.items()):
        words = label + " " + re.sub(r"(?<=[a-z])(?=[A-Z])", " ", concept)
        named = _OTHERS.search(words) and _CASH_OR_DEBT.search(words)
        if concept in used or not named or _NEITHER.search(words) or not v:
            continue
        # a total that holds our cash too: only what it adds is somebody else's
        more = v - cash if concept.startswith("CashCash") else v
        if abs(more) >= SCOPE_SHARE * (cash + debt):
            why = "is its owner in our cash, our debt or neither? (ours = cash)"
            hits.append(Finding("R4", concept, (p,), why, cash, v, label or "a tag in the notes"))
    return Outcome(f"tags and balance sheet lines at {end}, over 5% of cash + debt", hits)


# ---- R5: the printed cash flow line (ROAD: the standard tag moved to a note) --------------------
PRINTED = {
    "operating_cash_flow": (r"^NetCashProvidedByUsedInOperatingActivities", None, None),
    "capex": (
        r"^PaymentsTo(?:Acquire(?:Property|Productive|OtherProperty)|DevelopSoftware)",
        r"(?:purchase|addition|payment|acquisition|investment)s?\b.*(?:property|equipment)"
        r"|capital expenditure",
        r"proceed|sale|dispos|business|lease|accru|unpaid|payable|noncash|non-cash|change|incurred",
    ),
    "depreciation_amortization": (
        r"^Depreciation(?:DepletionAndAmortization|AndAmortization|AmortizationAndAccretionNet)$",
        r"depreciation|amortization|depletion",
        r"debt|discount|premium|financing|issuance|lease|content|stock|compensation|securit|film|"
        r"contract|deferred|(?<!intangible and )right-of-use|commission|inventor|step-up|tax|"
        r"notes|investment|pension|"
        r"accumulated|cost of|basis|customer|incentive|revenue|bond|program",
    ),
    "sbc": (
        r"^(?:ShareBasedCompensation|AllocatedShareBased)",
        r"(?:stock|share|equity|unit)s?[- ]based|stock compensation|stock awards",
        r"tax|excess|withh|proceed|settle|payment",
    ),
    "dividends": (
        r"^PaymentsOf(?:Dividends|OrdinaryDividends)",
        r"dividends?\b.*paid|payments? of .*dividend|cash dividends|^dividends",
        r"received|noncontrolling|non-controlling|subsidiar|declared|accrued|proceeds|unpaid",
    ),
    "buybacks": (
        r"^PaymentsForRepurchaseOf(?:CommonStock|Equity)",
        r"(?:repurchase|purchase|buyback|reacqui)\w*\b.*(?:common stock|shares|treasury stock)",
        r"bills|withh|tax|issu|proceed|unpaid|noncontrolling|accru|business|property|employee",
    ),
}


def _printed_lines(lines: tuple[Line, ...], col: int, metric: str) -> list[tuple[Line, float]]:
    """The lines of a cash flow statement that are, by tag or words, `metric`."""
    tag, words, unlike = PRINTED[metric]
    out = []
    for x in lines:
        label = re.sub(r"\(Notes?[^)]*\)", "", x.label)
        by_tag = tag and re.search(tag, x.concept)
        by_words = words and re.search(words, label, re.I) and not re.search(unlike, label, re.I)
        if (
            x.values[col]
            and not re.search(r"Incurred|Minority", x.concept)
            and (by_tag or by_words)
        ):
            out.append((x, x.values[col]))
    return out


def _is_sum_of(ours: float, values: list[float]) -> tuple[int, ...] | None:
    """Which printed lines, alone or added, make our figure; the most lines first, so that a line
    left out is really left out."""
    for k in range(min(len(values), 6), 0, -1):
        for picked in combinations(range(len(values)), k):
            if _near(ours, sum(values[i] for i in picked)):
                return picked
    return None


def _year_to_date(d: Data, metric: str, end: str, months: int) -> tuple[str, float | None] | None:
    """(last period, our figure) over the `months` to `end`: the year, or its quarters added."""
    if months == 12:
        year = next((y for y in d.years if d.span(y)[1] == end), None)
        return (year, d.value(year, metric)) if year else None
    last = next((p for p in d.quarters if d.span(p)[1] == end), None)
    if last is None or last[4] != "Q" or months != 3 * int(last[5]):
        return None
    parts = [d.value(f"{last[:4]}Q{i}", metric) for i in range(1, int(last[5]) + 1)]
    return last, None if None in parts else sum(parts)


def _against_line(d: Data, metric: str, period: str, ours: float, pages: list) -> Finding | None:
    """`pages`: the printed lines of each filing that covers the period."""
    for lines in pages:
        picked = _is_sum_of(ours, [v for _, v in lines])
        if picked is None:
            continue
        left = [x for i, x in enumerate(lines) if i not in picked and abs(x[1]) > 0.02 * abs(ours)]
        if metric != "depreciation_amortization" or not left:
            return None
        whole = ours + sum(v for _, v in left)
        why = "leaves out a printed line"
        return Finding("R5", metric, (period,), why, ours, whole, "with " + _names(left))
    printed = [v for _, v in pages[-1]]
    best = min([*printed, sum(printed)], key=lambda v: abs(abs(v) - abs(ours)))
    why = "is not the printed line, year to date"
    return Finding("R5", metric, (period,), why, ours, best, _names(pages[-1]))


def _names(lines: list[tuple[Line, float]]) -> str:
    return "; ".join(f"{x.label} [{x.concept}]" for x, _ in lines)


def _printed_windows(d: Data) -> dict[tuple[str, int], list]:
    """(end, months) -> the (statement, column) pairs that print that stretch of cash flow."""
    out: dict[tuple[str, int], list] = {}
    for s in (s for s in d.statements if s.kind == CASH_FLOW):
        for i, c in enumerate(s.columns):
            if c.months:
                out.setdefault((c.end.isoformat(), c.months), []).append((s, i))
    return out


def _less_sold(d: Data, metric: str, period: str) -> bool:
    """Whether the build took a sold business's share off this figure (decision 313)."""
    formulas = [
        r["formula"] or "" for (p, m), r in d.rows.items() if m == metric and p[:4] == period[:4]
    ]
    return any("less discontinued" in f for f in formulas)


def cash_flow_is_the_printed_line(d: Data) -> Outcome:
    windows, hits, n = _printed_windows(d), [], 0

    def pages(end: str, months: int, period: str, metric: str) -> list:
        """The metric's printed lines in each filing on the period's own basis."""
        seen = [(s, i) for s, i in windows.get((end, months), []) if d.on_basis(period, s.filed)]
        return [x for s, i in seen if (x := _printed_lines(s.lines, i, metric))]

    for end, months in windows:
        for metric in PRINTED:
            period, ours = _year_to_date(d, metric, end, months) or (None, None)
            here = pages(end, months, period, metric) if period else []
            if not here:
                continue
            n += 1
            if ours is not None and _less_sold(d, metric, period):
                continue  # the printed line holds the sold business; R6 looks at what was taken off
            if ours is not None:
                hits.append(_against_line(d, metric, period, ours, here))
            elif d.blank(period, metric) and metric not in d.cfg.blank_reasons:
                before = d.span(period)[0]  # the day after the previous year to date
                last = (date.fromisoformat(before) - timedelta(days=1)).isoformat()
                if months in (3, 12) or pages(last, months - 3, period, metric):
                    why = "is blank, but the cash flow statement prints it (year to date)"
                    v = here[-1][0][1]
                    hits.append(Finding("R5", metric, (period,), why, None, v, _names(here[-1])))
    checked = f"{n} figures against {len(windows)} printed cash flow periods"
    found = [h for h in hits if h] + _joined_tags(d) + software_is_subtracted(d)
    return Outcome(checked if n else "not checked: no printed cash flow pages", grouped(found))


def _joined_tags(d: Data) -> list[Finding]:
    """A metric read from one default tag in some periods and another in others, where the two
    often disagree over a period that carries both: the series joins two meanings. Debt is left
    to R3, because its tags are parts of a sum, not names of one line."""
    chosen = {*d.cfg.concept_overrides, *d.cfg.same_line_concepts, *d.cfg.concept_sums}
    if "depreciation_amortization" in chosen:
        chosen |= {"depreciation", "intangible_amortization"}  # read only where D&A is not
    out = []
    for m, mdef in FILED_METRICS.items():
        if m in chosen or m.endswith("_debt") or mdef.unit != "USD":
            continue  # a person chose the tags and gave the reason
        used = {r["concept"] for (_, x), r in d.rows.items() if x == m and r["concept"]}
        for a, b in combinations(sorted(used), 2):
            facts = {(f.start, f.end): f.value for f in d.index.of_concept(b)}
            both = [
                (f, facts[(f.start, f.end)])
                for f in d.index.of_concept(a)
                if (f.start, f.end) in facts
            ]
            apart = [(f, v) for f, v in both if not _near(f.value, v, 0.01)]
            if len(apart) > 0.3 * len(both):
                f, v = apart[-1]
                why = f"joins two tags that disagree on {len(apart)} of {len(both)} shared periods"
                out.append(
                    Finding("R5", f"{m} tags", (str(f.end),), why, f.value, v, f"{b}; ours = {a}")
                )
    return out


# ---- R5, second part: software paid for on a line of its own (Mastercard; decision 324) ----------
_SOFTWARE_LINE = re.compile(
    r"software|intangible|licen[cs]ed technology|capitali[sz]ed (?:development|technology)", re.I
)
_PAID_FOR = re.compile(
    r"^(?:cash paid|payments?|purchases?|additions?|acquisitions?|capitali[sz]\w+|investments?"
    r"|expenditures?)\b",
    re.I,
)
# A line that names property too is the capex line, which is subtracted (GE, Visa).
_NOT_APART = re.compile(
    r"property|proceeds|sales? of|amorti[sz]|impair|accrued|unpaid|payable|non-?cash|incurred", re.I
)


def _software_lines(d: Data) -> dict[str, tuple[str, float, str]]:
    """tag -> (period, amount, label) of the last printed payment for software or intangible
    assets, over the periods that have a free cash flow."""
    ends = {(d.span(p)[1], n): p for ps, n in ((d.quarters, 3), (d.years, 12)) for p in ps}
    out: dict[str, tuple[str, float, str]] = {}
    for s in (s for s in d.statements if s.kind == CASH_FLOW):
        for i, c in enumerate(s.columns):
            end = c.end.isoformat()
            p = ends.get((end, 12 if c.months == 12 else 3))
            if p is None or d.blank(p, "fcf") or not d.on_basis(p, s.filed):
                continue
            for x in s.lines:
                printed = _PAID_FOR.search(x.label) and _SOFTWARE_LINE.search(x.label)
                if not printed or _NOT_APART.search(x.label) or not x.values[i]:
                    continue
                if x.concept not in out or p >= out[x.concept][0]:
                    out[x.concept] = (p, x.values[i], x.label)
    return out


def software_is_subtracted(d: Data) -> list[Finding]:
    """Free cash flow takes off software at every company, so each printed line for it is
    subtracted, or company.yaml `software` says why not; and each company has an answer there."""
    answer = d.cfg.software
    if answer is None:
        why = "company.yaml `software` does not say where the filings hold spending on software"
        return [Finding("R5", "software", ("all",), why)]
    ours = {r["concept"] for (_, m), r in d.rows.items() if m in ("capex", "software_spending")}
    ours |= {*d.cfg.concept_overrides.get("software_spending", []), *answer.not_subtracted}
    if "capex" in d.cfg.concept_sums:
        ours |= {*d.cfg.concept_sums["capex"].concepts}
    why = "is a printed line that free cash flow does not take off, with no reason given"
    return [
        Finding("R5", f"software: {tag}", (p,), why, None, v, label)
        for tag, (p, v, label) in sorted(_software_lines(d).items())
        if tag not in ours
    ]


# ---- R6: a sold business (SNPS: its depreciation was still in EBITDA) ---------------------------
DISCONTINUED = "IncomeLossFromDiscontinuedOperationsNetOfTax"
_SOLD_DA = re.compile(
    rb"<[\w-]+:(\w*(?:Discontinued|DisposalGroup)\w*(?:Depreciation|Amortization)\w*)"
)


def _sold_da(d: Data) -> dict[tuple[str, str], tuple[str, float]]:
    """(start, end) -> the sold business's depreciation as tagged in the notes. Read from the
    filings themselves: companyfacts leaves out what a note gives by business."""
    out = {}
    for r in docs_of(d.conn, d.ticker, "xbrl"):
        path = path_of(d.paths.sec_cache, d.cfg.cik, r["accession"], r["doc"])
        body = path.read_bytes() if path.is_file() else b""
        if not _SOLD_DA.search(body):
            continue
        for f in parse_instance(body):
            if (
                f.start
                and f.value
                and re.search(
                    r"(?:Discontinued|DisposalGroup)\w*(?:Depreciation|Amortization)", f.concept
                )
            ):
                key = (f.start.isoformat(), f.end.isoformat())
                if key not in out or abs(f.value) > abs(out[key][1]):
                    out[key] = (f.concept, f.value)
    return out


def sold_business_is_out(d: Data) -> Outcome:
    sold = [f for f in d.index.of_concept(DISCONTINUED) if f.value and f.start]
    spans = {d.span(p): p for p in d.quarters + d.years}
    if not any((str(f.start), str(f.end)) in spans for f in sold):
        return Outcome("no discontinued operations tagged")
    hits, da_note = [], _sold_da(d)
    for span, (concept, v) in da_note.items():
        p = spans.get(span)
        da, ebitda = (d.rows.get((p, m)) for m in ("depreciation_amortization", "ebitda"))
        if not (da and ebitda) or None in (da["value"], ebitda["value"]):
            continue
        if "less discontinued" in (da["formula"] or "") or abs(v) < 0.02 * da["value"]:
            continue
        why = "adds back all depreciation, though the note gives the sold business's own"
        hits.append(Finding("R6", "ebitda", (p,), why, da["value"], v, concept))
    for f in sold:
        p = spans.get((str(f.start), str(f.end)))
        ni, eb = d.value(p, "net_income") if p else None, d.value(p, "ebitda") if p else None
        if p and p.endswith("FY") and ni and eb and abs(f.value) > 0.02 * abs(ni) and not da_note:
            why = "a business was sold and no note tags its depreciation: read the note"
            hits.append(Finding("R6", "ebitda", (p,), why, eb, f.value, f.concept))
    return Outcome(f"{len(sold)} periods with discontinued operations", grouped(hits))


# ---- R7: the costs chart (GE and 13 others: SG&A read by nothing) -------------------------------
COST_PARTS = ("cost_of_revenue", "marketing", "g_and_a", "tech_dev", "personnel", "fulfillment")
COST_GAP = 0.03
COST_YEAR_END = 0.01  # a fourth quarter this far off after three that add up (NFLX)


def costs_reach_the_total(d: Data) -> Outcome:
    """The parts the costs chart draws against its total. A card note on the costs is the
    explanation the reader sees, so a gap it covers is quiet. A smaller gap in the fourth
    quarter alone means the year is read from another figure (NFLX: the 10-K tags a note's
    research expense as the 10-Qs tag the printed line)."""
    hits, n, apart = [], 0, {}
    for p in d.quarters + d.years:
        total = d.value(p, "total_costs")
        parts = {m: v for m in COST_PARTS if (v := d.value(p, m)) is not None}
        if not {"marketing", "g_and_a"} & set(parts) and (v := d.value(p, "sga")) is not None:
            parts["sga"] = v
        if not total or not parts:
            continue
        n += 1
        # A cost line of its own that is entered as a one-off is named there (own_line_source).
        own = [a for a in d.company.adjustments if a.period == p and a.own_line_source]
        drawn = sum(parts.values()) - sum(a.amount_pretax_musd for a in own) * 1e6
        apart[p] = abs(total - drawn) / total
        year = [apart.get(f"{p[:4]}Q{q}", 1) for q in (1, 2, 3)]
        if drawn - total > COST_GAP * total:
            why = "is less than the lines drawn: a gain, or a cost counted twice"
        elif total - drawn > COST_GAP * total and not d.cfg.card_notes.get("total_costs"):
            why = 'leaves over 3% as "Other costs", with no card note that says what they are'
        elif p.endswith("Q4") and max(year) <= COST_YEAR_END < apart[p]:
            why = "is not the lines drawn, but was in the first three quarters: a wrong tag?"
        else:
            continue
        hits.append(Finding("R7", "total_costs", (p,), why, total, drawn, " + ".join(parts)))
    return Outcome(
        f"{n} periods with a cost split" if n else "not checked: no cost split", grouped(hits)
    )


# ---- R8: blanks (GE, ROAD, SNPS: blank with the figure one tag away) ----------------------------
def _why_blank(d: Data, period: str, metric: str) -> str:
    """The build's own reason, without its dates, so that one cause reads as one."""
    row = d.rows.get((period, metric))
    reason = (row["null_reason"] if row else None) or "no reason stored"
    return re.sub(r"\d{4}-\d\d-\d\d(?:\.\.\d{4}-\d\d-\d\d)?", "…", reason)


def _line_holes(d: Data, metric: str, span: list[str]) -> list[Finding]:
    """The blanks of one line over the quarters that have revenue, after its first value."""
    filled = [p for p in span if not d.blank(p, metric)]
    if not filled:
        return []
    start = span.index(filled[0])
    why = "hole in the line: "
    out = [
        Finding("R8", metric, (p,), why + _why_blank(d, p, metric))
        for p in span[start:]
        if d.blank(p, metric)
    ]
    if start > 4:
        out.append(Finding("R8", metric, (filled[0],), f"starts here, revenue at {span[0]}"))
    return out


def blanks_have_a_reason(d: Data) -> Outcome:
    """Empty cards come from the gap report; this adds the holes inside a line and a line that
    starts more than a year after revenue does. A quarter with no revenue is one blank, not one
    for each line."""
    from terminal.site import gaps

    hits, site = [], d.paths.data / "site" / "data" / f"{d.ticker}.js"
    if site.is_file():
        for m in gaps.unexplained_blanks(gaps.load_payload(site)):
            hits.append(Finding("R8", m, ("all",), "the card is empty and says nothing"))
    span = [p for p in d.quarters if not d.blank(p, "revenue")]
    for p in d.quarters[d.quarters.index(span[0]) :] if span else []:
        if p not in span and int(p[:4]) not in d.cfg.annual_only:
            hits.append(
                Finding("R8", "revenue", (p,), f"no quarter: {_why_blank(d, p, 'revenue')}")
            )
    for m in (*gaps.FIN_CORE[1:], "buybacks", "dividends", "gross_profit"):
        if m not in d.cfg.blank_reasons:
            hits += _line_holes(d, m, span)
    return Outcome("every Financials card and the periods inside each line", grouped(hits))


# ---- R9: one-offs (BAM, SNPS: write-downs and deal costs never entered) -------------------------
# kind -> (its tags, the words that name it in adjustments.yaml)
ONE_OFFS = {
    "impairment": (
        ("GoodwillImpairmentLoss", "GoodwillAndIntangibleAssetImpairment", "AssetImpairmentCharges",
         "ImpairmentOfIntangibleAssetsExcludingGoodwill", "ImpairmentOfIntangibleAssetsFinitelived",
         "ImpairmentOfLongLivedAssetsHeldForUse", "TangibleAssetImpairmentCharges",
         "OtherAssetImpairmentCharges", "ImpairmentOfInvestments"),
        r"impair|write-?down|written down|write-?off",
    ),
    "restructuring": (
        ("RestructuringCharges", "RestructuringCosts", "RestructuringAndRelatedCostIncurredCost",
         "SeveranceCosts1", "RestructuringCostsAndAssetImpairmentCharges",
         "RestructuringSettlementAndImpairmentProvisions", "BusinessExitCosts1"),
        r"restructur|severance|separation|workforce",
    ),
    "sale of a business": (
        ("GainLossOnSaleOfBusiness", "DisposalGroupNotDiscontinuedOperationGainLossOnDisposal",
         "GainLossOnDispositionOfAssets1", "DeconsolidationGainOrLossAmount",
         "BusinessCombinationStepAcquisitionEquityInterestInAcquireeRemeasurementGain"),
        r"sale|sold|divest|dispos|remeasur",
    ),
    "investment gain or loss": (
        ("GainLossOnInvestments", "EquitySecuritiesFvNiGainLoss", 
         "GainLossOnSaleOfEquityInvestments", "EquityMethodInvestmentRealizedGainLossOnDisposal"),
        r"invest|stake|equity securit|gain|mark",
    ),
    "deal costs": (
        ("BusinessCombinationAcquisitionRelatedCosts", "BusinessCombinationIntegrationRelatedCosts",
         "BusinessAcquisitionCostOfAcquiredEntityTransactionCosts"),
        r"acqui|merger|deal cost|transaction cost|integration",
    ),
    "legal": (
        ("LitigationSettlementExpense", "GainLossRelatedToLitigationSettlement",
         "LossContingencyLossInPeriod"),
        r"legal|litig|settle|fine|lawsuit",
    ),
    "debt extinguishment": (
        ("GainsLossesOnExtinguishmentOfDebt",),
        r"extinguish|early redemption|refinanc",
    ),
    "discontinued operations": ((DISCONTINUED,), r"discontinued"),
}  # fmt: skip
ONE_OFF_SHARE = 0.02  # of the period's pre-tax income


def _flow(d: Data, concept: str, period: str) -> float | None:
    """A flow tag over one period: as filed, or for a quarter the year to date less the last."""
    start, end = map(date.fromisoformat, d.span(period))
    if (f := d.index.get(concept, d.cfg.currency, start, end)) is not None:
        return f.value
    if period[4] != "Q" or period.endswith("Q1") or f"{period[:4]}Q1" not in d.quarters:
        return None
    year = date.fromisoformat(d.span(f"{period[:4]}Q1")[0])
    to_date = d.index.get(concept, d.cfg.currency, year, end)
    before = d.index.get(concept, d.cfg.currency, year, start - timedelta(days=1))
    return to_date.value - before.value if to_date and before else None


def _entered(d: Data, kind_words: str, period: str, value: float) -> bool:
    """Whether adjustments.yaml has a row for this period (or a quarter of this year) that names
    the kind or carries the amount."""
    year = period.endswith("FY")
    for a in d.company.adjustments:
        if a.period != period and not (year and a.period[:4] == period[:4]):
            continue
        if re.search(kind_words, f"{a.id} {a.item} {a.label or ''}", re.I):
            return True
        if _near(a.amount_pretax_musd * 1e6, value, 0.05):
            return True
    return False


def _header(d: Data) -> str:
    """The comment that opens adjustments.yaml: what the company's policy takes out or leaves in."""
    path = d.folder / "adjustments.yaml"
    lines = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    top = lines[: next((i for i, x in enumerate(lines) if x.startswith("-")), len(lines))]
    return " ".join(x.lstrip("# ") for x in top)


def one_offs_are_entered(d: Data) -> Outcome:
    header, hits = _header(d), []
    for kind, (concepts, words) in ONE_OFFS.items():
        m = re.search(rf"[^.]*(?:{words})[^.]*", header, re.I)
        named = (
            f'the file\'s header says: "{m[0].strip()[:150]}"'
            if m
            else "not named in the file's header"
        )
        done: set[str] = set()
        for p in d.quarters + d.years:
            got = {c: v for c in concepts if (v := _flow(d, c, p))}
            base = d.value(p, "pretax_income") or d.value(p, "net_income")
            if not got or not base or (p.endswith("FY") and p[:4] in done):
                continue
            done.add(p[:4])  # the year repeats what its quarters gave
            c = max(got, key=lambda k: abs(got[k]))
            if abs(got[c]) >= ONE_OFF_SHARE * abs(base) and not _entered(d, words, p, got[c]):
                why = f"no row in adjustments.yaml ({named})"
                hits.append(Finding("R9", kind, (p,), why, None, got[c], c))
    return Outcome("tagged one-offs over 2% of pre-tax income", grouped(hits))


# ---- R10: KPIs (BAM: definitions joined; ROAD: labels swapped) ----------------------------------
STEADY = 0.05  # a KPI whose usual quarterly move is no larger than this
_SPLIT = re.compile(r"revenue|sales|share|mix|region|segment|customer", re.I)


def stack_findings(
    chart: dict, points: dict[str, dict[str, float]], revenue: dict
) -> list[Finding]:
    """One stacked chart: parts that are negative, and a sum that usually is the whole (100%, or
    revenue) but not in some periods, or is drawn without one of its parts."""
    out = []
    for name, pts in points.items():
        below = [p for p, v in pts.items() if v < 0]
        if below and len(below) <= 0.1 * len(pts):  # a line often below zero is a net figure
            out.append(
                Finding(
                    "R10",
                    f"{chart['id']}: {name}",
                    tuple(below),
                    "a part is negative",
                    pts[below[-1]],
                )
            )
    shared = sorted(set.intersection(*(set(p) for p in points.values())))
    sums = {p: sum(pts[p] for pts in points.values()) for p in shared}
    hundred = dict.fromkeys(set().union(*points.values()), 100.0)
    for whole, label in ((hundred, "100%"), (revenue, "revenue")):
        have = [p for p in shared if whole.get(p)]
        off = [p for p in have if abs(sums[p] / whole[p] - 1) > 0.02]
        if have and off and len(off) <= 0.3 * len(have):
            fits = f"{len(have) - len(off)} of {len(have)} periods"
            why = f"the parts add to {label} in {fits}, not here"
            out.append(Finding("R10", chart["id"], tuple(off), why, sums[off[-1]], whole[off[-1]]))
        if have and len(off) <= 0.3 * len(have):
            # META: two of four regions had another tag before 2021, and the bars showed the rest
            every = sorted(set().union(*points.values()) - set(shared))
            drawn = {p: sum(pts.get(p, 0.0) for pts in points.values()) for p in every}
            short = [p for p in every if whole.get(p) and drawn[p] < 0.98 * whole[p]]
            if short:
                last = short[-1]
                gone = ", ".join(n for n, pts in points.items() if last not in pts)
                why = f"drawn without {gone}, so the bars stop short of {label}"
                out.append(Finding("R10", chart["id"], tuple(short), why, drawn[last], whole[last]))
    return out


def _restated_kpis(d: Data, drawn: set[str]) -> list[Finding]:
    """A KPI on a chart that a later filing changed from some quarter on, joined to older quarters
    it did not. Quiet where the chart marks a restatement at that very quarter."""
    out, by = [], {}
    sql = 'SELECT * FROM filing_kpis WHERE ticker=? ORDER BY "end"'
    for r in d.conn.execute(sql, (d.ticker,)):
        if r["metric"] in drawn:
            by.setdefault(r["metric"], []).append(r)
    basis = {p: r["basis"] for (p, _), r in d.rows.items()}
    for m, rows in by.items():
        moved = next(
            (
                i
                for i, r in enumerate(rows)
                if r["first_value"] is not None
                and not _near(r["first_value"], r["value"], 0.02, 1e-9)
            ),
            0,
        )
        r, before = rows[moved], rows[moved - 1]
        if moved and basis.get(r["fiscal_period"]) == basis.get(before["fiscal_period"]):
            why = "restated from here on, joined to older periods as first filed"
            source = f"as first filed; restated in {r['accession']}; {moved} older periods"
            out.append(
                Finding("R10", m, (r["fiscal_period"],), why, r["value"], r["first_value"], source)
            )
    return out


def _year_end_mixes_bases(d: Data, drawn: set[str]) -> list[Finding]:
    """A fourth quarter worked out as a year that a later 10-K changed, less nine months nobody
    changed: the whole year's change lands in one quarter (MSFT's segments in fiscal 2023). A
    10-K restates three years, the next 10-Qs only the last one's quarters."""
    by = {}
    for r in d.conn.execute("SELECT * FROM filing_kpis WHERE ticker=?", (d.ticker,)):
        if r["metric"] in drawn:
            by[(r["metric"], r["fiscal_period"])] = r

    def changed(r) -> bool:
        return r["first_value"] is not None and not _near(r["first_value"], r["value"], 0.01, 1e-9)

    out = []
    for (m, p), r in sorted(by.items()):
        year = [by.get((m, f"{p[:4]}Q{q}")) for q in (1, 2, 3)]
        if not p.endswith("Q4") or r["basis"] != "ytd_diff" or None in year:
            continue
        gap = abs(r["value"] - (r["first_value"] or 0))
        if changed(r) and gap > (r["rounding"] or 0) and not any(map(changed, year)):
            why = "a restated year less nine months as first filed: two bases in one quarter"
            source = f"both as first filed; year restated in {r['accession']}"
            out.append(Finding("R10", m, (p,), why, r["value"], r["first_value"], source))
    return out


# Two axes the taxonomy moved from us-gaap: to srt: in 2018.
_MOVED_AXES = {
    f"us-gaap:{a}": f"srt:{a}" for a in ("ProductOrServiceAxis", "StatementGeographicalAxis")
}


def _older_axis_unread(d: Data, cfg, drawn: set[str]) -> list[Finding]:
    """A split of sales read on the axis's new name only, so it starts a year or two after the
    filings do (AMZN: the lines began in 2017Q3). A metric with a start of its own is meant to."""
    from terminal.metrics.kpis import _match

    names = {
        m: s for m, s in cfg.metrics.items() if m in drawn and any("srt:" in a for a in s.dims)
    }
    names = {m: s for m, s in names.items() if not (s.first or s.filed_from) and s.kind == "flow"}
    if not names or cfg.axis_aliases:
        return []
    old = cfg.model_copy(update={"axis_aliases": _MOVED_AXES})
    ends = {d.span(p)[1]: p for p in d.quarters}
    sql = "SELECT metric, fiscal_period FROM filing_kpis WHERE ticker=?"
    have = {tuple(r) for r in d.conn.execute(sql, (d.ticker,))}
    unread: dict[str, dict[str, float]] = {}
    for r in docs_of(d.conn, d.ticker, "xbrl"):
        path = path_of(d.paths.sec_cache, d.cfg.cik, r["accession"], r["doc"])
        if r["filed"] > "2019" or not path.is_file():
            continue
        for f in parse_instance(path.read_bytes()):
            p = ends.get(f.end.isoformat())
            if not f.start or not p or (f.end - f.start).days > 100:
                continue
            for m, spec in names.items():
                if (m, p) not in have and _match(f, spec, old) is not None:
                    unread.setdefault(m, {})[p] = f.value
    # One member of an older, coarser split is another definition (META's rest of the world in
    # 2016), so only quarters where most of the lines are there count.
    found = Counter(p for by in unread.values() for p in by)
    full = {p for p, n in found.items() if n > len(names) / 2}
    why = "is filed under the axis's older name, which kpis.yaml does not read (axis_aliases)"
    return [
        Finding("R10", m, tuple(ps), why, None, by[ps[-1]])
        for m, by in unread.items()
        if (ps := sorted(full & set(by)))
    ]


def _typed_twice(d: Data) -> list[Finding]:
    """A KPI typed at two dates with two values: the later release changed the year-ago figure."""
    sql = """SELECT metric, fiscal_period, MIN(value), MAX(value) FROM manual_inputs
             WHERE ticker=? AND status IN ('filed', 'derived', 'stated')
             GROUP BY 1, 2 HAVING COUNT(DISTINCT value) > 1"""
    return [
        Finding("R10", r[0], (r[1],), "typed twice with different values", r[2], r[3])
        for r in d.conn.execute(sql, (d.ticker,))
        if not _near(r[2], r[3], 0.01, 1e-9)
    ]


def _follows(before: str, p: str) -> bool:
    """Whether p is the quarter (or half year) right after `before`."""
    n = 2 if "H" in p else 4
    return int(p[:4]) * n + int(p[5]) - int(before[:4]) * n - int(before[5]) == 1


def jumps(name: str, pts: dict[str, float], known: set[str]) -> list[Finding]:
    """A steady line (usually under 5% a quarter) that steps by over 30% and stays there: a new
    definition does that, a good quarter does not. A line that always moves is left to a person,
    and a move across a hole is a longer one, not a step (NFLX: a year apart)."""
    ps, out = sorted(pts), []
    pairs = zip(ps, ps[1:], strict=False)
    moves = {b: pts[b] / pts[a] - 1 for a, b in pairs if pts[a] > 0 and _follows(a, b)}
    if len(moves) < 6:
        return []
    usual = sorted(map(abs, moves.values()))[len(moves) // 2]
    for i, p in enumerate(ps[1:-1], 1):
        x = moves.get(p, 0.0)
        stays = abs(pts[ps[i + 1]] / pts[p] - 1) < abs(x) / 3 if pts[p] else False
        if usual <= STEADY and abs(x) > 0.3 and stays and p not in known:
            why = f"steps far beyond its usual {usual:.0%} a quarter and stays: a new definition?"
            out.append(
                Finding("R10", name, (p,), why, pts[p], pts[ps[i - 1]], "the quarter before")
            )
    return out


def _split_words(d: Data, cfg) -> list[Finding]:
    """A figure read from a later sentence because the page's markup splits a word in the first one
    (textkpis.split_word_reading)."""
    from terminal.metrics.textkpis import split_word_reading

    out, texts = [], {}
    rows = d.conn.execute(
        """SELECT k.metric, k.fiscal_period, k.value, k.accession, a.doc, a.kind
           FROM text_kpis k JOIN archive a ON a.ticker = k.ticker AND a.accession = k.accession
           WHERE k.ticker = ? ORDER BY k.fiscal_period""",
        (d.ticker,),
    ).fetchall()
    for r in rows:
        path = path_of(d.paths.sec_cache, d.cfg.cik, r["accession"], r["doc"])
        for m in cfg.text_metrics:
            named = any(f"(?P<{r['metric']}>" in p for p in m.patterns)
            if not named or m.docs != r["kind"] or not path.is_file():
                continue
            if path not in texts:
                texts[path] = html_text(path.read_bytes())
            read = split_word_reading(texts[path], m)
            if read and read[0].get(r["metric"], r["value"]) != r["value"]:
                why = "an earlier sentence, with a word split by the page's markup, says otherwise"
                other, quote = read[0][r["metric"]], read[1][:80]
                period = (r["fiscal_period"],)
                out.append(Finding("R10", r["metric"], period, why, r["value"], other, quote))
    return out


def kpis_keep_one_definition(d: Data) -> Outcome:
    from terminal.metrics.kpis import load_config
    from terminal.metrics.operations import Pool
    from terminal.site.gaps import chart_refs

    cfg = load_config(d.folder)
    if cfg is None or not cfg.charts:
        return Outcome("not checked: no KPI charts")
    pool = Pool(d.conn, d.ticker, d.cfg.currency)
    revenue = {p: v for p in d.quarters if (v := d.value(p, "revenue"))}
    deals = d.cfg.bases.acquisitions if d.cfg.bases else []
    known = {p for p in d.quarters for a in deals if d.span(p)[0] <= str(a.closed) <= d.span(p)[1]}
    refs = {r.partition(":")[2] for c in cfg.charts for r in chart_refs(c)}
    hits = _restated_kpis(d, refs) + _year_end_mixes_bases(d, refs) + _typed_twice(d)
    hits += _older_axis_unread(d, cfg, refs) + _split_words(d, cfg)
    for c in cfg.charts:
        plain = [t for t in c.get("traces", []) if "transform" not in t and "company" not in t]
        points = {t["name"]: {p: x.value for p, x in pool.trace_points(t).items()} for t in plain}
        points = {n: pts for n, pts in points.items() if pts}
        bars = {
            t["name"]: points[t["name"]]
            for t in plain
            if t.get("kind") == "bar" and t["name"] in points
        }
        if (
            c.get("stack")
            and len(bars) > 1
            and _SPLIT.search(f"{c['id']} {c.get('title')} {c.get('sub')}")
        ):
            hits += stack_findings(c, bars, revenue)
        for t in plain:
            # Core lines have their own rules; a ratio moves with its parts; guidance is no result.
            of = str(t.get("series", "core:"))
            if "core:" not in of and not re.search(r"guide|limit", of) and t["name"] in points:
                hits += jumps(f"{c['id']}: {t['name']}", points[t["name"]], known)
    return Outcome(f"{len(cfg.charts)} charts; definitions still need the filing", grouped(hits))


# ---- R11: case inputs ---------------------------------------------------------------------------
def case_inputs_are_current(d: Data) -> Outcome:
    from terminal.metrics.framework import owner_eps_year
    from terminal.valuation.scenarios import load_scenarios

    sf = load_scenarios(d.folder)
    if sf is None or sf.base.owner_eps is None:
        return Outcome("not checked: no base owner EPS")
    year = owner_eps_year(d.conn, d.company, sf.base_year)
    if year.owner_eps is None or year.estimated:
        return Outcome(f"not checked: fiscal {sf.base_year} is not fully filed yet")
    fy = f"{sf.base_year}FY"
    full = d.rows.get((fy, "owner_eps_full"))  # a year can have it where a quarter does not
    current = [year.owner_eps, *([full["value"]] if full and full["value"] is not None else [])]
    if any(abs(v / sf.base.owner_eps - 1) <= 0.01 for v in current):
        return Outcome(f"base owner EPS of fiscal {sf.base_year}")
    why = f"is not the page's owner EPS; scenarios.yaml says: {sf.base.source or 'nothing'}"
    hit = Finding("R11", "owner_eps", (fy,), why, sf.base.owner_eps, current[0], "the page")
    return Outcome(f"base owner EPS of fiscal {sf.base_year}", [hit])


# ---- R12: another entity's filing (BAM: its June 2024 6-K held 25% of the business) -------------
FOREIGN = ("6-K", "20-F", "40-F", "20-F/A", "40-F/A")


def filings_are_one_business(d: Data) -> Outcome:
    """Figures from a foreign filer's form inside the span a company's 10-Q and 10-K cover."""
    sql = """SELECT accession, form, MIN("end") FROM facts WHERE ticker=? AND form IS NOT NULL
             AND IFNULL(frame, '') <> ? GROUP BY accession, form"""
    forms = {r[0]: (r[1], r[2]) for r in d.conn.execute(sql, (d.ticker, "typed"))}
    if not any(form == "10-Q" for form, _ in forms.values()):
        return Outcome("not checked: one kind of form only")
    quarters = "SELECT MIN(\"end\") FROM facts WHERE ticker=? AND form='10-Q'"
    first = d.conn.execute(quarters, (d.ticker,)).fetchone()[0]
    hits = []
    for (p, m), r in d.rows.items():
        used = {x.rsplit("#", 1)[-1] for x in re.findall(r'"([^"]+)"', r["input_refs"] or "")}
        other = sorted(a for a in used if forms.get(a, ("",))[0] in FOREIGN)
        if m in FILED_METRICS and other and r["end"] >= first:
            why = f"read from a {forms[other[0]][0]} among 10-Q figures: is it the same entity?"
            hits.append(Finding("R12", m, (p,), why, r["value"], None, other[0]))
    return Outcome("the form behind every figure", grouped(hits))


CHECKS = {
    "R1": net_income_gives_eps,
    "R2": release_and_basis,
    "R3": debt_is_every_borrowing_line,
    "R4": cash_and_debt_scope,
    "R5": cash_flow_is_the_printed_line,
    "R6": sold_business_is_out,
    "R7": costs_reach_the_total,
    "R8": blanks_have_a_reason,
    "R9": one_offs_are_entered,
    "R10": kpis_keep_one_definition,
    "R11": case_inputs_are_current,
    "R12": filings_are_one_business,
}
