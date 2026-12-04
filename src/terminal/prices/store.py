"""Load prices and Treasury yields into the store, and read them back."""

from __future__ import annotations

import sqlite3
from datetime import date

from terminal.prices.provider import Bar, adjusted_closes


def save_prices(conn: sqlite3.Connection, ticker: str, bars: list[Bar], source: str) -> int:
    conn.execute("DELETE FROM prices WHERE ticker=?", (ticker,))
    conn.executemany(
        """INSERT INTO prices (ticker, date, open, high, low, close, volume, split_factor,
                                 div_cash, source)
           VALUES (?,?,?,?,?,?,?,?,?,?)""",
        [
            (
                ticker,
                b.date.isoformat(),
                b.open,
                b.high,
                b.low,
                b.close,
                b.volume,
                b.split_factor,
                b.div_cash,
                source,
            )
            for b in bars
        ],
    )
    conn.commit()
    return len(bars)


def load_bars(conn: sqlite3.Connection, ticker: str) -> list[Bar]:
    return [
        Bar(
            date.fromisoformat(r["date"]),
            r["open"],
            r["close"],
            r["split_factor"],
            r["div_cash"],
            r["high"],
            r["low"],
            r["volume"],
        )
        for r in conn.execute("SELECT * FROM prices WHERE ticker=? ORDER BY date", (ticker,))
    ]


def adjusted(conn: sqlite3.Connection, ticker: str) -> list[tuple[date, float]]:
    """Split-adjusted closes, using the company.yaml splits that `build` stored. Before the
    first build there are none stored, and the feed's own split events are used."""
    rows = conn.execute("SELECT effective, ratio FROM splits WHERE ticker=?", (ticker,)).fetchall()
    splits = [(date.fromisoformat(r["effective"]), r["ratio"]) for r in rows] or None
    return adjusted_closes(load_bars(conn, ticker), splits)


def save_treasury(
    conn: sqlite3.Connection, series: str, rows: list[tuple[date, float]], source: str
) -> int:
    conn.execute("DELETE FROM treasury WHERE series=?", (series,))
    conn.executemany(
        "INSERT INTO treasury (series, date, value, source) VALUES (?,?,?,?)",
        [(series, d.isoformat(), v, source) for d, v in rows],
    )
    conn.commit()
    return len(rows)


def load_treasury(conn: sqlite3.Connection, series: str = "DGS10") -> list[tuple[date, float]]:
    return [
        (date.fromisoformat(r["date"]), r["value"])
        for r in conn.execute(
            "SELECT date, value FROM treasury WHERE series=? ORDER BY date", (series,)
        )
    ]
