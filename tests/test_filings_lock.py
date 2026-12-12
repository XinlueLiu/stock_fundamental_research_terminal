"""A filings pass that finds no 10-K and no Form 4 must not leave a write transaction open
(decision 164). ASML files a 20-F and its officers file no Form 4s; the open insider_trades
delete held the lock, and `terminal run` stopped at the archive step with "database is
locked"."""

from __future__ import annotations

import sqlite3

from terminal import pipeline
from terminal.sec import filings as fl
from tests.conftest import make_home

# The forms ASML files: an annual report on 20-F and reports on 6-K, no 10-K, no Form 4.
PAYLOAD = {
    "filings": {
        "recent": {
            "accessionNumber": ["0001628280-26-065813", "0001628280-26-009999"],
            "form": ["6-K", "20-F"],
            "filingDate": ["2026-10-14", "2026-02-11"],
            "reportDate": ["2026-09-27", "2025-12-31"],
            "items": ["", ""],
            "primaryDocument": ["a.htm", "b.htm"],
            "primaryDocDescription": ["6-K", "20-F"],
        }
    }
}


def test_filings_pass_with_no_10k_and_no_form4_commits(tmp_path, monkeypatch):
    paths = make_home(tmp_path)
    ctx = pipeline.open_context(paths, "NFLX")
    monkeypatch.setattr(fl, "fetch_submissions", lambda client, cik, refresh=True: PAYLOAD)
    r = pipeline.filings(ctx, refresh_index=False)
    assert (r["filings"], r["form4_docs"], r["headcount"]) == (2, 0, None)
    assert not ctx.conn.in_transaction
    # What the next step of `terminal run` does: open its own connection and write.
    other = sqlite3.connect(paths.db, timeout=0.1)
    other.execute("BEGIN IMMEDIATE")
    other.rollback()
    other.close()
    # And through the store's own connect, which migrates (the call that failed on the Mac).
    pipeline.open_context(paths, "NFLX").conn.close()
