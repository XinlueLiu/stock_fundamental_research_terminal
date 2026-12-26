"""Figures a company states only in the text of its filings: growth rates, seat counts,
margin percentages ("Azure revenue increased 48%", "Microsoft Cloud gross margin percentage
decreased to 66%"). Each company lists its own in companies/<T>/kpis.yaml (`text_metrics`);
every value is stored with the sentence it came from and the filing, so it can be checked.

A text metric reads one kind of archived document (exhibit99: the earnings release; primary:
the 10-Q / 10-K) with one or more patterns, the first that matches wins. Named groups give
the values (group name = metric id); a group `dir` holding "decreased" / "declined" /
"decline" / "down" / "losses" makes every number of the match negative; a group `<id>_unit`
holding "million" or "billion" scales that value. A value written as a table cell reads as a
table does: "(14)" is -14 and a dash ("—") is zero (Alphabet's paid-clicks table). The
period: a 10-Q's report date is its quarter end; a 10-K speaks for the fiscal year (period
<FY>FY), or for its fourth quarter when the metric is a balance (`instant`); an earnings
release speaks for the quarter that ended last before it was filed."""

from __future__ import annotations

import re
import sqlite3
from datetime import date, timedelta
from pathlib import Path

from pydantic import BaseModel, Field

from terminal.sec.filings import html_text

NEGATIVE = {"decreased", "declined", "down", "losses", "decrease", "loss", "decline"}
SCALE = {"million": 1e6, "billion": 1e9}
DASHES = {"—", "–", "-"}  # a table's way of writing zero


def _number(v: str) -> float:
    """A captured figure: "1,234", "(14)" (a table's negative) or a dash (zero)."""
    v = v.replace(",", "").replace(" ", "")
    if v in DASHES:
        return 0.0
    if v.startswith("(") and v.endswith(")"):
        return -float(v[1:-1])
    return float(v)


class TextMetric(BaseModel):
    id: str
    docs: str = "exhibit99"  # exhibit99 | primary
    forms: list[str] = Field(default_factory=lambda: ["8-K", "10-Q", "10-K"])
    patterns: list[str]
    # Only the first sentence that matches `anchor` is read. A 10-Q discusses the quarter, then
    # the year to date: without it, a quarter whose sentence gives no level ("increased 1
    # point") would take the year-to-date sentence's (MSFT FY2024 Q2: 73%, a six-month figure).
    anchor: str | None = None
    first: str | None = None  # earliest fiscal period (a definition's start), e.g. 2027Q1
    last: str | None = None  # latest fiscal period (a definition's end)
    # A balance at the period end (Amazon's remaining performance obligations): a 10-K's
    # figure is the fourth quarter's closing balance, so it is stored for that quarter.
    instant: bool = False


def _period(
    form: str, report: str | None, filed: str, quarters, years, instant: bool = False
) -> str | None:
    """The fiscal period a filing's text speaks for (module docstring)."""
    if form.startswith("10-K") and instant:
        return next((fp for fp, end in quarters if end == report), None)
    if form.startswith("10-K"):
        return next((fy for fy, end in years if end == report), None)
    if form.startswith("10-Q"):
        return next((fp for fp, end in quarters if end == report), None)
    f = date.fromisoformat(filed)  # an earnings release: the last quarter ended before it
    done = [(fp, end) for fp, end in quarters if date.fromisoformat(end) < f]
    if not done or f - date.fromisoformat(done[-1][1]) > timedelta(days=75):
        return None
    return done[-1][0]


def _in_window(fp: str, m: TextMetric) -> bool:
    key = fp.replace("FY", "Q4")  # a fiscal year sorts with its fourth quarter
    return (not m.first or key >= m.first) and (not m.last or key <= m.last)


def _first_sentence(text: str, anchor: str) -> str | None:
    hit = re.search(anchor, text)
    if not hit:
        return None
    end = re.search(r"\.(?:\s|$)|•", text[hit.start() :])
    return text[hit.start() : hit.start() + (end.start() if end else 400)]


def extract(text: str, m: TextMetric) -> tuple[dict[str, float], str] | None:
    if m.anchor:
        text = _first_sentence(text, m.anchor)
        if text is None:
            return None
    for pat in m.patterns:
        hit = re.search(pat, text)
        if not hit:
            continue
        g = hit.groupdict()
        sign = -1 if (g.get("dir") or "").lower() in NEGATIVE else 1
        vals = {}
        for k, v in g.items():
            if k == "dir" or k.endswith("_unit") or v is None:
                continue
            vals[k] = sign * _number(v) * SCALE.get((g.get(f"{k}_unit") or "").lower(), 1)
        return vals, hit.group(0)
    return None


def split_word_reading(text: str, m: TextMetric) -> tuple[dict[str, float], str] | None:
    """What the metric reads where the page's markup splits a word ("gro wth of 11%"), if that
    comes before the sentence `extract` found and says something else (Mastercard, 2026Q3: the
    quarter's sentence was passed over for the year to date's). Spaces are left out of the text
    and of the pattern; None when both readings agree."""
    got = extract(text, m)
    if got is None or m.anchor:
        return None
    at = len(re.sub(r"\s", "", text[: text.find(got[1])]))
    tight = re.sub(r"\s", "", text)
    for pat in m.patterns:
        loose = re.sub(r"(?: |\\s)[?*+]?", "", pat)
        if hit := re.search(loose, tight[:at]):
            read = extract(hit.group(0), m.model_copy(update={"patterns": [loose]}))
            return read if read and read[0] != got[0] else None
    return None


def build(
    conn: sqlite3.Connection, cache_dir: Path, ticker: str, cik: str, metrics: list[TextMetric]
) -> int:
    from terminal.sec.archive import path_of

    conn.execute("DELETE FROM text_kpis WHERE ticker=?", (ticker,))
    q = conn.execute(
        """SELECT fiscal_period, "end" FROM periods WHERE ticker=? AND period_type='Q'
           ORDER BY "end" """,
        (ticker,),
    ).fetchall()
    y = conn.execute(
        """SELECT fiscal_period, "end" FROM periods WHERE ticker=? AND period_type='FY'""",
        (ticker,),
    ).fetchall()
    quarters, years = [(r[0], r[1]) for r in q], [(r[0], r[1]) for r in y]
    rows = []
    for kind in {m.docs for m in metrics}:
        docs = conn.execute(
            "SELECT accession, form, filed, report_date, doc FROM archive "
            "WHERE ticker=? AND kind=? ORDER BY filed",
            (ticker, kind),
        ).fetchall()
        for acc, form, filed, report, doc in docs:
            p = path_of(cache_dir, cik, acc, doc)
            if not p.is_file():
                continue
            text = None
            for m in metrics:
                if m.docs != kind or not any(form.startswith(f) for f in m.forms):
                    continue
                fp = _period(form, report, filed, quarters, years, m.instant)
                if fp is None or not _in_window(fp, m):
                    continue
                text = text if text is not None else html_text(p.read_bytes())
                got = extract(text, m)
                if got:
                    vals, quote = got
                    rows += [
                        (ticker, k, fp, v, quote[:400], acc, form, filed) for k, v in vals.items()
                    ]
    # a later filing about the same period (a 10-K/A, a re-filed release) replaces the earlier
    conn.executemany("INSERT OR REPLACE INTO text_kpis VALUES (?,?,?,?,?,?,?,?)", rows)
    conn.commit()
    return len(rows)


def series(conn: sqlite3.Connection, ticker: str) -> dict[str, dict[str, tuple]]:
    """metric -> fiscal period -> (value, quote, accession)."""
    out: dict[str, dict[str, tuple]] = {}
    for r in conn.execute(
        "SELECT metric, fiscal_period, value, quote, accession FROM text_kpis WHERE ticker=?",
        (ticker,),
    ):
        out.setdefault(r[0], {})[r[1]] = (r[2], r[3], r[4])
    return out
