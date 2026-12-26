"""Adding a company: `terminal add TICKER` drafts its files from SEC data, and the
onboarding report shows whether its numbers came out right (`terminal onboard TICKER`).

The draft holds only what the SEC says (CIK, name, fiscal year end); everything that is
judgment (splits with their 8-K source, concept overrides, one-offs, KPIs) is left for a
person to fill, and the onboarding report points at what needs it. Files that already
exist are never overwritten."""

from __future__ import annotations

import datetime as dt
import re
import sqlite3
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from terminal.normalize.concepts import FILED_METRICS
from terminal.sec.client import SecClient

TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik}.json"
# Ten fiscal years of history, as for NFLX (10-year charts and CAGRs need eleven).
HISTORY_YEARS = 11


@dataclass
class Draft:
    ticker: str
    name: str
    cik: str
    fiscal_year_end: str  # MM-DD
    exchanges: list[str]
    sic: str
    history_start: int
    notes: list[str] = field(default_factory=list)


def lookup(client: SecClient, ticker: str, today: dt.date | None = None) -> Draft:
    """CIK from SEC's ticker list, then name and fiscal year end from the submissions index."""
    t = ticker.upper()
    rows = client.get_json(TICKERS_URL, "company_tickers.json", refresh=True)
    row = next((r for r in rows.values() if r["ticker"].upper() == t), None)
    if row is None:
        raise LookupError(
            f"{t} is not in SEC's ticker list (company_tickers.json): not an SEC filer?"
        )
    cik = f"{int(row['cik_str']):010d}"
    sub = client.get_json(
        SUBMISSIONS_URL.format(cik=cik), f"submissions/CIK{cik}.json", refresh=True
    )
    fye = sub.get("fiscalYearEnd") or "1231"
    today = today or dt.date.today()
    # The fiscal year is labelled by the calendar year it ends in (normalize/periods.py).
    fy_now = today.year + (1 if (today.month, today.day) > (int(fye[:2]), int(fye[2:])) else 0)
    return Draft(
        ticker=t,
        name=row.get("title") or sub.get("name") or t,
        cik=cik,
        fiscal_year_end=f"{fye[:2]}-{fye[2:]}",
        exchanges=sub.get("exchanges") or [],
        sic=f"{sub.get('sic', '')} {sub.get('sicDescription', '')}".strip(),
        history_start=fy_now - HISTORY_YEARS,
    )


def company_yaml(d: Draft) -> str:
    return f"""# Identity and per-company configuration. Drafted by `terminal add {d.ticker}` from
# SEC data on {dt.date.today().isoformat()}; edit by hand. Judgment fields are left empty.
ticker: {d.ticker}
name: {d.name}
cik: "{d.cik}"
fiscal_year_end: "{d.fiscal_year_end}"   # [filed] SEC submissions index
currency: USD
taxonomy: us-gaap
tier: null                 # yours (framework Layer 1)
correlation_group: null    # yours
research_group: null       # the companies/phase_research/Group-* folder holding its research
coverage_start: {d.history_start}Q1   # no golden window: the rules check the whole history
history_start: {d.history_start}        # fiscal years built (10-year charts need eleven)

# Stock splits inside the price history (Jan 1 eleven years back, decision 256), each with the
# 8-K that announced it ([filed]). The price check compares these with the split events in the
# price feed and fails any it misses; a spin-off the feed books as a split goes in
# price_distributions instead.
splits: []

# Metric -> ordered candidate XBRL concepts, only where the defaults pick the wrong one
# (the onboarding report, `terminal onboard {d.ticker}`, shows what each metric used).
concept_overrides: {{}}

# Where the filings hold cash spent on software; free cash flow takes it off (decision 324).
# Read the investing section and the property note, then fill in (docs/project/09):
# software: {{where: in_capex, reason: "..."}}   # own_line | in_capex | no_line | mixed

fact_exclusions: []

# Optional: accounting-basis breaks (a disposal restated as continuing operations, a
# segment recast) and acquisitions. Leave it out when the history is one basis. Example:
# bases:
#   restatements:
#     - id: continuing_ops
#       label: "Continuing operations (X sold; earlier years restated)"
#       first_filing: 2024-05-24
#       annual_from: 2022
#       quarterly_from: 2023Q1
#       reason: "..."
#       bridge:
#         - {{metric: revenue, period: 2022FY, usd: 465828000, source: "10-K Note 3"}}
#   acquisitions:
#     - {{id: y, label: "Y acquired", closed: 2025-07-17, source: "8-K"}}
bases: {{}}

kpis: []

# Shown on the Company tab, entered by hand [L].
profile: {{}}
"""


# Empty judgment files, each with the header that says how to fill it (as for NFLX).
BLANKS = {
    "adjustments.yaml": "# One-time items excluded from the clean view (fields as in\n"
    "# companies/NFLX/adjustments.yaml). None yet: every number is as reported.\n[]\n",
    "manual_kpis.yaml": "# Values not in XBRL, each with source and date (fields as in\n"
    "# companies/NFLX/manual_kpis.yaml). None yet.\n[]\n",
    "decisions.yaml": "# Dated decisions with price and reason. Add with `terminal decide`.\n[]\n",
    "estimates.yaml": "# Consensus snapshots you took (licensed data, never fetched). See\n"
    "# companies/NFLX/estimates.yaml for the format.\nsnapshots: []\n",
    "thesis.yaml": "# Thesis file (decision layer); fields as in companies/NFLX/thesis.yaml.\n"
    "premises: []\ndebates: []\ntripwires: []\n",
}


def write_files(company_dir: Path, d: Draft) -> list[str]:
    """Create the company folder's files that do not exist yet; return the names written."""
    company_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for name, text in {"company.yaml": company_yaml(d), **BLANKS}.items():
        p = company_dir / name
        if not p.exists():
            p.write_text(text, encoding="utf-8")
            written.append(name)
    return written


# ---- onboarding report ----------------------------------------------------------------
@dataclass
class MetricRow:
    metric: str
    label: str
    concepts: dict[str, int]  # concept -> number of filed periods that used it
    periods: int  # periods with a value (quarters + fiscal years)
    missing: int  # periods built with no value
    first: str | None
    last: str | None
    reasons: dict[str, int]  # null reason -> count


def metric_rows(conn: sqlite3.Connection, ticker: str) -> list[MetricRow]:
    """Per filed metric, as built (view `reported`, quarters and fiscal years): which XBRL
    concept each value came from and which periods have none, and why."""
    rows = conn.execute(
        "SELECT metric, fiscal_period, value, status, concept, null_reason FROM quarters "
        "WHERE ticker = ? AND view = 'reported' ORDER BY fiscal_period",
        (ticker,),
    ).fetchall()
    by: dict[str, list] = defaultdict(list)
    for r in rows:
        by[r[0]].append(r)
    out = []
    for m, mdef in FILED_METRICS.items():
        rs = by.get(m, [])
        have = [r for r in rs if r[2] is not None]
        concepts: dict[str, int] = defaultdict(int)
        for r in have:
            if r[4]:
                concepts[r[4]] += 1
        reasons: dict[str, int] = defaultdict(int)
        for r in rs:
            if r[2] is None:
                reasons[r[5] or "no reason given"] += 1
        out.append(
            MetricRow(
                m,
                mdef.label,
                dict(concepts),
                len(have),
                len(rs) - len(have),
                have[0][1] if have else None,
                have[-1][1] if have else None,
                dict(reasons),
            )
        )
    return out


def unused_candidates(conn: sqlite3.Connection, ticker: str, metric: str) -> list[str]:
    """For a metric with no values: concepts in the company's facts whose name shares a word
    with the metric's default candidates, as leads for a concept override (never applied)."""
    words = {
        w
        for c in FILED_METRICS[metric].candidates
        for w in re.findall(r"[A-Z][a-z]+", c)
        if len(w) > 4
    }
    names = [
        r[0] for r in conn.execute("SELECT DISTINCT concept FROM facts WHERE ticker = ?", (ticker,))
    ]
    hits = [n for n in names if sum(w in n for w in words) >= 2]
    return sorted(hits)[:8]


def _cell(r: MetricRow) -> str:
    used = "; ".join(f"`{c}` ({n})" for c, n in sorted(r.concepts.items(), key=lambda x: -x[1]))
    return (
        f"| {r.label} (`{r.metric}`) | {used or '—'} | {r.periods} | {r.missing} "
        f"| {r.first or '—'} | {r.last or '—'} |"
    )


def _reasons(r: MetricRow) -> str:
    return "; ".join(f"{k} ({n})" for k, n in r.reasons.items())


def report_markdown(ctx, results) -> tuple[str, str]:
    """The onboarding report: metrics as built, then the checks grouped by name, fails and
    flags in full. Returns the Markdown and a one-line summary."""
    t = ctx.ticker
    rows = metric_rows(ctx.conn, t)
    fails = [r for r in results if r.status == "fail"]
    flags = [r for r in results if r.status == "flag"]
    passes = len(results) - len(fails) - len(flags)
    empty = [r for r in rows if not r.periods]
    gappy = [r for r in rows if r.periods and r.missing]
    with_values = len(rows) - len(empty)
    cfg = ctx.company.config
    lines = [
        f"# {t} onboarding report ({dt.date.today().isoformat()})",
        "",
        f"{cfg.name}, CIK {cfg.cik or 'none (not an SEC filer)'}, "
        f"fiscal year ends {cfg.fiscal_year_end}, "
        f"history from FY{cfg.history_start_year}.",
        "",
        f"Checks: {passes} pass, {len(fails)} fail, {len(flags)} flag. Metrics: {with_values} of "
        f"{len(rows)} filed metrics have values; {len(empty)} have none; {len(gappy)} have gaps.",
    ]
    bases = cfg.bases
    if bases and (bases.restatements or bases.acquisitions):
        lines += ["", "## Bases", ""]
        for r in bases.restatements:
            lines.append(
                f"- **{r.id}** ({r.label}): first filing {r.first_filing}, annual from "
                f"FY{r.annual_from}, quarterly from {r.quarterly_from}. {r.reason}"
            )
            for b in r.bridge:
                br = next(
                    (
                        x
                        for x in results
                        if x.check == "restatement_bridge"
                        and x.metric == b.metric
                        and x.period == b.period
                    ),
                    None,
                )
                if br:
                    lines.append(f"  - bridge {b.metric} {b.period}: {br.status}; {br.detail}")
        for a in bases.acquisitions:
            lines.append(f"- Acquisition **{a.id}** ({a.label}) closed {a.closed}: {a.source}")
    lines += [
        "",
        "## Metrics as built (reported view, quarters and fiscal years)",
        "",
        "| Metric | Concept(s) used (periods) | Periods | Missing | First | Last |",
        "|---|---|---|---|---|---|",
        *[_cell(r) for r in rows],
    ]
    if empty or gappy:
        lines += ["", "## What needs a look", ""]
    for r in empty:
        leads = ", ".join(f"`{c}`" for c in unused_candidates(ctx.conn, t, r.metric))
        hint = (
            f"Concepts in the filings that may fit (check before overriding): {leads}."
            if leads
            else "No similar concept in the filings."
        )
        lines.append(f"- **{r.label}**: no values ({_reasons(r) or 'not built'}). {hint}")
    for r in gappy:
        lines.append(f"- {r.label}: {r.missing} periods without a value: {_reasons(r)}")
    by: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0])
    for r in results:
        by[r.check][{"pass": 0, "fail": 1, "flag": 2}.get(r.status, 2)] += 1
    lines += ["", "## Checks", "", "| Check | Pass | Fail | Flag |", "|---|---|---|---|"]
    lines += [f"| {k} | {v[0]} | {v[1]} | {v[2]} |" for k, v in sorted(by.items())]
    for title, items in (("Fails", fails), ("Flags", flags)):
        if items:
            lines += ["", f"## {title}", ""]
            lines += [
                f"- {r.check} {r.metric or ''} {r.period or ''}: expected {r.expected}, "
                f"got {r.actual}. {r.detail}"
                for r in items
            ]
    summary = (
        f"{passes} pass, {len(fails)} fail, {len(flags)} flag; "
        f"{with_values}/{len(rows)} metrics with values, {len(gappy)} with gaps"
    )
    return "\n".join(lines) + "\n", summary


# ---- finding what a company reports (terminal survey / terminal textscan) ---------------
@dataclass
class SurveyRow:
    concept: str
    dims: tuple[tuple[str, str], ...]
    periods: int  # distinct periods reported
    quarters: int  # of which three-month periods
    first: str
    last: str
    latest: float  # the value for the last period, in the latest filing that reports it


def survey_facts(
    docs, match: str | None = None, custom_prefix: str | None = None
) -> list[SurveyRow]:
    """What a company tags beyond the plain statements, for writing its kpis.yaml: every
    fact with a dimension (segment, product, region, customer, investee) and every
    company-specific concept (`custom_prefix`, e.g. msft:), grouped by concept and
    dimension members. `docs` are (filed, facts) pairs, oldest first; `match` keeps rows
    whose concept or members contain it (case-insensitive)."""
    seen: dict[tuple, dict] = {}
    for _, facts in docs:
        for f in facts:
            custom = custom_prefix and f.concept.startswith(custom_prefix)
            if not f.dims and not custom:
                continue
            key = (f.concept, tuple(sorted((a, str(m)) for a, m in f.dims)))
            text = (f.concept + " " + " ".join(m for _, m in key[1])).lower()
            if match and match.lower() not in text:
                continue
            row = seen.setdefault(key, {})
            row[(f.start, f.end)] = f.value  # a later filing overwrites: the latest value
    out = []
    for (concept, dims), vals in seen.items():
        spans = sorted(vals, key=lambda se: se[1])
        q = sum(1 for s, e in spans if s and 80 <= (e - s).days <= 100)
        out.append(
            SurveyRow(
                concept,
                dims,
                len(spans),
                q,
                spans[0][1].isoformat(),
                spans[-1][1].isoformat(),
                vals[spans[-1]],
            )
        )
    return sorted(out, key=lambda r: (r.dims, r.concept))


def text_scan(docs, pattern: str, anchor: str | None = None) -> list[tuple[str, str, str]]:
    """Test a text_metrics pattern against archived documents before it goes into
    kpis.yaml: (filed, form, the matched sentence or '-- no match --') per document. With
    `anchor`, only the first sentence matching it is read (as textkpis does)."""
    from terminal.metrics.textkpis import TextMetric, extract

    tm = TextMetric(id="scan", patterns=[pattern], anchor=anchor)
    out = []
    for filed, form, text in docs:
        got = extract(text, tm)
        out.append((filed, form, got[1] if got else "-- no match --"))
    return out
