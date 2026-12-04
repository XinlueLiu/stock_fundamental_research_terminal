"""Phase 2: growth rates, prices, Treasury, valuation and the dashboard.

Prices here are synthetic and exist only inside these tests: they exercise the code paths
(split adjustment, point-in-time multiples, ranges), never a real-world number.
"""

from __future__ import annotations

import sqlite3
from datetime import date, timedelta

import httpx
import pytest

from terminal import pipeline
from terminal.checks import market
from terminal.metrics import growth, valuation
from terminal.prices import tiingo, treasury
from terminal.prices.provider import Bar, adjusted_closes
from terminal.prices.store import save_prices, save_treasury
from terminal.store import connect
from tests.conftest import make_home


# ---- growth -----------------------------------------------------------------------------
def test_yoy_lags_and_bases():
    q = [100, 110, 120, 130, 120, None, 60, -10, 50]
    g = growth.yoy(q, "quarterly")
    assert g[:4] == [None] * 4
    assert g[4] == pytest.approx(0.2)
    assert g[5] is None  # missing value
    assert g[6] == pytest.approx(-0.5)
    assert g[8] == pytest.approx(50 / 120 - 1)
    assert growth.yoy([-5, 10], "annual") == [None, None]
    assert growth.yoy([10, 15], "annual")[1] == pytest.approx(0.5)


def test_cagr():
    assert growth.cagr(100, 200, 5) == pytest.approx(2**0.2 - 1)
    assert growth.cagr(-1, 200, 5) is None


def test_range_starts():
    last = date(2026, 12, 3)
    dates = [date(2026, 12, 1), date(2026, 12, 2), last]
    assert growth.range_start(last, "1D", dates) == date(2026, 12, 2)
    assert growth.range_start(last, "1W") == date(2026, 11, 26)
    assert growth.range_start(last, "1M") == date(2026, 11, 3)
    assert growth.range_start(last, "6M") == date(2026, 6, 3)
    assert growth.range_start(last, "YTD") == date(2025, 12, 31)
    assert growth.range_start(last, "1Y") == date(2025, 12, 3)
    assert growth.range_start(last, "10Y") == date(2016, 12, 3)
    assert growth.range_start(date(2024, 3, 31), "1M") == date(2024, 2, 29)


def test_range_change_uses_close_before_range():
    pts = [(date(2026, 1, 1) + timedelta(days=i), 100 + i) for i in range(10)]
    r = growth.range_change(pts, "1D")
    assert r["change"] == pytest.approx(109 / 108 - 1)
    r = growth.range_change(pts, "1W")
    assert r["start"] == date(2026, 1, 3)


# ---- prices -----------------------------------------------------------------------------
def test_adjusted_closes_split():
    bars = [
        Bar(date(2025, 11, 13), 1000, 1000),
        Bar(date(2025, 11, 14), 1010, 1010),
        Bar(date(2025, 11, 17), 101, 102, split_factor=10.0),
    ]
    adj = dict(adjusted_closes(bars))
    assert adj[date(2025, 11, 13)] == 100
    assert adj[date(2025, 11, 14)] == 101
    assert adj[date(2025, 11, 17)] == 102


def test_tiingo_header_cache_and_key(tmp_path):
    seen = []

    def handler(req: httpx.Request):
        seen.append(req)
        return httpx.Response(
            200,
            json=[
                {
                    "date": "2026-12-02T00:00:00.000Z",
                    "open": 1.0,
                    "close": 2.0,
                    "splitFactor": 1.0,
                    "divCash": 0.0,
                }
            ],
        )

    t = tiingo.Tiingo(tmp_path, key="k123", transport=httpx.MockTransport(handler))
    bars = t.daily("NFLX", date(2015, 1, 1))
    assert bars == [Bar(date(2026, 12, 2), 1.0, 2.0, 1.0, 0.0)]
    assert seen[0].headers["Authorization"] == "Token k123"
    assert "k123" not in str(seen[0].url)
    t.daily("NFLX", date(2015, 1, 1))
    assert t.network_calls == 1
    with pytest.raises(tiingo.PriceAccessError, match="TIINGO_API_KEY"):
        tiingo.Tiingo(tmp_path / "empty", key="").daily("NFLX", date(2015, 1, 1))


def test_treasury_parse_and_fetch(tmp_path):
    text = "observation_date,DGS10\n2026-11-26,4.9\n2026-11-27,.\n2026-11-30,4.93\n"
    assert treasury.parse(text) == [(date(2026, 11, 26), 4.9), (date(2026, 11, 30), 4.93)]
    t = httpx.MockTransport(lambda r: httpx.Response(200, text=text))
    _, net = treasury.fetch_csv(tmp_path, transport=t)
    _, net2 = treasury.fetch_csv(tmp_path, transport=t)
    assert (net, net2) == (True, False)


# ---- synthetic NFLX market data -----------------------------------------------------------
def synthetic_bars() -> list[Bar]:
    bars, d, px = [], date(2015, 1, 2), 350.0
    while d <= date(2026, 12, 3):
        if d.weekday() < 5:
            sf = 1.0
            if d == date(2015, 7, 15):
                px, sf = px / 7, 7.0
            if d == date(2025, 11, 17):
                px, sf = px / 10, 10.0
            bars.append(Bar(d, px, px, sf))
        d += timedelta(days=1)
    return bars


@pytest.fixture(scope="module")
def market_home(tmp_path_factory):
    paths = make_home(tmp_path_factory.mktemp("mkt"))
    ctx = pipeline.open_context(paths, "NFLX")
    pipeline.fetch(ctx)
    pipeline.build(ctx)
    save_prices(ctx.conn, "NFLX", synthetic_bars(), "synthetic-test")
    save_treasury(
        ctx.conn, "DGS10", [(date(2015, 1, 2), 2.0), (date(2026, 12, 2), 5.0)], "synthetic-test"
    )
    pipeline.check(ctx)
    return paths, ctx


def test_price_split_checks(market_home):
    _, ctx = market_home
    res = market.price_checks(ctx.conn, ctx.company, today=date(2026, 12, 4))
    splits = [r for r in res if r.check == "price_splits"]
    assert [(r.period, r.status) for r in splits] == [
        ("2015-07-14", "pass"),
        ("2025-11-14", "pass"),
    ]
    assert all(r.status != "fail" for r in res)


def test_price_check_catches_unrecorded_split(tmp_path):
    conn = connect(tmp_path / "t.db")
    from tests.test_normalize import company

    bars = [
        Bar(date(2024, 1, 2), 100, 100),
        Bar(date(2024, 1, 3), 50, 50, split_factor=2.0),
        Bar(date(2024, 1, 4), 20, 20),
    ]
    save_prices(conn, "TST", bars, "t")
    c = company()  # 2-for-1 effective 2024-08-01, no feed event near it
    res = market.price_checks(conn, c, today=date(2024, 1, 5))
    statuses = {(r.check, r.status) for r in res}
    assert ("price_splits", "fail") in statuses  # feed split not in yaml + yaml split absent
    assert ("price_continuity", "flag") in statuses  # 50 -> 20 in one day


def test_point_in_time_basis(market_home):
    _, ctx = market_home
    before = valuation.snapshot(ctx.conn, "NFLX", on=date(2026, 10, 20))
    after = valuation.snapshot(ctx.conn, "NFLX", on=date(2026, 10, 21))
    assert before["basis_quarter"] == "2026Q2"
    assert after["basis_quarter"] == "2026Q3"


def test_multiples_math():
    b = {
        "shares_outstanding": 100.0,
        "total_debt": 50.0,
        "cash": 20.0,
        "ttm_eps_diluted": 2.0,
        "ttm_revenue": 400.0,
        "ttm_ebitda": 100.0,
        "stockholders_equity": 250.0,
        "ttm_fcf": 80.0,
        "ttm_fcf_ex_sbc": 60.0,
        "ttm_sbc": 20.0,
        "ttm_net_income": 200.0,
        "ttm_operating_income": 220.0,
    }
    m = valuation.multiples(10.0, b, 4.0)
    assert m["market_cap"] == 1000 and m["enterprise_value"] == 1030
    assert m["pe_ttm"] == 5 and m["ps_ttm"] == 2.5 and m["ev_ebitda_ttm"] == 10.3
    assert m["pb"] == 4 and m["fcf_yield"] == 0.08 and m["sbc_adj_fcf_yield"] == 0.06
    assert m["sbc_pct_fcf"] == 0.25 and m["treasury_10y"] == 0.04
    assert m["sbc_adj_fcf_yield_minus_10y"] == pytest.approx(0.02)
    assert valuation.multiples(10.0, {**b, "ttm_eps_diluted": -1.0}, None)["pe_ttm"] is None


def test_phase2_gate_qualtrim_reconciliation(nflx):
    """Gate: Qualtrim's method reproduces $2.64; the clean figure is about $1.96."""
    r = valuation.qualtrim_reconciliation(nflx["ctx"].conn, "NFLX")
    assert r[("reported", "b")][0] == "2026Q3"
    assert round(r[("reported", "b")][1], 2) == 2.64
    assert round(r[("clean", "b")][1], 2) == 1.96
    assert round(r[("reported", "a")][1], 4) == 2.5375
    assert round(r[("clean", "a")][1], 4) == 1.8861


# ---- schema migration ------------------------------------------------------------------
def test_old_prices_table_is_replaced(tmp_path):
    db = tmp_path / "t.db"
    connect(db).close()
    raw = sqlite3.connect(db)  # make it look like a Phase 1 database
    raw.execute("DROP TABLE prices")
    raw.execute("CREATE TABLE prices (ticker TEXT, date TEXT, close REAL, source TEXT)")
    raw.execute("""INSERT INTO facts (ticker, taxonomy, concept, unit, "end", value,
                   accession, filed) VALUES ('KEEP','t','c','u','2020-01-01',1,'a','2020')""")
    raw.commit()
    raw.close()
    conn = connect(db)
    cols = [r[1] for r in conn.execute("PRAGMA table_info(prices)")]
    assert "split_factor" in cols
    assert conn.execute("SELECT ticker FROM facts").fetchone()[0] == "KEEP"


# ---- dashboard --------------------------------------------------------------------------
def test_dashboard_renders_every_view_and_range(market_home, monkeypatch):
    from pathlib import Path

    from streamlit.testing.v1 import AppTest

    import terminal

    paths, _ = market_home
    monkeypatch.setenv("TERMINAL_HOME", str(paths.root))
    app = str(Path(terminal.__file__).parent / "dashboard" / "app.py")
    at = AppTest.from_file(app, default_timeout=120).run()
    assert not at.exception
    assert "Checks pass" in at.success[0].value
    for view in ("Quarterly", "TTM", "Annual"):
        at.sidebar.radio[0].set_value(view).run()
        assert not at.exception, view
    at.sidebar.radio[1].set_value("Clean").run()
    assert not at.exception
    for rng in growth.RANGES:
        at.segmented_control[0].set_value(rng).run()
        assert not at.exception, rng
        assert any(m.label.startswith("Close") for m in at.metric)


def test_unbuilt_database_fails_clearly(tmp_path, monkeypatch):
    """Prices loaded but no fetch/build: check says what to run, the dashboard does not
    crash."""
    from pathlib import Path

    from streamlit.testing.v1 import AppTest
    from typer.testing import CliRunner

    import terminal
    from terminal.cli import app as cli

    paths = make_home(tmp_path)
    monkeypatch.setenv("TERMINAL_HOME", str(paths.root))
    res = CliRunner().invoke(cli, ["check", "NFLX"])
    assert res.exit_code == 2 and "terminal run NFLX" in res.output
    at = AppTest.from_file(
        str(Path(terminal.__file__).parent / "dashboard" / "app.py"), default_timeout=60
    ).run()
    assert not at.exception
    assert "terminal run NFLX" in at.warning[0].value


def _split_rows(tmp_path, bars):
    from tests.test_normalize import company

    conn = connect(tmp_path / "s.db")
    save_prices(conn, "TST", bars, "t")
    c = company()  # 2-for-1 effective 2024-08-01 (a Thursday); ex-date is Friday 2024-08-02
    res = market.price_checks(conn, c, today=bars[-1].date)
    return [r for r in res if r.check == "price_splits"]


def _days(start, n, events):
    return [
        Bar(start + timedelta(days=i), 10, 10, events.get(start + timedelta(days=i), 1.0))
        for i in range(n)
    ]


def test_split_on_ex_date_passes(tmp_path):
    rows = _split_rows(tmp_path, _days(date(2024, 7, 29), 10, {date(2024, 8, 2): 2.0}))
    assert [(r.period, r.status) for r in rows] == [("2024-08-01", "pass")]


def test_duplicate_feed_split_is_flagged_not_failed(tmp_path):
    ev = {date(2024, 8, 2): 2.0, date(2024, 8, 5): 2.0}
    rows = _split_rows(tmp_path, _days(date(2024, 7, 29), 10, ev))
    assert [(r.period, r.status) for r in rows] == [("2024-08-01", "flag")]
    assert "2024-08-05 x2" in rows[0].detail


def test_feed_split_on_wrong_day_fails_with_dates(tmp_path):
    rows = _split_rows(tmp_path, _days(date(2024, 7, 29), 10, {date(2024, 8, 5): 2.0}))
    assert [(r.period, r.status) for r in rows] == [("2024-08-01", "fail")]
    assert "2024-08-05 x2" in rows[0].detail and "2024-08-02" in rows[0].detail


def test_adjustment_uses_company_splits_not_feed():
    bars = [
        Bar(date(2025, 11, 14), 1010, 1010),
        Bar(date(2025, 11, 17), 101, 102, split_factor=10.0),
        Bar(date(2025, 11, 18), 103, 103, split_factor=10.0),  # bogus repeat in the feed
    ]
    adj = dict(adjusted_closes(bars, [(date(2025, 11, 14), 10.0)]))
    assert adj[date(2025, 11, 14)] == 101
    assert adj[date(2025, 11, 17)] == 102


def test_formatting_negatives_and_negative_base():
    import pandas as pd

    from terminal.dashboard import data as D

    assert D.fmt_money(-6.94e9) == "-$6.94B"
    df = pd.DataFrame(
        {
            "period": ["2022Q1", "2023Q1"],
            "end": pd.to_datetime(["2022-03-31", "2023-03-31"]),
            "value": [-100e6, 200e6],
            "yoy": [None, None],
        }
    )
    g = D.range_growth(df, "quarterly")
    assert g["change"] is None and "negative or zero base" in g["reason"]


def test_feed_split_ratio_float_noise_passes(tmp_path):
    rows = _split_rows(tmp_path, _days(date(2024, 7, 29), 10, {date(2024, 8, 2): 2.00001}))
    assert [(r.period, r.status) for r in rows] == [("2024-08-01", "pass")]
    rows = _split_rows(tmp_path, _days(date(2024, 7, 29), 10, {date(2024, 8, 2): 2.01}))
    assert [(r.period, r.status) for r in rows] == [("2024-08-01", "fail")]
