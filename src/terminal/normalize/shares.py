"""Stock splits and share-count conventions.

Every share count and per-share value is expressed on the current share basis. A fact's
basis is decided by its filing date: a filing made before a split's effective date reports
pre-split numbers, so share counts are multiplied (and per-share values divided) by the
ratio of every split it predates. Filings made after a split already restate earlier
periods; the split-continuity check verifies that restated = original x ratio.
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


def q4_from_fy_and_9m(fy_value: float, nine_month_value: float) -> float:
    """Diluted weighted-average shares have no tagged Q4 value. The FY average is
    (Q1+Q2+Q3+Q4)/4 and the 9M average is (Q1+Q2+Q3)/3 when quarters have equal weight,
    so Q4 = 4 x FY - 3 x 9M. Quarters differ slightly in length, so this is an
    approximation and is tagged [derived]."""
    return 4 * fy_value - 3 * nine_month_value
