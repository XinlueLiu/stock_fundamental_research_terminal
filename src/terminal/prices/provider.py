"""Price providers. A provider returns raw daily bars plus split and dividend events;
split adjustment is done here, from those events, so it stays testable."""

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


class PriceProvider(Protocol):
    name: str

    def daily(self, ticker: str, start: date, refresh: bool = False) -> list[Bar]: ...


def adjusted_closes(bars: list[Bar]) -> list[tuple[date, float]]:
    """Split-adjusted closes on the current share basis: each close is divided by the
    product of split factors on later ex-dates. Dividends are not adjusted for."""
    out = []
    factor = 1.0
    for b in sorted(bars, key=lambda b: b.date, reverse=True):
        out.append((b.date, b.close / factor))
        if b.split_factor and b.split_factor != 1.0:
            factor *= b.split_factor  # bars before the ex-date are on the older basis
    return list(reversed(out))
