"""Stock splits and share-count conventions.

Every share count and per-share value is expressed on the current share basis. A fact's
basis is decided by its filing date: a filing made before a split's effective date reports
pre-split numbers, so share counts are multiplied (and per-share values divided) by the
ratio of every split it predates. Filings made after a split already restate earlier
periods; the split-continuity check verifies that restated = original x ratio. A later
filing that repeats a first-filed number unchanged has not restated it, so the number keeps
its first filing's basis (decision 152).
"""

from __future__ import annotations

from datetime import date

from terminal.company import Split


def split_factor(filed: date, splits: list[Split]) -> float:
    f = 1.0
    for s in splits:
        if filed < s.effective:
            f *= s.ratio
    return f


def basis_date(value: float, filed: date, f) -> date:
    """The filing date that decides `value`'s share basis. A later filing that repeats the
    first-filed number unchanged has not restated it, so the number is on the first filing's
    basis (decision 152: Intuitive's 2021 10-K, filed after the October 2021 split, repeats
    2020's quarterly EPS as first filed, beside a restated full year). `f` is the fact, with
    `original_value` and `original_filed`."""
    if f.original_filed is not None and value == f.original_value:
        return min(filed, f.original_filed)
    return filed


def q4_from_fy_and_9m(fy_value: float, nine_month_value: float) -> float:
    """Diluted weighted-average shares have no tagged Q4 value. The FY average is
    (Q1+Q2+Q3+Q4)/4 and the 9M average is (Q1+Q2+Q3)/3 when quarters have equal weight,
    so Q4 = 4 x FY - 3 x 9M. Quarters differ slightly in length, so this is an
    approximation and is tagged [derived]."""
    return 4 * fy_value - 3 * nine_month_value


def last_from_fy_and_ytd(fy_value: float, ytd_value: float, per_year: int) -> float:
    """The last period's weighted-average shares from the year's and the year to date
    before it: Q4 = 4 x FY - 3 x 9M (q4_from_fy_and_9m), H2 = 2 x FY - H1 (decision 215).
    Equal-weight periods assumed, so [derived]."""
    return per_year * fy_value - (per_year - 1) * ytd_value
