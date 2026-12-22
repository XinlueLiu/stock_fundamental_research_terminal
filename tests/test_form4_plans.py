"""Form 4 lines from foreign issuers' insiders, from filings as filed (tests/fixtures/form4):
TSMC's employee stock purchase plan buys are not open-market buys, its common-share lines
read in ADR equivalents, and BN's insiders file under the new parent's CIK."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pytest

from terminal import pipeline, store
from terminal.sec import archive, filings, form4
from terminal.site import export

FIX = Path(__file__).parent / "fixtures" / "form4"
TSMC, BN_OLD, BN_NEW = "0001046179", "0001001085", "0002161815"


def lines(accession: str, issuer: str) -> list[form4.Trade]:
    return form4.parse((FIX / f"{accession}.xml").read_bytes(), accession, "2026-12-21", issuer)


@pytest.fixture
def tsm(tmp_path):
    conn = store.connect(tmp_path / "t.db")
    for a in ("0001046179-26-000814", "0001046179-26-000285", "0001046179-26-000286",
              "0001046179-26-000132"):  # fmt: skip
        form4.store(conn, "TSM", lines(a, TSMC))
    return conn


def test_espp_line_is_marked_from_its_own_footnote():
    (espp,) = lines("0001046179-26-000814", TSMC)
    assert (espp.code, espp.shares, espp.price, espp.espp) == ("P", 50, 70.14, True)
    buys = lines("0001046179-26-000285", TSMC)  # Taiwan buys with only a price footnote
    assert [(t.code, t.shares, t.price, t.espp) for t in buys] == [
        ("P", 1000, 69.98, False),
        ("P", 1000, 69.83, False),
    ]


def test_summary_leaves_plan_purchases_out_of_buys(tsm):
    rows = form4.trades(tsm, "TSM", adr_ratio=5)
    s = form4.summary(rows, date(2026, 12, 21), 365)
    assert s["buys"]["transactions"] == 3  # the two Taiwan buys and the ADS buy
    assert s["buys"]["value_usd"] == pytest.approx(1000 * 69.98 + 1000 * 69.83 + 1000 * 322.05)
    assert s["sells"]["transactions"] == 1 and s["sells"]["value_usd"] == pytest.approx(
        200_000 * 69.83
    )
    assert s["plan_purchases"] == {"transactions": 1, "insiders": 1, "value_usd": 50 * 70.14}
    assert s["other_lines"] == 1
    assert {b["insider_filed"] for b in s["by_insider"]} == {
        "Chuang Tzu-Sou",  # the sale; the same insider's plan buy adds nothing
        *(t.insider for t in lines("0001046179-26-000285", TSMC)),
        "BURNS URSULA M",
    }
    chuang = next(b for b in s["by_insider"] if b["insider_filed"] == "Chuang Tzu-Sou")
    assert chuang["bought_usd"] == 0 and chuang["insider"] == "Tzu-Sou Chuang"


def test_common_share_lines_read_in_adr_equivalents(tsm):
    rows = {(r["accession"], r["line"]): r for r in form4.trades(tsm, "TSM", adr_ratio=5)}
    sale = rows[("0001046179-26-000286", 0)]  # 200,000 common at US$69.83 = 40,000 ADS
    assert sale["shares_adj"] == pytest.approx(40_000) and sale["price_adj"] == pytest.approx(
        349.15
    )
    assert sale["value"] == pytest.approx(200_000 * 69.83)  # value does not change basis
    assert sale["per_adr"] == 5  # the site's "shown per ADR" note keys on this
    ads = rows[("0001046179-26-000132", 0)]  # already in ADS: unchanged
    assert (ads["shares_adj"], ads["price_adj"], ads["share_factor"]) == (1000, 322.05, 1)
    assert ads["per_adr"] == 1
    plain = {(r["accession"], r["line"]): r for r in form4.trades(tsm, "TSM")}
    assert plain[("0001046179-26-000286", 0)]["price_adj"] == pytest.approx(69.83)
    assert plain[("0001046179-26-000286", 0)]["per_adr"] == 1  # no ratio, no conversion
    # The site export copies these keys from each row (a missing one would raise there).
    assert set(export.INSIDER_FIELDS) <= set(sale)


def test_bn_insiders_are_under_the_new_parent():
    # In the old CIK's index: Brookfield as a reporting owner of BREIT, not BN's insider.
    assert lines("0001193125-26-473371", BN_OLD) == []
    (buy,) = lines("0001104659-26-135943", BN_NEW)
    assert (buy.insider, buy.code, buy.shares, buy.price) == (
        "Goodman Nicholas Howard",
        "P",
        758,
        41.74,
    )
    assert not buy.espp  # bought in an RRSP: footnoted, but not a purchase plan
    (sale,) = lines("0001104659-26-135569", BN_NEW)
    assert (sale.insider, sale.code, sale.shares, sale.price) == (
        "MARKS HOWARD S",
        "S",
        122391,
        43.21,
    )


def test_form4_indexes_add_each_extra_cik(monkeypatch):
    got = []
    monkeypatch.setattr(
        filings, "fetch_submissions", lambda c, cik, refresh: got.append(cik) or cik
    )
    monkeypatch.setattr(archive, "all_filing_rows", lambda c, payload: [{"of": payload}])
    ctx = SimpleNamespace(company=SimpleNamespace(config=SimpleNamespace(form4_ciks=[BN_NEW])))
    own = [{"of": BN_OLD}]
    out = pipeline._form4_indexes(ctx, None, BN_OLD, own, False)
    assert out == [(BN_OLD, own), (BN_NEW, [{"of": BN_NEW}])] and got == [BN_NEW]
