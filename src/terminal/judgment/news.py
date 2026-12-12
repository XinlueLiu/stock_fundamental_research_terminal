"""News: dated headlines with publisher and link, never article text.

- The company's own 8-Ks from EDGAR (earnings releases, officer changes, agreements), each
  labelled by its item numbers and linked to the filing index.
- companies/<T>/news.yaml for anything else you want on the timeline (a press release on
  the IR site, your Muse newsletter): {date, publisher, title, url}.
"""

from __future__ import annotations

import sqlite3
from datetime import date
from pathlib import Path

import yaml
from pydantic import BaseModel

from terminal.sec.filings import ITEMS_8K, filing_url


class NewsItem(BaseModel):
    date: date
    publisher: str
    title: str
    url: str | None = None


def load_manual(company_dir: Path) -> list[NewsItem]:
    p = company_dir / "news.yaml"
    raw = yaml.safe_load(p.read_text(encoding="utf-8")) if p.is_file() else None
    return [NewsItem.model_validate(x) for x in (raw or [])]


def headlines(
    conn: sqlite3.Connection, ticker: str, cik: str | None, manual: list[NewsItem], limit: int = 60
) -> list[dict]:
    out = []
    for r in conn.execute(
        "SELECT * FROM filings WHERE ticker=? AND form IN ('8-K','8-K/A') ORDER BY filed DESC",
        (ticker,),
    ):
        items = [i for i in (r["items"] or "").split(",") if i and i != "9.01"]
        title = "; ".join(ITEMS_8K.get(i, f"Item {i}") for i in items) or "Current report"
        out.append(
            {
                "date": r["filed"],
                "publisher": f"SEC {r['form']}",
                "title": title,
                "items": items,
                "url": filing_url(cik, r["accession"]),
                "accession": r["accession"],
                "source": "filed",
            }
        )
    for n in manual:
        out.append(
            {
                "date": n.date.isoformat(),
                "publisher": n.publisher,
                "title": n.title,
                "items": [],
                "url": n.url,
                "accession": None,
                "source": "news.yaml",
            }
        )
    return sorted(out, key=lambda x: x["date"], reverse=True)[:limit]
