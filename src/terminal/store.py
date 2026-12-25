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
    alt_original_ok INTEGER,         -- 1 holds among original values; 2 input restated; 0 no
    PRIMARY KEY (ticker, metric, view, fiscal_period)
);

-- A foreign filer's reported quarters (and halves) before translation to US$ (decision
-- 260): Operations charts read these so a company's charts stay in its own currency.
CREATE TABLE IF NOT EXISTS quarters_reported_currency (
    ticker        TEXT NOT NULL,
    metric        TEXT NOT NULL,
    fiscal_period TEXT NOT NULL,
    "end"         TEXT NOT NULL,
    value         REAL NOT NULL,
    status        TEXT,
    currency      TEXT NOT NULL,     -- the filing currency (EUR, TWD, ...)
    PRIMARY KEY (ticker, metric, fiscal_period)
);

CREATE TABLE IF NOT EXISTS periods (
    ticker        TEXT NOT NULL,
    fiscal_period TEXT NOT NULL,     -- 2026Q3 | 2025FY
    period_type   TEXT NOT NULL,
    start         TEXT NOT NULL,
    "end"         TEXT NOT NULL,
    filing_accn   TEXT,              -- the 10-Q / 10-K that first reported the period
    filed         TEXT,              -- its filing date: when the numbers became public
    basis         TEXT,              -- as_first_filed | a restatement id (company.yaml bases)
    acquisitions  TEXT,              -- JSON: acquisition id -> none | partial | full
    ttm_across    TEXT,              -- the earlier basis a TTM may be summed with (mixed)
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
-- The primary key lets an instant fact (NULL start) in again on every build, as facts did
-- before facts_uniq; this index is what keeps INSERT OR IGNORE from duplicating it.
CREATE UNIQUE INDEX IF NOT EXISTS restatements_uniq
    ON restatements (ticker, concept, unit, IFNULL(start, ''), "end", latest_accn);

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

-- Daily prices exactly as the provider reports them: raw (unadjusted) open, high, low,
-- close and volume, plus the split factor and dividend on the ex-date. Split adjustment
-- is ours.
CREATE TABLE IF NOT EXISTS prices (
    ticker       TEXT NOT NULL,
    date         TEXT NOT NULL,
    open         REAL,
    high         REAL,
    low          REAL,
    close        REAL NOT NULL,
    volume       REAL,
    split_factor REAL NOT NULL DEFAULT 1.0,
    div_cash     REAL NOT NULL DEFAULT 0.0,
    source       TEXT NOT NULL,
    PRIMARY KEY (ticker, date)
);
CREATE TABLE IF NOT EXISTS treasury (
    series TEXT NOT NULL, date TEXT NOT NULL, value REAL NOT NULL, source TEXT NOT NULL,
    PRIMARY KEY (series, date)
);
CREATE TABLE IF NOT EXISTS decisions_log (
    ticker TEXT NOT NULL, date TEXT NOT NULL, decision TEXT NOT NULL, price REAL, reason TEXT
);
-- Form 4 transactions exactly as filed (shares and price on the basis of the trade date;
-- split adjustment happens on read). One row per transaction line.
CREATE TABLE IF NOT EXISTS insider_trades (
    ticker       TEXT NOT NULL,
    accession    TEXT NOT NULL,
    line         INTEGER NOT NULL,     -- position in the filing
    filed        TEXT NOT NULL,
    date         TEXT NOT NULL,        -- transaction date
    insider      TEXT NOT NULL,
    insider_cik  TEXT,
    role         TEXT,                 -- "Director", "Co-CEO", "10% owner", ...
    code         TEXT NOT NULL,        -- P buy, S sale, A award, M exercise, F tax, G gift ...
    acq_disp     TEXT,                 -- A acquired | D disposed
    shares       REAL,
    price        REAL,
    owned_after  REAL,
    direct       TEXT,                 -- D direct | I indirect
    derivative   INTEGER NOT NULL,     -- 1 for options/RSUs (derivative table)
    security     TEXT,
    plan_10b5_1  INTEGER,              -- 1 when the filing marks a Rule 10b5-1 plan
    espp         INTEGER,              -- 1: a code P line its footnotes say the ESPP made
    PRIMARY KEY (ticker, accession, line)
);
-- The company's EDGAR filing index (submissions API), for news, print dates and Form 4s.
CREATE TABLE IF NOT EXISTS filings (
    ticker      TEXT NOT NULL,
    accession   TEXT NOT NULL,
    form        TEXT NOT NULL,
    filed       TEXT NOT NULL,
    report_date TEXT,
    items       TEXT,
    primary_doc TEXT,
    description TEXT,
    PRIMARY KEY (ticker, accession)
);
-- A foreign issuer's earnings releases furnished on 6-K (sec/sixk.py), the first per quarter.
CREATE TABLE IF NOT EXISTS earnings_releases (
    ticker        TEXT NOT NULL,
    accession     TEXT NOT NULL,
    form          TEXT NOT NULL,
    filed         TEXT NOT NULL,
    released      TEXT NOT NULL,   -- the release's dateline if 0-7 days before filed, else filed
    fiscal_period TEXT NOT NULL,   -- the quarter its words name ("2026Q3")
    headline      TEXT NOT NULL,   -- the words that made it a release, as written
    doc           TEXT NOT NULL,   -- the document read (usually Exhibit 99.1)
    PRIMARY KEY (ticker, accession)
);
-- Values read from filing text (not XBRL), e.g. headcount from the 10-K, with the sentence.
CREATE TABLE IF NOT EXISTS filing_text_facts (
    ticker    TEXT NOT NULL,
    key       TEXT NOT NULL,
    value     REAL,
    text      TEXT,
    accession TEXT NOT NULL,
    filed     TEXT NOT NULL,
    PRIMARY KEY (ticker, key, accession)
);
-- Figures stated only in a filing's text (metrics/textkpis.py), with the sentence quoted.
CREATE TABLE IF NOT EXISTS text_kpis (
    ticker        TEXT NOT NULL,
    metric        TEXT NOT NULL,
    fiscal_period TEXT NOT NULL,
    value         REAL NOT NULL,
    quote         TEXT NOT NULL,   -- the matched sentence
    accession     TEXT NOT NULL,
    form          TEXT NOT NULL,
    filed         TEXT NOT NULL,
    PRIMARY KEY (ticker, metric, fiscal_period)
);
-- Local filing archive: one row per downloaded document, with its SHA-256. Never dropped:
-- a filed document does not change, so it is downloaded once.
CREATE TABLE IF NOT EXISTS archive (
    ticker      TEXT NOT NULL,
    accession   TEXT NOT NULL,
    form        TEXT NOT NULL,
    filed       TEXT NOT NULL,
    report_date TEXT,
    doc         TEXT NOT NULL,
    kind        TEXT NOT NULL,     -- primary | xbrl | summary | statement | exhibit99
    sha256      TEXT NOT NULL,
    bytes       INTEGER NOT NULL,
    archived_at TEXT NOT NULL,
    complete    INTEGER NOT NULL,  -- 1 once every document of the filing is in
    PRIMARY KEY (ticker, accession, doc)
);
-- Operating KPIs read from the archived XBRL instances (region revenue, content spend...).
CREATE TABLE IF NOT EXISTS filing_kpis (
    ticker        TEXT NOT NULL,
    metric        TEXT NOT NULL,
    fiscal_period TEXT NOT NULL,
    start         TEXT,
    "end"         TEXT NOT NULL,
    value         REAL NOT NULL,
    unit          TEXT NOT NULL,
    concept       TEXT NOT NULL,
    basis         TEXT NOT NULL,   -- quarter | ytd_diff | instant
    accession     TEXT NOT NULL,   -- the latest filing that reported it
    filed         TEXT NOT NULL,
    first_value   REAL,            -- as first reported, when a later filing changed it
    rounding      REAL NOT NULL,   -- possible error from inputs tagged rounded (0 = exact)
    PRIMARY KEY (ticker, metric, fiscal_period)
);
"""


# Tables rebuilt from other data (`build`, `prices`, `treasury`, `filings`). When their
# columns change between versions they are dropped and recreated; `facts`, `restatements`,
# `checks_log` and the logs are never dropped.
REBUILDABLE = (
    "quarters",
    "periods",
    "prices",
    "treasury",
    "insider_trades",
    "filings",
    "earnings_releases",
    "filing_kpis",
)


def _columns(conn: sqlite3.Connection, table: str) -> list[str]:
    return [r[1] for r in conn.execute(f"PRAGMA table_info({table})")]


def _migrate(conn: sqlite3.Connection) -> list[str]:
    if _columns(conn, "restatements"):
        # Rows duplicated by builds before restatements_uniq; the unique index can't be
        # created over them.
        conn.execute(
            """DELETE FROM restatements WHERE rowid NOT IN (SELECT MIN(rowid)
               FROM restatements GROUP BY ticker, concept, unit, IFNULL(start, ''),
               "end", latest_accn)"""
        )
        conn.commit()
    ref = sqlite3.connect(":memory:")
    ref.executescript(SCHEMA)
    dropped = []
    for t in REBUILDABLE:
        have = _columns(conn, t)
        if have and have != _columns(ref, t):
            conn.execute(f"DROP TABLE {t}")
            dropped.append(t)
    return dropped


def connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    _migrate(conn)
    conn.executescript(SCHEMA)
    return conn


def connect_read_only(db_path: Path) -> sqlite3.Connection:
    """The store for a command that only reads: SQLite refuses any write, and no migration runs."""
    conn = sqlite3.connect(f"{db_path.resolve().as_uri()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn
