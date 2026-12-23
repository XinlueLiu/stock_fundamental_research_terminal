"""Price over trailing-year owner EPS, by day. Run uv run python scripts/owner_multiple_history.py.

Reads the local price and quarter database, so it runs on the Mac only. A quarter counts from
35 days after it ends, about when it is filed. Owner EPS is the terminal's clean view.
"""

import sqlite3
from bisect import bisect_right
from datetime import date, timedelta
from pathlib import Path
from statistics import median

DATABASE = Path(__file__).resolve().parents[1] / "data" / "terminal.db"
END = "2026-12-18"


def history(conn, ticker):
    """(date, multiple) for every day with four quarters of positive owner EPS behind it."""
    quarters = conn.execute(
        'SELECT "end", value FROM quarters WHERE ticker = ? AND metric = \'owner_eps\' AND '
        "view = 'clean' AND period_type = 'Q' AND value IS NOT NULL ORDER BY 1", (ticker,)
    ).fetchall()
    known = [str(date.fromisoformat(end) + timedelta(days=35)) for end, _ in quarters[3:]]
    trailing = [sum(v for _, v in quarters[i - 3 : i + 1]) for i in range(3, len(quarters))]
    prices = conn.execute("SELECT date, close, split_factor FROM prices WHERE ticker = ? AND "
                          "date <= ? ORDER BY date DESC", (ticker, END)).fetchall()
    rows, splits = [], 1.0
    for day, close, factor in prices:
        n = bisect_right(known, day) - 1
        if n >= 0 and trailing[n] > 0:
            rows.append((day, close / splits / trailing[n]))
        splits *= factor
    return rows[::-1]


def main():
    print("| | From | Median | Lowest | On | Last |\n|---|---|---:|---:|---|---:|")
    with sqlite3.connect(DATABASE) as conn:
        for ticker in ("MSFT", "GOOGL", "AMZN", "META"):
            rows = history(conn, ticker)
            low = min(rows, key=lambda r: r[1])
            print(f"| {ticker} | {rows[0][0]} | {median(m for _, m in rows):.1f} | {low[1]:.1f} | "
                  f"{low[0]} | {rows[-1][1]:.1f} |")


if __name__ == "__main__":
    main()
