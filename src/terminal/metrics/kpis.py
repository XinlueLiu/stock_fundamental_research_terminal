"""Operating KPIs read from the archived XBRL instances (Phase 6).

These numbers are in the 10-K and 10-Q but not in companyfacts, either because they use
the company's own concepts (nflx:...) or because they are split by a dimension (region).
Each value keeps the concept, the filing it came from and how the quarter was obtained:

- quarter:  the filing reports the three months directly (income statement items).
- ytd_diff: the filing reports year-to-date only (cash-flow items, and the fourth quarter,
            which the 10-K reports as a full year): quarter = YTD - YTD one quarter earlier.
- instant:  a balance at the quarter end.

When a later filing reports the same period with a different number, the latest is used
and the first one is kept in `first_value`.

Netflix's concepts have changed names over the years, so each metric lists its concepts in
order of preference. Metric definitions are in docs/DATA_NOTES.md (Phase 6).
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from terminal.sec.xbrl import Fact, parse_instance, precision

STREAMING = ("srt:ProductOrServiceAxis", "nflx:StreamingMember")
GEO = "srt:StatementGeographicalAxis"


@dataclass(frozen=True)
class Spec:
    concepts: tuple[str, ...]
    kind: str  # flow | instant
    dims: tuple[tuple[str, str], ...] = ()  # required dimensions (StreamingMember optional)
    unit: str = "USD"


REGION_REVENUE = ("us-gaap:Revenues", "us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax")

SPECS: dict[str, Spec] = {
    "revenue_ucan": Spec(REGION_REVENUE, "flow", ((GEO, "nflx:UnitedStatesAndCanadaMember"),)),
    "revenue_emea": Spec(REGION_REVENUE, "flow", ((GEO, "us-gaap:EMEAMember"),)),
    "revenue_latam": Spec(REGION_REVENUE, "flow", ((GEO, "srt:LatinAmericaMember"),)),
    "revenue_apac": Spec(REGION_REVENUE, "flow", ((GEO, "srt:AsiaPacificMember"),)),
    # DVD rental revenue (US only; the business closed in September 2023), so that the
    # regions (streaming) plus DVD add up to total revenue
    "revenue_dvd": Spec(REGION_REVENUE, "flow", (("srt:ProductOrServiceAxis", "nflx:DVDMember"),)),
    "content_amortization": Spec(
        (
            "nflx:CostOfServicesAmortizationOfStreamingContentAssets",
            "nflx:CostofServicesAmortizationofStreamingContentAssets",
        ),
        "flow",
    ),
    "content_additions": Spec(
        ("nflx:AdditionsToStreamingContentAssets", "nflx:AdditionstoStreamingContentAssets"),
        "flow",
    ),
    "content_liability_change": Spec(
        ("nflx:ChangeInStreamingContentLiabilities",),
        "flow",
    ),
    "content_obligations": Spec(("us-gaap:PurchaseObligation",), "instant"),
    "content_obligations_off_bs": Spec(
        ("us-gaap:UnrecordedUnconditionalPurchaseObligationBalanceSheetAmount",), "instant"
    ),
    "content_liabilities_current": Spec(("nflx:ContentLiabilitiesCurrent",), "instant"),
    "content_liabilities_noncurrent": Spec(("nflx:ContentLiabilitiesNoncurrent",), "instant"),
    "content_assets": Spec(("nflx:ContentAssetsNetNoncurrent", "nflx:ContentAssetsNet"), "instant"),
    # paid memberships by region, tagged from 2020 (2019 10-K) until Netflix stopped
    # reporting them after 2024
    **{
        f"paid_memberships_{k}": Spec(
            ("nflx:NumberOfPaidMemberships",), "instant", ((GEO, member),), unit="membership"
        )
        for k, member in (
            ("ucan", "nflx:UnitedStatesAndCanadaMember"),
            ("emea", "us-gaap:EMEAMember"),
            ("latam", "srt:LatinAmericaMember"),
            ("apac", "srt:AsiaPacificMember"),
        )
    },
}

# Member aliases: the same region has had different member names across taxonomy years.
MEMBER_ALIASES = {
    "srt:EuropeMiddleEastAndAfricaMember": "us-gaap:EMEAMember",
    "us-gaap:EuropeMiddleEastAndAfricaMember": "us-gaap:EMEAMember",
    "srt:EMEAMember": "us-gaap:EMEAMember",
}

# derived metric -> (sign, part) list: value = sum(sign x part), when every part exists
DERIVED = {
    # cash paid for content = additions to content assets - increase in content liabilities
    "content_payments": ((1, "content_additions"), (-1, "content_liability_change")),
    "paid_memberships": tuple(
        (1, f"paid_memberships_{k}") for k in ("ucan", "emea", "latam", "apac")
    ),
}


def _dims(f: Fact) -> tuple[tuple[str, str], ...]:
    return tuple(sorted((a, MEMBER_ALIASES.get(m, m)) for a, m in f.dims if (a, m) != STREAMING))


def _match(f: Fact, spec: Spec) -> int | None:
    """Preference rank of the fact's concept for this metric, or None."""
    if f.concept not in spec.concepts or _dims(f) != tuple(sorted(spec.dims)):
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


def collect(docs: list[tuple[str, str, list[Fact]]]) -> dict[str, dict[tuple, Obs]]:
    """docs: (accession, filed, facts), oldest first. Returns metric -> (start, end) -> Obs,
    where the latest filing wins and the first reported value is remembered."""
    out: dict[str, dict[tuple, Obs]] = {m: {} for m in SPECS}
    for acc, filed, facts in docs:
        best: dict[tuple, tuple] = {}
        for f in facts:
            for m, spec in SPECS.items():
                rank = _match(f, spec)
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


def quarters(conn: sqlite3.Connection, ticker: str) -> list[tuple[str, date, date]]:
    return [
        (r[0], date.fromisoformat(r[1]), date.fromisoformat(r[2]))
        for r in conn.execute(
            """SELECT fiscal_period, start, "end" FROM periods
               WHERE ticker=? AND period_type='Q' ORDER BY "end" """,
            (ticker,),
        )
    ]


def derive(obs: dict[str, dict[tuple, Obs]], qs: list[tuple[str, date, date]]) -> list[dict]:
    """Quarterly rows from the collected facts."""
    from datetime import timedelta

    rows = []
    for m, spec in SPECS.items():
        series = obs[m]
        for fp, s, e in qs:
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
            if pair is None:
                continue
            ytd, before = pair
            first = None
            if ytd.first_value is not None or before.first_value is not None:
                first = (ytd.first_value if ytd.first_value is not None else ytd.value) - (
                    before.first_value if before.first_value is not None else before.value
                )
            r = _row(m, fp, s, e, ytd.value - before.value, spec, ytd, "ytd_diff", first)
            r["rounding"] += _row(m, fp, s, e, 0, spec, before, "", None)["rounding"]
            rows.append(r)
    by = {(r["metric"], r["fiscal_period"]): r for r in rows}
    for m, parts in DERIVED.items():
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


def build(conn: sqlite3.Connection, cache_dir: Path, ticker: str, cik: str) -> int:
    from terminal.sec.archive import docs_of, path_of

    docs = []
    for r in docs_of(conn, ticker, "xbrl"):
        p = path_of(cache_dir, cik, r["accession"], r["doc"])
        if p.is_file():
            docs.append((r["accession"], r["filed"], parse_instance(p.read_bytes())))
    rows = derive(collect(docs), quarters(conn, ticker))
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
