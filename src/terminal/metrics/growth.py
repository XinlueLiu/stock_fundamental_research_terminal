"""Growth rates for prices and fundamentals.

- Period-over-period growth is YoY: a quarter against the same quarter a year earlier, a
  TTM value against the TTM four quarters earlier, a fiscal year against the prior year.
- Growth from a zero or negative base is not meaningful and is returned as None.
- CAGR over a range uses the first and last values and the exact time between them.
"""

from __future__ import annotations

import calendar
from datetime import date, timedelta

YOY_LAG = {"quarterly": 4, "ttm": 4, "annual": 1}  # quarters; halves lag 2 (yoy per_year)

RANGES = ["1D", "1W", "1M", "6M", "YTD", "1Y", "2Y", "3Y", "5Y", "10Y", "All"]
RANGE_YEARS = {"1Y": 1, "2Y": 2, "3Y": 3, "5Y": 5, "10Y": 10}


def growth(base: float | None, value: float | None) -> float | None:
    if base is None or value is None or base <= 0:
        return None
    return value / base - 1


def cagr(first: float | None, last: float | None, years: float) -> float | None:
    if first is None or last is None or first <= 0 or last <= 0 or years <= 0:
        return None
    return (last / first) ** (1 / years) - 1


def yoy(
    values: list[float | None],
    view: str,
    keys: list[tuple | None] | None = None,
    per_year: int = 4,
) -> list[float | None]:
    """Year-over-year growth. `keys` are the comparability keys (metrics/basis.py) of the
    same points; a pair across a restatement or acquisition gets None, never a rate.
    `per_year` is 2 for a half-year filer, whose interim points are halves (decision 215)."""
    lag = 1 if view == "annual" else per_year
    return [
        growth(values[i - lag], v)
        if i >= lag and (keys is None or (keys[i] is not None and keys[i] == keys[i - lag]))
        else None
        for i, v in enumerate(values)
    ]


def _minus_months(d: date, months: int) -> date:
    y, m = divmod(d.year * 12 + d.month - 1 - months, 12)
    last = calendar.monthrange(y, m + 1)[1]
    return date(y, m + 1, min(d.day, last))


def range_start(last: date, rng: str, dates: list[date] | None = None) -> date:
    """First date of a range ending at `last`. 1D is the previous trading day, so the change
    is last close against the close before it."""
    if rng == "1D":
        prior = [d for d in (dates or []) if d < last]
        return prior[-1] if prior else last - timedelta(days=1)
    if rng == "1W":
        return last - timedelta(days=7)
    if rng == "1M":
        return _minus_months(last, 1)
    if rng == "6M":
        return _minus_months(last, 6)
    if rng == "YTD":
        return date(last.year - 1, 12, 31)  # change from the last close of the prior year
    if rng in RANGE_YEARS:
        return _minus_months(last, 12 * RANGE_YEARS[rng])
    return date.min


def window(points: list[tuple[date, float]], rng: str) -> list[tuple[date, float]]:
    """Points inside the range; the base is the last point on or before the range start."""
    if not points:
        return []
    last = points[-1][0]
    start = range_start(last, rng, [d for d, _ in points])
    before = [p for p in points if p[0] <= start]
    inside = [p for p in points if p[0] > start]
    return ([before[-1]] if before else []) + inside


def range_change(points: list[tuple[date, float]], rng: str) -> dict:
    w = window(points, rng)
    if len(w) < 2:
        return {"change": None, "cagr": None, "start": None, "end": None}
    (d0, v0), (d1, v1) = w[0], w[-1]
    years = (d1 - d0).days / 365.25
    return {
        "change": growth(v0, v1),
        "cagr": cagr(v0, v1, years) if years >= 1 else None,
        "start": d0,
        "end": d1,
    }


def fundamentals_years(rng: str) -> int | None:
    """How many years of periods a fundamentals chart shows for a range. Statements are
    quarterly, so ranges under a year show the last year."""
    if rng == "All":
        return None
    return RANGE_YEARS.get(rng, 1)
