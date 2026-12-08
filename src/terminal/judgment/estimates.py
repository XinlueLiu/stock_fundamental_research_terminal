"""Consensus estimate snapshots (companies/<T>/estimates.yaml).

Consensus data is licensed: the terminal never fetches it. You record a dated snapshot
of what you saw, with its source, and the terminal tracks revisions between snapshots.
Every value is [C, est]. EPS means for a quarter or fiscal year are also loaded as
`consensus_eps_diluted` manual inputs, so owner EPS for open quarters uses them.
"""

from __future__ import annotations

import sqlite3
from datetime import date

from pydantic import BaseModel, Field, model_validator

METRICS = {"revenue", "eps_diluted", "operating_income", "net_income", "fcf"}
CONSENSUS_EPS = "consensus_eps_diluted"


class EstimateValue(BaseModel):
    metric: str  # revenue | eps_diluted | operating_income | net_income | fcf
    period: str  # 2026Q4 | 2027FY
    mean: float
    high: float | None = None
    low: float | None = None
    analysts: int | None = None
    unit: str = "USD"  # USD | USD_millions | USD/shares

    @model_validator(mode="after")
    def _check(self):
        if self.metric not in METRICS:
            raise ValueError(f"metric must be one of {sorted(METRICS)}")
        if not (self.period[:4].isdigit() and self.period[4:] in ("FY", "Q1", "Q2", "Q3", "Q4")):
            raise ValueError(f"period {self.period!r}: use 2027FY or 2026Q4")
        return self

    def base(self, v: float | None) -> float | None:
        return None if v is None else (v * 1e6 if self.unit == "USD_millions" else v)


class EstimateSnapshot(BaseModel):
    date: date
    source: str
    source_class: str = "C"
    values: list[EstimateValue] = Field(default_factory=list)


def load_into_manual_inputs(conn: sqlite3.Connection, ticker: str, snaps) -> int:
    rows = [
        (
            ticker,
            CONSENSUS_EPS,
            v.period,
            v.mean,
            "USD/shares",
            "est",
            s.source_class,
            s.source,
            s.date.isoformat(),
        )
        for s in snaps
        for v in s.values
        if v.metric == "eps_diluted"
    ]
    conn.executemany(
        """INSERT OR REPLACE INTO manual_inputs (ticker, metric, fiscal_period, value, unit,
           status, source_class, source, source_date) VALUES (?,?,?,?,?,?,?,?,?)""",
        rows,
    )
    conn.commit()
    return len(rows)


def _actual(conn, ticker: str, metric: str, period: str) -> float | None:
    r = conn.execute(
        """SELECT value FROM quarters WHERE ticker=? AND metric=? AND view='reported'
           AND fiscal_period=?""",
        (ticker, metric, period),
    ).fetchone()
    return r["value"] if r else None


def view(
    conn: sqlite3.Connection,
    ticker: str,
    snaps,
    rules: dict,
    price: float | None,
    today: date | None = None,
    bases=None,
) -> dict:
    """Latest consensus per metric and period, the revision trail, cut chains, forward P/E
    and staleness."""
    from terminal.metrics import basis as basis_mod

    today = today or date.today()
    cfg = rules.get("estimates") or {}
    chain_min = cfg.get("cut_chain_min", 2)
    max_age = cfg.get("max_age_days", 45)
    snaps = sorted(snaps, key=lambda s: s.date)
    trail: dict[tuple[str, str], list[dict]] = {}
    for s in snaps:
        for v in s.values:
            trail.setdefault((v.metric, v.period), []).append(
                {
                    "date": s.date.isoformat(),
                    "source": s.source,
                    "mean": v.base(v.mean),
                    "high": v.base(v.high),
                    "low": v.base(v.low),
                    "analysts": v.analysts,
                }
            )
    rows = []
    for (metric, period), pts in sorted(trail.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        last = pts[-1]
        # consecutive cuts ending at the latest snapshot
        cuts = 0
        for a, b in zip(reversed(pts[:-1]), reversed(pts), strict=False):
            if b["mean"] < a["mean"]:
                cuts += 1
            else:
                break
        prior = f"{int(period[:4]) - 1}{period[4:]}"
        act = _actual(conn, ticker, metric, prior)
        # A forward estimate against a prior actual on the other side of a restatement or
        # acquisition is not like-for-like.
        acq = bases.acquisitions if bases else []
        span = conn.execute(
            """SELECT start, "end" FROM periods
               WHERE ticker=? AND fiscal_period=? AND period_type='FY'""",
            (ticker, prior),
        ).fetchone()
        cross = basis_mod.period_basis(bases, prior) != basis_mod.period_basis(bases, period)
        if not cross and span and acq and period.endswith("FY"):
            s, e = date.fromisoformat(span[0]), date.fromisoformat(span[1])
            nxt = (s.replace(year=s.year + 1), e.replace(year=e.year + 1))
            cross = basis_mod.footprint_for(acq, s, e) != basis_mod.footprint_for(acq, *nxt)
        yoy = (last["mean"] / act - 1) if act and act > 0 and not cross else None
        rows.append(
            {
                "metric": metric,
                "period": period,
                **last,
                "first_mean": pts[0]["mean"],
                "first_date": pts[0]["date"],
                "revision": (last["mean"] / pts[0]["mean"] - 1) if pts[0]["mean"] else None,
                "cuts_in_a_row": cuts,
                "cut_chain": cuts >= chain_min,
                "prior_actual": act,
                "prior_period": prior,
                "yoy": yoy,
                "trail": pts,
            }
        )
    fy = sorted(
        {r["period"] for r in rows if r["metric"] == "eps_diluted" and r["period"].endswith("FY")}
    )
    filed_fy = {
        r["fiscal_period"]
        for r in conn.execute(
            "SELECT fiscal_period FROM periods WHERE ticker=? AND period_type='FY'", (ticker,)
        )
    }
    open_fy = [p for p in fy if p not in filed_fy]
    fwd = []
    for p in open_fy[:2]:
        eps = next(r["mean"] for r in rows if r["metric"] == "eps_diluted" and r["period"] == p)
        fwd.append(
            {"period": p, "eps": eps, "pe": price / eps if price and eps and eps > 0 else None}
        )
    latest = snaps[-1].date if snaps else None
    age = (today - latest).days if latest else None
    return {
        "rows": rows,
        "forward_pe": fwd,
        "latest_snapshot": latest.isoformat() if latest else None,
        "age_days": age,
        "stale": age is not None and age > max_age,
        "max_age_days": max_age,
        "cut_chains": [f"{r['metric']} {r['period']}" for r in rows if r["cut_chain"]],
        "snapshots": len(snaps),
    }
