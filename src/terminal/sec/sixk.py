"""Earnings releases a foreign private issuer furnishes on Form 6-K.

An 8-K names its items, so an earnings release is Item 2.02. A 6-K has no item numbers, its
cover page is boilerplate and its file names are often print-house numbers
(`tm2626649d2_6k.htm`), so the release is recognised from its own words:

1. The filing's SGML header (`<accession>-index-headers.html`) lists every document with
   its type. The main document is the lowest-numbered EX-99 exhibit; with none, the 6-K
   document itself, where older TSMC filings put the release after the cover's signature.
2. The opening of that document is classified. It is an earnings release when its headline
   says the company reports or announces results for a period ("GFL Environmental Reports
   Third Quarter 2026 Results", "TSMC Reports Second Quarter EPS of NT$3.06", "ASML reports
   €7.5 billion total net sales and €2.1 billion net income in Q3 2025"), or when its lead
   sentence says the company today published results for a period ("ASML Holding N.V.
   (ASML) today publishes its 2017 first-quarter results"; "today announced ... for the
   second quarter ended June 30, 2015"). The headline varies too much to rely on alone
   (ASML 2015-2018: "Q3 sales strong across the full product portfolio"; BN: "Reports
   Record Financial Results and Announces a Dividend Increase of 8%").
3. Not a release, whatever else it says: an announcement of the release date or the call,
   monthly revenue (TSMC files one a month), meeting results, interim financial statements
   or an interim report filed after the release, and results of another entity (BN files
   releases of the partnerships it sponsors). The subject must be the registrant, by the
   name in the filing's own header at the time it was filed.

Every document is fetched once and cached forever (filed documents never change).

The marker date is the release's own dateline when it falls up to a week before the filing
date (BN's Q3 2016 release is dated Friday November 11 and was filed on Monday the 14th),
otherwise the filing date. Each release maps to the fiscal quarter its words name (an
annual release is Q4); its quarter must have ended before the release and at most
`MAX_LAG_DAYS` before it, or it is not this quarter's release. Only the first release for a
quarter is kept. A quarter with no recognised release stays missing.
"""

from __future__ import annotations

import calendar
import html
import re
import sqlite3
from datetime import date, timedelta
from typing import NamedTuple

from terminal.sec.client import SecAccessError, SecClient
from terminal.sec.filings import archive_key, fetch_doc, html_text

FORMS = ("6-K", "6-K/A")
HEADER_URL = "https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/{acc_dash}-index-headers.html"
# A quarter's results come out within weeks (TSMC, ASML: two to three; GFL's Q4: about
# eight); four months after the quarter end the words name some other period.
MAX_LAG_DAYS = 120
OPENING = 2500  # characters of the release read: headline, dateline and lead sentence
HEADLINE = 400  # of which the headline (after the exhibit label and contacts, if any)


class Release(NamedTuple):
    accession: str
    form: str
    filed: str
    released: str  # the dateline date when 0-7 days before `filed`, else `filed`
    fiscal_period: str  # "2026Q3"
    headline: str  # the words that made it a release, as written
    doc: str


# ---- the filing header ----------------------------------------------------------------------
_DOC = re.compile(r"<DOCUMENT>\s*<TYPE>([^\n<]+?)\s*<SEQUENCE>(\d+)\s*<FILENAME>([^\n<]+)", re.S)
_FILER = re.compile(
    r"COMPANY CONFORMED NAME:\s*(?P<name>[^\n]+?)\s*\n\s*CENTRAL INDEX KEY:\s*(?P<cik>\d+)"
)


def header(client: SecClient, cik: str, accession: str) -> str:
    acc = accession.replace("-", "")
    name = f"{accession}-index-headers.html"
    url = HEADER_URL.format(cik=int(cik), acc=acc, acc_dash=accession)
    return html.unescape(
        client.get_bytes(url, archive_key(cik, accession, name)).decode("utf-8", "replace")
    )


def documents(head: str) -> list[tuple[str, int, str]]:
    """(type, sequence, file name) of each document in the filing."""
    return [(t.strip().upper(), int(s), f.strip()) for t, s, f in _DOC.findall(head)]


def main_doc(docs: list[tuple[str, int, str]]) -> tuple[str, bool] | None:
    """(file name, is the 6-K document itself): the first EX-99 in sequence order, else the
    6-K document."""
    text = [d for d in docs if d[2].lower().endswith((".htm", ".html", ".txt"))]
    ex = sorted((d for d in text if d[0].startswith("EX-99")), key=lambda d: d[1])
    if ex:
        return ex[0][2], False
    own = [d for d in text if d[0] in FORMS]
    return (own[0][2], True) if own else None


def filer_name(head: str, cik: str) -> str | None:
    """The registrant's name as the header gives it at filing time (not its former names:
    BN's 2026 filings are "Brookfield Corp /ON/", so "Brookfield Asset Management Ltd."
    then names another company)."""
    for m in _FILER.finditer(head):
        if int(m.group("cik")) == int(cik):
            return m.group("name")
    return None


# ---- the opening of the release ---------------------------------------------------------------
# A word split by inline formatting tags ("Repor<FONT ...>ts", GFL; "report</font><font ...>s",
# ASML) reads as two words once tags become spaces; join them when a lowercase letter follows.
_SPLIT = re.compile(r"(?<=[A-Za-z])(?:</?(?:font|span|b|i|u|em|strong)\b[^>]*>)+(?=[a-z])", re.I)


def opening(body: bytes, cover: bool) -> str:
    """Plain text from the release's start: after the cover's signature when the release
    follows a 6-K cover in the same document."""
    t = html_text(_SPLIT.sub("", body.decode("utf-8", errors="replace")).encode())
    if cover and (i := t.find("/s/")) >= 0:
        t = t[i:]
    return t[:OPENING]


_ORD = {"first": 1, "second": 2, "third": 3, "fourth": 4, "1st": 1, "2nd": 2, "3rd": 3, "4th": 4}
_YEAR = r"(?:19|20)\d{2}"
_QUARTER = re.compile(
    r"\b(?:(?P<ord>first|second|third|fourth|[1-4](?:st|nd|rd|th))[- ]quarter|Q(?P<n>[1-4]))\b",
    re.I,
)
_ANNUAL = re.compile(r"\b(?:full[- ]year|annual|year[- ]end|fiscal year)\b", re.I)
_YEAR_RE = re.compile(rf"(?<![\d.,$€£¥])\b{_YEAR}\b(?![.,]\d)")
# What a results headline reports.
_METRIC = re.compile(
    r"\b(?:results|EPS|earnings per share|net income|net profit|net sales|total net sales|"
    r"distributable earnings|funds from operations|FFO)\b",
    re.I,
)
_VERB = re.compile(r"\b(?:reports|reported|announces|announced|publishes|posts)\b", re.I)
# A lead sentence that says results came out, for a period: "today publishes its 2017
# first-quarter results" (ASML), "today announced consolidated revenue ... for the second quarter
# ended June 30, 2015" (TSMC), "(NYSE: BN, TSX: BN) announced strong financial results for the
# quarter ended March 31, 2025" (BN since 2025, without "today": then only with a stated end).
_ENDED = (
    r"\bfor the (?:(?:first|second|third|fourth) quarter|quarter(?: and (?:full )?year)?|"
    r"three months|six months|nine months|year|fiscal year|twelve months) ended "
    r"(?P<end>[A-Z][a-z]+\.? \d{1,2},? " + _YEAR + r")"
)
_LEAD = re.compile(
    r"\b(?P<today>today )?(?:publishes|published|announced|announces|reported|reports|released)\b"
    r"(?P<what>[^.•]{0,300}?)"
    r"(?P<period>\b(?:its |the )?(?:" + _YEAR + r" )?(?:first|second|third|fourth)[- ]quarter"
    r"(?: and (?:full[- ]year|annual))? (?:financial )?results|" + _ENDED + r")",
    re.S,
)
_LEAD_METRIC = re.compile(r"\b(?:results|revenue|net income|earnings|net sales|EPS)\b", re.I)
# Things that are not a release even when they name a quarter and results.
_NOT_RELEASE = re.compile(
    r"\bsets? (?:the )?date\b|\bnotice\b|conference call|webcast|\bwill (?:announce|report|"
    r"publish|release|host)\b|\bto (?:announce|report|release|host)\b|\binvestor day\b|"
    r"\bmonthly\b|\b(?:January|February|March|April|May|June|July|August|September|October|"
    r"November|December) (?:" + _YEAR + r" )?(?:net )?(?:revenues?|sales)\b|\bmeeting\b|"
    r"\binterim (?:condensed |consolidated |financial |report)|\bfinancial statements\b|"
    r"\bmanagement.s discussion\b|\bconversion\b",
    re.I,
)
_MONTHS = {m.lower(): i for i, m in enumerate(calendar.month_name) if m}
_MONTHS |= {m.lower(): i for i, m in enumerate(calendar.month_abbr) if m}
_MONTHS["sept"] = 9
_DATELINE = re.compile(
    r"\b(?:(?P<m1>[A-Z][a-z]{2,8})\.? (?P<d1>\d{1,2}) ?, (?P<y1>" + _YEAR + r")|"
    r"(?P<d2>\d{1,2}) (?P<m2>[A-Z][a-z]{2,8}) (?P<y2>" + _YEAR + r"))\b"
)
# A preceding word that only says what kind of company it is ("Brookfield Corporation").
_SUFFIX = {"inc", "corp", "corporation", "ltd", "limited", "nv", "holding", "holdings", "co"}
_SUFFIX |= {"company", "plc", "sa", "ag", "se"}


def _date(m: re.Match) -> date | None:
    mon = (m.group("m1") or m.group("m2")).lower()
    day, year = (m.group("d1") or m.group("d2")), (m.group("y1") or m.group("y2"))
    if mon not in _MONTHS:
        return None
    try:
        return date(int(year), _MONTHS[mon], int(day))
    except ValueError:
        return None


def _tokens(name: str) -> list[str]:
    return [w for w in re.split(r"[^a-z0-9]+", name.lower()) if w]


def subject(before: str, name: str | None) -> str | None:
    """The registrant's name as written just before the verb, "" when no capitalised word
    precedes it (the headline starts with the verb), or None when those words name someone
    else. Read from the verb leftwards over words of the registrant's name (or its initials,
    "TSMC") and company-type words ("Corporation"); at least one name word is needed.
    "Brookfield Renewable Partners" is None for Brookfield Corp: "Partners" is not in its
    name. A lowercase word before the verb is None too (mid-sentence). Parenthesised tickers
    are skipped."""
    words = re.sub(r"\([^)]*\)", " ", before).split()
    if not words or not words[-1][:1].isalpha():
        return ""
    if words[-1][:1].islower():  # mid-sentence ("today publishes"): not a headline's start
        return None
    if not name:
        return ""
    toks = _tokens(name)
    initials = {"".join(t[0] for t in toks[:n]) for n in range(3, len(toks) + 1)}
    ok = {t for t in toks if t not in _SUFFIX} | initials
    took, named = [], False
    for w in reversed(words):
        k = re.sub(r"[^a-z0-9]", "", w.lower())
        if not w[:1].isupper() or (k not in ok and k not in _SUFFIX):
            break
        took.append(w)
        named = named or k in ok
    return " ".join(reversed(took)) if named else None


class Period(NamedTuple):
    fy: int
    q: int


def _quarter_end(fye: str, p: Period) -> date:
    """End of fiscal quarter `p` for a year ending on `fye` ("MM-DD"), to the month end (a
    52/53-week quarter ends within days of it)."""
    m_end = int(fye[:2])
    m = (m_end + 3 * p.q - 1) % 12 + 1
    y = p.fy if m <= m_end else p.fy - 1
    return date(y, m, calendar.monthrange(y, m)[1])


def _period_of_end(end: date, fye: str) -> Period | None:
    if end.day <= 7:  # a 52/53-week period ending in the first days of the next month
        end = end.replace(day=1) - timedelta(days=1)
    m_end = int(fye[:2])
    k = (end.month - m_end) % 12
    if k % 3:
        return None
    return Period(end.year if end.month <= m_end else end.year + 1, k // 3 or 4)


def _latest(fye: str, q: int, filed: date) -> Period:
    """The fiscal year whose quarter `q` ended most recently before `filed`."""
    fy = filed.year + 1
    while _quarter_end(fye, Period(fy, q)) >= filed:
        fy -= 1
    return Period(fy, q)


def _period(words: str, end: str | None, fye: str, filed: date) -> Period | None:
    """The fiscal quarter the release's words name: a stated end date, else a quarter (with
    its year, or the latest such quarter), else an annual or year-only release (Q4)."""
    if end:
        m = _DATELINE.search(end)
        d = _date(m) if m else None
        return _period_of_end(d, fye) if d else None
    qm = _QUARTER.search(words)
    years = [int(y) for y in _YEAR_RE.findall(words)]
    if qm:
        q = _ORD[qm.group("ord").lower()] if qm.group("ord") else int(qm.group("n"))
        after = [int(y) for y in _YEAR_RE.findall(words[qm.end() : qm.end() + 12])]
        before = [int(y) for y in _YEAR_RE.findall(words[max(0, qm.start() - 8) : qm.start()])]
        fy = (after or before or [None])[0]
        return Period(fy, q) if fy else _latest(fye, q, filed)
    if _ANNUAL.search(words) or years:
        return Period(years[0], 4) if years else _latest(fye, 4, filed)
    return None


def _headlines(text: str, name: str | None):
    """(the words, the period words, None) of each results headline in the opening: a verb,
    then a metric and a period before the sentence, a bullet or the dateline ends it."""
    head = text[:HEADLINE]
    for v in _VERB.finditer(head):
        words = head[v.start() :]
        if d := _DATELINE.search(words):  # before the sentence split: "Apr. 20, 2023"
            words = words[: d.start()]
        words = re.split(r"(?<=[a-z0-9%)])\.\s|•|·", words)[0].rstrip()
        # the dateline's place ("Hsinchu, Taiwan, R.O.C., -", "VELDHOVEN, the") is not part of
        # the headline
        words = re.sub(r"\s+[A-Z]{3,}(?: [A-Z]{3,})*,.*$", "", words)
        words = re.sub(r"(?:\s+[A-Z][\w.]*,)+[\s\-–—]*$", "", words)
        span = words[:160]  # the metric and the period must be near the verb
        if not _METRIC.search(span) or _NOT_RELEASE.search(span):
            continue
        if not (_QUARTER.search(span) or _ANNUAL.search(span) or _YEAR_RE.search(span)):
            continue
        who = subject(head[: v.start()], name)
        if who is not None:
            if len(words) > 200:  # a run-on headline (subheads without punctuation)
                words = words[:200].rsplit(" ", 1)[0]
            yield f"{who} {words}".strip(), span, None


def _leads(text: str, name: str | None):
    """(the words, the period words, the stated end date or None) of each lead sentence."""
    for m in _LEAD.finditer(text):
        if not _LEAD_METRIC.search(m.group(0)) or _NOT_RELEASE.search(m.group(0)):
            continue
        # Without "today" only "results for the quarter ended <date>": TSMC's IFRS reconciliation
        # 6-K "reported consolidated net income ... for the six months ended June 30, 2021"
        # restates figures released three months before.
        if not m.group("today") and not (m.group("end") and re.search(r"\bresults\b", m.group(0))):
            continue
        who = subject(text[max(0, m.start() - 160) : m.start()], name)
        if who is not None:
            yield f"{who} {m.group(0).strip()}".strip(), m.group("period"), m.group("end")


def classify(text: str, filed: date, fye: str, name: str | None) -> tuple[Period, str, date] | None:
    """(fiscal quarter, the words, release date) when the opening is this registrant's
    earnings release, else None. The headline is tried first, then the lead sentence; a
    candidate whose period did not end in the `MAX_LAG_DAYS` before filing is passed over
    ("Reports 27% Increase in Distributable Earnings ... in 2025" names no quarter; its lead
    says "for the quarter ended March 31, 2025")."""
    for words, period_words, end in (*_headlines(text, name), *_leads(text, name)):
        p = _period(period_words, end, fye, filed)
        if p is None:
            continue
        q_end = _quarter_end(fye, p)
        if timedelta(0) < filed - q_end <= timedelta(days=MAX_LAG_DAYS):
            return p, words, _released(text, filed, q_end)
    return None


def _released(text: str, filed: date, q_end: date) -> date:
    """The first dateline date in the opening that falls in the week before filing (after the
    quarter end), else the filing date."""
    for m in _DATELINE.finditer(text):
        d = _date(m)
        if d and timedelta(0) <= filed - d <= timedelta(days=7) and d > q_end:
            return d
    return filed


# ---- the pass over a company's 6-Ks ----------------------------------------------------------
def releases(
    client: SecClient,
    cik: str,
    rows: list[dict],
    since: date,
    fye: str,
    unread: list[str] | None = None,
) -> list[Release]:
    """Every 6-K earnings release filed on or after `since`, the first per fiscal quarter.

    With `unread`, a 6-K SEC cannot serve (CP's of Oct 20, 2015 answers 504) is named there and
    tried again next run. Two in a row mean SEC itself is down, so the error is raised."""
    out: dict[str, Release] = {}
    last_failed = False
    for f in sorted(rows, key=lambda r: (r["filed"], r["accession"])):
        if f["form"] not in FORMS or date.fromisoformat(f["filed"]) < since:
            continue
        try:
            head = header(client, cik, f["accession"])
            doc = main_doc(documents(head))
            body = fetch_doc(client, cik, f["accession"], doc[0]) if doc else b""
        except SecAccessError as e:
            if unread is None or not e.transient or last_failed:
                raise
            unread.append(f["accession"])
            last_failed = True
            continue
        last_failed = False
        if not doc:
            continue
        filed = date.fromisoformat(f["filed"])
        hit = classify(opening(body, doc[1]), filed, fye, filer_name(head, cik))
        if hit:
            p, words, released = hit
            label = f"{p.fy}Q{p.q}"
            out.setdefault(
                label,
                Release(
                    f["accession"],
                    f["form"],
                    f["filed"],
                    released.isoformat(),
                    label,
                    words,
                    doc[0],
                ),
            )
    return sorted(out.values(), key=lambda r: r.released)


def store(conn: sqlite3.Connection, ticker: str, rels: list[Release]) -> int:
    conn.execute("DELETE FROM earnings_releases WHERE ticker=?", (ticker,))
    conn.executemany(
        """INSERT INTO earnings_releases (ticker, accession, form, filed, released,
           fiscal_period, headline, doc) VALUES (?,?,?,?,?,?,?,?)""",
        [(ticker, *r) for r in rels],
    )
    conn.commit()
    return len(rels)
