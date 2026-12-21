"""The company's EDGAR filing index (submissions API) and documents in the archive.

- The submissions document lists every filing with form, dates, 8-K item numbers and the
  primary document. It changes with every new filing, so it is re-fetched on each run
  (the previous copy is kept under history/). Archive documents never change once filed
  and are cached forever.
- Used for: Form 4 insider trades, news (8-K items; 6-K / 20-F / 40-F by form),
  earnings-print dates (8-K Item 2.02),
  the profile (SIC, exchange, state, address) and the 10-K headcount sentence.
"""

from __future__ import annotations

import re
import sqlite3
from html import unescape
from typing import Any, NamedTuple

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
_DATE = r"[A-Z][a-z]+ \d{1,2}, \d{4}|fiscal \d{4} year-end"
_N = r"(?P<q>approximately |about |more than )?(?P<n>\d{1,3}(?:,\d{3})+|\d+)"
# Each 10-K's own Human Capital wording, tried in order; every pattern names the as-of date
# (`date`) and the stated number (`n`). A sentence that splits the count into parts with no
# total (ROAD: "2,013 salaried employees and 5,448 hourly employees") is not matched: the
# headcount is only ever a number the 10-K states.
HEADCOUNT = [
    re.compile(
        # "we had approximately 16,000 full-time employees" (NFLX); "we employed approximately
        # 223,000 people on a full-time basis" (MSFT); "Synopsys had approximately 24,800
        # employees" (SNPS); "1,576,000 full-time and part-time employees" (AMZN); "the Company
        # had approximately 167,000 full-time equivalent employees" (AAPL); "we had more than
        # 5,100 full-time employees" (AXON); "39,800 persons globally" (MA); "the Company has
        # approximately 9,600 employees" (MLM); "57,000 full-time, part-time and temporary
        # workers" (QCOM); "44,500 permanent employees" (SPGI)
        rf"(?:As of|At)\s+(?P<date>{_DATE}),?\s+(?:we|the Company|[A-Z][a-z]+) "
        rf"(?:had|has|employed) {_N}\s+(?:[a-z][a-z-]*,?\s+){{0,4}}"
        r"(?:employees|people|persons|workers)(?: on a full-time basis)?(?!\s+and\s+\d)"
    ),
    # "We had a global workforce of 78,865 employees as of December 31, 2025" (META)
    re.compile(rf"workforce of {_N} employees as of (?P<date>{_DATE})"),
    # "our highly skilled workforce, which was comprised of 85,100 1 people as of December 27,
    # 2025" (INTC; the "1" is a footnote mark set in its own superscript span)
    re.compile(rf"workforce, which was comprised of {_N}(?: \d)? people as of (?P<date>{_DATE})"),
    # "Berkshire and its operating subsidiaries employed approximately 387,800 people
    # worldwide at the end of 2025" (BRK-B: a year, no day)
    re.compile(
        rf"[A-Z][a-z]+ and its (?:operating )?subsidiaries employed {_N} people worldwide "
        r"at (?P<date>the end of \d{4})"
    ),
    # A table, not a sentence (CEG): "total number of employees, management, and executives
    # as of December 31, 2025: Metric All Employees Full-Time 15,291 Part-Time 48 Total
    # Employees 15,339"
    re.compile(
        rf"total number of employees[^.:]{{0,60}} as of (?P<date>{_DATE}):"
        rf"[^.]{{0,120}}?Total Employees {_N}"
    ),
]
# A word split over two inline spans ("approxima</span><span ...>tely", QCOM FY2026) reads as
# two words once tags become spaces; join the spans when both sides are letters.
_SPLIT_WORD = re.compile(r"(?<=[a-z])</span><span[^>]*>(?=[a-z])")


class Headcount(NamedTuple):
    value: float
    text: str  # the 10-K's words, quoted
    as_of: str  # as the 10-K states it: "December 31, 2025", "fiscal 2026 year-end"
    qualifier: str | None  # "approximately", "about", "more than", or None for an exact count


def html_text(body: bytes) -> str:
    t = body.decode("utf-8", errors="replace")
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", unescape(t).replace("\xa0", " "))


def parse_headcount(text: str) -> Headcount | None:
    """The first headcount statement in plain text (the earliest in the document across all
    patterns: Item 1, Human Capital, comes before any later mention)."""
    hits = [m for p in HEADCOUNT if (m := p.search(text))]
    if not hits:
        return None
    m = min(hits, key=lambda x: x.start())
    q = (m.group("q") or "").strip() or None
    return Headcount(float(m.group("n").replace(",", "")), m.group(0) + ".", m.group("date"), q)


def headcount(body: bytes) -> Headcount | None:
    """The headcount statement of a 10-K primary document (Item 1, Human Capital)."""
    raw = body.decode("utf-8", errors="replace")
    return parse_headcount(html_text(_SPLIT_WORD.sub("", raw).encode()))


def store_text_fact(
    conn: sqlite3.Connection, ticker: str, key: str, value, text, accession, filed
) -> None:
    conn.execute(
        """INSERT OR REPLACE INTO filing_text_facts (ticker, key, value, text, accession, filed)
           VALUES (?,?,?,?,?,?)""",
        (ticker, key, value, text, accession, filed),
    )
    conn.commit()
