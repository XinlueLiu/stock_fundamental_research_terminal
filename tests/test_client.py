from __future__ import annotations

import httpx
import pytest

from terminal.sec import client as client_mod
from terminal.sec.client import RateLimiter, SecAccessError, SecClient


def test_cache_then_no_network(tmp_path):
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"ok": 1})

    c = SecClient(tmp_path, "Test Person test@example.com", transport=httpx.MockTransport(handler))
    assert c.get_json("https://data.sec.gov/x", "x.json") == {"ok": 1}
    assert c.get_json("https://data.sec.gov/x", "x.json") == {"ok": 1}
    assert c.network_calls == 1 and c.cache_hits == 1
    assert seen[0].headers["User-Agent"] == "Test Person test@example.com"


def test_refresh_keeps_history(tmp_path):
    n = iter(range(10))
    c = SecClient(
        tmp_path,
        "T t@example.com",
        transport=httpx.MockTransport(lambda r: httpx.Response(200, json={"n": next(n)})),
    )
    c.get_json("https://data.sec.gov/x", "a/x.json")
    assert c.get_json("https://data.sec.gov/x", "a/x.json", refresh=True) == {"n": 1}
    assert len(list((tmp_path / "a" / "history").iterdir())) == 1


def test_user_agent_required(tmp_path):
    c = SecClient(tmp_path, None)
    with pytest.raises(SecAccessError, match="SEC_USER_AGENT"):
        c.get_json("https://data.sec.gov/x", "x.json")


def test_rate_limit_spacing():
    t = [0.0]
    sleeps = []

    def sleep(s):
        sleeps.append(s)
        t[0] += s

    rl = RateLimiter(10, clock=lambda: t[0], sleep=sleep)
    for _ in range(5):
        rl.wait()
    assert sleeps == pytest.approx([0.1] * 4)


def test_rate_limit_capped():
    with pytest.raises(ValueError):
        SecClient(None, "x", max_rps=11)


def test_retry_on_429(tmp_path, monkeypatch):
    monkeypatch.setattr(client_mod.time, "sleep", lambda s: None)
    codes = iter([429, 200])
    c = SecClient(
        tmp_path,
        "T t@example.com",
        transport=httpx.MockTransport(lambda r: httpx.Response(next(codes), json={})),
    )
    c.get_json("https://data.sec.gov/x", "x.json")
    assert c.network_calls == 2


def test_hard_error_not_retried(tmp_path):
    c = SecClient(
        tmp_path, "T t@example.com", transport=httpx.MockTransport(lambda r: httpx.Response(404))
    )
    with pytest.raises(SecAccessError, match="404"):
        c.get_json("https://data.sec.gov/x", "x.json")
    assert c.network_calls == 1
