"""Read the printed financial statements the archive keeps for each 10-Q and 10-K.

The SEC renders every statement of a filing as a page (R2.htm, R4.htm...) that carries, for each
line, the words and figures as printed and the tag behind them. That is the one place where
"which tag is on the statement?" has an answer: a us-gaap tag can stay in use for a note after
the statement has moved to a tag of the company's own (ROAD, decision 314).
"""

from __future__ import annotations

import re
import sqlite3
from dataclasses import dataclass
from datetime import date, datetime
from html import unescape
from pathlib import Path

from terminal.sec.archive import docs_of, path_of

CASH_FLOW, BALANCE = "cash flow", "balance sheet"
_TITLES = (
    (CASH_FLOW, re.compile(r"cash flow", re.I)),
    (BALANCE, re.compile(r"financial (?:position|condition)|balance sheet", re.I)),
)
_SCALE = {"Thousands": 1e3, "Millions": 1e6, "Billions": 1e9}


@dataclass(frozen=True)
class Column:
    months: int | None  # None: a balance at `end`
    end: date


@dataclass(frozen=True)
class Line:
    concept: str  # as the facts table names it: `Assets`, `road:Depreciation...`
    label: str
    values: tuple[float | None, ...]  # one per column, in dollars


@dataclass(frozen=True)
class Statement:
    kind: str
    accession: str
    form: str
    filed: str
    columns: tuple[Column, ...]
    lines: tuple[Line, ...]


def text_of(html: str) -> str:
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", html)).replace("\xa0", " ")).strip()


def figure(cell: str, scale: float) -> float | None:
    m = re.search(r"\(?-?[\d,]*\.?\d+\)?", cell)
    if m is None:
        return None
    v = float(re.sub(r"[(),-]", "", m[0])) * scale
    return -v if m[0].startswith(("(", "-")) else v


def _columns(heads: list[tuple[int, str]]) -> tuple[Column, ...]:
    """The page's columns, from its header cells as (columns spanned, words): "9 Months Ended"
    over two dates, or dates alone on a balance sheet."""
    spans: list[int] = []
    dates: list[date] = []
    for span, words in heads:
        if m := re.match(r"(\d+) Months? Ended", words):
            spans += [int(m[1])] * span
        elif m := re.match(r"([A-Z][a-z]{2})[a-z]*\.? (\d{1,2}), (\d{4})", words):
            dates.append(datetime.strptime(" ".join(m.groups()), "%b %d %Y").date())
    if spans and len(spans) != len(dates):
        return ()  # a layout this reader does not know: better no page than a shifted one
    return tuple(Column(m, d) for m, d in zip(spans or [None] * len(dates), dates, strict=True))


def _concept(ref: str) -> str:
    prefix, _, name = ref.partition("_")
    return name if prefix == "us-gaap" else f"{prefix}:{name}"


def parse_page(html: str) -> tuple[str, tuple[Column, ...], tuple[Line, ...]] | None:
    """(kind, columns, lines) of one page, or None when it is not a cash flow statement or a
    balance sheet. Lines below a dimension heading ("Equipment", "Variable interest entities")
    repeat part of a line above, so reading stops there."""
    heads = [
        (int(m[1] or 1), text_of(m[2]))
        for m in re.finditer(r'<th class="th"(?: colspan="(\d+)")?[^>]*>(.*?)</th>', html, re.S)
    ]
    top = re.search(r'<th class="tl".*?</th>', html, re.S)
    title = text_of(top[0]) if top else ""
    kind = next((k for k, pat in _TITLES if pat.search(title)), None)
    if kind is None or "parenthetical" in title.lower():
        return None
    unit = re.search(r"\$ in (Thousands|Millions|Billions)", title)
    scale = _SCALE[unit[1]] if unit else 1.0
    columns = _columns(heads)
    lines = []
    for row in re.findall(r"<tr.*?</tr>", html, re.S):
        ref = re.search(r"defref_([^']+)'", row)
        if ref is None:
            continue
        if "=" in ref[1]:
            break
        # A footnote mark ("[1]") has a cell of its own, class "th" or "fn": not a figure.
        cells = [text_of(c) for c in re.findall(r'<td(?! class="(?:fn|th)").*?</td>', row, re.S)]
        values = tuple(figure(c, scale) for c in cells[1 : len(columns) + 1])
        if len(values) == len(columns) and any(v is not None for v in values):
            lines.append(Line(_concept(ref[1]), cells[0], values))
    return (kind, columns, tuple(lines)) if columns and lines else None


def load(conn: sqlite3.Connection, cache_dir: Path, ticker: str, cik: str) -> list[Statement]:
    """Every archived cash flow statement and balance sheet of a company, oldest first. Empty for
    a filer whose reports carry no such pages (20-F, 40-F and 6-K filers)."""
    out = []
    for r in docs_of(conn, ticker, "statement"):
        path = path_of(cache_dir, cik, r["accession"], r["doc"])
        page = parse_page(path.read_text(errors="replace")) if path.is_file() else None
        if page:
            out.append(Statement(page[0], r["accession"], r["form"], r["filed"], *page[1:]))
    return sorted(out, key=lambda s: (s.filed, s.accession))
