"""Phase 6: filing archive, XBRL instance reader, operating KPIs, verification."""

from __future__ import annotations

import hashlib
from datetime import date
from pathlib import Path

import httpx
import pytest

from terminal.checks import verify
from terminal.metrics import kpis
from terminal.sec import archive as ar
from terminal.sec.client import SecClient
from terminal.sec.xbrl import Fact, instance_name, parse_instance
from terminal.store import connect

# Netflix's operating-KPI definitions, as the pipeline reads them (companies/NFLX/kpis.yaml).
NFLX_KPIS = kpis.load_config(Path(__file__).resolve().parents[1] / "companies" / "NFLX")

FIX = Path(__file__).parent / "fixtures" / "sec" / "archive_10q"
CIK = "1065280"
TENQ = {
    "accession": "0001065280-26-000291",
    "form": "10-Q",
    "filed": "2026-10-21",
    "report_date": "2026-09-30",
    "items": "",
    "primary_doc": "nflx-20260930.htm",
    "description": "10-Q",
}
EIGHTK = {
    "accession": "0001065280-26-000290",
    "form": "8-K",
    "filed": "2026-10-20",
    "report_date": "2026-10-20",
    "items": "2.02,9.01",
    "primary_doc": "nflx-20261020.htm",
    "description": "8-K",
}
OTHER_8K = EIGHTK | {"accession": "0001065280-26-000214", "items": "5.02", "filed": "2026-07-30"}
OLD_10Q = TENQ | {"accession": "0001065280-15-000001", "filed": "2015-04-20"}


def _served() -> dict[str, bytes]:
    a10 = "/Archives/edgar/data/1065280/000106528026000291/"
    a8 = "/Archives/edgar/data/1065280/000106528026000290/"
    files = {
        a10 + "index.json": "index_10q.json",
        a10 + "nflx-20260930.htm": "nflx-20260930.htm",
        a10 + "nflx-20260930_htm.xml": "nflx-20260930_htm.xml",
        a10 + "FilingSummary.xml": "FilingSummary.xml",
        a10 + "R2.htm": "R2.htm",
        a10 + "R4.htm": "R4.htm",
        a8 + "index.json": "index_8k.json",
        a8 + "nflx-20261020.htm": "nflx-20261020.htm",
        a8 + "ex991_q326.htm": "ex991_q326.htm",
    }
    return {k: (FIX / v).read_bytes() for k, v in files.items()}


@pytest.fixture
def client(tmp_path):
    served, calls = _served(), []

    def handler(req: httpx.Request) -> httpx.Response:
        calls.append(req.url.path)
        body = served.get(req.url.path)
        return httpx.Response(200, content=body) if body else httpx.Response(404)

    c = SecClient(tmp_path / "sec", "Test test@example.com", transport=httpx.MockTransport(handler))
    c.calls = calls
    return c


@pytest.fixture
def conn(tmp_path):
    return connect(tmp_path / "t.db")


# ---- XBRL instance ------------------------------------------------------------------------
def test_parse_instance_dimensions_and_typed_members():
    facts = parse_instance((FIX / "nflx-20260930_htm.xml").read_bytes())
    q3 = (date(2026, 7, 1), date(2026, 9, 30))
    ucan = [
        f
        for f in facts
        if f.concept == "us-gaap:Revenues"
        and (f.start, f.end) == q3
        and f.dim("srt:StatementGeographicalAxis") == "nflx:UnitedStatesAndCanadaMember"
    ]
    assert ucan and ucan[0].value == 5_628_215_000
    po = [
        f for f in facts if f.concept == "us-gaap:PurchaseObligation" and f.end == date(2026, 9, 30)
    ]
    typed = {f.dim("us-gaap:StatementOfFinancialPositionLocationBalanceAxis") for f in po}
    assert "nflx:ContentLiabilitiesCurrent" in typed  # typedMember is read
    assert max(f.value for f in po if not f.dims) == 25_222_800_000


def test_instance_name():
    assert instance_name(["a.htm", "nflx-20260930_htm.xml", "nflx-20260930_cal.xml"]) == (
        "nflx-20260930_htm.xml"
    )
    assert instance_name(["nflx-20171231.xml", "nflx-20171231_lab.xml", "FilingSummary.xml"]) == (
        "nflx-20171231.xml"
    )
    assert instance_name(["FilingSummary.xml"]) is None


# ---- archive ------------------------------------------------------------------------------
def test_plan_keeps_periodic_and_earnings_8k_since_start():
    rows = [TENQ, EIGHTK, OTHER_8K, OLD_10Q, TENQ | {"form": "4", "accession": "x"}]
    got = ar.plan(rows, date(2016, 12, 4))
    assert [f["accession"] for f in got] == [EIGHTK["accession"], TENQ["accession"]]


def test_statement_reports_and_letters():
    assert ar.statement_reports((FIX / "FilingSummary.xml").read_bytes()) == ["R2.htm", "R4.htm"]
    names = ["nflx-20261020.htm", "ex991_q326.htm", "a-ex99_2.htm", "nflx.xsd", "exhibit10.htm"]
    assert ar.letter_docs(names, "nflx-20261020.htm") == ["ex991_q326.htm", "a-ex99_2.htm"]
    snps = ["d157153d8k.htm", "d157153dex991.htm", "d157153d8k_htm.xml", "index-headers.html"]
    assert ar.letter_docs(snps, "d157153d8k.htm") == ["d157153dex991.htm"]
    cdns = ["cdns-20261026.htm", "cdns10262026ex9901.htm", "cdns-20261026_htm.xml"]
    assert ar.letter_docs(cdns, "cdns-20261026.htm") == ["cdns10262026ex9901.htm"]
    # ROAD's own filings spell the exhibit out (2021 through 2026 releases).
    road = ["road-20211123.htm", "exhibit991_earnings093021.htm", "capturea03a.jpg", "R1.htm"]
    assert ar.letter_docs(road, "road-20211123.htm") == ["exhibit991_earnings093021.htm"]
    for release in ("spgi3q2026-earningsrelease.htm", "spgi2q2020-earningsrel.htm"):  # SPGI
        assert ar.letter_docs([release, "a.jpg"], "spgi-20261027.htm") == [release]
    assert ar.letter_docs(["exhibit991_earningspressre.htm", "exhibit101.htm"], "x.htm") == [
        "exhibit991_earningspressre.htm"
    ]
    # Workiva's naming (MA's releases since 2020): "exx991x".
    ma = ["ma-20261029.htm", "ma09302026-exx991xearnings.htm", "mclogoa03.jpg", "R1.htm"]
    assert ar.letter_docs(ma, "ma-20261029.htm") == ["ma09302026-exx991xearnings.htm"]
    assert ar.letter_docs(["ma-exx101.htm", "ma-exx31.htm"], "x.htm") == []
    # ... and with the "x" before "ex" (META, AMZN, AVGO, AXON, NFLX, WM).
    wk = ["meta-09302026xexhibit991.htm", "fb-12312016xex991.htm", "axon-20240506xex99d1.htm"]
    assert ar.letter_docs(wk + ["meta-20261029.htm", "meta-x10q.htm"], "meta-20261029.htm") == wk
    assert ar.letter_docs(["meta-20240331xex101.htm", "box99.htm"], "x.htm") == []
    # GE's own name for it, read only when nothing carries the exhibit number
    ge = ["ge-20261020.htm", "ge3q2026earningsrelease.htm", "R1.htm"]
    assert ar.letter_docs(ge, "ge-20261020.htm") == ["ge3q2026earningsrelease.htm"]
    both = ["x-ex991.htm", "ge3q2026earningsrelease.htm"]
    assert ar.letter_docs(both, "x.htm") == ["x-ex991.htm"]


def test_archive_downloads_once_and_verifies(client, conn, tmp_path):
    since = date(2016, 12, 4)
    r1 = ar.update(client, conn, "NFLX", CIK, [TENQ, EIGHTK, OTHER_8K], since)
    assert r1["new_filings"] == 2
    kinds = {
        (r["accession"][-6:], r["doc"]): r["kind"]
        for r in conn.execute("SELECT accession, doc, kind FROM archive")
    }
    assert kinds == {
        ("000291", "nflx-20260930.htm"): "primary",
        ("000291", "nflx-20260930_htm.xml"): "xbrl",
        ("000291", "FilingSummary.xml"): "summary",
        ("000291", "R2.htm"): "statement",
        ("000291", "R4.htm"): "statement",
        ("000290", "nflx-20261020.htm"): "primary",
        ("000290", "ex991_q326.htm"): "exhibit99",
    }
    sha = conn.execute("SELECT sha256 FROM archive WHERE doc='nflx-20260930_htm.xml'").fetchone()[0]
    assert sha == hashlib.sha256((FIX / "nflx-20260930_htm.xml").read_bytes()).hexdigest()
    n_calls = len(client.calls)
    r2 = ar.update(client, conn, "NFLX", CIK, [TENQ, EIGHTK, OTHER_8K], since)
    assert r2["new_filings"] == 0 and len(client.calls) == n_calls  # what's filed is filed
    assert ar.verify(conn, tmp_path / "sec", "NFLX", CIK) == []
    p = ar.path_of(tmp_path / "sec", CIK, TENQ["accession"], "R2.htm")
    p.write_text("tampered")
    bad = ar.verify(conn, tmp_path / "sec", "NFLX", CIK)
    assert bad == [{"accession": TENQ["accession"], "doc": "R2.htm", "problem": "changed"}]


def test_archive_refills_an_8k_kept_without_its_exhibit(client, conn):
    """An earnings 8-K archived before letter_docs covered its exhibit's name (only the
    primary kept, marked complete) gets the exhibit on the next update; once it is in, the
    filing is not looked at again (decision 139)."""
    since = date(2016, 12, 4)
    conn.execute(
        """INSERT INTO archive (ticker, accession, form, filed, report_date, doc, kind, sha256,
           bytes, archived_at, complete) VALUES (?,?,?,?,?,?,?,?,?,?,1)""",
        (
            "NFLX",
            EIGHTK["accession"],
            "8-K",
            EIGHTK["filed"],
            EIGHTK["report_date"],
            EIGHTK["primary_doc"],
            "primary",
            "x",
            1,
            "2026-12-01T00:00:00+00:00",
        ),
    )
    r1 = ar.update(client, conn, "NFLX", CIK, [EIGHTK, OTHER_8K], since)
    assert (r1["new_filings"], r1["refilled"]) == (0, 1)
    docs = {r[0]: r[1] for r in conn.execute("SELECT doc, kind FROM archive")}
    assert docs == {"nflx-20261020.htm": "primary", "ex991_q326.htm": "exhibit99"}
    n_calls = len(client.calls)
    r2 = ar.update(client, conn, "NFLX", CIK, [EIGHTK, OTHER_8K], since)
    assert r2["refilled"] == 0 and len(client.calls) == n_calls


def test_one_page_sec_cannot_serve_does_not_block_later_filings(client, conn, monkeypatch):
    """SEC answered 502 for one statement page of VMC's Q1 2019 10-Q for a while (Dec 24, 2026),
    and every later filing waited behind it. That filing stays incomplete; the rest go on."""
    from terminal.sec import filings as fl
    from terminal.sec.client import SecAccessError

    real, down = fl.fetch_doc, {"R4.htm"}

    def fetch(c, cik, accession, doc):
        if doc in down:
            raise SecAccessError(f"GET {doc} failed after 5 tries: 502", transient=True)
        return real(c, cik, accession, doc)

    monkeypatch.setattr(fl, "fetch_doc", fetch)
    since = date(2016, 12, 4)
    first = TENQ | {"filed": "2026-10-01"}  # before the 8-K, so it is tried first
    r = ar.update(client, conn, "NFLX", CIK, [first, EIGHTK], since)
    assert [i["accession"] for i in r["incomplete"]] == [TENQ["accession"]]
    assert r["new_filings"] == 1 and ar.archived(conn, "NFLX") == {EIGHTK["accession"]}
    down.clear()  # SEC serves it again: the next run completes it
    r = ar.update(client, conn, "NFLX", CIK, [first, EIGHTK], since)
    assert r["incomplete"] == [] and r["new_filings"] == 1
    # two filings in a row: SEC is down, so the run stops as before
    conn.execute("DELETE FROM archive")
    down |= {"R4.htm", EIGHTK["primary_doc"]}
    with pytest.raises(SecAccessError):
        ar.update(client, conn, "NFLX", CIK, [first, EIGHTK], since)


# ---- KPIs ---------------------------------------------------------------------------------
Q = [
    ("2025Q4", date(2025, 10, 1), date(2025, 12, 31)),
    ("2026Q1", date(2026, 1, 1), date(2026, 3, 31)),
    ("2026Q2", date(2026, 4, 1), date(2026, 6, 30)),
    ("2026Q3", date(2026, 7, 1), date(2026, 9, 30)),
]


def _f(concept, v, s, e, dims=(), dec="-3"):
    return Fact(concept, v, "USD", s, e, dims, dec)


def test_kpis_from_real_instance(conn):
    facts = parse_instance((FIX / "nflx-20260930_htm.xml").read_bytes())
    rows = kpis.derive(
        kpis.collect([(TENQ["accession"], TENQ["filed"], facts)], NFLX_KPIS), Q, NFLX_KPIS
    )
    got = {(r["metric"], r["fiscal_period"]): r for r in rows}
    # cross-checked against the Qualtrim readings of 2026-12-04 (Phase 6)
    assert round(got[("revenue_ucan", "2026Q3")]["value"] / 1e9, 2) == 5.63
    assert round(got[("revenue_emea", "2026Q3")]["value"] / 1e9, 2) == 4.11
    assert round(got[("content_additions", "2026Q3")]["value"] / 1e9, 2) == 5.16
    assert got[("content_additions", "2026Q3")]["basis"] == "quarter"
    assert round(got[("content_amortization", "2026Q3")]["value"] / 1e9, 2) == 4.24
    assert got[("content_obligations", "2026Q3")]["value"] == 25_222_800_000  # precise one
    pay = got[("content_payments", "2026Q3")]
    assert pay["value"] == pytest.approx(5_159_790_000 - 93_508_000, abs=1e3)
    assert pay["basis"] == "derived"


def test_ytd_difference_and_q4_from_full_year():
    add = "nflx:AdditionsToStreamingContentAssets"
    y25, y26 = date(2025, 1, 1), date(2026, 1, 1)
    docs = [
        ("a-9m25", "2025-10-21", [_f(add, 12.0, y25, date(2025, 9, 30))]),
        ("a-fy25", "2026-01-23", [_f(add, 17.0, y25, date(2025, 12, 31))]),
        ("a-q1", "2026-04-17", [_f(add, 4.0, y26, date(2026, 3, 31))]),
        ("a-q2", "2026-07-17", [_f(add, 9.5, y26, date(2026, 6, 30))]),
    ]
    rows = kpis.derive(kpis.collect(docs, NFLX_KPIS), Q, NFLX_KPIS)
    got = {r["fiscal_period"]: r for r in rows if r["metric"] == "content_additions"}
    assert got["2025Q4"]["value"] == 5.0 and got["2025Q4"]["basis"] == "ytd_diff"
    assert got["2026Q1"]["value"] == 4.0
    assert got["2026Q2"]["value"] == 5.5 and got["2026Q2"]["accession"] == "a-q2"
    assert "2026Q3" not in got


def test_q4_left_blank_when_nine_months_recast_after_the_year():
    # MLM 2025Q4: the Q3 2026 10-Q recast the 2025 nine months to new segments, the 10-K's
    # full year is still on the old ones. One unit of the decimals is a rounding re-report.
    add = "nflx:AdditionsToStreamingContentAssets"
    y25, end9, end12 = date(2025, 1, 1), date(2025, 9, 30), date(2025, 12, 31)

    def q4(recast_9m: float):
        docs = [
            ("a-9m25", "2025-10-21", [_f(add, 12e6, y25, end9, dec="-6")]),
            ("a-fy25", "2026-01-23", [_f(add, 17e6, y25, end12, dec="-6")]),
            ("a-9m26", "2026-10-20", [_f(add, recast_9m, y25, end9, dec="-6")]),
        ]
        rows = kpis.derive(kpis.collect(docs, NFLX_KPIS), Q, NFLX_KPIS)
        return {r["fiscal_period"]: r["value"] for r in rows if r["metric"] == "content_additions"}

    assert "2025Q4" not in q4(14e6)
    assert q4(13e6)["2025Q4"] == 4e6


def test_first_drops_quarters_before_the_definition():
    # `first`: the 2025 full year minus nine months would mix two definitions (AXON's
    # software segment before its recast), so nothing before 2026Q1 is derived.
    add = "nflx:AdditionsToStreamingContentAssets"
    y25, y26 = date(2025, 1, 1), date(2026, 1, 1)
    docs = [
        ("a-9m25", "2025-10-21", [_f(add, 12.0, y25, date(2025, 9, 30))]),
        ("a-fy25", "2026-01-23", [_f(add, 17.0, y25, date(2025, 12, 31))]),
        ("a-q1", "2026-04-17", [_f(add, 4.0, y26, date(2026, 3, 31))]),
    ]
    spec = NFLX_KPIS.metrics["content_additions"].model_copy(update={"first": "2026Q1"})
    cfg = NFLX_KPIS.model_copy(update={"metrics": {"content_additions": spec}, "derived": {}})
    got = {r["fiscal_period"]: r["value"] for r in kpis.derive(kpis.collect(docs, cfg), Q, cfg)}
    assert got == {"2026Q1": 4.0}


def test_restated_value_keeps_first_reported():
    am = "nflx:CostOfServicesAmortizationOfStreamingContentAssets"
    s, e = date(2026, 1, 1), date(2026, 3, 31)
    docs = [("q1", "2026-04-17", [_f(am, 100.0, s, e)]), ("q2", "2026-07-17", [_f(am, 90.0, s, e)])]
    r = next(
        r
        for r in kpis.derive(kpis.collect(docs, NFLX_KPIS), Q, NFLX_KPIS)
        if r["fiscal_period"] == "2026Q1"
    )
    assert (r["value"], r["first_value"], r["accession"]) == (90.0, 100.0, "q2")


def test_region_member_aliases_and_memberships():
    geo = "srt:StatementGeographicalAxis"
    e = date(2026, 9, 30)
    docs = [
        (
            "x",
            "2026-10-21",
            [
                Fact(
                    "nflx:NumberOfPaidMemberships",
                    10.0,
                    "membership",
                    None,
                    e,
                    ((geo, "nflx:UnitedStatesAndCanadaMember"),),
                ),
                Fact(
                    "nflx:NumberOfPaidMemberships",
                    20.0,
                    "membership",
                    None,
                    e,
                    ((geo, "srt:EuropeMiddleEastAndAfricaMember"),),
                ),
                Fact(
                    "nflx:NumberOfPaidMemberships",
                    5.0,
                    "membership",
                    None,
                    e,
                    ((geo, "srt:LatinAmericaMember"),),
                ),
                Fact(
                    "nflx:NumberOfPaidMemberships",
                    7.0,
                    "membership",
                    None,
                    e,
                    ((geo, "srt:AsiaPacificMember"),),
                ),
            ],
        )
    ]
    got = {
        r["metric"]: r["value"] for r in kpis.derive(kpis.collect(docs, NFLX_KPIS), Q, NFLX_KPIS)
    }
    assert got["paid_memberships_emea"] == 20.0  # srt alias maps to us-gaap:EMEAMember
    assert got["paid_memberships"] == 42.0


# ---- verification -------------------------------------------------------------------------
def _kpi(conn, metric, fp, v):
    conn.execute(
        """INSERT INTO filing_kpis (ticker, metric, fiscal_period, start, "end", value, unit,
           concept, basis, accession, filed, rounding) VALUES ('NFLX',?,?,NULL,'2026-09-30',?,'USD',
           'c','quarter','a','2026-10-21',0)""",
        (metric, fp, v),
    )


def test_crosscheck_compare_match_definition_and_no_data(conn):
    _kpi(conn, "content_additions", "2026Q3", 5_159_790_000)
    _kpi(conn, "content_amortization", "2026Q3", 4_235_454_000)
    doc = {
        "file": "x.yaml",
        "source": "S",
        "read_on": "2026-12-04",
        "display_decimals": 2,
        "series": {
            "content_additions": {
                "ours": "filing_kpis.content_additions",
                "scale": "1e9",
                "values": {"2026Q3": 5.16, "2026Q2": 4.93},
            },
            "amort": {
                "ours": "filing_kpis.content_amortization",
                "scale": "1e9",
                "definition": "they add something",
                "values": {"2026Q3": 4.50},
            },
            "both": {
                "ours": "filing_kpis.content_additions+filing_kpis.content_amortization",
                "scale": "1e9",
                "values": {"2026Q3": 9.40},
            },
        },
    }
    rows = {(r["series"], r["period"]): r["status"] for r in verify.compare(doc, conn, "NFLX")}
    assert rows == {
        ("content_additions", "2026Q3"): "match",
        ("content_additions", "2026Q2"): "no_data",
        ("amort", "2026Q3"): "definition",
        ("both", "2026Q3"): "match",
    }
    res = verify.crosscheck_results(verify.compare(doc, conn, "NFLX"))
    assert {r.status for r in res} == {"flag", "pass"}
    assert not any(r.status == "fail" for r in res)  # aggregators never fail the gate


def test_identities_regions_and_obligations(conn):
    for m, v in (
        ("content_obligations", 25.2e9),
        ("content_liabilities_current", 3.9e9),
        ("content_liabilities_noncurrent", 1.7e9),
        ("content_obligations_off_bs", 19.6e9),
    ):
        _kpi(conn, m, "2026Q3", v)
    res = verify.identities(conn, "NFLX")
    assert [r.status for r in res] == ["pass"]


def test_repo_crosscheck_file_loads():
    root = Path(__file__).resolve().parent.parent / "companies" / "NFLX"
    docs = verify.load_crosschecks(root)
    assert docs and docs[0]["read_on"] == date(2026, 12, 4)
    s = docs[0]["series"]
    assert s["revenue"]["values"]["2026Q3"] == 12.87
    assert "definition" in s["ebitda"]


def test_nflx_session_runs_verification(nflx):
    """With no archive in the test home, the tie-out reports nothing archived and
    nothing fails; cross-checks of KPI series have no data (flags, not failures)."""
    res = [r for r in nflx["results"] if r.check.startswith("verify_")]
    assert res and not any(r.status == "fail" for r in res)
    rev = [r for r in res if r.check == "verify_crosscheck" and r.metric == "revenue"]
    assert rev and rev[-1].period is None


def test_tieout_reads_a_restating_filing_under_the_concept_the_build_used(
    conn, tmp_path, monkeypatch
):
    """Decision 182: a period restated only under a new tag (Intuitive's Q3 2018 10-Q files
    Q3 2017 cost of revenue as CostOfGoodsAndServicesSold, $239.7M; the first filing had
    CostOfRevenue $239.3M) ties out to the restating filing, not as a fail."""
    s, e = date(2017, 7, 1), date(2017, 9, 30)
    first, restating = "0001035267-17-000147", "0001035267-18-000150"
    inst = {
        first: [Fact("us-gaap:CostOfRevenue", 239_300_000.0, "USD", s, e, (), "-5")],
        restating: [
            Fact("us-gaap:CostOfGoodsAndServicesSold", 239_700_000.0, "USD", s, e, (), "-5")
        ],
    }
    for acc, filed in ((first, "2017-10-20"), (restating, "2018-10-19")):
        doc = f"{acc}.xml"
        p = ar.path_of(tmp_path, "1035267", acc, doc)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(acc.encode())
        conn.execute(
            "INSERT INTO archive VALUES ('ISRG', ?, '10-Q', ?, NULL, ?, 'xbrl', '', 0, '', 1)",
            (acc, filed, doc),
        )
    monkeypatch.setattr("terminal.sec.xbrl.parse_instance", lambda body: inst[body.decode()])
    conn.execute(
        """INSERT INTO periods (ticker, fiscal_period, period_type, start, "end",
           filing_accn, filed, basis) VALUES ('ISRG', '2017Q3', 'Q', ?, ?, ?, '2017-10-20',
           'as_first_filed')""",
        (s.isoformat(), e.isoformat(), first),
    )

    def run(concept):
        conn.execute("DELETE FROM quarters")
        conn.execute(
            """INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start,
               "end", value, unit, concept) VALUES ('ISRG', 'cost_of_revenue', 'reported',
               'Q', '2017Q3', ?, ?, 239700000.0, 'USD', ?)""",
            (s.isoformat(), e.isoformat(), concept),
        )
        return verify.filing_tieout(conn, tmp_path, "ISRG", "1035267")

    out = run("CostOfGoodsAndServicesSold")
    assert [r.status for r in out] == ["pass"]
    assert "1 match a later filing" in out[0].detail
    # without the concept the build used, no later filing holds our number: still a fail
    out = run("CostOfRevenue")
    assert [r.status for r in out] == ["fail", "fail"]
