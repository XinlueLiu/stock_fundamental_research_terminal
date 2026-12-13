"""SEC EDGAR client with fair-access rules built in.

- User-Agent comes from SEC_USER_AGENT ("Name email"); requests are refused without it.
- At most `max_rps` requests a second (SEC's limit is 10).
- Every raw response is cached on disk. A cached response is served without a network
  call unless `refresh=True`. A refresh keeps the previous copy under `history/`.
"""

from __future__ import annotations

import json
import shutil
import threading
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import httpx

RETRY_STATUS = (429, 500, 502, 503, 504)


class SecAccessError(RuntimeError):
    """`transient` is True when SEC kept answering 429 or 5xx (or the network failed) for
    every try: nothing was wrong with the request, so a later run can fetch it."""

    def __init__(self, message: str, transient: bool = False):
        super().__init__(message)
        self.transient = transient


class RateLimiter:
    def __init__(
        self,
        max_per_second: float,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
    ):
        self.min_interval = 1.0 / max_per_second
        self._clock = clock
        self._sleep = sleep
        self._next = 0.0
        self._lock = threading.Lock()

    def wait(self) -> None:
        with self._lock:
            now = self._clock()
            if now < self._next:
                self._sleep(self._next - now)
                now = self._next
            self._next = now + self.min_interval


class SecClient:
    def __init__(
        self,
        cache_dir: Path,
        user_agent: str | None,
        max_rps: float = 10.0,
        transport: httpx.BaseTransport | None = None,
        max_retries: int = 5,
    ):
        if max_rps > 10:
            raise ValueError("SEC fair access allows at most 10 requests a second")
        self.cache_dir = cache_dir
        self.user_agent = user_agent
        self.limiter = RateLimiter(max_rps)
        self.max_retries = max_retries
        self._transport = transport
        self.network_calls = 0
        self.cache_hits = 0

    def _path(self, cache_key: str) -> Path:
        return self.cache_dir / cache_key

    def is_cached(self, cache_key: str) -> bool:
        return self._path(cache_key).is_file()

    def get_bytes(self, url: str, cache_key: str, refresh: bool = False) -> bytes:
        path = self._path(cache_key)
        if path.is_file() and not refresh:
            self.cache_hits += 1
            return path.read_bytes()
        body = self._fetch(url)
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.is_file():
            stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
            hist = path.parent / "history" / f"{path.stem}.{stamp}{path.suffix}"
            hist.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, hist)
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_bytes(body)
        tmp.replace(path)
        meta = {"url": url, "fetched_at": datetime.now(UTC).isoformat(), "bytes": len(body)}
        path.with_suffix(path.suffix + ".meta.json").write_text(json.dumps(meta, indent=2))
        return body

    def get_json(self, url: str, cache_key: str, refresh: bool = False) -> dict:
        return json.loads(self.get_bytes(url, cache_key, refresh))

    def _fetch(self, url: str) -> bytes:
        if not self.user_agent:
            raise SecAccessError(
                "SEC_USER_AGENT is not set. SEC requires a User-Agent naming you, "
                'e.g. SEC_USER_AGENT="Jane Doe jane@example.com".'
            )
        headers = {"User-Agent": self.user_agent, "Accept-Encoding": "gzip, deflate"}
        last: Exception | None = None
        with httpx.Client(transport=self._transport, headers=headers, timeout=60.0) as http:
            for attempt in range(self.max_retries):
                if attempt:
                    time.sleep(2 ** (attempt - 1))  # 1, 2, 4, 8 s: a 502 usually clears
                self.limiter.wait()
                self.network_calls += 1
                try:
                    r = http.get(url)
                except httpx.TransportError as e:
                    last = e
                else:
                    if r.status_code == 200:
                        return r.content
                    if r.status_code not in RETRY_STATUS:
                        raise SecAccessError(f"GET {url} returned {r.status_code}")
                    last = SecAccessError(f"GET {url} returned {r.status_code}")
        raise SecAccessError(
            f"GET {url} failed after {self.max_retries} tries: {last}", transient=True
        )
