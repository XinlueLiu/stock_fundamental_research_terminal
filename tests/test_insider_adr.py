"""Form 4 prices for an ADR issuer (decision 109): insiders report ordinary shares, the
close is per ADR, so the check compares the price times the shares per ADR."""

from __future__ import annotations

from datetime import date

from terminal.checks import breadth_checks


def trade(price: float, security: str = "Common Shares") -> dict:
    return {
        "code": "S",
        "derivative": 0,
        "shares": 1000,
        "price": price,
        "price_adj": price,
        "date": "2026-11-20",
        "insider": "A",
        "accession": "x",
        "line": 1,
        "security": security,
    }


def run(monkeypatch, trades, ratio):
    monkeypatch.setattr(breadth_checks, "adjusted", lambda conn, t: [(date(2026, 11, 20), 340.0)])
    out = breadth_checks.insider_checks(None, "TSM", trades, ratio)
    return {r.status for r in out if r.check == "insider_price"}


def test_ordinary_share_prices_are_compared_per_adr(monkeypatch):
    assert run(monkeypatch, [trade(70.14)], 5) == {"pass"}
    assert run(monkeypatch, [trade(70.14)], None) == {"flag"}  # a US filer: as before


def test_a_line_in_depositary_shares_is_already_per_adr(monkeypatch):
    assert run(monkeypatch, [trade(345.0, "American Depositary Shares")], 5) == {"pass"}
