"""Tiingo end-of-day prices (free Starter plan: personal use only, no redistribution).

Needs TIINGO_API_KEY. Raw responses are cached on disk; `refresh=True` re-downloads and
keeps the previous copy. Sent as an Authorization header so the key never lands in a URL
or a log.
"""

from __future__ import annotations

import json
import os
import shutil
from datetime import UTC, date, datetime
from pathlib import Path

import httpx

from terminal.prices.provider import Bar

BASE = "https://api.tiingo.com/tiingo/daily/{ticker}/prices"


class PriceAccessError(RuntimeError):
    pass


def api_key() -> str | None:
    k = os.environ.get("TIINGO_API_KEY", "").strip()
    return k or None


class Tiingo:
    name = "tiingo"

    def __init__(
        self, cache_dir: Path, key: str | None = None, transport: httpx.BaseTransport | None = None
    ):
        self.cache_dir = cache_dir
        self.key = key if key is not None else api_key()
        self._transport = transport
        self.network_calls = 0

    def _path(self, ticker: str) -> Path:
        return self.cache_dir / f"{ticker.upper()}.json"

    def daily(self, ticker: str, start: date, refresh: bool = False) -> list[Bar]:
        path = self._path(ticker)
        if path.is_file() and not refresh:
            return parse(json.loads(path.read_text()))
        if not self.key:
            raise PriceAccessError(
                "TIINGO_API_KEY is not set. Get a free key at tiingo.com and set it as an "
                "environment variable."
            )
        headers = {"Authorization": f"Token {self.key}", "Content-Type": "application/json"}
        with httpx.Client(transport=self._transport, headers=headers, timeout=60) as http:
            self.network_calls += 1
            r = http.get(
                BASE.format(ticker=ticker.lower()),
                params={"startDate": start.isoformat(), "format": "json"},
            )
        if r.status_code != 200:
            raise PriceAccessError(f"Tiingo returned {r.status_code}: {r.text[:200]}")
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.is_file():
            stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
            hist = path.parent / "history" / f"{path.stem}.{stamp}.json"
            hist.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, hist)
        path.write_bytes(r.content)
        return parse(r.json())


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
