"""An instant fact (no start date) is logged as restated once, however many builds run:
SQLite treats NULLs as distinct in the primary key, so before restatements_uniq every
build added the balance-sheet rows again and the flag count grew with each run."""

from __future__ import annotations

import sqlite3

from terminal.store import connect

ROW = ("TSM", "Assets", "TWD", None, "2021-06-30", 1.0, "a", 2.0, "b", "restatement", "t")
INSERT = """INSERT OR IGNORE INTO restatements (ticker, concept, unit, start, "end",
    original_value, original_accn, latest_value, latest_accn, kind, logged_at)
    VALUES (?,?,?,?,?,?,?,?,?,?,?)"""


def count(conn) -> int:
    return conn.execute("SELECT COUNT(*) FROM restatements").fetchone()[0]


def test_an_instant_restatement_is_kept_once(tmp_path):
    conn = connect(tmp_path / "t.db")
    for _ in range(3):
        conn.execute(INSERT, ROW)
    assert count(conn) == 1


def test_rows_duplicated_by_older_builds_are_folded(tmp_path):
    db = tmp_path / "old.db"
    old = sqlite3.connect(db)
    old.execute(
        """CREATE TABLE restatements (ticker TEXT NOT NULL, concept TEXT NOT NULL,
        unit TEXT NOT NULL, start TEXT, "end" TEXT NOT NULL, original_value REAL NOT NULL,
        original_accn TEXT NOT NULL, latest_value REAL NOT NULL, latest_accn TEXT NOT NULL,
        kind TEXT NOT NULL, logged_at TEXT NOT NULL,
        PRIMARY KEY (ticker, concept, unit, start, "end", latest_accn))"""
    )
    for _ in range(4):
        old.execute(INSERT, ROW)
    old.commit()
    assert count(old) == 4
    old.close()
    assert count(connect(db)) == 1
