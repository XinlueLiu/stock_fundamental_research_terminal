"""Operating KPIs read from the archived XBRL instances (Phase 6).

These numbers are in the 10-K and 10-Q but not in companyfacts, either because they use
the company's own concepts (nflx:..., msft:...) or because they are split by a dimension
(region, segment, product). Which ones, and how to find them, is per company:
companies/<T>/kpis.yaml (no file = no operating KPIs). Each value keeps the concept, the
filing it came from and how the quarter was obtained:

- quarter:  the filing reports the three months directly (income statement items).
- ytd_diff: the filing reports year-to-date only (cash-flow items, and the fourth quarter,
            which the 10-K reports as a full year): quarter = YTD - YTD one quarter earlier;
            blank when the earlier YTD was recast after the later one (decision 244).
- instant:  a balance at the quarter end.

When a later filing reports the same period with a different number, the latest is used
and the first one is kept in `first_value`. Metric definitions are in docs/DATA_NOTES.md.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Annotated, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

from terminal.metrics.textkpis import TextMetric
from terminal.sec.xbrl import Fact, parse_instance, precision


class Spec(BaseModel):
    concepts: list[str]  # in order of preference
    kind: str  # flow | instant
    dims: dict[str, str] = Field(default_factory=dict)  # axis -> member the fact must carry
    unit: str = "USD"
    label: str | None = None
    # A share filed as a ratio (e.g. a product group's % of revenue) times another metric of
    # the same period, before the quarter derivation: SNPS EDA $ = EDA share x revenue, so
    # Q4 is the year's dollars minus nine months' dollars, never a difference of shares.
    times: str | None = None
    # The first quarter of the definition (fiscal label): earlier facts under the same member
    # belong to another one (AXON's software segment before its 2025 recast), and a fourth
    # quarter derived across the two would mix them.
    first: str | None = None
    # Read only filings from this date on, or before it: the two sides of a restatement, when a
    # quarter was filed on both and the later one is not always repeated (SNPS: revenue with and
    # without the business sold in 2024). With `filed_from`, a first quarter filed only before is
    # worked out: the restated half-year less the second quarter.
    filed_from: date | None = None
    filed_before: date | None = None

    def reads(self, filed: str) -> bool:
        """Whether this metric reads a filing made on `filed` (ISO date)."""
        day = date.fromisoformat(filed)
        return (self.filed_from is None or day >= self.filed_from) and (
            self.filed_before is None or day < self.filed_before
        )

    @property
    def dim_key(self) -> tuple[tuple[str, str], ...]:
        return tuple(sorted(self.dims.items()))


class BusinessReview(BaseModel):
    """Public filing summary and hypotheses, separate from scenario inputs."""

    model_config = ConfigDict(extra="forbid", strict=True)
    drivers: str
    peer_scope: str
    moat: str
    questions: list[str] = Field(min_length=1)


class ResearchEvidence(BaseModel):
    """Public wording and filing links only. Values come from the gated site series."""

    model_config = ConfigDict(extra="forbid", strict=True)
    # How the site shows the dated evidence: compact on-demand controls (the default,
    # decision 240), or the older card on every tab.
    presentation: Literal["cards", "compact"] = "compact"
    quarter: str = Field(pattern=r"^[0-9]{4}Q[1-4]$")
    reviewed: date
    status: str
    question: str
    definitions: str
    clean_label: str
    business: BusinessReview | None = None
    scenario_warning: str | None = None
    sources: dict[
        str,
        Annotated[
            str,
            Field(
                pattern=(
                    r"^https://www\.sec\.gov/Archives/edgar/data/[0-9]+/[0-9]{18}/"
                    r"[A-Za-z0-9_-]+\.html?$"
                )
            ),
        ],
    ] = Field(min_length=1)


class KpiConfig(BaseModel):
    """companies/<T>/kpis.yaml: the XBRL part. (`charts` is read by the site export.)"""

    # (axis, member) pairs that do not split a figure; member "*" is any member of the axis
    ignore_dims: list[tuple[str, str]] = Field(default_factory=list)
    member_aliases: dict[str, str] = Field(default_factory=dict)
    # An axis the taxonomy renamed: us-gaap:ProductOrServiceAxis is srt: from the summer of 2018,
    # so a split of sales read on the new name alone starts a year or two late (AMZN).
    axis_aliases: dict[str, str] = Field(default_factory=dict)
    metrics: dict[str, Spec] = Field(default_factory=dict)
    derived: dict[str, list[tuple[int, str]]] = Field(default_factory=dict)
    text_metrics: list[TextMetric] = Field(default_factory=list)  # metrics/textkpis.py
    charts: list[dict] = Field(default_factory=list)  # the Operations tab (metrics/operations.py)
    glossary: dict[str, dict] = Field(default_factory=dict)  # the company's wording for a term
    research: ResearchEvidence | None = None

    @model_validator(mode="after")
    def _focus_names_a_trace(self) -> KpiConfig:
        for c in self.charts:
            focus = c.get("focus")
            if focus is not None and not any(
                t.get("name") == focus for t in c.get("traces", [])
            ):
                raise ValueError(
                    f"chart {c.get('id')!r}: focus {focus!r} does not name a trace in its traces"
                )
        return self


def load_config(company_dir: Path) -> KpiConfig | None:
    p = company_dir / "kpis.yaml"
    if not p.is_file():
        return None
    return KpiConfig.model_validate(yaml.safe_load(p.read_text(encoding="utf-8")) or {})


def _dims(f: Fact, cfg: KpiConfig) -> tuple[tuple[str, str], ...]:
    ignore = {tuple(x) for x in cfg.ignore_dims}
    return tuple(
        sorted(
            (cfg.axis_aliases.get(a, a), cfg.member_aliases.get(m, m))
            for a, m in f.dims
            if (a, m) not in ignore and (a, "*") not in ignore
        )
    )


def _match(f: Fact, spec: Spec, cfg: KpiConfig) -> int | None:
    """Preference rank of the fact's concept for this metric, or None."""
    if f.concept not in spec.concepts or _dims(f, cfg) != spec.dim_key:
        return None
    if spec.kind == "instant" and not f.instant:
        return None
    if spec.kind == "flow" and f.instant:
        return None
    return spec.concepts.index(f.concept)


@dataclass
class Obs:
    value: float
    concept: str
    accession: str
    filed: str
    first_value: float | None = None
    precision: float = -99.0  # XBRL decimals: 3 = thousandths, -6 = millions, -8 = 0.1B


def collect(docs: list[tuple[str, str, list[Fact]]], cfg: KpiConfig) -> dict[str, dict[tuple, Obs]]:
    """docs: (accession, filed, facts), oldest first. Returns metric -> (start, end) -> Obs,
    where the latest filing wins and the first reported value is remembered."""
    out: dict[str, dict[tuple, Obs]] = {m: {} for m in cfg.metrics}
    for acc, filed, facts in docs:
        best: dict[tuple, tuple] = {}
        specs = [(m, spec) for m, spec in cfg.metrics.items() if spec.reads(filed)]
        for f in facts:
            for m, spec in specs:
                rank = _match(f, spec, cfg)
                if rank is None:
                    continue
                key = (m, f.start, f.end)
                cand = (rank, -precision(f), f)
                if key not in best or cand[:2] < best[key][:2]:
                    best[key] = cand
        for (m, s, e), (_, _, f) in best.items():
            prev = out[m].get((s, e))
            p = precision(f)
            if (
                prev is not None
                and p < prev.precision
                and abs(prev.value - f.value) <= (0.5 * 10 ** (-p) if p > -99 else 0.0)
            ):
                continue  # a later filing repeats it more coarsely rounded: keep the exact one
            if prev is None:
                first = None
            elif abs(prev.value - f.value) <= 0.5:  # same number re-reported
                first = prev.first_value
            else:  # changed: keep the value as first reported
                first = prev.first_value if prev.first_value is not None else prev.value
            out[m][(s, e)] = Obs(f.value, f.concept, acc, filed, first, p)
    return out


def apply_times(obs: dict[str, dict[tuple, Obs]], cfg: KpiConfig) -> dict[str, dict[tuple, Obs]]:
    """`times`: the share x the other metric over the same span, for every span both have.
    The share is filed to 0.1 point, so the product can be off by 0.05% of the other metric:
    that is its recorded precision (shown as rounding in the checks)."""
    import math

    out = dict(obs)
    for m, spec in cfg.metrics.items():
        if not spec.times:
            continue
        base = obs[spec.times]
        out[m] = {
            k: Obs(
                o.value * base[k].value,
                f"{o.concept} x {base[k].concept}",
                o.accession,
                o.filed,
                None if o.first_value is None else o.first_value * base[k].value,
                -math.log10(abs(base[k].value) * 1e-3) if base[k].value else -99.0,
            )
            for k, o in obs[m].items()
            if k in base
        }
    return out


def quarters(conn: sqlite3.Connection, ticker: str) -> list[tuple[str, date, date]]:
    return [
        (r[0], date.fromisoformat(r[1]), date.fromisoformat(r[2]))
        for r in conn.execute(
            """SELECT fiscal_period, start, "end" FROM periods
               WHERE ticker=? AND period_type='Q' ORDER BY "end" """,
            (ticker,),
        )
    ]


def derive(
    obs: dict[str, dict[tuple, Obs]], qs: list[tuple[str, date, date]], cfg: KpiConfig
) -> list[dict]:
    """Quarterly rows from the collected facts."""
    from datetime import timedelta

    rows = []
    for m, spec in cfg.metrics.items():
        series = obs[m]
        for fp, s, e in qs:
            if spec.first and fp < spec.first:
                continue
            if spec.kind == "instant":
                o = series.get((None, e))
                if o:
                    rows.append(_row(m, fp, None, e, o.value, spec, o, "instant", o.first_value))
                continue
            o = series.get((s, e))
            if o:
                rows.append(_row(m, fp, s, e, o.value, spec, o, "quarter", o.first_value))
                continue
            # year-to-date: a period ending this quarter that started earlier, and the same
            # start ending the day before this quarter began
            prev = s - timedelta(days=1)
            pair = next(
                (
                    (series[(ys, e)], series[(ys, prev)])
                    for (ys, ye) in sorted(series, key=lambda k: (k[0] is None, k[0]))
                    if ys is not None and ye == e and ys < s and (ys, prev) in series
                ),
                None,
            )
            if pair is None and spec.filed_from is not None and fp.endswith("Q1"):
                pair = _half_less_second(series, s, e)
            if pair is None:
                continue
            ytd, before = pair
            if before.filed > ytd.filed and _recast(before):
                # a later filing recast the earlier months (new segments, discontinued
                # operations) but not yet the year: the difference would mix two definitions
                # (MLM 2025Q4 East: FY on the old groups minus nine months on the new)
                continue
            first = None
            if ytd.first_value is not None or before.first_value is not None:
                first = (ytd.first_value if ytd.first_value is not None else ytd.value) - (
                    before.first_value if before.first_value is not None else before.value
                )
            r = _row(m, fp, s, e, ytd.value - before.value, spec, ytd, "ytd_diff", first)
            r["rounding"] += _row(m, fp, s, e, 0, spec, before, "", None)["rounding"]
            rows.append(r)
    by = {(r["metric"], r["fiscal_period"]): r for r in rows}
    for m, parts in cfg.derived.items():
        for fp, _s, _e in qs:
            got = [(k, by.get((p, fp))) for k, p in parts]
            if any(r is None for _, r in got):
                continue
            base = got[0][1]
            rows.append(
                {
                    **base,
                    "metric": m,
                    "value": sum(k * r["value"] for k, r in got),
                    "concept": " ".join(f"{'+' if k > 0 else '-'} {p}" for k, p in parts).lstrip(
                        "+ "
                    ),
                    "basis": "derived",
                    "first_value": None,
                    "rounding": sum(r["rounding"] for _, r in got),
                }
            )
    return rows


def _half_less_second(series: dict[tuple, Obs], start: date, end: date) -> tuple[Obs, Obs] | None:
    """The half-year that starts at `start` and its second quarter, which starts the day after
    `end`: their difference is the first quarter."""
    from datetime import timedelta

    q2 = end + timedelta(days=1)
    return next(
        ((o, series[(q2, e)]) for (s, e), o in series.items() if s == start and (q2, e) in series),
        None,
    )


def _recast(o: Obs) -> bool:
    """Changed since first reported by more than one unit of its decimals: a restatement,
    not a re-report rounded differently (ISRG nine months 2021 services, $678.3M then
    $678.2M, tagged to $0.1M)."""
    if o.first_value is None:
        return False
    unit = 10 ** (-o.precision) if o.precision > -99 else 0.5
    return abs(o.value - o.first_value) > unit * 1.001


def _row(m, fp, s, e, v, spec, o: Obs, basis, first, prec=None):
    """`rounding` is how far the value can be from exact because a filing tagged an input
    rounded (half a unit of the coarsest decimals; a YTD difference adds both)."""
    p = o.precision if prec is None else prec
    return {
        "rounding": 0.0 if p <= -99 or p == float("inf") else 0.5 * 10 ** (-p),
        "metric": m,
        "fiscal_period": fp,
        "start": s.isoformat() if s else None,
        "end": e.isoformat(),
        "value": v,
        "unit": spec.unit,
        "concept": o.concept,
        "basis": basis,
        "accession": o.accession,
        "filed": o.filed,
        "first_value": first,
    }


def build(
    conn: sqlite3.Connection, cache_dir: Path, ticker: str, cik: str, cfg: KpiConfig | None = None
) -> int:
    from terminal.sec.archive import docs_of, path_of

    if cfg is None or not cfg.metrics:  # no companies/<T>/kpis.yaml: no operating KPIs
        conn.execute("DELETE FROM filing_kpis WHERE ticker=?", (ticker,))
        conn.commit()
        return 0
    docs = []
    for r in docs_of(conn, ticker, "xbrl"):
        p = path_of(cache_dir, cik, r["accession"], r["doc"])
        if p.is_file():
            docs.append((r["accession"], r["filed"], parse_instance(p.read_bytes())))
    rows = derive(apply_times(collect(docs, cfg), cfg), quarters(conn, ticker), cfg)
    conn.execute("DELETE FROM filing_kpis WHERE ticker=?", (ticker,))
    conn.executemany(
        """INSERT INTO filing_kpis (ticker, metric, fiscal_period, start, "end", value, unit,
           concept, basis, accession, filed, first_value, rounding)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        [
            (
                ticker,
                r["metric"],
                r["fiscal_period"],
                r["start"],
                r["end"],
                r["value"],
                r["unit"],
                r["concept"],
                r["basis"],
                r["accession"],
                r["filed"],
                r["first_value"],
                r["rounding"],
            )
            for r in rows
        ],
    )
    conn.commit()
    return len(rows)


def series(conn: sqlite3.Connection, ticker: str) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for r in conn.execute(
        """SELECT * FROM filing_kpis WHERE ticker=? ORDER BY metric, "end" """, (ticker,)
    ):
        out.setdefault(r["metric"], []).append(dict(r))
    return out
