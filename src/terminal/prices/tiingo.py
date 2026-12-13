"""Tiingo end-of-day prices (free Starter plan: personal use only, no redistribution).

Needs TIINGO_API_KEY. Raw responses are cached on disk; `refresh=True` re-downloads and
keeps the previous copy. Sent as an Authorization header so the key never lands in a URL
or a log.

The free plan allows 50 requests an hour. One `Tiingo` object is one session: a refresh
downloads a ticker at most once per session (the SPY benchmark is shared by every company),
and after a 429 the session makes no more calls, since the limit lasts the hour.
"""

from __future__ import annotations

import json
import os
import shutil
import time
from collections.abc import Callable
from datetime import UTC, date, datetime
from pathlib import Path

import httpx

from terminal.prices.provider import Bar

BASE = "https://api.tiingo.com/tiingo/daily/{ticker}/prices"


RETRY_STATUS = (500, 502, 503, 504)


class PriceAccessError(RuntimeError):
    """`transient` is True for the hourly limit and server or network errors that outlast
    the retries: the stored prices stay as they were and a later run can fetch them."""

    def __init__(self, message: str, transient: bool = False):
        super().__init__(message)
        self.transient = transient


def api_key() -> str | None:
    k = os.environ.get("TIINGO_API_KEY", "").strip()
    return k or None


class Tiingo:
    name = "tiingo"

    def __init__(
        self,
        cache_dir: Path,
        key: str | None = None,
        transport: httpx.BaseTransport | None = None,
        max_retries: int = 3,
        sleep: Callable[[float], None] = time.sleep,
    ):
        self.cache_dir = cache_dir
        self.key = key if key is not None else api_key()
        self._transport = transport
        self.max_retries = max_retries
        self._sleep = sleep
        self.network_calls = 0
        self._downloaded: set[str] = set()  # tickers refreshed in this session
        self._limited: str | None = None  # the 429 message once the hourly limit is hit

    def _path(self, ticker: str) -> Path:
        return self.cache_dir / f"{ticker.upper()}.json"

    def daily(self, ticker: str, start: date, refresh: bool = False) -> list[Bar]:
        path = self._path(ticker)
        if path.is_file() and (not refresh or ticker.upper() in self._downloaded):
            return parse(json.loads(path.read_text()))
        if not self.key:
            raise PriceAccessError(
                "TIINGO_API_KEY is not set. Get a free key at tiingo.com and set it as an "
                "environment variable."
            )
        if self._limited:
            raise PriceAccessError(f"not called, {self._limited}", transient=True)
        r = self._get(ticker, start)
        self._downloaded.add(ticker.upper())
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.is_file():
            stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
            hist = path.parent / "history" / f"{path.stem}.{stamp}.json"
            hist.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, hist)
        path.write_bytes(r.content)
        return parse(r.json())

    def _get(self, ticker: str, start: date) -> httpx.Response:
        """One download, retried on server and network errors with 1, 2, 4 s waits. A 429
        is not retried: it means the hourly allocation is used up."""
        headers = {"Authorization": f"Token {self.key}", "Content-Type": "application/json"}
        last = ""
        with httpx.Client(transport=self._transport, headers=headers, timeout=60) as http:
            for attempt in range(self.max_retries):
                if attempt:
                    self._sleep(2 ** (attempt - 1))
                self.network_calls += 1
                try:
                    r = http.get(
                        BASE.format(ticker=ticker.lower()),
                        params={"startDate": start.isoformat(), "format": "json"},
                    )
                except httpx.TransportError as e:
                    last = f"{type(e).__name__}: {e}"
                    continue
                if r.status_code == 200:
                    return r
                last = f"Tiingo returned {r.status_code}: {r.text[:200]}"
                if r.status_code == 429:
                    self._limited = "Tiingo's hourly request limit was reached"
                    raise PriceAccessError(last, transient=True)
                if r.status_code not in RETRY_STATUS:
                    raise PriceAccessError(last)
        raise PriceAccessError(f"{last} (after {self.max_retries} tries)", transient=True)


def parse(rows: list[dict]) -> list[Bar]:
    return [
        Bar(
            date=date.fromisoformat(r["date"][:10]),
            open=r.get("open"),
            close=float(r["close"]),
            split_factor=float(r.get("splitFactor") or 1.0),
            div_cash=float(r.get("divCash") or 0.0),
            high=r.get("high"),
            low=r.get("low"),
            volume=r.get("volume"),
        )
        for r in rows
    ]
