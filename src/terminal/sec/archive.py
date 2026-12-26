"""Local filing archive: what's filed is filed.

Every 10-K and 10-Q (and their amendments) and every earnings 8-K (Item 2.02) since a start
date is downloaded once into the SEC cache and recorded in the `archive` table with its
SHA-256. A filed document never changes, so it is never fetched again: later runs only
add filings that are new since the last run, and `verify` re-hashes the files to prove
nothing on disk has changed.

What is kept for each filing:
- 10-K / 10-Q: the primary document (the human-readable filing), the XBRL instance (every
  tagged number, dimensions included), FilingSummary.xml and the statement pages (R files)
  that it lists under "Statements".
- Earnings 8-K: the primary document and the Exhibit 99 documents (the shareholder letter
  and the press release).
"""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import xml.etree.ElementTree as ET
from datetime import UTC, date, datetime
from pathlib import Path

from terminal.sec.client import SecAccessError, SecClient
from terminal.sec.filings import archive_key, filing_rows
from terminal.sec.xbrl import instance_name

PERIODIC = ("10-K", "10-Q", "10-K/A", "10-Q/A")
OLDER_URL = "https://data.sec.gov/submissions/{name}"
INDEX_URL = "https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/index.json"


# ---- which filings ---------------------------------------------------------------------------
def all_filing_rows(client: SecClient, payload: dict) -> list[dict]:
    """The `recent` block holds about 1,000 filings (for NFLX, back to mid-2023 because of
    Form 4 volume). Older filings are in numbered pages listed under `files`; a page covers
    a closed date range, so it is cached forever."""
    rows = filing_rows(payload)
    for f in (payload.get("filings") or {}).get("files") or []:
        page = client.get_json(OLDER_URL.format(name=f["name"]), f"submissions/{f['name']}")
        rows += filing_rows({"filings": {"recent": page}})
    seen, out = set(), []
    for r in rows:
        if r["accession"] not in seen:
            seen.add(r["accession"])
            out.append(r)
    return out


def is_earnings_8k(f: dict) -> bool:
    return f["form"] in ("8-K", "8-K/A") and "2.02" in (f["items"] or "")


def plan(rows: list[dict], since: date) -> list[dict]:
    """Filings the archive should hold, oldest first."""
    keep = [
        f
        for f in rows
        if date.fromisoformat(f["filed"]) >= since and (f["form"] in PERIODIC or is_earnings_8k(f))
    ]
    return sorted(keep, key=lambda f: (f["filed"], f["accession"]))


# ---- which documents in a filing --------------------------------------------------------------
def index_names(client: SecClient, cik: str, accession: str) -> list[str]:
    acc = accession.replace("-", "")
    payload = client.get_json(
        INDEX_URL.format(cik=int(cik), acc=acc), archive_key(cik, accession, "index.json")
    )
    return [i["name"] for i in payload["directory"]["item"]]


def statement_reports(filing_summary: bytes) -> list[str]:
    """R files FilingSummary.xml lists under the Statements menu (income statement,
    balance sheet, cash flows, equity...)."""
    root = ET.fromstring(filing_summary)
    out = []
    for r in root.iter("Report"):
        if (r.findtext("MenuCategory") or "").strip() == "Statements":
            name = (r.findtext("HtmlFileName") or "").strip()
            if name:
                out.append(name)
    return out


# "ex99_1.htm", "msft-ex99_1.htm", the print-house style "d157153dex991.htm" (SNPS:
# filing number + "d" + exhibit), the date style "cdns10262026ex9901.htm" (CDNS), where
# no separator precedes "ex", and the spelled-out "exhibit991_earnings093021.htm" (ROAD's
# own filings, decision 139), and Workiva's "ma09302026-exx991xearnings.htm" (MA since 2020:
# "ex" then "x", so every MA release after Q4 2019 was missed), and Workiva's
# "x" before "ex": "meta-09302026xexhibit991.htm", "amzn-20220331xex991.htm" (META, AMZN,
# AVGO, AXON, NFLX, WM, review Dec 20).
EX99 = re.compile(r"(?:^|[_\-.\dx]|\dd)ex(?:hibit|x)?[-_]?99", re.I)
# An Exhibit 99 named by ticker and quarter, with no number: "ge3q2026earningsrelease.htm" (GE
# since Q2 2021), "spgi3q2026-earningsrelease.htm" and the cut-off "spgi2q2020-earningsrel.htm"
# (SPGI). Used only when no document carries the exhibit number.
RELEASE = re.compile(r"^[a-z]+[1-4]q\d{4}-?earningsrel", re.I)


def letter_docs(names: list[str], primary: str) -> list[str]:
    """Exhibit 99 documents of an earnings 8-K (shareholder letter, press release)."""
    docs = [n for n in names if n != primary and n.lower().endswith((".htm", ".html", ".pdf"))]
    return [n for n in docs if EX99.search(n)] or [n for n in docs if RELEASE.search(n)]


def documents(client: SecClient, cik: str, f: dict) -> list[tuple[str, str]]:
    """(document name, kind) for one filing."""
    names = index_names(client, cik, f["accession"])
    primary = f["primary_doc"].split("/")[-1]
    docs = [(primary, "primary")] if primary else []
    if f["form"] in PERIODIC:
        inst = instance_name(names)
        if inst:
            docs.append((inst, "xbrl"))
        if "FilingSummary.xml" in names:
            docs.append(("FilingSummary.xml", "summary"))
    else:
        docs += [(n, "exhibit99") for n in letter_docs(names, primary)]
    return docs


# ---- download and record -----------------------------------------------------------------------
def archived(conn: sqlite3.Connection, ticker: str) -> set[str]:
    return {
        r[0]
        for r in conn.execute(
            "SELECT DISTINCT accession FROM archive WHERE ticker=? AND complete=1", (ticker,)
        )
    }


def _record(conn, ticker, f, doc, kind, body: bytes) -> None:
    conn.execute(
        """INSERT OR REPLACE INTO archive (ticker, accession, form, filed, report_date, doc,
           kind, sha256, bytes, archived_at, complete) VALUES (?,?,?,?,?,?,?,?,?,?,0)""",
        (
            ticker,
            f["accession"],
            f["form"],
            f["filed"],
            f["report_date"],
            doc,
            kind,
            hashlib.sha256(body).hexdigest(),
            len(body),
            datetime.now(UTC).isoformat(timespec="seconds"),
        ),
    )


def archive_filing(
    client: SecClient, conn: sqlite3.Connection, ticker: str, cik: str, f: dict
) -> int:
    """Download one filing's documents; mark it complete only when all of them are in."""
    from terminal.sec.filings import fetch_doc

    n = 0
    for doc, kind in documents(client, cik, f):
        body = fetch_doc(client, cik, f["accession"], doc)
        _record(conn, ticker, f, doc, kind, body)
        n += 1
        if kind == "summary":
            for r in statement_reports(body):
                _record(conn, ticker, f, r, "statement", fetch_doc(client, cik, f["accession"], r))
                n += 1
    conn.execute(
        "UPDATE archive SET complete=1 WHERE ticker=? AND accession=?", (ticker, f["accession"])
    )
    conn.commit()
    return n


def _letters_missing(
    client: SecClient, conn: sqlite3.Connection, ticker: str, cik: str, f: dict
) -> bool:
    """An archived earnings 8-K with no Exhibit 99 row whose index (cached on disk, so no
    request) now has documents letter_docs selects: a filing archived before the name
    pattern covered the issuer's naming (decision 139). A filed document never changes, but
    which documents we keep can widen."""
    if f["form"] in PERIODIC:
        return False
    kept = conn.execute(
        "SELECT 1 FROM archive WHERE ticker=? AND accession=? AND kind='exhibit99' LIMIT 1",
        (ticker, f["accession"]),
    ).fetchone()
    if kept:
        return False
    primary = f["primary_doc"].split("/")[-1]
    return bool(letter_docs(index_names(client, cik, f["accession"]), primary))


def update(
    client: SecClient,
    conn: sqlite3.Connection,
    ticker: str,
    cik: str,
    rows: list[dict],
    since: date,
) -> dict:
    """Archive every planned filing not archived yet, and refill earnings 8-Ks archived
    without an Exhibit 99 that letter_docs now finds. Returns counts.

    A filing SEC cannot serve in full (one page answering 502) stays incomplete, is named in
    `incomplete` and is tried again next run; the later filings are still archived. Two such
    filings in a row mean SEC itself is down, so the error is raised."""
    planned = plan(rows, since)
    have = archived(conn, ticker)
    todo = [f for f in planned if f["accession"] not in have]
    refill = [
        f
        for f in planned
        if f["accession"] in have and _letters_missing(client, conn, ticker, cik, f)
    ]
    docs, incomplete, last_failed = 0, [], False
    for f in todo + refill:
        try:
            docs += archive_filing(client, conn, ticker, cik, f)
            last_failed = False
        except SecAccessError as e:
            if not e.transient or last_failed:
                raise
            incomplete.append({"accession": f["accession"], "error": str(e)})
            last_failed = True
    skipped = {i["accession"] for i in incomplete}
    total = conn.execute(
        "SELECT COUNT(DISTINCT accession), COUNT(*), COALESCE(SUM(bytes),0) FROM archive "
        "WHERE ticker=?",
        (ticker,),
    ).fetchone()
    return {
        "new_filings": sum(f["accession"] not in skipped for f in todo),
        "refilled": sum(f["accession"] not in skipped for f in refill),
        "incomplete": incomplete,
        "new_documents": docs,
        "filings": total[0],
        "documents": total[1],
        "megabytes": round(total[2] / 1e6, 1),
    }


def verify(conn: sqlite3.Connection, cache_dir: Path, ticker: str, cik: str) -> list[dict]:
    """Re-hash every archived document. Returns the ones missing or changed on disk."""
    bad = []
    for r in conn.execute("SELECT accession, doc, sha256 FROM archive WHERE ticker=?", (ticker,)):
        p = cache_dir / archive_key(cik, r["accession"], r["doc"])
        if not p.is_file():
            bad.append({"accession": r["accession"], "doc": r["doc"], "problem": "missing"})
        elif hashlib.sha256(p.read_bytes()).hexdigest() != r["sha256"]:
            bad.append({"accession": r["accession"], "doc": r["doc"], "problem": "changed"})
    return bad


def path_of(cache_dir: Path, cik: str, accession: str, doc: str) -> Path:
    return cache_dir / archive_key(cik, accession, doc)


def docs_of(conn: sqlite3.Connection, ticker: str, kind: str) -> list[sqlite3.Row]:
    return list(
        conn.execute(
            "SELECT * FROM archive WHERE ticker=? AND kind=? AND complete=1 ORDER BY filed",
            (ticker, kind),
        )
    )


def manifest(conn: sqlite3.Connection, ticker: str) -> str:
    rows = [
        dict(r)
        for r in conn.execute(
            "SELECT accession, form, filed, report_date, doc, kind, sha256, bytes FROM archive "
            "WHERE ticker=? ORDER BY filed, accession, doc",
            (ticker,),
        )
    ]
    return json.dumps(rows, indent=1)
