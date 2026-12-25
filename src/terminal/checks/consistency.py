"""`terminal consistency`: the framework's rules applied to one company, for a person to read
(decision 315; the rule list is in docs/project/12-data-review-log.md).

Each rule returns what it found and what it could check. The second half matters as much: a rule
that had nothing to read says so, and the rules no script can decide are listed as such, so a
clean run is never mistaken for a finished review. Nothing here writes to the database or uses
the network, and nothing here changes a figure.
"""

from __future__ import annotations

import re
import sqlite3
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field, replace
from functools import cached_property
from pathlib import Path

from terminal.company import AcceptedFinding, Company
from terminal.config import Paths
from terminal.metrics.basis import restatement_for
from terminal.normalize.build import FactIndex
from terminal.normalize.concepts import ADDITIVE
from terminal.sec import statements
from terminal.sec.typed import TYPED

AUTOMATIC, PART, READ = "automatic", "part automatic", "read the filing"


@dataclass(frozen=True)
class Rule:
    id: str
    name: str
    how: str  # AUTOMATIC | PART | READ


RULES = {
    r.id: r
    for r in (
        Rule("R1", "Net income to common / diluted shares = EPS", AUTOMATIC),
        Rule("R2", "One accounting basis; Q4 and the latest quarter = the release", PART),
        Rule("R3", "Debt counts every borrowing line", PART),
        Rule("R4", "Cash and debt cover the same entities", PART),
        Rule("R5", "Cash flow figures are the printed line", PART),
        Rule("R6", "A sold business is out of every line added together", PART),
        Rule("R7", "The costs drawn reach the total", AUTOMATIC),
        Rule("R8", "Every blank and hole is filled or has a reason", PART),
        Rule("R9", "One-offs are entered or excluded by name", PART),
        Rule("R10", "KPI parts add up and keep one definition", PART),
        Rule("R11", "Case inputs equal the current figures", PART),
        Rule("R12", "Every filing used describes the same business", PART),
        Rule("R13", "Each cited page was opened", READ),
        Rule("R14", "Each nightly step runs for each kind of filer", READ),
        Rule("R15", "KPIs test the story and its warning signs", READ),
    )
}
STALE = "stale"  # the pseudo-rule of an acceptance that no longer matches a finding


@dataclass(frozen=True)
class Finding:
    rule: str
    item: str  # the metric, chart trace or kind of one-off
    periods: tuple[str, ...]
    detail: str  # what is wrong, in words that do not change from period to period
    ours: float | None = None  # at the last of `periods`, in the filing's currency
    other: float | None = None
    source: str = ""  # the concept, line or document of `other`, at the last period
    accepted: str | None = None  # the reason in company.yaml

    @property
    def size(self) -> float | None:
        if self.ours is None or self.other is None:
            return None
        return abs(abs(self.ours) - abs(self.other))


@dataclass
class Outcome:
    """One rule on one company: what it found, and what it could and could not look at."""

    checked: str
    findings: list[Finding] = field(default_factory=list)


@dataclass
class Data:
    """What the rules read for one company."""

    conn: sqlite3.Connection
    company: Company
    paths: Paths

    @property
    def cfg(self):
        return self.company.config

    @property
    def ticker(self) -> str:
        return self.cfg.ticker

    @property
    def folder(self) -> Path:
        return self.paths.company_dir(self.ticker)

    @cached_property
    def rows(self) -> dict[tuple[str, str], sqlite3.Row]:
        """(fiscal period, metric) -> the stored reported row."""
        sql = """SELECT q.*, p.basis, p.filed FROM quarters q LEFT JOIN periods p
                 ON p.ticker = q.ticker AND p.fiscal_period = q.fiscal_period
                 WHERE q.ticker=? AND q.view='reported' ORDER BY q."end" """
        return {
            (r["fiscal_period"], r["metric"]): r for r in self.conn.execute(sql, (self.ticker,))
        }

    @cached_property
    def _in_filing_currency(self) -> dict[tuple[str, str], float]:
        sql = "SELECT fiscal_period, metric, value FROM quarters_reported_currency WHERE ticker=?"
        return {(r[0], r[1]): r[2] for r in self.conn.execute(sql, (self.ticker,))}

    def value(self, period: str, metric: str) -> float | None:
        """Our figure in the currency of the filing. A foreign filer's rows are in US$ and only
        its quarters are kept untranslated, so its year is their sum."""
        if self.cfg.currency != "USD":
            if period.endswith("FY") and metric in ADDITIVE:
                quarters = [self.value(f"{period[:4]}Q{i}", metric) for i in range(1, 5)]
                return None if None in quarters else sum(quarters)
            return self._in_filing_currency.get((period, metric))
        row = self.rows.get((period, metric))
        return row["value"] if row else None

    def blank(self, period: str, metric: str) -> bool:
        row = self.rows.get((period, metric))
        return row is None or row["value"] is None

    @cached_property
    def quarters(self) -> list[str]:
        """The interim periods, oldest first: quarters, or halves for a half-year filer."""
        kind = "H" if self.cfg.half_years else "Q"
        return list(dict.fromkeys(p for (p, _), r in self.rows.items() if r["period_type"] == kind))

    @cached_property
    def years(self) -> list[str]:
        return list(dict.fromkeys(p for p, _ in self.rows if p.endswith("FY")))

    def span(self, period: str) -> tuple[str, str]:
        r = next(r for (p, _), r in self.rows.items() if p == period and r["start"])
        return r["start"], r["end"]

    def on_basis(self, period: str, filed: str) -> bool:
        """Whether a filing of that day shows `period` as we do: after a restatement, the filings
        made before it describe another set of businesses."""
        r = restatement_for(self.cfg.bases, period)
        return r is None or filed >= r.first_filing.isoformat()

    @cached_property
    def index(self) -> FactIndex:
        return FactIndex(self.conn, self.ticker, self.cfg.fact_exclusions)

    @cached_property
    def statements(self) -> list[statements.Statement]:
        if self.cfg.cik is None:
            return []
        return statements.load(self.conn, self.paths.sec_cache, self.ticker, self.cfg.cik)

    @cached_property
    def typed(self) -> set[tuple[str, str | None, str]]:
        """(concept, start, end) of every figure typed in filed_quarters.yaml that is in use."""
        sql = (
            """SELECT concept, start, "end" FROM facts WHERE ticker=? AND frame=? AND is_latest=1"""
        )
        return {tuple(r) for r in self.conn.execute(sql, (self.ticker, TYPED))}


def _in_time(f: Finding) -> tuple[str, bool, str]:
    p = f.periods[0]
    return p[:4], p.endswith("FY"), p  # a year after its quarters


def grouped(hits: Iterable[Finding]) -> list[Finding]:
    """One finding for each (rule, item, detail), with every period it holds in; the figures are
    those of the last one. Forty quarters with one cause are one thing to read."""
    out: dict[tuple, Finding] = {}
    for f in sorted(hits, key=_in_time):
        key = (f.rule, f.item, f.detail)
        old = out.get(key)
        out[key] = replace(f, periods=old.periods + f.periods) if old else f
    return list(out.values())


# ---- accepting a finding --------------------------------------------------------------------
def _covers(a: AcceptedFinding, f: Finding) -> set[str]:
    """The periods of `f` that `a` explains."""
    if a.rule != f.rule or a.item != f.item:
        return set()
    return set(f.periods) if a.periods == "all" else set(f.periods) & set(a.periods)


def accept(findings: list[Finding], accepted: list[AcceptedFinding]) -> list[Finding]:
    """Mark what company.yaml explains. A finding explained for some of its periods is split, so
    a new quarter with an old cause is loud again; an entry, or a period of one, that matches
    nothing any more is a finding of its own."""
    out: list[Finding] = []
    used: list[set[str]] = [set() for _ in accepted]
    for f in findings:
        left = set(f.periods)
        for i, a in enumerate(accepted):
            if hit := _covers(a, f):
                used[i] |= hit
                left -= hit
                mine = tuple(p for p in f.periods if p in hit)
                out.append(replace(f, periods=mine, accepted=a.reason))
        if left or not f.periods:
            out.append(replace(f, periods=tuple(p for p in f.periods if p in left)))
    for a, hit in zip(accepted, used, strict=True):
        gone = ("all",) if not hit else () if a.periods == "all" else set(a.periods) - hit
        if gone:
            why = f"company.yaml accepts {a.rule} {a.item}, but nothing is found there any more"
            out.append(Finding(STALE, a.item, tuple(sorted(gone)), why))
    return out


def unexplained(findings: Iterable[Finding]) -> list[Finding]:
    return [f for f in findings if f.accepted is None]


# ---- running and reporting ------------------------------------------------------------------
def run(d: Data) -> dict[str, Outcome]:
    """Rule id -> outcome for every rule a script can check, with acceptances applied."""
    from terminal.checks.consistency_rules import CHECKS

    checks: dict[str, Callable[[Data], Outcome]] = CHECKS
    out = {rule: check(d) for rule, check in checks.items()}
    marked = accept([f for o in out.values() for f in o.findings], d.cfg.accepted_findings)
    for rule, o in out.items():
        o.findings = [f for f in marked if f.rule == rule]
    if stale := [f for f in marked if f.rule == STALE]:
        out[STALE] = Outcome("company.yaml accepted_findings", stale)
    return out


def _m(v: float | None) -> str:
    if v is None:
        return "—"
    return f"{v / 1e6:,.1f}M" if abs(v) >= 1e5 else f"{v:,.4g}"


def periods_text(periods: tuple[str, ...]) -> str:
    if len(periods) <= 4:
        return ", ".join(periods)
    return f"{periods[0]} to {periods[-1]} ({len(periods)})"


def _line(f: Finding) -> str:
    size = f", apart by {_m(f.size)}" if f.size else ""
    tail = f" Accepted: {f.accepted}" if f.accepted else ""
    figures = (
        ""
        if f.ours is None and f.other is None
        else f" ours {_m(f.ours)}, other {_m(f.other)}{size};"
    )
    source = f" (other = {f.source})" if f.source else ""
    return f"- **{f.item}**, {periods_text(f.periods)}:{figures} {f.detail}{source}.{tail}"


def table(results: dict[str, dict[str, Outcome]], reviewed: dict[str, object]) -> str:
    """One row per company: unexplained findings per rule. A dot is a rule that had nothing to
    read, which is not the same as nothing found."""
    ids = [r for r in RULES if RULES[r].how != READ] + [STALE]
    lines = [
        "| Company | Reviewed | " + " | ".join(ids) + " | All |",
        "|---" * (len(ids) + 3) + "|",
    ]
    for t, outcomes in results.items():
        cells, total = [], 0
        for rule in ids:
            o = outcomes.get(rule)
            n = len(unexplained(o.findings)) if o else 0
            total += n
            cells.append(
                "·" if o and re.match("not checked", o.checked) and not n else str(n or "")
            )
        lines.append(f"| {t} | {reviewed.get(t) or ''} | " + " | ".join(cells) + f" | {total} |")
    return "\n".join(lines)


def markdown(ticker: str, outcomes: dict[str, Outcome]) -> str:
    lines = [f"## {ticker}", ""]
    for rule, o in outcomes.items():
        name = RULES[rule].name if rule in RULES else "Acceptances that match nothing"
        lines += [f"### {rule} {name}", f"Looked at: {o.checked}", *map(_line, o.findings), ""]
    return "\n".join(lines)


def report(results: dict[str, dict[str, Outcome]], reviewed: dict[str, object]) -> str:
    by_hand = "; ".join(f"{r.id} {r.name.lower()}" for r in RULES.values() if r.how == READ)
    head = [
        "# Consistency check",
        "",
        "Findings for a person to read against the filing, not errors. Blank = nothing found, · = "
        "nothing to read, so not checked. The rules marked part automatic still need the filing: "
        "see docs/project/12-data-review-log.md.",
        f"Never checked here: {by_hand}.",
        "",
    ]
    parts = [markdown(t, o) for t, o in results.items()]
    return "\n".join([*head, table(results, reviewed), "", *parts])


def gate(results: dict[str, dict[str, Outcome]], reviewed: dict[str, object]) -> list[str]:
    """Reviewed companies with a finding nobody has explained: the gate's failures."""
    out = []
    for t, outcomes in results.items():
        n = sum(len(unexplained(o.findings)) for o in outcomes.values())
        if reviewed.get(t) and n:
            out.append(f"{t}: {n} unexplained")
    return out
