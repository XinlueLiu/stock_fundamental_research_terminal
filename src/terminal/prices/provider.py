"""Price providers. A provider returns raw daily bars plus split and dividend events.
Split adjustment is done here. It uses the splits in company.yaml (sourced from 8-Ks) when
given, and the feed's own split events only as a fallback; the price_splits check compares
the two."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Protocol


@dataclass(frozen=True)
class Bar:
    date: date
    open: float | None
    close: float  # raw, as traded that day
    split_factor: float = 1.0  # >1 on a split's ex-date (10.0 for 10-for-1)
    div_cash: float = 0.0
    high: float | None = None  # raw, as traded that day
    low: float | None = None
    volume: float | None = None  # raw shares traded that day (old share basis before a split)


class PriceProvider(Protocol):
    name: str

    def daily(self, ticker: str, start: date, refresh: bool = False) -> list[Bar]: ...


def adjusted_closes(
    bars: list[Bar], splits: list[tuple[date, float]] | None = None
) -> list[tuple[date, float]]:
    """Split-adjusted closes on the current share basis: each close is divided by the
    product of split factors on later ex-dates. Dividends are not adjusted for."""
    if splits is not None:
        # (effective date, ratio): a close on or before the effective date is on the old
        # basis. The split trades on the new basis from the next session (the ex-date).
        out = []
        for b in bars:
            factor = 1.0
            for eff, ratio in splits:
                if b.date <= eff:
                    factor *= ratio
            out.append((b.date, b.close / factor))
        return sorted(out)
    out = []
    factor = 1.0
    for b in sorted(bars, key=lambda b: b.date, reverse=True):
        out.append((b.date, b.close / factor))
        if b.split_factor and b.split_factor != 1.0:
            factor *= b.split_factor  # bars before the ex-date are on the older basis
    return list(reversed(out))
