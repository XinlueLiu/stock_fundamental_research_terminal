"""News: dated headlines with publisher and link, never article text.

- The company's own 8-Ks from EDGAR (earnings releases, officer changes, agreements), each
  labelled by its item numbers and linked to the filing index; for a foreign private issuer,
  its 6-Ks and 20-F / 40-F annual reports, labelled by form.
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


# A foreign private issuer's current and annual reports (6-K, 20-F; 40-F for a Canadian
# filer) stand in for the 8-K and 10-K. They carry no item numbers, and the index's
# description is mostly the form name again, so the title is what the form is.
FOREIGN_FORMS = {
    "6-K": "Report of foreign issuer",
    "20-F": "Annual report (20-F)",
    "40-F": "Annual report (40-F)",
}
NEWS_FORMS = ("8-K", *FOREIGN_FORMS)


def _title(form: str, items: list[str], description: str) -> str:
    base = form.removesuffix("/A")
    if base == "8-K":
        return "; ".join(ITEMS_8K.get(i, f"Item {i}") for i in items) or "Current report"
    title = FOREIGN_FORMS[base] + (" (amendment)" if form.endswith("/A") else "")
    # Keep a description only when it says more than the form name ("FORM 6-K", "6-K").
    desc = (description or "").strip()
    return f"{title}: {desc}" if desc and base not in desc.upper() else title


def empty_reason(sec_filer: bool) -> str:
    """Why a company's news list is empty, in the same words for every company."""
    if not sec_filer:
        return "not an SEC filer: no EDGAR current reports to list, and no news.yaml items"
    return "no 8-K, 6-K, 20-F or 40-F in the EDGAR index yet, and no news.yaml items"


def headlines(
    conn: sqlite3.Connection, ticker: str, cik: str | None, manual: list[NewsItem], limit: int = 60
) -> list[dict]:
    out = []
    forms = [f for b in NEWS_FORMS for f in (b, f"{b}/A")]
    marks = ",".join("?" * len(forms))
    for r in conn.execute(
        f"SELECT * FROM filings WHERE ticker=? AND form IN ({marks}) ORDER BY filed DESC",
        (ticker, *forms),
    ):
        items = [i for i in (r["items"] or "").split(",") if i and i != "9.01"]
        title = _title(r["form"], items, r["description"])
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
