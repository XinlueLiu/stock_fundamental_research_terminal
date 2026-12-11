"""The company's EDGAR filing index (submissions API) and documents in the archive.

- The submissions document lists every filing with form, dates, 8-K item numbers and the
  primary document. It changes with every new filing, so it is re-fetched on each run
  (the previous copy is kept under history/). Archive documents never change once filed
  and are cached forever.
- Used for: Form 4 insider trades, news (8-K items), earnings-print dates (8-K Item 2.02),
  the profile (SIC, exchange, state, address) and the 10-K headcount sentence.
"""

from __future__ import annotations

import re
import sqlite3
from html import unescape
from typing import Any

from terminal.sec.client import SecClient

SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik}.json"
ARCHIVE_URL = "https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/{doc}"

# 8-K item numbers -> what they mean (Form 8-K general instructions).
ITEMS_8K = {
    "1.01": "Entry into a material agreement",
    "1.02": "Termination of a material agreement",
    "2.01": "Acquisition or disposition of assets",
    "2.02": "Results of operations (earnings release)",
    "2.03": "New direct financial obligation",
    "2.05": "Exit or disposal costs",
    "2.06": "Material impairment",
    "3.02": "Unregistered sale of equity",
    "5.02": "Director or officer change / compensation",
    "5.03": "Charter or bylaw amendment",
    "5.07": "Shareholder vote results",
    "7.01": "Regulation FD disclosure",
    "8.01": "Other events",
    "9.01": "Financial statements and exhibits",
}


def submissions_key(cik: str) -> str:
    return f"submissions/CIK{int(cik):010d}.json"


def fetch_submissions(client: SecClient, cik: str, refresh: bool = True) -> dict[str, Any]:
    url = SUBMISSIONS_URL.format(cik=f"{int(cik):010d}")
    return client.get_json(url, submissions_key(cik), refresh=refresh)


def filing_rows(payload: dict[str, Any]) -> list[dict]:
    """The `recent` block (about the last 1,000 filings; enough for the windows used here)."""
    r = payload.get("filings", {}).get("recent", {})
    n = len(r.get("accessionNumber", []))
    return [
        {
            "accession": r["accessionNumber"][i],
            "form": r["form"][i],
            "filed": r["filingDate"][i],
            "report_date": (r.get("reportDate") or [None] * n)[i] or None,
            "items": (r.get("items") or [""] * n)[i] or "",
            "primary_doc": (r.get("primaryDocument") or [""] * n)[i] or "",
            "description": (r.get("primaryDocDescription") or [""] * n)[i] or "",
        }
        for i in range(n)
    ]


def store_filings(conn: sqlite3.Connection, ticker: str, rows: list[dict]) -> int:
    conn.execute("DELETE FROM filings WHERE ticker=?", (ticker,))
    conn.executemany(
        """INSERT OR REPLACE INTO filings (ticker, accession, form, filed, report_date, items,
           primary_doc, description) VALUES (?,?,?,?,?,?,?,?)""",
        [
            (
                ticker,
                f["accession"],
                f["form"],
                f["filed"],
                f["report_date"],
                f["items"],
                f["primary_doc"],
                f["description"],
            )
            for f in rows
        ],
    )
    conn.commit()
    return len(rows)


def raw_doc(doc: str) -> str:
    """Form 4 primary documents are listed with their XSL rendering path
    (xslF345X06/wk-form4_1.xml); the filed XML is the same name at the filing root."""
    return doc.split("/")[-1]


def archive_url(cik: str, accession: str, doc: str) -> str:
    return ARCHIVE_URL.format(cik=int(cik), acc=accession.replace("-", ""), doc=raw_doc(doc))


def archive_key(cik: str, accession: str, doc: str) -> str:
    return f"archives/{int(cik)}/{accession}/{raw_doc(doc)}"


def fetch_doc(client: SecClient, cik: str, accession: str, doc: str) -> bytes:
    return client.get_bytes(archive_url(cik, accession, doc), archive_key(cik, accession, doc))


def filing_url(cik: str, accession: str) -> str:
    """The filing index page (human-readable, lists every exhibit)."""
    return (
        f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}/"
        f"{accession}-index.htm"
    )


# ---- text facts from the 10-K ---------------------------------------------------------------
HEADCOUNT = re.compile(
    # "we had approximately 14,000 full-time employees" (Netflix); "we employed
    # approximately 223,000 people on a full-time basis" (Microsoft); "As of fiscal 2025
    # year-end, Synopsys had approximately 28,000 employees" (Synopsys names itself); "we
    # employed approximately 1,576,000 full-time and part-time employees" (Amazon)
    r"(?:As of|At)\s+([A-Z][a-z]+ \d{1,2}, \d{4}|fiscal \d{4} year-end),?\s+"
    r"(?:we|[A-Z][a-z]+) (?:had|employed) "
    r"(?:approximately |about )?([\d,]+)\s+(?:full-time\s+(?:and part-time\s+)?)?"
    r"(?:employees|people(?: on a full-time basis)?)",
)


def html_text(body: bytes) -> str:
    t = body.decode("utf-8", errors="replace")
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", unescape(t).replace("\xa0", " "))


def headcount(body: bytes) -> tuple[float, str] | None:
    """The 'As of <date>, we had approximately N full-time employees' sentence (Item 1,
    Human Capital). Returns (N, sentence) for the first match, or None."""
    m = HEADCOUNT.search(html_text(body))
    if not m:
        return None
    return float(m.group(2).replace(",", "")), m.group(0) + "."


def store_text_fact(
    conn: sqlite3.Connection, ticker: str, key: str, value, text, accession, filed
) -> None:
    conn.execute(
        """INSERT OR REPLACE INTO filing_text_facts (ticker, key, value, text, accession, filed)
           VALUES (?,?,?,?,?,?)""",
        (ticker, key, value, text, accession, filed),
    )
    conn.commit()
