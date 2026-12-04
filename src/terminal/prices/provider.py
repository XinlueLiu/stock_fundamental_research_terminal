"""Pluggable daily-close provider (Phase 2). Store the raw close plus split events; never
adjusted closes from a vendor, so split handling stays ours and testable."""

from __future__ import annotations

from datetime import date
from typing import Protocol


class DailyClose(Protocol):
    date: date
    close: float


class PriceProvider(Protocol):
    name: str

    def closes(self, ticker: str, start: date, end: date) -> list[DailyClose]: ...

    def splits(self, ticker: str) -> list[tuple[date, float]]: ...
