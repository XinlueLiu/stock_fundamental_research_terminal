"""Read numeric facts from a filing's XBRL instance document.

companyfacts (the SEC JSON API) carries only standard-taxonomy facts without dimensions.
Revenue by region, content amortization, content cash spend and the like are either
company-extension concepts (nflx:...) or dimensioned facts, so they come from the
instance document filed with each 10-K and 10-Q.

Concepts are returned as "prefix:Name" with standard prefixes (us-gaap, srt, dei) whatever
taxonomy year the filing used; a company's own prefix is kept as declared.
"""

from __future__ import annotations

import io
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import date

XBRLI = "http://www.xbrl.org/2003/instance"
XBRLDI = "http://xbrl.org/2006/xbrldi"
STANDARD = (
    (re.compile(r"fasb\.org/us-gaap/"), "us-gaap"),
    (re.compile(r"fasb\.org/srt/"), "srt"),
    (re.compile(r"xbrl\.sec\.gov/dei/"), "dei"),
)


@dataclass(frozen=True)
class Fact:
    concept: str
    value: float
    unit: str
    start: date | None
    end: date  # the instant for balance-sheet facts
    dims: tuple[tuple[str, str], ...] = field(default=())
    decimals: str | None = None

    @property
    def instant(self) -> bool:
        return self.start is None

    @property
    def days(self) -> int | None:
        return None if self.start is None else (self.end - self.start).days + 1

    def dim(self, axis: str) -> str | None:
        return dict(self.dims).get(axis)


def _prefix(uri: str, declared: dict[str, str]) -> str:
    for pat, p in STANDARD:
        if pat.search(uri):
            return p
    return declared.get(uri, uri)


def _d(s: str) -> date:
    return date.fromisoformat(s.strip()[:10])


def parse_instance(body: bytes) -> list[Fact]:
    declared: dict[str, str] = {}
    for _ev, (pfx, uri) in ET.iterparse(io.BytesIO(body), events=("start-ns",)):
        declared.setdefault(uri, pfx)
    root = ET.fromstring(body)

    contexts: dict[str, tuple[date | None, date, tuple]] = {}
    for c in root.iter(f"{{{XBRLI}}}context"):
        per = c.find(f"{{{XBRLI}}}period")
        inst = per.find(f"{{{XBRLI}}}instant")
        if inst is not None:
            start, end = None, _d(inst.text)
        else:
            start = _d(per.find(f"{{{XBRLI}}}startDate").text)
            end = _d(per.find(f"{{{XBRLI}}}endDate").text)
        dims = []
        for m in c.iter(f"{{{XBRLDI}}}explicitMember"):
            dims.append((_norm_qname(m.get("dimension"), declared), _norm_qname(m.text, declared)))
        for m in c.iter(f"{{{XBRLDI}}}typedMember"):
            val = "".join(m.itertext()).strip()
            dims.append((_norm_qname(m.get("dimension"), declared), _norm_qname(val, declared)))
        contexts[c.get("id")] = (start, end, tuple(sorted(dims)))

    units: dict[str, str] = {}
    for u in root.iter(f"{{{XBRLI}}}unit"):
        units[u.get("id")] = " ".join(
            (x.text or "").split(":")[-1] for x in u.iter(f"{{{XBRLI}}}measure")
        )

    out: list[Fact] = []
    for el in root:
        ref, unit = el.get("contextRef"), el.get("unitRef")
        if ref is None or unit is None or ref not in contexts:
            continue
        if el.get("{http://www.w3.org/2001/XMLSchema-instance}nil") == "true":
            continue
        try:
            v = float((el.text or "").strip())
        except ValueError:
            continue
        uri, local = el.tag[1:].split("}")
        start, end, dims = contexts[ref]
        out.append(
            Fact(
                f"{_prefix(uri, declared)}:{local}",
                v,
                units.get(unit, unit),
                start,
                end,
                dims,
                el.get("decimals"),
            )
        )
    return out


def precision(f: Fact) -> float:
    """Larger is more precise: decimals="INF" beats -3 beats -8 (a rounded repeat)."""
    if f.decimals in (None, ""):
        return -99.0
    return float("inf") if f.decimals == "INF" else float(f.decimals)


def _norm_qname(q: str | None, declared: dict[str, str]) -> str:
    """Members and axes are written as prefix:Name with the filing's own prefixes; map the
    standard ones to their usual prefix (a filing may declare us-gaap as anything)."""
    if not q or ":" not in q:
        return q or ""
    p, name = q.strip().split(":", 1)
    uri = next((u for u, pp in declared.items() if pp == p), None)
    return f"{_prefix(uri, declared) if uri else p}:{name}"


def instance_name(names: list[str]) -> str | None:
    """Pick the instance document from a filing's file list: `*_htm.xml` for inline XBRL
    (2019 on), else the `<ticker>-<date>.xml` that is not a linkbase or the summary."""
    inline = [n for n in names if n.endswith("_htm.xml")]
    if inline:
        return inline[0]
    skip = ("_cal.xml", "_def.xml", "_lab.xml", "_pre.xml")
    cands = [
        n
        for n in names
        if n.endswith(".xml")
        and not n.endswith(skip)
        and n != "FilingSummary.xml"
        and re.match(r"^[a-z]+-\d{8}\.xml$", n)
    ]
    return cands[0] if cands else None
