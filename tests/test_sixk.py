"""Earnings releases furnished on 6-K (sec/sixk.py): read from the release's own words.

The texts are the openings of the filed documents (accession in each comment), cut short;
the subsidiary headline is made up (no such 6-K is in BN's index since 2015), in the form
the partnerships use.
"""

from __future__ import annotations

from datetime import date

import pytest

from terminal.judgment import position as pos
from terminal.sec import sixk
from terminal.sec.client import SecAccessError
from terminal.store import connect

TSMC = "TAIWAN SEMICONDUCTOR MANUFACTURING CO LTD"
ASML = "ASML HOLDING NV"
BAM = "BROOKFIELD ASSET MANAGEMENT INC."
BN = "Brookfield Corp /ON/"
GFL = "GFL Environmental Inc."


def hit(text, filed, name, fye="12-31"):
    r = sixk.classify(text, date.fromisoformat(filed), fye, name)
    return (f"{r[0].fy}Q{r[0].q}", r[1], r[2].isoformat()) if r else None


@pytest.mark.parametrize(
    ("text", "filed", "name", "period", "words"),
    [
        # 0001046179-26-000726: no year in the headline, so the latest third quarter
        (
            "/s/ Wendell Huang Senior Vice President and Chief Financial Officer TSMC Reports "
            "Third Quarter EPS of NT$29.43 HSINCHU, Taiwan, R.O.C., Oct. 15, 2026 -- TSMC "
            "(TWSE: 2330, NYSE: TSM) today announced consolidated revenue of NT$1,234.5 billion",
            "2026-10-15",
            TSMC,
            "2026Q3",
            "TSMC Reports Third Quarter EPS of NT$29.43",
        ),
        # 0001628280-26-065813
        (
            "EX-99.1 Document Exhibit 99.1 ASML reports €11.7 billion total net sales and €5.0 "
            "billion net income in Q3 2026 Full-year 2026 total net sales expected to be between "
            "€44 billion and €45 billion VELDHOVEN, the Netherlands, October 14, 2026",
            "2026-10-14",
            ASML,
            "2026Q3",
            "ASML reports €11.7 billion total net sales and €5.0 billion net income in Q3 2026 "
            "Full-year 2026 total net sales expected to be between €44 billion and €45 billion",
        ),
        # 0000937966-24-000003: an annual release is the fourth quarter's
        (
            "Exhibit 99.1 ASML reports €27.6 billion net sales and €7.8 billion net income in "
            "2023 2024 expected to be a transition year with sales similar to 2023 VELDHOVEN, "
            "the Netherlands, January 24, 2024",
            "2024-01-24",
            ASML,
            "2023Q4",
            "ASML reports €27.6 billion net sales and €7.8 billion net income in 2023 2024 "
            "expected to be a transition year with sales similar to 2023",
        ),
        # 0000937966-17-000010: the headline names no result, the lead sentence does
        (
            "Exhibit 99.1 Stronger than expected demand drives ASML Q1 sales Positive momentum "
            "expected to continue throughout 2017 VELDHOVEN, the Netherlands, April 19, 2017 - "
            "ASML Holding N.V. (ASML) today publishes its 2017 first-quarter results. • Q1 net",
            "2017-04-19",
            ASML,
            "2017Q1",
            "ASML Holding N.V. today publishes its 2017 first-quarter results",
        ),
        # 0001102624-15-000217: a notice line first, the release's lead sentence below it
        (
            "Exhibit 99.1 Brookfield Asset Management Inc. Investors, analysts and other "
            "interested parties can access Brookfield Asset Management’s 2014 Fourth Quarter and "
            "Year End Results ... TORONTO, February 13, 2015 – Brookfield Asset Management Inc. "
            "(NYSE: BAM) (TSX: BAM.A) (Euronext: BAMA) today announced financial results for the "
            "quarter and year ended December 31, 2014.",
            "2015-02-13",
            BAM,
            "2014Q4",
            "Brookfield Asset Management Inc. today announced financial results for the quarter "
            "and year ended December 31, 2014",
        ),
        # 0001171843-21-003458: the headline starts with the verb
        (
            "EX-99.1 2 exh_991.htm PRESS RELEASE EdgarFiling EXHIBIT 99.1 Reports $6.4 billion of "
            "Investment Gains in First Quarter on $13 billion of Asset Sales Record Corporate FFO",
            "2021-05-13",
            BAM,
            "2021Q1",
            "Reports $6.4 billion of Investment Gains in First Quarter on $13 billion of Asset "
            "Sales Record Corporate FFO",
        ),
        # 0001171843-25-002934: the headline names a year, not the quarter; the lead (no
        # "today") states the quarter's end
        (
            "EXHIBIT 99.1 Brookfield Corporation Reports 27% Increase in Distributable Earnings "
            "to $1.5 Billion $850 million of Shares Repurchased to Date in 2025 BROOKFIELD, Nnews, "
            "May 08, 2025 (GLOBE NEWSWIRE) -- Brookfield Corporation (NYSE: BN, TSX: BN) announced "
            "strong financial results for the quarter ended March 31, 2025. Nick Goodman",
            "2025-05-08",
            BN,
            "2025Q1",
            "Brookfield Corporation announced strong financial results for the quarter ended "
            "March 31, 2025",
        ),
    ],
)
def test_release_recognised(text, filed, name, period, words):
    assert hit(text, filed, name)[:2] == (period, words)


@pytest.mark.parametrize(
    ("text", "filed", "name"),
    [
        # 0001046179-26-000796: TSMC's monthly revenue is not an earnings release
        (
            "/s/ Wendell Huang TSMC October 2026 Revenue Report HSINCHU, Taiwan, R.O.C. – November "
            "10, 2026 - TSMC (TWSE: 2330, NYSE: TSM) today announced its net revenue for October "
            "2026: On a consolidated basis, revenue for October 2026 was approximately NT$586.89",
            "2026-11-10",
            TSMC,
        ),
        # 0001104659-26-111558: dividend
        (
            "GFL Environmental Inc. Announces Quarterly Dividend MIAMI BEACH, FL, September 29, "
            "2026 – GFL Environmental Inc. (NYSE: GFL) (TSX: GFL) today announced",
            "2026-09-29",
            GFL,
        ),
        # 0001104659-26-110148: the date of the release
        (
            "GFL Environmental Inc. Sets Date for Q3 2026 Earnings Release MIAMI BEACH, FL, "
            "September 24, 2026 – GFL Environmental Inc. (NYSE: GFL) (TSX: GFL)",
            "2026-09-24",
            GFL,
        ),
        # 0001171843-26-006563: the call
        (
            "EXHIBIT 99.1 Brookfield Corporation to Host Third Quarter 2026 Results Conference "
            "Call BROOKFIELD NEWS, Oct. 09, 2026",
            "2026-10-09",
            BN,
        ),
        # 0001628280-26-026703: meeting results
        (
            "Exhibit 99.1 ASML discloses 2026 AGM results Veldhoven, the Netherlands, April 22, "
            "2026 – ASML Holding N.V. (ASML) today announces the results of its Annual General "
            "Meeting of Shareholders",
            "2026-04-23",
            ASML,
        ),
        # 0001104659-26-060345
        (
            "GFL Environmental Inc. Announces Results from Annual and Special Meeting of "
            "Shareholders MIAMI BEACH, FL, May 13, 2026",
            "2026-05-13",
            GFL,
        ),
        # 0000937966-24-000024: investor day
        (
            "Exhibit 99.1 ASML provides updated view on market opportunities at 2024 Investor Day "
            "meeting Positioned for significant growth in revenue and profitability",
            "2024-11-14",
            ASML,
        ),
        # 0001104659-25-017748: buyback
        (
            "GFL Environmental Inc. Announces Commencement of Share Repurchase Program VAUGHAN, "
            "ON, February 27, 2025",
            "2025-02-27",
            GFL,
        ),
        # 0001193125-20-127508: bond
        (
            "Exhibit 99.1 ASML successfully places Eurobond offering for €750 million VELDHOVEN, "
            "the Netherlands, April 28, 2020 – ASML Holding NV (ASML) today announces",
            "2020-04-30",
            ASML,
        ),
        # 0001171843-21-007084: preferred share conversion results
        (
            "EXHIBIT 99.1 Brookfield Asset Management Announces Results of Conversion of its "
            "Series 8 and Series 9 Preferred Shares BROOKFIELD, NEWS, Oct. 22, 2021",
            "2021-10-22",
            BAM,
        ),
        # 0001104659-26-120719: the interim statements filed after the release
        (
            "GFL Environmental Inc. Unaudited Interim Condensed Consolidated Financial Statements "
            "For the three and nine months ended September 30, 2026",
            "2026-10-30",
            GFL,
        ),
        # 0001564590-21-051075: restates figures released three months before
        (
            "/s/ Wendell Huang This is to announce the differences between IFRSs as adopted for "
            "use in Taiwan and IFRSs as issued by the IASB for the six months ended June 30, 2021 "
            "consolidated financial statements. 1. Under International Financial Reporting "
            "Standards ... Taiwan Semiconductor Manufacturing Company Ltd. (The Company; “TSMC”) "
            "(NYSE:TSM) reported consolidated net income attributable to shareholders of the "
            "parent of NT$274,049 million for the six months ended June 30, 2021 and 2020",
            "2021-10-19",
            TSMC,
        ),
        # A partnership's results in the parent's index (made up)
        (
            "EXHIBIT 99.1 Brookfield Renewable Partners Reports Third Quarter 2026 Results "
            "BROOKFIELD, NEWS, Nov. 04, 2026",
            "2026-11-04",
            BN,
        ),
        # After the rename, the former name is another company (made up)
        (
            "EXHIBIT 99.1 Brookfield Asset Management Ltd. Reports Third Quarter 2026 Results",
            "2026-11-05",
            BN,
        ),
    ],
)
def test_not_a_release(text, filed, name):
    assert hit(text, filed, name) is None


def test_quarter_must_have_just_ended():
    # The words name the third quarter of 2026, but it is filed after the 120-day window.
    text = "GFL Environmental Reports Third Quarter 2026 Results"
    assert hit(text, "2026-11-01", GFL)[0] == "2026Q3"
    assert hit(text, "2027-02-15", GFL) is None
    assert hit(text, "2026-09-15", GFL) is None  # before the quarter ended


def test_release_date_is_the_dateline_within_a_week():
    # 0001102624-16-003637: dated Friday November 11, filed Monday the 14th
    text = (
        "PRESS RELEASE Brookfield Asset Management Reports Third Quarter 2016 Results Brookfield, "
        "November 11, 2016 – Brookfield Asset Management Inc. (NYSE: BAM, TSX: BAM.A)"
    )
    assert hit(text, "2016-11-14", BAM)[2] == "2016-11-11"
    assert hit(text, "2016-11-25", BAM)[2] == "2016-11-25"  # more than a week: the filing date


def test_fiscal_year_not_ending_in_december():
    # A June year end: the quarter ended September 30, 2026 is fiscal 2027 Q1.
    text = "Acme Corp today announced financial results for the quarter ended September 30, 2026."
    assert hit(text, "2026-10-28", "ACME CORP", fye="06-30")[0] == "2027Q1"


def test_word_split_by_formatting_tags_is_joined():
    # 0001104659-21-061715
    body = (
        b'<P><B>GFL Environmental Repor<FONT STYLE="background-color: white">ts\n'
        b"First Quarter 2021 Results</FONT></B></P>"
    )
    want = "GFL Environmental Reports First Quarter 2021 Results"
    assert sixk.opening(body, False).strip() == want


def test_main_document_and_cover():
    docs = sixk.documents(
        "<DOCUMENT>\n<TYPE>6-K\n<SEQUENCE>1\n<FILENAME>tsm-20261015x6k.htm\n"
        "<DOCUMENT>\n<TYPE>EX-99.2\n<SEQUENCE>3\n<FILENAME>a3q26presentatione.htm\n"
        "<DOCUMENT>\n<TYPE>EX-99.1\n<SEQUENCE>2\n<FILENAME>a3q26e_withguidancexfinal.htm\n"
        "<DOCUMENT>\n<TYPE>GRAPHIC\n<SEQUENCE>4\n<FILENAME>image_1.jpg\n"
    )
    assert sixk.main_doc(docs) == ("a3q26e_withguidancexfinal.htm", False)
    assert sixk.main_doc([("6-K", 1, "d138469d6k.htm"), ("GRAPHIC", 2, "g1.jpg")]) == (
        "d138469d6k.htm",
        True,
    )
    cover = b"<p>FORM 6-K ... By /s/ Lora Ho Lora Ho CFO</p><p>TSMC Reports Second Quarter EPS</p>"
    assert sixk.opening(cover, True).startswith("/s/ Lora Ho")


def test_filer_name_is_the_one_at_filing_time():
    head = (
        "FILER:\n\tCOMPANY DATA:\n\t\tCOMPANY CONFORMED NAME:\t\t\tBrookfield Corp /ON/\n"
        "\t\tCENTRAL INDEX KEY:\t\t\t0001001085\n\tFORMER COMPANY:\n"
        "\t\tFORMER CONFORMED NAME:\tBROOKFIELD ASSET MANAGEMENT INC.\n"
    )
    assert sixk.filer_name(head, "1001085") == "Brookfield Corp /ON/"
    assert sixk.filer_name(head, "999") is None


class FakeClient:
    """Serves each 6-K's header and main document from memory."""

    def __init__(self, filings: dict[str, tuple[str, str]]):
        self.filings = filings  # accession -> (document name, text)

    def get_bytes(self, url: str, key: str, refresh: bool = False) -> bytes:
        acc = key.split("/")[2]
        name, text = self.filings[acc]
        if key.endswith("-index-headers.html"):
            return (
                f"COMPANY CONFORMED NAME:\t{GFL}\n\tCENTRAL INDEX KEY:\t0001780232\n"
                f"<DOCUMENT>\n<TYPE>6-K\n<SEQUENCE>1\n<FILENAME>cover_6k.htm\n"
                f"<DOCUMENT>\n<TYPE>EX-99.1\n<SEQUENCE>2\n<FILENAME>{name}\n"
            ).encode()
        return text.encode()


def test_releases_keep_the_first_per_quarter(tmp_path):
    rows = [
        {"accession": "a1", "form": "6-K", "filed": "2026-10-28", "primary_doc": "cover_6k.htm"},
        {"accession": "a2", "form": "6-K", "filed": "2026-10-30", "primary_doc": "cover_6k.htm"},
        {"accession": "a3", "form": "6-K", "filed": "2014-10-29", "primary_doc": "cover_6k.htm"},
        {"accession": "a4", "form": "6-K", "filed": "2026-09-29", "primary_doc": "cover_6k.htm"},
        {"accession": "a5", "form": "40-F", "filed": "2026-03-01", "primary_doc": "x.htm"},
    ]
    client = FakeClient(
        {
            "a1": ("r.htm", "GFL Environmental Reports Third Quarter 2026 Results"),
            "a2": ("s.htm", "GFL Environmental Reports Third Quarter 2026 Results (repeat)"),
            "a3": ("t.htm", "GFL Environmental Reports Third Quarter 2014 Results"),
            "a4": ("d.htm", "GFL Environmental Inc. Announces Quarterly Dividend"),
        }
    )
    rels = sixk.releases(client, "1780232", rows, date(2015, 1, 1), "12-31")
    assert [(r.accession, r.fiscal_period, r.doc) for r in rels] == [("a1", "2026Q3", "r.htm")]

    conn = connect(tmp_path / "t.db")
    conn.execute(
        "INSERT INTO filings (ticker, accession, form, filed, items) VALUES ('X','b','8-K',"
        "'2025-10-29','2.02,9.01')"
    )
    sixk.store(conn, "X", rels)
    assert pos.releases(conn, "X") == [date(2025, 10, 29), date(2026, 10, 28)]
    nxt = pos.next_print(conn, "X", date(2026, 11, 1))
    assert nxt["date"] == "2027-10-27"
    assert nxt["basis"] == "52 weeks after the 6-K release of 2026-10-28"
    assert nxt["source"] == "6-K"


def test_one_6k_sec_cannot_serve_is_named_and_the_rest_are_read():
    class DownClient(FakeClient):
        def __init__(self, filings, down, transient=True):
            super().__init__(filings)
            self.down, self.transient = down, transient

        def get_bytes(self, url: str, key: str, refresh: bool = False) -> bytes:
            if key.split("/")[2] in self.down:
                raise SecAccessError("HTTP 504", transient=self.transient)
            return super().get_bytes(url, key, refresh)

    docs = {"a3": ("r.htm", "GFL Environmental Reports Third Quarter 2026 Results")}
    rows = [
        {"accession": f"a{n}", "form": "6-K", "filed": f"2026-10-2{n}", "primary_doc": "c.htm"}
        for n in (1, 2, 3)
    ]
    args = ("1780232", rows[1:], date(2015, 1, 1), "12-31")
    unread: list[str] = []
    rels = sixk.releases(DownClient(docs, {"a2"}), *args, unread)
    assert [r.accession for r in rels] == ["a3"] and unread == ["a2"]
    with pytest.raises(SecAccessError):  # a caller that keeps no list still sees the error
        sixk.releases(DownClient(docs, {"a2"}), *args)
    with pytest.raises(SecAccessError):  # a refusal is not an outage
        sixk.releases(DownClient(docs, {"a2"}, transient=False), *args, [])
    with pytest.raises(SecAccessError):  # two in a row: SEC is down
        sixk.releases(DownClient(docs, {"a1", "a2"}), "1780232", rows, args[2], args[3], [])
