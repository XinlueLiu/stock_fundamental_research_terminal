"""Fiscal calendar and de-cumulation.

Periods are identified by start and end dates, never by the fy / fp fields (those describe
the filing). A fiscal year is any 12-month duration reported in a 10-K or 20-F for an anchor
concept; the open year starts the day after the last fiscal year end. Year-to-date facts
share the fiscal year's start date; their end dates are the quarter ends.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import ClassVar

# A foreign private issuer's annual report: 20-F, or 40-F for a Canadian issuer under the
# multijurisdictional system (decisions 109, 116). Its quarters are 6-Ks, usually without XBRL.
# AR: the audited annual report of a company with nothing on EDGAR, typed (decision 121).
FOREIGN_ANNUAL_FORMS = ("20-F", "40-F", "AR")

BUCKETS = {3: (80, 100), 6: (172, 192), 9: (263, 284), 12: (350, 380)}


def months(start: date, end: date) -> int | None:
    days = (end - start).days + 1
    for m, (lo, hi) in BUCKETS.items():
        if lo <= days <= hi:
            return m
    return None


@dataclass(frozen=True)
class Quarter:
    fy: int
    q: int
    start: date
    end: date
    per_year: ClassVar[int] = 4

    @property
    def label(self) -> str:
        return f"{self.fy}Q{self.q}"

    @property
    def display(self) -> str:
        return f"Q{self.q} {self.fy}"


@dataclass(frozen=True)
class Half(Quarter):
    """A half year of a company that files full statements twice a year (company.yaml
    `half_years`, decision 215). `q` is 1 or 2; the build reads it as it reads a quarter's
    number, so H2 is the year less H1."""

    per_year: ClassVar[int] = 2

    @property
    def label(self) -> str:
        return f"{self.fy}H{self.q}"

    @property
    def display(self) -> str:
        return f"H{self.q} {self.fy}"


@dataclass
class FiscalYear:
    label: int
    start: date
    end: date | None  # None while the year is open
    ytd_ends: list[date] = field(default_factory=list)  # 3M, 6M, 9M ends seen

    @property
    def complete(self) -> bool:
        return self.end is not None

    def quarters(self) -> list[Quarter]:
        ends = sorted(self.ytd_ends)
        if self.end is not None:
            ends = [e for e in ends if e < self.end] + [self.end]
        out: list[Quarter] = []
        prev = self.start - timedelta(days=1)
        for i, e in enumerate(ends, start=1):
            out.append(Quarter(self.label, i, prev + timedelta(days=1), e))
            prev = e
        return out

    def halves(self) -> list[Half]:
        """H1 to the six-month year-to-date end, and H2 to the year end once the year is
        complete; empty when no six-month end was seen."""
        h1_end = next((e for e in sorted(self.ytd_ends) if months(self.start, e) == 6), None)
        if h1_end is None:
            return []
        out = [Half(self.label, 1, self.start, h1_end)]
        if self.end is not None:
            out.append(Half(self.label, 2, h1_end + timedelta(days=1), self.end))
        return out

    @property
    def fiscal_period(self) -> str:
        return f"{self.label}FY"


def fy_label(end: date) -> int:
    """The fiscal year a year ending on `end` is named for: the calendar year it ends in,
    except a 52/53-week year ending on the Saturday nearest Dec 31 that falls in the first
    days of January, which belongs to the year before (Cadence's fiscal 2020 ended Jan 2,
    2021)."""
    return end.year - 1 if end.month == 1 and end.day <= 7 else end.year


def build_calendar(durations: list[tuple[date, date, str]]) -> list[FiscalYear]:
    """`durations` holds (start, end, form) of anchor-concept duration facts."""
    fys: dict[date, FiscalYear] = {}
    annual_only: set[date] = set()  # years seen in a 20-F or 40-F (decisions 109, 116)
    for start, end, form in durations:
        if months(start, end) == 12 and (form or "").startswith(("10-K", *FOREIGN_ANNUAL_FORMS)):
            fys.setdefault(start, FiscalYear(label=fy_label(end), start=start, end=end))
            if (form or "").startswith(FOREIGN_ANNUAL_FORMS):
                annual_only.add(start)
    if fys:
        last = max(fys.values(), key=lambda f: f.end)
        open_start = last.end + timedelta(days=1)
        starts = {s for s, _, _ in durations}
        if last.start in annual_only:
            # A 20-F filer's quarters come from 6-Ks (typed, decision 110) that can run more
            # than a year past its last 20-F in companyfacts. A year whose quarters exist
            # and are followed by quarters of the next year is complete; it ends the day
            # before the next one starts, and its Q4 stays empty until its 20-F is loaded.
            while open_start not in fys and _year_later(open_start) in starts:
                end = _year_later(open_start) - timedelta(days=1)
                fys[open_start] = FiscalYear(label=fy_label(end), start=open_start, end=end)
                open_start = end + timedelta(days=1)
        if open_start not in fys and open_start in starts:
            fys[open_start] = FiscalYear(
                label=fy_label(open_start + timedelta(days=364)), start=open_start, end=None
            )
        if last.start in annual_only:
            # the years after the last 20-F or 40-F are the same filer's years
            annual_only |= {s for s in fys if s > last.start}
    for start, end, _ in durations:
        fy = fys.get(start)
        if fy is not None and months(start, end) in (3, 6, 9) and end not in fy.ytd_ends:
            fy.ytd_ends.append(end)
    for start, end, _ in durations:
        # A 20-F filer's typed quarters are three-month facts (decision 110). When its
        # quarters end on a Sunday (ASML: Jun 28, 2026) they are not calendar quarters, so
        # each three-month end inside the year is a quarter end of that year (decision 128).
        if months(start, end) != 3:
            continue
        for fy in fys.values():
            inside = fy.start < start and (fy.end is None or end < fy.end)
            if fy.start in annual_only and inside and end not in fy.ytd_ends:
                fy.ytd_ends.append(end)
    if annual_only:
        # Quarters typed from releases that give three-month figures only, with no
        # year-to-date column (Tencent, decision 124): a three-month period inside a year
        # marks a quarter end of that year as a year-to-date one does. An open year then
        # runs to its last typed quarter, not only to Q1.
        for start, end, _ in durations:
            fy = _year_holding(fys, start, end)
            if fy is not None and months(start, end) == 3 and end not in fy.ytd_ends:
                fy.ytd_ends.append(end)
    for fy in fys.values():
        if fy.start in annual_only:
            # A 20-F or 40-F filer files few quarters in XBRL: none (TSMC), or only a
            # half-year 6-K (Brookfield: six months and three months to June 30). Its
            # quarters are the calendar quarters of a year that runs whole months, so they
            # exist, with no values until quarterly figures are loaded, instead of one
            # 12-month "Q1" or a six-month "Q1" ending at the half year (decision 118).
            end = fy.end or _year_later(fy.start) - timedelta(days=1)
            months_q = _month_quarter_ends(fy.start, end)
            if fy.end is None:  # an open year runs only to its last filed quarter
                months_q = [e for e in months_q if fy.ytd_ends and e <= max(fy.ytd_ends)]
            if months_q and set(fy.ytd_ends) <= set(months_q):
                fy.ytd_ends = months_q
        fy.ytd_ends.sort()
    return sorted(fys.values(), key=lambda f: f.start)


def _year_holding(fys: dict[date, FiscalYear], start: date, end: date) -> FiscalYear | None:
    """The fiscal year a period ending before that year's end falls inside, if any."""
    for fy in fys.values():
        if fy.start <= start and (fy.end is None or end < fy.end):
            return fy
    return None


def _year_later(d: date) -> date:
    """The same day a year on (28 February for 29 February)."""
    try:
        return d.replace(year=d.year + 1)
    except ValueError:
        return d.replace(year=d.year + 1, day=28)


def _month_quarter_ends(start: date, end: date) -> list[date]:
    """The 3-, 6- and 9-month ends of a fiscal year that starts on the first of a month and
    ends on the last day of a month; empty for any other year (a 52/53-week year)."""
    if start.day != 1 or (end + timedelta(days=1)).day != 1:
        return []
    out = []
    for k in (3, 6, 9):
        m = start.month - 1 + k
        first_next = date(start.year + m // 12, m % 12 + 1, 1)
        out.append(first_next - timedelta(days=1))
    return out
