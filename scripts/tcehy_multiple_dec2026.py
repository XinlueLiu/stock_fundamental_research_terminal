"""Tencent's core multiple by day since May 2023.

Run uv run python scripts/tcehy_multiple_dec2026.py.

Price less stakes (listed at 75%, unlisted at 50%), over four quarters of core owner EPS:
non-IFRS profit less stock pay and associates. Each quarter counts from its release date.
Reads local prices and FRED's yuan rate, so it runs on the Mac only. RMB billions, from the
quarterly results linked in companies/TCEHY/filed_quarters.yaml.
"""

import sqlite3
from bisect import bisect_right
from csv import DictReader
from pathlib import Path
from statistics import median

DATA = Path(__file__).resolve().parents[1] / "data"
# Non-IFRS profit, all stock pay, associates' part of it, associates' non-IFRS profit. The 2022
# and Q1 2023 associates' figures are rounded in the text; their stock pay then is estimated.
QUARTERS = [
    (25.545, 9.452, 1.2, -2.2), (28.139, 8.257, 1.2, -1.0), (32.254, 7.818, 1.2, 2.4),
    (29.711, 7.124, 1.2, 3.1), (32.538, 7.094, 1.3, -0.1), (37.548, 6.661, 1.308, 3.862),
    (44.921, 6.833, 1.293, 4.786), (42.681, 6.512, 0.914, 4.516), (50.265, 6.035, 1.509, 5.491),
    (57.313, 6.981, 0.926, 9.886), (59.813, 7.180, 0.985, 8.509), (55.312, 7.034, 1.003, 7.749),
    (61.329, 10.833, 0.968, 7.640), (63.052, 8.071, 0.903, 6.348), (70.551, 7.905, 0.909, 10.322),
    (64.694, 7.902, 0.773, 9.147), (67.905, 7.193, 0.810, 7.123), (68.415, 7.756, 1.327, 6.359),
    (66.519, 7.834, 0.898, 8.826),
]
# Release date, diluted shares, listed stakes at market, unlisted stakes at book; from Q1 2023.
RELEASES = [
    ("2023-05-17", 9.7908, 472.8, 332.5), ("2023-08-16", 9.7109, 435.4, 347.0),
    ("2023-11-15", 9.6434, 464.4, 347.2), ("2024-03-20", 9.6277, 550.7, 337.3),
    ("2024-05-14", 9.5506, 522.4, 328.8), ("2024-08-14", 9.5374, 564.5, 327.4),
    ("2024-11-13", 9.4313, 612.5, 327.7), ("2025-03-19", 9.3572, 569.8, 335.6),
    ("2025-05-14", 9.3236, 653.4, 337.9), ("2025-08-13", 9.2775, 714.3, 342.3),
    ("2025-11-13", 9.3130, 800.8, 345.2), ("2026-03-18", 9.2830, 672.7, 363.1),
    ("2026-05-13", 9.2182, 547.1, 365.1), ("2026-08-12", 9.1779, 487.2, 387.9),
    ("2026-11-18", 9.1568, 505.4, 397.2),
]


def history(prices, rates):
    """(date, core multiple) from (date, US$ close) rows and {date: yuan per US$}."""
    released, rate_days, rows = [r[0] for r in RELEASES], sorted(rates), []
    for day, close in prices:
        n = bisect_right(released, day) - 1
        if n < 0:
            continue
        _, shares, listed, unlisted = RELEASES[n]
        core = sum(p - pay + theirs - share for p, pay, theirs, share in QUARTERS[n + 1 : n + 5])
        yuan = close * rates[rate_days[bisect_right(rate_days, day) - 1]]
        rows.append((day, (yuan * shares - listed * 0.75 - unlisted * 0.50) / core))
    return rows


def main():
    with (DATA / "cache/fred/DEXCHUS.csv").open(encoding="utf-8") as f:
        rows = [r for r in DictReader(f) if r["DEXCHUS"] not in ("", ".")]
    rates = {r["observation_date"]: float(r["DEXCHUS"]) for r in rows}
    with sqlite3.connect(DATA / "terminal.db") as conn:
        prices = conn.execute(
            "SELECT date, close FROM prices WHERE ticker = 'TCEHY' AND date <= '2026-12-18' "
            "ORDER BY date").fetchall()
    days = history(prices, rates)
    values = [m for _, m in days]
    this_year = [m for d, m in days if d >= "2026"]
    print(f"{len(days)} days from {days[0][0]} to {days[-1][0]}: median {median(values):.1f}x, "
          f"2026 median {median(this_year):.1f}x, last {values[-1]:.1f}x, "
          f"low {min(values):.1f}x, high {max(values):.1f}x, "
          f"below 15x on {sum(m < 15 for m in values) / len(values):.0%} of days")


if __name__ == "__main__":
    main()
