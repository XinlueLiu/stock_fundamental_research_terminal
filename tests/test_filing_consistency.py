"""Cross-company consistency of the filings-based parts (audit, Dec 21 2026): the full
EDGAR index behind earnings markers and news, the 10-K headcount in each company's own
wording, 6-K / 20-F / 40-F news for foreign issuers, and stale site exports."""

from __future__ import annotations

import pytest

from terminal import pipeline
from terminal.judgment import news
from terminal.judgment import position as pos
from terminal.sec import filings as fl
from terminal.sec.filings import headcount
from terminal.site.export import remove_stale_exports
from tests.conftest import make_home


def _block(rows: list[tuple[str, str, str, str]]) -> dict:
    """A submissions block from (accession, form, filed, items) rows."""
    return {
        "accessionNumber": [r[0] for r in rows],
        "form": [r[1] for r in rows],
        "filingDate": [r[2] for r in rows],
        "reportDate": [""] * len(rows),
        "items": [r[3] for r in rows],
        "primaryDocument": ["d.htm"] * len(rows),
        "primaryDocDescription": [r[1] for r in rows],
    }


# The `recent` block of a heavy Form 4 filer ends in 2024 (GOOGL: 2023-11); its older
# filings, the 2016 earnings 8-K among them, are only in the numbered page under `files`.
RECENT = _block([("0000000001-26-000001", "8-K", "2026-10-28", "2.02,9.01")])
OLDER = _block([("0000000001-16-000001", "8-K", "2016-04-21", "2.02,9.01")])
PAYLOAD = {"filings": {"recent": RECENT, "files": [{"name": "CIK0000000001-submissions-001.json"}]}}


class PagedClient:
    """Serves the one older page; no other request is expected."""

    network_calls = cache_hits = 0

    def get_json(self, url: str, key: str, refresh: bool = False) -> dict:
        assert key == "submissions/CIK0000000001-submissions-001.json", key
        return OLDER


def test_filings_pass_reads_the_older_pages(tmp_path, monkeypatch):
    ctx = pipeline.open_context(make_home(tmp_path), "NFLX")
    monkeypatch.setattr(fl, "fetch_submissions", lambda client, cik, refresh=True: PAYLOAD)
    r = pipeline.filings(ctx, refresh_index=False, client=PagedClient())
    assert r["filings"] == 2
    rel = pos.releases(ctx.conn, "NFLX")
    assert [d.isoformat() for d in rel] == ["2016-04-21", "2026-10-28"]


# ---- headcount: each company's own 10-K sentence (latest 10-K in the cache, Dec 21 2026) ----
GFL_AIF = (
    "<p>Employees As of December 31, 2025, we had approximately 15,000 employees across our"
    " operations, 44.1% in Canada and 55.9% in the United States.</p>"
)
CASES = [
    # (ticker, the 10-K's words as filed, value, as-of as stated, qualifier)
    (
        "AAPL",  # 10-K 0000320193-26-000026
        "<p>As of September&#160;26, 2026, the Company had approximately 167,000 full-time"
        " equivalent employees.</p>",
        167_000,
        "September 26, 2026",
        "approximately",
    ),
    (
        "AXON",  # 10-K 0001628280-26-011360
        "<p>As of December 31, 2025, we had more than 5,100 full-time employees and more than"
        " 1,200 temporary employees (which include contractors, interns and individual"
        " consultants).</p>",
        5_100,
        "December 31, 2025",
        "more than",
    ),
    (
        "MA",  # 10-K 0001141391-26-000013
        "<p>Our People As of December 31, 2025, we employed approximately 39,800 persons"
        " globally, of which approximately 70% were employed outside of the U.S.</p>",
        39_800,
        "December 31, 2025",
        "approximately",
    ),
    (
        "META",  # 10-K 0001628280-26-003942
        "<p>We had a global workforce of 78,865 employees as of December 31, 2025, and we have"
        " offices in more than 90 cities around the world.</p>",
        78_865,
        "December 31, 2025",
        None,
    ),
    (
        "MLM",  # 10-K 0001193125-26-059193
        "<p>As of January 31, 2026, the Company has approximately 9,600 employees, of which"
        " approximately 7,100 are hourly employees</p>",
        9_600,
        "January 31, 2026",
        "approximately",
    ),
    (
        "SPGI",  # 10-K 0000064040-26-000013
        "<p>As of December 31, 2025, we had approximately 44,500 permanent employees located"
        " worldwide, including around 26,200 in Asia</p>",
        44_500,
        "December 31, 2025",
        "approximately",
    ),
    (
        "QCOM",  # 10-K 0000804328-26-000128: "approximately" split over two spans
        '<span style="x">At September&#160;27, 2026, we had approxima</span><span style="y">'
        "tely 57,000 full-time, part-time and temporary workers, the overwhelming majority of"
        " which were full-time employees.</span>",
        57_000,
        "September 27, 2026",
        "approximately",
    ),
    (
        "INTC",  # 10-K 0000050863-26-000011: footnote mark "1" in its own superscript span
        "<span>We invest in our highly skilled workforce, which was comprised of 85,100</span>"
        '<span style="vertical-align:baseline">1</span><span> </span><span>people as of'
        " December&#160;27, 2025, by creating practices</span>",
        85_100,
        "December 27, 2025",
        None,
    ),
    (
        "BRK-B",  # 10-K 0001193125-26-083899: a year, no day
        "<p>Berkshire and its operating subsidiaries employed approximately 387,800 people"
        " worldwide at the end of 2025, of which approximately 80% were in the United"
        " States</p>",
        387_800,
        "the end of 2025",
        "approximately",
    ),
    (
        "CEG",  # 10-K 0001868275-26-000032: a table under the sentence
        "<p>The following table shows total number of employees, management, and executives as"
        " of December&#160;31, 2025: </p><table><tr><td>Metric</td><td>All Employees</td></tr>"
        "<tr><td>Full-Time</td><td>15,291&#160;</td></tr><tr><td>Part-Time</td><td>48&#160;"
        "</td></tr><tr><td>Total Employees</td><td>15,339&#160;</td></tr></table>",
        15_339,
        "December 31, 2025",
        None,
    ),
    (
        "GFL",  # 40-F 0001104659-26-016748, Exhibit 99.1 (annual information form)
        GFL_AIF,
        15_000,
        "December 31, 2025",
        "approximately",
    ),
    (
        "TSM",  # 20-F 0001628280-26-025362: the sentence after the tables, space before comma
        "<td>Total</td><td>76,478</td><td>83,825</td><td>90,557</td></table><p>As of December"
        " 31, 2025 , our total employee population was 90,557 with an educational makeup of"
        "</p>",
        90_557,
        "December 31, 2025",
        None,
    ),
    (
        "ASML",  # 20-F 0001628280-26-011378: ESRS headcount table, years as column headers
        "<tr><td>Topic</td><td>Description</td><td>2024</td><td>2025</td></tr><tr><td>Total"
        " number of employees &#8211; headcount by gender (as of December 31)</td></tr><tr>"
        "<td>Male</td><td>34,454</td><td>34,844</td></tr><tr><td>Female</td><td>8,899</td>"
        "<td>9,270</td></tr><tr><td>Other</td><td>38</td><td>57</td></tr><tr><td>Not reported"
        "</td><td>4</td><td>4</td></tr><tr><td>Total number of employees</td><td>43,395</td>"
        "<td>44,175</td></tr>",
        44_175,
        "December 31, 2025",
        None,
    ),
]


@pytest.mark.parametrize(("ticker", "html", "value", "as_of", "qualifier"), CASES)
def test_headcount_in_each_10k_wording(ticker, html, value, as_of, qualifier):
    hc = headcount(html.encode())
    assert hc is not None, ticker
    assert (hc.value, hc.as_of, hc.qualifier) == (value, as_of, qualifier)
    assert f"{value:,}" in hc.text


def test_headcount_split_into_parts_is_not_summed():
    # ROAD (10-K 0001628280-26-075744) states no total; a sum would be our number, not its.
    road = (
        b"<p>As of September 30, 2026, we employed 2,013 salaried employees and 5,448 hourly"
        b" employees.</p>"
    )
    assert headcount(road) is None


def test_headcount_with_no_total_or_date_is_blank():
    # BN 40-F 0001001085-26-000006 (AIF) and BAM 10-K 0001628280-26-013098: corporate staff,
    # operating staff and portfolio-company employees, none dated; no single headcount.
    bn = (
        b"<p>Employees We have over 5,800 investment professionals, asset management"
        b" professionals and employees, which includes Oaktree employees that will become"
        b" Brookfield employees following the completion of the Oaktree acquisition, and"
        b" approximately 1,500 fully-dedicated Brookfield operating employees. Globally, we are"
        b" supported by approximately 250,000 operating employees located in over 50 countries"
        b" on five continents.</p>"
    )
    assert headcount(bn) is None
    # ASML's FTE note and undated round figure are not the headcount either.
    asml_fte = (
        b"<p>we are a global team of more than 44,000 employees (FTEs)</p><p>Average number of"
        b" payroll employees in FTEs 2023 2024 2025 Worldwide 38,805 41,697 43,267</p>"
    )
    assert headcount(asml_fte) is None


def test_headcount_table_needs_oldest_to_newest_columns():
    # With the years the other way round the last column is not the latest: no value.
    newest_first = (
        b"<p>Topic Description 2025 2024 Total number of employees - headcount by gender (as of"
        b" December 31) Male 1 2 Total number of employees 44,175 43,395</p>"
    )
    assert headcount(newest_first) is None


def test_headcount_from_the_40f_annual_information_form(tmp_path, monkeypatch):
    # A 40-F's cover form states no employees; Exhibit 99.1 (the AIF) does.
    ctx = pipeline.open_context(make_home(tmp_path), "NFLX")
    acc = "0001104659-26-016748"
    recent = _block([(acc, "40-F", "2026-02-18", "")]) | {
        "primaryDocument": ["gfl-20251231x40f.htm"]
    }
    payload = {"filings": {"recent": recent}}
    docs = {
        "gfl-20251231x40f.htm": b"<p>Form 40-F annual report.</p>",
        "gfl-20251231xex99d1.htm": GFL_AIF.encode(),
        "gfl-20251231xex99d2.htm": b"<p>As of December 31, 2025, we had 1 employees.</p>",
    }
    monkeypatch.setattr(fl, "fetch_submissions", lambda client, cik, refresh=True: payload)
    monkeypatch.setattr(fl, "fetch_doc", lambda client, cik, a, doc: docs[doc])
    monkeypatch.setattr(
        "terminal.sec.archive.index_names", lambda client, cik, a: ["R1.htm", *sorted(docs)]
    )
    assert pipeline.filings(ctx, refresh_index=False)["headcount"] == 15_000
    from terminal.metrics.profile import headcount as profile_headcount

    hc = profile_headcount(ctx.conn, "NFLX")
    assert (hc["source"], hc["as_of"]) == (f"[filed] 40-F {acc}", "2025-12-31")
    assert hc["as_of_filed"] == "December 31, 2025"  # the filing's words stay in the data


def test_headcount_takes_the_first_statement():
    # The Human Capital sentence comes before any later count in the document.
    body = (
        b"<p>As of December 31, 2025, we had approximately 16,000 full-time employees.</p>"
        b"<p>We had a global workforce of 99,999 employees as of December 31, 2024.</p>"
    )
    assert headcount(body).value == 16_000


# ---- news ------------------------------------------------------------------------------------
def test_news_lists_foreign_issuer_reports(tmp_path):
    ctx = pipeline.open_context(make_home(tmp_path), "NFLX")
    rows = [
        ("a-1", "6-K", "2026-10-15", "", "6-K"),
        ("a-2", "6-K/A", "2026-10-16", "", "FORM 6-K/A"),
        ("a-3", "20-F", "2026-02-11", "", "FORM 20-F"),
        ("a-4", "40-F", "2026-03-01", "", "Annual report 2025"),
        ("a-5", "8-K", "2026-10-28", "2.02,9.01", "8-K"),
        ("a-6", "4", "2026-10-29", "", ""),
    ]
    fl.store_filings(
        ctx.conn,
        "NFLX",
        [
            {
                "accession": a,
                "form": f,
                "filed": d,
                "report_date": None,
                "items": i,
                "primary_doc": "d.htm",
                "description": desc,
            }
            for a, f, d, i, desc in rows
        ],
    )
    got = {n["accession"]: n["title"] for n in news.headlines(ctx.conn, "NFLX", "1", [])}
    assert got == {
        "a-1": "Report of foreign issuer",
        "a-2": "Report of foreign issuer (amendment)",
        "a-3": "Annual report (20-F)",
        "a-4": "Annual report (40-F): Annual report 2025",
        "a-5": "Results of operations (earnings release)",
    }


def test_news_empty_reason_is_uniform():
    assert news.empty_reason(False).startswith("not an SEC filer")
    assert "6-K" in news.empty_reason(True)


# ---- site exports ------------------------------------------------------------------------------
def test_stale_company_exports_are_removed(tmp_path):
    for name in ("NFLX.js", "KKR.js", "BRK-B.js", "manifest.js", "notes.txt"):
        (tmp_path / name).write_text("x", encoding="utf-8")
    assert remove_stale_exports(tmp_path, ["NFLX", "BRK-B"]) == ["KKR.js"]
    left = sorted(p.name for p in tmp_path.iterdir())
    assert left == ["BRK-B.js", "NFLX.js", "manifest.js", "notes.txt"]
