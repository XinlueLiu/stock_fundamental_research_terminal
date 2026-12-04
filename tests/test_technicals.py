"""Technical map (framework 7.3) and the MarketWatch price cross-check.

Prices here are synthetic and exist only inside these tests: they exercise the formulas,
never a real-world number.
"""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from terminal.checks import market
from terminal.metrics import technicals as tech
from terminal.prices.provider import Bar
from terminal.prices.store import load_bars, save_prices
from terminal.store import connect
from tests.test_phase2 import market_home  # noqa: F401  (shared fixture)

D0 = date(2026, 1, 5)


def rows(closes, spread=1.0, vol=1000.0):
    return [
        tech.Row(D0 + timedelta(days=i), c, c + spread, c - spread, c, vol)
        for i, c in enumerate(closes)
    ]


# ---- indicators ---------------------------------------------------------------------------
def test_sma_and_ema():
    assert tech.sma([1, 2, 3, 4], 2) == [None, 1.5, 2.5, 3.5]
    e = tech.ema([2, 4, 6, 8], 3)
    assert e[:2] == [None, None] and e[2] == 4  # seeded with the SMA of the first 3
    assert e[3] == pytest.approx(0.5 * 8 + 0.5 * 4)  # alpha = 2 / (3 + 1)
    assert tech.ema([None, None, 1, 1, 1], 2)[3] == 1


def test_rsi_wilder():
    up = [float(i) for i in range(30)]
    assert tech.rsi(up, 14)[14] == 100.0 and tech.rsi(up, 14)[13] is None
    zig = [10.0 + (i % 2) for i in range(40)]  # equal gains and losses
    r = tech.rsi(zig, 14)
    assert 50 < r[-1] < 55 and 45 < r[-2] < 50  # just above 50 after an up day, below after a down
    # hand-computed: 3 periods, gains 1,0,2 losses 0,1,0 -> 1 / (1/3) -> RS 3 -> 75
    assert tech.rsi([10, 11, 10, 12], 3)[3] == pytest.approx(75)


def test_macd_flat_is_zero_and_atr_constant_range():
    line, sig, hist = tech.macd([50.0] * 60)
    assert line[-1] == pytest.approx(0) and sig[-1] == pytest.approx(0) and hist[-1] == 0
    a = tech.atr(rows([100.0] * 30, spread=2.0), 14)
    assert a[13] is None and a[14] == pytest.approx(4.0) and a[-1] == pytest.approx(4.0)


def test_adjusted_ohlcv_divides_prices_multiplies_volume():
    bars = [
        Bar(date(2025, 11, 14), 1000, 1010, 1.0, 0.0, 1020, 990, 5_000),
        Bar(date(2025, 11, 17), 101, 102, 10.0, 0.0, 103, 100, 60_000),
    ]
    a, b = tech.adjusted_ohlcv(bars, [(date(2025, 11, 14), 10.0)])
    assert (a.open, a.high, a.low, a.close, a.volume) == (100, 102, 99, 101, 50_000)
    assert (b.close, b.volume) == (102, 60_000)


# ---- gaps, levels, profile -------------------------------------------------------------------
def test_gaps_and_fill():
    rs = rows([100, 100, 110, 111, 108, 98, 97, 96], spread=1.0)
    # 100 -> 110: low 109 > prior high 101, 8% of 100; filled when a low gets back to 101
    # 108 -> 98: high 99 < prior low 107, gap down 7.4%; never filled afterwards
    g = tech.gaps(rs, 0.02)
    assert [(x["kind"], x["date"]) for x in g] == [("up", rs[2].date), ("down", rs[5].date)]
    assert g[0]["size"] == pytest.approx(8 / 100) and g[0]["filled"] == rs[5].date
    assert g[1]["filled"] is None
    assert tech.gaps(rs, 0.09) == []


def test_levels_cluster_swing_lows_and_mark_volume_nodes():
    closes = [20, 15, 10, 15, 20, 25, 20, 15, 10.2, 15, 20, 25, 30, 28]
    rs = rows(closes, spread=0.5)
    prof = tech.volume_profile(rs, 10)
    lv = tech.levels(rs, 2, tol=0.5, each_side=4, profile=prof)
    # swing lows 9.5 and 9.7 cluster into one level; swing high 25.5 is its own level
    assert [(round(x["price"], 2), x["touches"], x["kind"]) for x in lv] == [
        (25.5, 1, "support"),  # below the last close 28, so support (old resistance)
        (9.6, 2, "support"),
    ]


def test_volume_profile_point_of_control():
    rs = [
        tech.Row(D0 + timedelta(days=i), c, c + 0.1, c - 0.1, c, v)
        for i, (c, v) in enumerate([(10, 100), (21, 5000), (30, 100), (21, 4000)])
    ]
    p = tech.volume_profile(rs, 4)
    assert p["poc"]["low"] <= 21 <= p["poc"]["high"]
    total = sum(b["volume"] for b in p["bins"])
    assert total == 9200


# ---- drawdowns and earnings -----------------------------------------------------------------
def test_drawdowns_episodes():
    rs = rows([100, 80, 90, 110, 55, 60])
    dd = tech.drawdowns(rs, 5)
    assert [round(x["depth"], 3) for x in dd] == [-0.5, -0.2]
    assert dd[0]["recovered"] is None and dd[1]["recovered"] == rs[3].date


def test_earnings_reaction_window_and_recovery():
    rs = rows([100, 100, 90, 92, 95, 101, 102])
    rel = rs[1].date  # filed on day 1 (after the close): reaction is day 0 close -> day 2
    (e,) = tech.earnings_reactions(rs, [rel], follow=2, recovery=10)
    assert e["move"] == pytest.approx(-0.10) and e["post_date"] == rs[2].date
    assert e["follow"] == pytest.approx(95 / 90 - 1)
    assert e["recovered"] == rs[5].date


# ---- buy zone --------------------------------------------------------------------------------
def _valuation(as_of="2026-11-10"):
    return {
        "as_of": as_of,
        "horizon": 5,
        "end_year": 2031,
        "rules": {"target_return": 0.15, "line_multiples": [18, 20]},
        "scenarios": [{"id": "base", "fy_end_owner_eps": 7.0}],
    }


def test_buy_zone_from_engine_and_tranches_and_expiry():
    z = tech.buy_zone(
        _valuation(),
        [
            {"id": "t1", "action": "buy", "price_gate": 50.0},
            {"id": "s", "action": "sell", "price_gate": 99},
        ],
        [date(2026, 10, 20)],
        date(2026, 12, 4),
    )
    assert [round(e["price"], 4) for e in z["entries"]] == [
        round(18 * 7 / 1.15**5, 4),
        round(20 * 7 / 1.15**5, 4),
    ]
    assert z["tranches"] == [{"id": "t1", "price": 50.0}]
    assert z["top"] == pytest.approx(20 * 7 / 1.15**5) and z["expired"] is None
    z2 = tech.buy_zone(_valuation(), [], [date(2027, 1, 19)], date(2027, 1, 25))
    assert z2["expired"] == date(2027, 1, 19)
    assert tech.buy_zone(None, [], [], date(2026, 12, 4))["top"] is None


def test_compute_end_to_end_and_map():
    bars, d, px = [], date(2020, 1, 1), 50.0
    i = 0
    while d <= date(2026, 12, 3):
        if d.weekday() < 5:
            px = 50 + 10 * ((i % 40) / 40) - (i // 400)
            bars.append(Bar(d, px, px, 1.0, 0.0, px + 0.5, px - 0.5, 1e6))
            i += 1
        d += timedelta(days=1)
    t = tech.compute(bars, [], None, _valuation(), [], [date(2026, 10, 20)], date(2026, 12, 4))
    assert set(t["ranges"]) == {"1M", "6M", "1Y", "2Y", "3Y", "5Y"}
    assert len(t["series"]["date"]) == len(t["series"]["ma200"])
    assert t["series"]["ma200"][0] is not None  # warm-up included before the 5Y window
    assert t["zone"]["top"] is not None and t["statement"] == tech.STATEMENT
    text = tech.render_map("ZZ", "Test Co", t, date(2026, 12, 4))
    assert tech.STATEMENT in text
    assert "## Not verified" in text and "## Sources" in text
    assert tech.map_filename("NFLX", date(2026, 12, 4)) == "NFLX-Technical-Map-Dec04-2026.md"


# ---- CLI: the map is written by `technicals` and skipped without prices ------------------------
def test_technical_map_written_and_skipped(market_home, tmp_path, monkeypatch):
    from typer.testing import CliRunner

    from terminal import cli
    from tests.conftest import make_home

    paths, _ = market_home
    monkeypatch.setenv("TERMINAL_HOME", str(paths.root))
    res = CliRunner().invoke(cli.app, ["technicals", "NFLX"])
    assert res.exit_code == 0, res.output
    assert list(paths.reports.glob("NFLX-Technical-Map-*.md"))
    empty = make_home(tmp_path)  # no prices loaded
    monkeypatch.setenv("TERMINAL_HOME", str(empty.root))
    cli._technical_map("NFLX")  # must not raise


# ---- MarketWatch cross-check ----------------------------------------------------------------
def _mw_setup(tmp_path, csv_rows):
    from tests.test_normalize import company

    c = company()  # ticker TST, 2-for-1 effective 2024-08-01
    conn = connect(tmp_path / "m.db")
    save_prices(
        conn,
        c.config.ticker,
        [
            Bar(date(2024, 7, 31), 200.0, 202.0, 1.0, 0.0, 204.0, 198.0, 1000),
            Bar(date(2024, 8, 1), 202.0, 204.0, 1.0, 0.0, 206.0, 200.0, 1000),
            Bar(date(2024, 8, 2), 102.0, 103.0, 2.0, 0.0, 104.0, 101.0, 3000),
        ],
        "t",
    )
    folder = tmp_path / "data" / "technical" / c.config.ticker.lower()
    folder.mkdir(parents=True)
    (folder / "Download Data - TST.csv").write_text(
        "Date,Open,High,Low,Close,Volume\n" + "\n".join(csv_rows) + "\n", encoding="utf-8"
    )
    return conn, c, tmp_path / "data"


def test_marketwatch_agrees_within_rounding_and_lists_holiday_rows(tmp_path):
    conn, c, data = _mw_setup(
        tmp_path,
        [
            '08/02/2024,"102.00","104.00","101.00","103.00","3,000"',
            '08/01/2024,"101.00","103.00","100.00","102.00","2,000"',
            '07/31/2024,"100.00","102.00","99.00","101.00","2,000"',
            '07/30/2024,"99.00","99.00","99.00","99.00","0"',  # not in Tiingo: placeholder
        ],
    )
    assert load_bars(conn, "TST")[0].volume == 1000
    res = {r.metric: r for r in market.marketwatch_checks(conn, c, data)}
    assert all(r.status == "pass" for r in res.values()), [r.detail for r in res.values()]
    assert "placeholder" in res["dates"].detail and "2024-07-30" in res["dates"].detail


def test_marketwatch_flags_differences(tmp_path):
    conn, c, data = _mw_setup(
        tmp_path,
        [
            '08/02/2024,"102.00","104.00","101.00","103.00","3,000"',
            '08/01/2024,"101.00","103.00","100.00","102.40","2,000"',  # close off by 0.40
            '07/31/2024,"100.00","102.00","99.00","101.00","2,500"',  # volume off by 25%
        ],
    )
    res = {r.metric: r for r in market.marketwatch_checks(conn, c, data)}
    assert res["close"].status == "flag" and "2024-08-01" in res["close"].detail
    assert res["volume"].status == "flag" and res["open"].status == "pass"
    assert market.marketwatch_checks(conn, c, tmp_path / "nowhere") == []
