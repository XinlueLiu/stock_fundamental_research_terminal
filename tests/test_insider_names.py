"""How Form 4 names and headcount dates are shown on the Company tab: filed names in
EDGAR's "LAST FIRST MIDDLE" order read "First Middle Last" (the filed name stays in the data
and identity follows the owner CIK), filed headcount dates read in ISO form, and a company
with no insider lines says why (BAM: every Form 4 in its index is BAM as an owner)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from terminal import store
from terminal.metrics.profile import iso_as_of
from terminal.sec import filings, form4

FIX = Path(__file__).parent / "fixtures" / "form4"
BAM = "0001937926"


@pytest.mark.parametrize(
    ("filed", "shown"),
    [
        ("DEVGAN ANIRUDH", "Anirudh Devgan"),  # capitals re-cased
        ("Flatt Bruce", "Bruce Flatt"),
        ("Abel Gregory E.", "Gregory E. Abel"),  # the manual profile's form
        ("BUFFETT WARREN E", "Warren E. Buffett"),  # a lone initial gets its point
        ("WITMER MERYL  B", "Meryl B. Witmer"),  # double space as filed
        ("Wei Che-Chia", "Che-Chia Wei"),  # family name first as filed; TSMC's 20-F: "C.C. Wei"
        ("TENG CHIN-CHI", "Chin-Chi Teng"),
        ("LAVIZZO-MOUREY RISA J", "Risa J. Lavizzo-Mourey"),
        ("O'BRIEN DEIRDRE", "Deirdre O'Brien"),
        ("MCBRADY MATTHEW R", "Matthew R. McBrady"),
        ("MAZZARELLA KATHLEEN M", "Kathleen M. Mazzarella"),  # "Mac"/"Ma" left alone
        ("McGrath Judith A", "Judith A. McGrath"),  # mixed case kept as filed
        ("MacGregor Catherine", "Catherine MacGregor"),
        ("GORE ALBERT JR", "Albert Gore Jr."),  # suffixes go last
        ("Ferguson Roger W. Jr.", "Roger W. Ferguson Jr."),
        ("Fleming Ned N III", "Ned N. Fleming III"),
        ("DE GEUS AART", "Aart de Geus"),  # particles stay with the surname
        ("DE BALMANN YVES C", "Yves C. de Balmann"),
        ("Van den hove Luc", "Luc Van den hove"),  # mixed-case particles as filed
        ("Le Pallec Yann", "Yann Le Pallec"),
        ("Di Sibio Carmine", "Carmine Di Sibio"),
        ("Low Check Kian", "Check Kian Low"),
        ("Velaga S. Ram", "S. Ram Velaga"),
        ("Sergey Brin", "Brin Sergey"),  # filed first-last: only an override fixes it
        ("Mastercard Foundation; Mastercard Foundation Asset Management Corp",
         "Mastercard Foundation; Mastercard Foundation Asset Management Corp"),  # fmt: skip
        ("Fleming Ned N III; Jennings Craig; Matteson Mark R",
         "Ned N. Fleming III; Craig Jennings; Mark R. Matteson"),  # fmt: skip
        ("SUNTX CAPITAL PARTNERS II LP", "SUNTX CAPITAL PARTNERS II LP"),  # entity as filed
        ("Madonna", "Madonna"),
    ],
)
def test_display_name(filed, shown):
    assert form4.display_name(filed) == shown


def test_override_is_for_one_owner_only():
    assert form4.display_name("Sergey Brin", "Sergey Brin") == "Sergey Brin"
    joint = "Fleming Ned N III; Jennings Craig"  # the CIK is only the first owner's
    assert form4.display_name(joint, "Wrong") == "Ned N. Fleming III; Craig Jennings"


def _line(acc: str, name: str, cik: str, filed: str, code: str = "S") -> form4.Trade:
    return form4.Trade(acc, 0, filed, filed, name, cik, "Director", code, "D", 100, 10.0,
                       None, "D", False, "Common", False)  # fmt: skip


@pytest.fixture
def conn(tmp_path):
    c = store.connect(tmp_path / "t.db")
    form4.store(c, "GOOGL", [
        _line("a1", "HENNESSY JOHN L", "0001198046", "2026-03-01"),
        _line("a2", "Hennessy John L.", "0001198046", "2026-06-01"),  # same CIK, new spelling
        _line("a3", "Sergey Brin", "0001295032", "2026-05-01"),
    ])  # fmt: skip
    return c


def test_identity_follows_the_owner_cik(conn):
    names = {"0001295032": "Sergey Brin"}
    offs = form4.officers(conn, "GOOGL", names)
    assert [(o["insider"], o["insider_filed"]) for o in offs] == [
        ("John L. Hennessy", "Hennessy John L."),  # one row, the latest spelling
        ("Sergey Brin", "Sergey Brin"),
    ]
    rows = form4.trades(conn, "GOOGL", names=names)
    assert {r["insider_filed"] for r in rows} == {"HENNESSY JOHN L", "Hennessy John L.",
                                                  "Sergey Brin"}  # fmt: skip
    s = form4.summary(rows, date(2026, 12, 1))
    assert s["sells"]["insiders"] == 2
    assert [(b["insider"], b["sold_usd"]) for b in s["by_insider"]] == [
        ("John L. Hennessy", 2000.0),
        ("Sergey Brin", 1000.0),
    ]


def test_bam_form4s_name_another_issuer(tmp_path):
    xml = (FIX / "0001193125-26-139182.xml").read_bytes()
    assert form4.parse(xml, "0001193125-26-139182", "2026-04-02", BAM) == []
    assert form4.other_issuer(xml, BAM) == "BROOKFIELD REAL ESTATE INCOME TRUST INC."
    assert form4.other_issuer(xml, "0001713407") is None  # its own issuer
    c = store.connect(tmp_path / "t.db")
    filings.store_text_fact(c, "BAM", "form4_other_issuer", None, form4.other_issuer(xml, BAM),
                            "0001193125-26-139182", "2026-04-02")  # fmt: skip
    assert form4.empty_reason(c, "BAM", True, 3) == (
        "no Form 4 names BAM as the issuer; the 1 in its EDGAR index from the last 3 years are "
        "BAM reporting its own holdings in BROOKFIELD REAL ESTATE INCOME TRUST INC."
    )
    assert form4.empty_reason(c, "ASML", True, 3) == (
        "no Form 4 in its EDGAR index from the last 3 years"
    )
    assert form4.empty_reason(c, "CNSWF", False, 3) == "not an SEC filer, so no Form 4s"


@pytest.mark.parametrize(
    ("stated", "shown"),
    [
        ("December 31, 2025", "2025-12-31"),
        ("September 26, 2026", "2026-09-26"),
        ("the end of 2025", "the end of 2025"),  # BRK-B: a year, not a day
        ("fiscal 2026 year-end", "fiscal 2026 year-end"),  # SNPS
    ],
)
def test_headcount_as_of_in_iso_where_it_is_a_day(stated, shown):
    assert iso_as_of(stated) == shown
