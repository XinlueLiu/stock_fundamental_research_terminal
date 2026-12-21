"""Form 4 prices for an ADR issuer (decision 109): insiders mostly report home-market
ordinary shares, and the ADR trades at a premium to those that moves by itself, so only
lines in the depositary shares are held against the ADR close."""

from __future__ import annotations

from datetime import date

from terminal.checks import breadth_checks


def trade(price: float, security: str = "Common Shares (2330.TW)") -> dict:
    return {
        "code": "P",
        "derivative": 0,
        "shares": 31,
        "price": price,
        "price_adj": price,
        "date": "2026-10-07",
        "insider": "A",
        "accession": "x",
        "line": 1,
        "security": security,
        "espp": 0,
    }


def run(monkeypatch, trades, ratio):
    monkeypatch.setattr(breadth_checks, "adjusted", lambda conn, t: [(date(2026, 10, 7), 472.2)])
    out = breadth_checks.insider_checks(None, "TSM", trades, ratio)
    return [r for r in out if r.check == "insider_price"]


def test_home_market_shares_are_not_held_against_the_adr_close(monkeypatch):
    # TSMC's ESPP line: NT$2,524.2277 at 31.795 = $79.39 a share, x 5 = $397 vs a $472 ADR.
    (r,) = run(monkeypatch, [trade(79.39)], 5)
    assert r.status == "pass" and "1 lines in home-market ordinary shares" in r.detail


def test_a_us_filer_is_compared_as_before(monkeypatch):
    assert [r.status for r in run(monkeypatch, [trade(79.39)], None)] == ["flag"]


def test_a_line_in_depositary_shares_is_compared(monkeypatch):
    ads = "American Depositary Shares"
    assert [r.status for r in run(monkeypatch, [trade(470.0, ads)], 5)] == ["pass"]
    assert [r.status for r in run(monkeypatch, [trade(380.0, ads)], 5)] == ["flag"]
