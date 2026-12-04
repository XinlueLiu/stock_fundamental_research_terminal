"""The fact store: one SQLite file.

Tables follow the brief's data model. `facts` holds every XBRL value exactly as filed
(one row per filing that reports it). Rows are inserted, never updated in value: a later
filing that reports a different number for the same period is a new row, and the
`is_original` / `is_latest` flags say which is which.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS facts (
    id          INTEGER PRIMARY KEY,
    ticker      TEXT NOT NULL,
    taxonomy    TEXT NOT NULL,
    concept     TEXT NOT NULL,
    unit        TEXT NOT NULL,
    start       TEXT,              -- NULL for instant facts
    "end"       TEXT NOT NULL,
    value       REAL NOT NULL,
    form        TEXT,
    accession   TEXT NOT NULL,
    filed       TEXT NOT NULL,
    fy          INTEGER,           -- describes the filing, not the period
    fp          TEXT,
    frame       TEXT,
    is_original INTEGER NOT NULL DEFAULT 0,
    is_latest   INTEGER NOT NULL DEFAULT 0
);
-- IFNULL because SQLite treats NULLs as distinct in a UNIQUE constraint, and instant
-- facts have no start date.
CREATE UNIQUE INDEX IF NOT EXISTS facts_uniq
    ON facts (ticker, taxonomy, concept, unit, IFNULL(start, ''), "end", accession);
CREATE INDEX IF NOT EXISTS facts_key ON facts (ticker, concept, unit, start, "end");

CREATE TABLE IF NOT EXISTS quarters (
    ticker        TEXT NOT NULL,
    metric        TEXT NOT NULL,
    view          TEXT NOT NULL,     -- reported | clean
    period_type   TEXT NOT NULL,     -- Q | FY
    fiscal_period TEXT NOT NULL,     -- 2026Q3 | 2025FY
    start         TEXT,
    "end"         TEXT NOT NULL,
    value         REAL,              -- NULL when missing; see null_reason
    unit          TEXT NOT NULL,
    status        TEXT,              -- filed | derived | est | cf
    source_class  TEXT,              -- M | C | L
    concept       TEXT,
    formula       TEXT,
    input_refs    TEXT,              -- JSON list
    null_reason   TEXT,
    alt_value     REAL,              -- independent derivation (YTD difference), for checks
    PRIMARY KEY (ticker, metric, view, fiscal_period)
);

CREATE TABLE IF NOT EXISTS periods (
    ticker        TEXT NOT NULL,
    fiscal_period TEXT NOT NULL,     -- 2026Q3 | 2025FY
    period_type   TEXT NOT NULL,
    start         TEXT NOT NULL,
    "end"         TEXT NOT NULL,
    filing_accn   TEXT,              -- the 10-Q / 10-K that first reported the period
    PRIMARY KEY (ticker, fiscal_period)
);

CREATE TABLE IF NOT EXISTS splits (
    ticker    TEXT NOT NULL,
    effective TEXT NOT NULL,
    ratio     REAL NOT NULL,
    source    TEXT,
    PRIMARY KEY (ticker, effective)
);

CREATE TABLE IF NOT EXISTS manual_inputs (
    ticker        TEXT NOT NULL,
    metric        TEXT NOT NULL,
    fiscal_period TEXT NOT NULL,
    value         REAL NOT NULL,
    unit          TEXT NOT NULL,
    status        TEXT,
    source_class  TEXT,
    source        TEXT NOT NULL,
    source_date   TEXT NOT NULL,
    PRIMARY KEY (ticker, metric, fiscal_period, source_date)
);

CREATE TABLE IF NOT EXISTS restatements (
    ticker         TEXT NOT NULL,
    concept        TEXT NOT NULL,
    unit           TEXT NOT NULL,
    start          TEXT,
    "end"          TEXT NOT NULL,
    original_value REAL NOT NULL,
    original_accn  TEXT NOT NULL,
    latest_value   REAL NOT NULL,
    latest_accn    TEXT NOT NULL,
    kind           TEXT NOT NULL,   -- split | restatement
    logged_at      TEXT NOT NULL,
    PRIMARY KEY (ticker, concept, unit, start, "end", latest_accn)
);

CREATE TABLE IF NOT EXISTS checks_log (
    run_id        TEXT NOT NULL,
    ticker        TEXT NOT NULL,
    "check"       TEXT NOT NULL,
    metric        TEXT,
    period        TEXT,
    expected      REAL,
    actual        REAL,
    status        TEXT NOT NULL,   -- pass | fail | flag
    detail        TEXT
);
CREATE INDEX IF NOT EXISTS checks_run ON checks_log (ticker, run_id);

-- Phase 2+ tables, created now so the schema is stable.
CREATE TABLE IF NOT EXISTS prices (
    ticker TEXT NOT NULL, date TEXT NOT NULL, close REAL NOT NULL, source TEXT NOT NULL,
    PRIMARY KEY (ticker, date)
);
CREATE TABLE IF NOT EXISTS treasury (
    series TEXT NOT NULL, date TEXT NOT NULL, value REAL NOT NULL,
    PRIMARY KEY (series, date)
);
CREATE TABLE IF NOT EXISTS decisions_log (
    ticker TEXT NOT NULL, date TEXT NOT NULL, decision TEXT NOT NULL, price REAL, reason TEXT
);
CREATE TABLE IF NOT EXISTS insider_trades (
    ticker TEXT NOT NULL, accession TEXT NOT NULL, date TEXT NOT NULL, insider TEXT,
    action TEXT, shares REAL, price REAL
);
"""


def connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    return conn
