"""The nightly run must not end on a rate limit or a passing outage (run #15, 2026-12-12:
Tiingo's 51st call of the hour returned 429 and `update` stopped before SPGI; an SEC 502 on
one KKR document failed the archive step). Downloads retry, a provider-side failure is
`transient` (exit 75), and `update` keeps going and lists what it skipped."""

from __future__ import annotations

from datetime import date

import httpx
import pytest
from typer.testing import CliRunner

from terminal import pipeline
from terminal.cli import TRANSIENT_EXIT, app
from terminal.prices import tiingo
from terminal.sec.client import SecAccessError, SecClient
from tests.conftest import make_home

ROW = [{"date": "2026-12-11T00:00:00.000Z", "open": 1.0, "close": 2.0}]


def _tiingo(tmp_path, codes):
    """A Tiingo session whose responses come from `codes`, in order."""
    seen, it, sleeps = [], iter(codes), []

    def handler(req):
        seen.append(req.url.path)
        code = next(it)
        return httpx.Response(code, json=ROW if code == 200 else {"detail": "x"})

    t = tiingo.Tiingo(
        tmp_path, key="k", transport=httpx.MockTransport(handler), sleep=sleeps.append
    )
    return t, seen, sleeps


def test_tiingo_refreshes_each_ticker_once_per_session(tmp_path):
    """SPY is every company's beta benchmark: one download per run, not one per company."""
    t, seen, _ = _tiingo(tmp_path, [200, 200])
    for _ in range(3):
        t.daily("SPY", date(2016, 1, 1), refresh=True)
    t.daily("AAPL", date(2016, 1, 1), refresh=True)
    assert t.network_calls == 2 and len(seen) == 2


def test_tiingo_429_stops_the_session_without_retrying(tmp_path):
    t, seen, sleeps = _tiingo(tmp_path, [429])
    with pytest.raises(tiingo.PriceAccessError, match="429") as e:
        t.daily("SPGI", date(2016, 1, 1), refresh=True)
    assert e.value.transient and sleeps == []
    with pytest.raises(tiingo.PriceAccessError, match="hourly request limit") as e:
        t.daily("TSM", date(2016, 1, 1), refresh=True)  # not called: the limit lasts the hour
    assert e.value.transient and t.network_calls == 1 and len(seen) == 1


def test_tiingo_retries_server_errors_then_gives_up_as_transient(tmp_path):
    t, _, sleeps = _tiingo(tmp_path, [502, 200])
    assert t.daily("V", date(2016, 1, 1), refresh=True)[0].close == 2.0
    assert sleeps == [1]
    t, _, sleeps = _tiingo(tmp_path / "b", [503, 502, 500])
    with pytest.raises(tiingo.PriceAccessError, match="after 3 tries") as e:
        t.daily("V", date(2016, 1, 1), refresh=True)
    assert e.value.transient and sleeps == [1, 2]


def test_tiingo_bad_request_is_not_transient(tmp_path):
    t, _, sleeps = _tiingo(tmp_path, [404])
    with pytest.raises(tiingo.PriceAccessError, match="404") as e:
        t.daily("NOPE", date(2016, 1, 1), refresh=True)
    assert not e.value.transient and sleeps == []


def test_sec_502_after_every_try_is_transient(tmp_path, monkeypatch):
    from terminal.sec import client as client_mod

    sleeps = []
    monkeypatch.setattr(client_mod.time, "sleep", sleeps.append)
    c = SecClient(
        tmp_path, "T t@example.com", transport=httpx.MockTransport(lambda r: httpx.Response(502))
    )
    with pytest.raises(SecAccessError, match="after 5 tries") as e:
        c.get_bytes("https://www.sec.gov/x/R2.htm", "x.htm")
    assert e.value.transient and c.network_calls == 5
    assert sleeps == [1, 2, 4, 8]  # no wait after the last try
    c = SecClient(
        tmp_path, "T t@example.com", transport=httpx.MockTransport(lambda r: httpx.Response(404))
    )
    with pytest.raises(SecAccessError) as e:
        c.get_bytes("https://www.sec.gov/x/R3.htm", "y.htm")
    assert not e.value.transient


@pytest.fixture
def built_home(tmp_path, monkeypatch):
    make_home(tmp_path, scenario_market=True)
    monkeypatch.setenv("TERMINAL_HOME", str(tmp_path))
    monkeypatch.delenv("SEC_USER_AGENT", raising=False)
    r = CliRunner()
    for cmd in (["fetch", "NFLX"], ["build", "NFLX"]):
        assert r.invoke(app, cmd).exit_code == 0
    return tmp_path


class _LimitedTiingo:
    """Stands in for a Tiingo session that has hit the hourly limit."""

    name = "tiingo"
    network_calls = 0

    def __init__(self, *_a, **_k):
        pass

    def daily(self, ticker, start, refresh=False):
        raise tiingo.PriceAccessError("Tiingo returned 429: hourly allocation", transient=True)


def test_update_keeps_going_and_lists_what_it_skipped(built_home, monkeypatch):
    def sec_502(*_a, **_k):
        raise SecAccessError("GET R2.htm failed after 5 tries: 502", transient=True)

    def fred_down(*_a, **_k):
        raise httpx.ConnectError("FRED unreachable")

    monkeypatch.setattr(tiingo, "Tiingo", _LimitedTiingo)
    monkeypatch.setattr(pipeline, "treasury", fred_down)
    monkeypatch.setattr(pipeline, "filings", sec_502)
    monkeypatch.setattr(pipeline, "archive", sec_502)
    res = CliRunner().invoke(app, ["update"])
    assert res.exit_code == TRANSIENT_EXIT, res.output
    assert "NFLX run " in res.output  # the checks still ran after the skipped downloads
    for step in ("treasury", "NFLX prices", "NFLX filings", "NFLX archive"):
        assert f"skipped: {step} (download failed after retries" in res.output


def test_update_still_fails_on_a_hard_error(built_home, monkeypatch):
    """A request that is wrong (here: a 404) is not a passing outage: exit 1."""

    def sec_404(*_a, **_k):
        raise SecAccessError("GET x returned 404")

    monkeypatch.setattr(tiingo, "Tiingo", _LimitedTiingo)
    monkeypatch.setattr(pipeline, "treasury", lambda *a, **k: {"rows": 1, "last": (1, 4.9)})
    monkeypatch.setattr(pipeline, "filings", sec_404)
    monkeypatch.setattr(pipeline, "archive", sec_404)
    res = CliRunner().invoke(app, ["update"])
    assert res.exit_code == 1, res.output
    assert "failed: NFLX filings" in res.output and "skipped: NFLX prices" in res.output


def test_fx_rate_failure_keeps_the_filings_and_is_transient(tmp_path, monkeypatch):
    """Run #29, 2026-12-21: FRED answered GitHub's runners with 403 and `fetch` for the five
    foreign filers crashed (exit 1) after the SEC facts were stored."""
    from terminal.company import Company, CompanyConfig, ThesisFile
    from terminal.config import Paths
    from terminal.prices import treasury as tr
    from terminal.store import connect

    def fred_403(*_a, **_k):
        raise tr.TreasuryAccessError("FRED returned 403")

    monkeypatch.setattr(tr, "fetch_csv", fred_403)
    cfg = CompanyConfig(
        ticker="TSX", name="T", cik=None, fiscal_year_end="12-31", coverage_start="2024Q1",
        currency="TWD", taxonomy="ifrs-full", fx_series="DEXTAUS",
    )  # fmt: skip
    company = Company(config=cfg, adjustments=[], manual_kpis=[], thesis=ThesisFile())
    ctx = pipeline.Context(Paths(tmp_path), company, connect(tmp_path / "t.db"))
    out = pipeline.fetch(ctx, refresh=True)
    assert out["fx_error"] == "DEXTAUS: FRED returned 403" and "fx" not in out

    def boom(*_a, **_k):
        raise ValueError("not a download error")

    monkeypatch.setattr(tr, "fetch_csv", boom)
    with pytest.raises(ValueError):
        pipeline.fetch(ctx, refresh=True)


def test_fetch_exits_transient_on_an_fx_failure(built_home, monkeypatch):
    r = {"seen": 1, "new": 0, "total": 1, "network_calls": 1, "cache_hits": 0}
    monkeypatch.setattr(pipeline, "fetch", lambda *_a, **_k: r | {"fx_error": "DEXTAUS: 403"})
    res = CliRunner().invoke(app, ["fetch", "NFLX"])
    assert res.exit_code == TRANSIENT_EXIT, res.output
    assert "NFLX: 1 facts seen" in res.output and "exchange rate DEXTAUS: 403" in res.output
    monkeypatch.setattr(pipeline, "fetch", lambda *_a, **_k: r)
    assert CliRunner().invoke(app, ["fetch", "NFLX"]).exit_code == 0


def test_price_calls_are_counted_per_company_in_a_shared_session(tmp_path, monkeypatch):
    """The Dec 13 rerun printed a running total (2, 3, ... 30) because `update` shares one
    session; each company's line counts its own calls."""
    make_home(tmp_path)
    monkeypatch.setenv("TERMINAL_HOME", str(tmp_path))
    t, _, _ = _tiingo(tmp_path / "px", [200, 200])
    ctx = pipeline.open_context(pipeline.Paths(tmp_path), "NFLX")
    assert pipeline.prices(ctx, refresh=True, provider=t)["network_calls"] == 2  # NFLX, SPY
    assert pipeline.prices(ctx, refresh=True, provider=t)["network_calls"] == 0  # same run


def test_prices_reach_back_eleven_years_whatever_the_fundamentals_start(tmp_path, monkeypatch):
    """Price depth is fixed (decision 256): every company's Price card can show a 10Y CAGR,
    not only those whose fundamentals start early (CEG 2023, CNSWF 2024)."""
    make_home(tmp_path)
    monkeypatch.setenv("TERMINAL_HOME", str(tmp_path))
    monkeypatch.setenv("TERMINAL_TODAY", "2026-01-02")
    asked = []

    class Recording:
        name = "tiingo"

        def daily(self, ticker, start, refresh=False):
            asked.append((ticker, start))
            return []

    ctx = pipeline.open_context(pipeline.Paths(tmp_path), "NFLX")
    pipeline.prices(ctx, provider=Recording())
    # 2026-01-02 needs a close on or before 2016-01-02 for its 10Y CAGR: Jan 1, 2015 covers it.
    assert asked == [("NFLX", date(2015, 1, 1)), ("SPY", date(2015, 1, 1))]
    # Not read from history_start (NFLX's is 2015): the window moves with today.
    monkeypatch.setenv("TERMINAL_TODAY", "2030-06-01")
    asked.clear()
    pipeline.prices(ctx, provider=Recording())
    assert asked[0] == ("NFLX", date(2019, 1, 1))
