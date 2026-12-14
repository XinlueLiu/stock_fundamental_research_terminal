"""Translate a build in a foreign filing currency into US$ per ADR (decision 109).

A 20-F filer (TSMC) reports in its own currency (NT$) and per ordinary share, while its
price is in US$ per ADR. The build runs in the filing currency; this step translates every
value before it is written, so the rest of the terminal sees US$ and ADRs as for any
company:

- amounts over a quarter: divided by the average of the daily rate over that quarter;
- amounts at a date (balance sheet): divided by the rate on that date (or the last
  published day before it, at most a week earlier);
- a fiscal year's flows: the year as filed, at the rate that makes the translated quarters
  add up (translated quarters / quarters in the filing currency). If the filed quarters add
  to the filed year, this equals the sum of the translated quarters; if they don't, the
  quarter-sum check still sees the same gap, in US$. With a quarter missing: the year's
  average rate;
- per-share values: times the shares per ADR, then translated as amounts; share counts:
  divided by the shares per ADR (ADR equivalents). A fiscal year's filed EPS uses the same
  effective rate as the year's net income, so translated net income / translated shares
  still rebuilds it (the year's simple average rate does not when profit is weighted to
  quarters with a different rate: 2022 moved the NT$ about 15%);
- ratios (the tax rate): unchanged.

The rate is a FRED daily series in units of the filing currency per US$ (DEXTAUS for NT$,
the Federal Reserve's H.10 noon buying rates). Each translated value says which rate and
window it used. Nothing is filled: a period the series does not cover is blank.
"""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from dataclasses import dataclass, replace
from datetime import date, timedelta

from terminal.normalize.build import FY_FROM_QUARTERS, BuildResult, V
from terminal.normalize.concepts import ADDITIVE, INSTANT, UNITS

STALE = timedelta(days=7)  # a rate older than this does not stand for a date


@dataclass(frozen=True)
class Rates:
    series: str
    days: list[date]
    values: list[float]

    @classmethod
    def of(cls, series: str, rows: list[tuple[date, float]]) -> Rates:
        rows = sorted(rows)
        return cls(series, [d for d, _ in rows], [v for _, v in rows])

    def at(self, d: date) -> float | None:
        """The rate on `d`, or on the last published day before it within a week."""
        i = bisect_right(self.days, d)
        if i == 0 or d - self.days[i - 1] > STALE:
            return None
        return self.values[i - 1]

    def average(self, start: date, end: date) -> float | None:
        """Mean of the daily rates from `start` to `end`; None unless the series runs to
        within a week of both ends (a half-covered quarter is not averaged)."""
        lo, hi = bisect_left(self.days, start), bisect_right(self.days, end)
        if lo >= hi or self.days[lo] - start > STALE or end - self.days[hi - 1] > STALE:
            return None
        window = self.values[lo:hi]
        return sum(window) / len(window)


def translate(
    result: BuildResult, rates: Rates, currency: str, adr_ratio: float | None
) -> BuildResult:
    """A copy of `result` with every money, per-share and share-count value in US$ per
    ADR. Views (reported, clean, x:<id>) are translated the same way."""
    ratio = adr_ratio or 1.0
    t = _Translator(result, rates, currency, ratio)
    values = {}
    # Quarters and halves first: a fiscal year's flows are built from its translated parts.
    for key in sorted(result.values, key=lambda k: result.periods[k[1]].period_type == "FY"):
        values[key] = t.value(key, values)
    return replace(result, values=values)


class _Translator:
    def __init__(self, result: BuildResult, rates: Rates, currency: str, ratio: float):
        self.r, self.rates, self.cur, self.ratio = result, rates, currency, ratio
        self.qs_of = {fy.fiscal_period: self._parts(fy) for fy in result.years}

    def _parts(self, fy) -> list[str]:
        """The periods a fiscal year is built from: its two halves for a half-year filer
        (decision 215), else its quarters."""
        hs = [h.label for h in fy.halves() if h.label in self.r.periods]
        return hs if len(hs) == 2 else [q.label for q in fy.quarters()]

    def _whole(self, fp: str, qs: list) -> bool:
        """A whole year of parts: two halves for a half-year filer (decision 215), else
        four quarters."""
        parts = self.qs_of.get(fp, [])
        return len(qs) == (2 if parts and parts[0].endswith("H1") else 4)

    def value(self, key: tuple[str, str, str], done: dict) -> V:
        view, fp, metric = key
        v = self.r.values[key]
        unit = UNITS[metric]
        if v.value is None or unit == "pure":
            return v
        if unit == "shares":
            return self._scaled(v, 1 / self.ratio, f"/ {self.ratio:g} shares per ADR", None)
        p = self.r.periods[fp]
        per_ads = self.ratio if unit == "USD/shares" else 1.0
        if p.period_type == "FY":
            qs = [done.get((view, q, metric)) for q in self.qs_of.get(fp, [])]
            if metric in FY_FROM_QUARTERS:
                return _sum(qs, metric, self._whole(fp, qs))
            if (
                metric in ADDITIVE
                and self._whole(fp, qs)
                and all(q and q.value is not None for q in qs)
            ):
                return self._effective(v, key, qs)
            if metric == "eps_diluted":
                ni = (view, fp, "net_income")
                nq = [done.get((view, q, "net_income")) for q in self.qs_of.get(fp, [])]
                own = self.r.values.get(ni)
                if (
                    own
                    and own.value
                    and self._whole(fp, nq)
                    and all(q and q.value is not None for q in nq)
                ):
                    e = self._effective(own, ni, nq)
                    if e.value is not None:
                        factor = e.value / own.value * per_ads
                        note = (
                            f"x {per_ads:g} shares per ADR, {self.cur} -> US$ at net income's "
                            f"effective rate {per_ads / factor:.4f} (translated quarters / "
                            f"{self.cur} quarters)"
                        )
                        return self._scaled(v, factor, note, f"fx:{self.rates.series}:{fp}")
        if metric in INSTANT:
            rate, how = self.rates.at(p.end), f"on {p.end}"
        else:
            rate, how = self.rates.average(p.start, p.end), f"average {p.start}..{p.end}"
        if rate is None:
            return V.null(f"no {self.rates.series} rate for {how.split(' ', 1)[1]}")
        note = f"{self.cur} -> US$ at {rate:.4f} ({self.rates.series} {how})"
        if per_ads != 1.0:
            note = f"x {per_ads:g} shares per ADR, " + note
        ref = f"fx:{self.rates.series}:{p.start}..{p.end}"
        return self._scaled(v, per_ads / rate, note, ref)

    def _effective(self, v: V, key: tuple[str, str, str], qs: list[V]) -> V:
        view, fp, metric = key
        own = [self.r.values[(view, q, metric)].value for q in self.qs_of[fp]]
        if not sum(own):
            return V.null(f"quarters of {metric} add to zero in {self.cur}; no rate")
        factor = sum(q.value for q in qs) / sum(own)
        note = (
            f"{self.cur} -> US$ at the quarters' effective rate {1 / factor:.4f} "
            f"(translated quarters / {self.cur} quarters)"
        )
        return self._scaled(v, factor, note, f"fx:{self.rates.series}:{fp}")

    @staticmethod
    def _scaled(v: V, factor: float, note: str, ref: str | None) -> V:
        base = v.formula or v.concept or ""
        return V(
            v.value * factor,
            "derived",
            v.concept,
            f"{base} | {note}" if base else note,
            v.refs + ([ref] if ref else []),
            alt=v.alt * factor if v.alt is not None else None,
            alt_original_ok=v.alt_original_ok,
        )


def _sum(qs: list[V | None], metric: str, whole: bool) -> V:
    if not whole or any(q is None or q.value is None for q in qs):
        return V.null(f"a {'half' if len(qs) == 2 else 'quarter'} of {metric} is missing")
    return V(
        sum(q.value for q in qs),
        "derived",
        None,
        f"sum of the {'two translated halves' if len(qs) == 2 else 'four translated quarters'}",
        [r for q in qs for r in q.refs],
    )


def is_translated(formula: str | None) -> bool:
    """A value translated from a filed figure (for checks that look at filed values)."""
    return bool(formula) and " -> US$ at " in formula
