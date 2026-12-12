"""SPGI: the Mac run's failed checks (Dec 12 2026), fixed at the source.

- Buybacks paid in a later quarter, tagged as the quarter's cash (Q3 2018, Q4 2019), and a
  "$3 million" tagged as 3.0 million shares (Q4 2019): left out (decision 155), so the
  quarter comes from the year-to-date figures and the year adds up.
- Cost of revenue reclassified in the Q2 2019 six months, never re-filed for Q1: the Q2
  three-month value is left out and Q2 carries the change (decision 112).
- The Q2 and Q3 2021 10-Qs tag the 2021 year-to-date tax rate on the 2020 quarter: the
  tie-out passes over a stated rate company.yaml excludes (decision 155).
- The all-stock IHS Markit merger steps the share count up in 2022Q1: flagged as an
  acquisition break, not failed as a missed split (decision 154).

Filed values are the SEC's companyfacts for CIK 0000064040 (accessions shortened)."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from terminal.checks.framework_checks import tax_rate_tieout
from terminal.checks.rules import split_continuity
from terminal.company import load_company
from terminal.normalize.build import Builder, FactIndex
from terminal.normalize.concepts import FILED_METRICS
from terminal.normalize.periods import FiscalYear
from terminal.sec.facts import store_facts
from terminal.store import connect
from tests.conftest import payload

ROOT = Path(__file__).resolve().parents[1]

# (start, end, value in $M or millions of shares, accession, filed, form)
BUYBACKS = [
    ("2018-01-01", "2018-03-31", 1100, "18-000125", "2018-04-26", "10-Q"),
    ("2018-01-01", "2018-06-30", 1100, "18-000162", "2018-07-26", "10-Q"),
    ("2018-01-01", "2018-09-30", 1108, "18-000183", "2018-10-26", "10-Q"),
    ("2018-07-01", "2018-09-30", 6, "18-000183", "2018-10-26", "10-Q"),
    ("2018-01-01", "2018-12-31", 1660, "19-000059", "2019-02-13", "10-K"),
    ("2019-01-01", "2019-03-31", 644, "19-000132", "2019-05-03", "10-Q"),
    ("2019-01-01", "2019-06-30", 644, "19-000162", "2019-08-01", "10-Q"),
    ("2019-01-01", "2019-09-30", 1144, "19-000189", "2019-10-30", "10-Q"),
    ("2019-01-01", "2019-12-31", 1240, "20-000055", "2020-02-10", "10-K"),
    ("2019-10-01", "2019-12-31", 3, "21-000063", "2021-02-09", "10-K"),
]
TREASURY_SHARES = [
    ("2019-01-01", "2019-03-31", 3.4, "19-000132", "2019-05-03", "10-Q"),
    ("2019-01-01", "2019-06-30", 3.4, "19-000162", "2019-08-01", "10-Q"),
    ("2019-04-01", "2019-06-30", 0.0, "19-000162", "2019-08-01", "10-Q"),
    ("2019-01-01", "2019-09-30", 5.4, "19-000189", "2019-10-30", "10-Q"),
    ("2019-07-01", "2019-09-30", 2.0, "19-000189", "2019-10-30", "10-Q"),
]
REPURCHASED_SHARES = [
    ("2019-01-01", "2019-09-30", 5.4, "20-000188", "2020-10-28", "10-Q"),
    ("2019-01-01", "2019-12-31", 5.9, "20-000055", "2020-02-10", "10-K"),
    ("2019-10-01", "2019-12-31", 3.0, "20-000119", "2020-04-28", "10-Q"),
]
COST_OF_REVENUE = [
    ("2019-01-01", "2019-03-31", 439, "19-000132", "2019-05-03", "10-Q"),
    ("2019-01-01", "2019-03-31", 473, "20-000119", "2020-04-28", "10-Q"),
    ("2019-01-01", "2019-06-30", 898, "19-000162", "2019-08-01", "10-Q"),
    ("2019-01-01", "2019-06-30", 944, "20-000144", "2020-07-28", "10-Q"),
    ("2019-04-01", "2019-06-30", 452, "19-000162", "2019-08-01", "10-Q"),
    ("2019-04-01", "2019-06-30", 471, "20-000144", "2020-07-28", "10-Q"),
    ("2019-01-01", "2019-09-30", 1337, "19-000189", "2019-10-30", "10-Q"),
    ("2019-01-01", "2019-09-30", 1460, "20-000188", "2020-10-28", "10-Q"),
    ("2019-07-01", "2019-09-30", 438, "19-000189", "2019-10-30", "10-Q"),
    ("2019-07-01", "2019-09-30", 480, "20-000188", "2020-10-28", "10-Q"),
    ("2019-01-01", "2019-12-31", 1801, "20-000055", "2020-02-10", "10-K"),
    ("2019-01-01", "2019-12-31", 1976, "21-000063", "2021-02-09", "10-K"),
]
TAX_RATE = [
    ("2020-04-01", "2020-06-30", 0.217, "20-000144", "2020-07-28", "10-Q"),
    ("2020-04-01", "2020-06-30", 0.243, "21-000155", "2021-07-29", "10-Q"),
    ("2020-07-01", "2020-09-30", 0.217, "20-000188", "2020-10-28", "10-Q"),
    ("2020-07-01", "2020-09-30", 0.228, "21-020543", "2021-10-26", "10-Q"),
]


def _rows(rows, scale):
    return [
        {"start": s, "end": e, "val": v * scale, "accn": a, "filed": f, "form": fm}
        for s, e, v, a, f, fm in rows
    ]


def _year(y: int) -> FiscalYear:
    ends = [date(y, 3, 31), date(y, 6, 30), date(y, 9, 30)]
    return FiscalYear(y, date(y, 1, 1), date(y, 12, 31), ends)


def _quarters(b: Builder, metric: str, y: int) -> list[float]:
    mdef, fy = FILED_METRICS[metric], _year(y)
    qs = fy.quarters()
    vals = [
        b.quarter_value(mdef, fy, q, qs[i - 1].end if i else None, None) for i, q in enumerate(qs)
    ]
    return [round(v.value / (1e5 if mdef.share_count else 1e6)) for v in vals]


def _builder(tmp_path):
    conn = connect(tmp_path / "t.db")
    facts = {
        "PaymentsForRepurchaseOfCommonStock": _rows(BUYBACKS, 1e6),
        "TreasuryStockSharesAcquired": _rows(TREASURY_SHARES, 1e6),
        "StockRepurchasedDuringPeriodShares": _rows(REPURCHASED_SHARES, 1e6),
        "CostOfRevenue": _rows(COST_OF_REVENUE, 1e6),
    }
    units = {
        "TreasuryStockSharesAcquired": "shares",
        "StockRepurchasedDuringPeriodShares": "shares",
    }
    store_facts(conn, "SPGI", payload(facts, units))
    company = load_company(ROOT / "companies" / "SPGI")
    return Builder(FactIndex(conn, "SPGI", company.config.fact_exclusions), company)


def test_buybacks_paid_later_come_from_the_year_to_date_cash(tmp_path):
    b = _builder(tmp_path)
    assert _quarters(b, "buybacks", 2018)[2] == 8  # 9M 1,108 - H1 1,100, not the $6M bought
    assert _quarters(b, "buybacks", 2019) == [644, 0, 500, 96]  # adds up to FY 1,240


def test_buyback_shares_q4_2019_is_fy_less_nine_months(tmp_path):
    # tenths of a million: 3.4 + 0 + 2.0 + 0.5 = 5.9
    assert _quarters(_builder(tmp_path), "buyback_shares", 2019) == [34, 0, 20, 5]


def test_cost_of_revenue_2019_adds_up_as_first_filed(tmp_path):
    q = _quarters(_builder(tmp_path), "cost_of_revenue", 2019)
    assert q == [439, 459, 438, 464]  # Q2 = H1 898 - Q1 439 carries the $7M reclass
    assert abs(sum(q) - 1801) <= 1


def _tax_db(tmp_path):
    conn = connect(tmp_path / "t.db")
    facts = {"EffectiveIncomeTaxRateContinuingOperations": _rows(TAX_RATE, 1)}
    store_facts(
        conn, "SPGI", payload(facts, {"EffectiveIncomeTaxRateContinuingOperations": "pure"})
    )
    for fp, s, e, v in [
        ("2020Q2", "2020-04-01", "2020-06-30", 233 / 1075),
        ("2020Q3", "2020-07-01", "2020-09-30", 138 / 636),
    ]:
        conn.execute(
            """INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start,
               "end", value, unit) VALUES ('SPGI','tax_rate','reported','Q',?,?,?,?,'pure')""",
            (fp, s, e, v),
        )
    return conn


def test_tax_rate_tieout_passes_over_the_mis_tagged_rate(tmp_path):
    conn = _tax_db(tmp_path)
    company = load_company(ROOT / "companies" / "SPGI")
    rows = tax_rate_tieout(conn, "SPGI", None, company.config.fact_exclusions)
    assert [(r.period, r.expected, r.status) for r in rows] == [
        ("2020Q2", 0.217, "pass"),
        ("2020Q3", 0.217, "pass"),
    ]
    # without the exclusions the 2021 filings' mis-tags fail both quarters
    assert [r.status for r in tax_rate_tieout(conn, "SPGI")] == ["fail", "fail"]


def test_share_step_at_a_declared_acquisition_is_flagged_not_failed(tmp_path):
    conn = connect(tmp_path / "t.db")
    for fp, s, e, v, acq in [
        ("2021Q4", "2021-10-01", "2021-12-31", 241.1e6, {"ihs_markit": "none"}),
        ("2022Q1", "2022-01-01", "2022-03-31", 339.9e6, {"ihs_markit": "partial"}),
        ("2022Q2", "2022-04-01", "2022-06-30", 333.0e6, {"ihs_markit": "full"}),
    ]:
        conn.execute(
            """INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start,
               "end", value, unit) VALUES ('SPGI','shares_outstanding','reported','Q',?,?,?,?,
               'shares')""",
            (fp, s, e, v),
        )
        conn.execute(
            """INSERT INTO periods (ticker, fiscal_period, period_type, start, "end",
               acquisitions) VALUES ('SPGI',?,'Q',?,?,?)""",
            (fp, s, e, json.dumps(acq)),
        )
    rows = {r.period: r for r in split_continuity(conn, "SPGI")}
    assert rows["2022Q1"].status == "flag" and "ihs_markit" in rows["2022Q1"].detail
    assert rows["2022Q2"].status == "pass"
    # the same step with no declared acquisition is a failure
    conn.execute("UPDATE periods SET acquisitions = '{}'")
    assert {r.period: r.status for r in split_continuity(conn, "SPGI")}["2022Q1"] == "fail"


# ---- verify: the Q2 2019 quarter against the filings' year-to-date figures (decision 184) --
def _instance(facts: list[tuple[str, str, float]]) -> bytes:
    """A minimal XBRL instance with CostOfRevenue facts: (start, end, value in $M)."""
    ctx = "".join(
        f'<xbrli:context id="c{i}"><xbrli:entity><xbrli:identifier scheme="x">64040'
        f"</xbrli:identifier></xbrli:entity><xbrli:period><xbrli:startDate>{s}</xbrli:startDate>"
        f"<xbrli:endDate>{e}</xbrli:endDate></xbrli:period></xbrli:context>"
        for i, (s, e, _) in enumerate(facts)
    )
    vals = "".join(
        f'<us-gaap:CostOfRevenue contextRef="c{i}" unitRef="usd" decimals="-6">{v * 1_000_000:.0f}'
        "</us-gaap:CostOfRevenue>"
        for i, (_, _, v) in enumerate(facts)
    )
    return (
        '<xbrli:xbrl xmlns:xbrli="http://www.xbrl.org/2003/instance" '
        'xmlns:us-gaap="http://fasb.org/us-gaap/2019-01-31" '
        'xmlns:iso4217="http://www.xbrl.org/2003/iso4217">'
        f'{ctx}<xbrli:unit id="usd"><xbrli:measure>iso4217:USD</xbrli:measure></xbrli:unit>'
        f"{vals}</xbrli:xbrl>"
    ).encode()


def _tieout(tmp_path, q2_value: float, exclusions):
    from terminal.checks.verify import filing_tieout
    from terminal.sec.archive import path_of

    conn = connect(tmp_path / "t.db")
    filings = {  # accession: (filed, the 2019 10-Q's own CostOfRevenue facts)
        "0000064040-19-000132": ("2019-05-03", [("2019-01-01", "2019-03-31", 439)]),
        "0000064040-19-000162": (
            "2019-08-01",
            [("2019-04-01", "2019-06-30", 452), ("2019-01-01", "2019-06-30", 898)],
        ),
        "0000064040-19-000189": (
            "2019-10-30",
            [("2019-07-01", "2019-09-30", 438), ("2019-01-01", "2019-09-30", 1337)],
        ),
    }
    quarters = [
        ("2019Q1", "2019-01-01", "2019-03-31", 439, "0000064040-19-000132"),
        ("2019Q2", "2019-04-01", "2019-06-30", q2_value, "0000064040-19-000162"),
        ("2019Q3", "2019-07-01", "2019-09-30", 438, "0000064040-19-000189"),
    ]
    for acc, (filed, facts) in filings.items():
        p = path_of(tmp_path / "cache", "0000064040", acc, "i.xml")
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(_instance(facts))
        conn.execute(
            """INSERT INTO archive VALUES ('SPGI',?,'10-Q',?,NULL,'i.xml','xbrl','x',1,'t',1)""",
            (acc, filed),
        )
    for fp, s, e, v, acc in quarters:
        conn.execute(
            """INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start,
               "end", value, unit) VALUES ('SPGI','cost_of_revenue','reported','Q',?,?,?,?,
               'USD')""",
            (fp, s, e, v * 1_000_000),
        )
        conn.execute(
            """INSERT INTO periods (ticker, fiscal_period, period_type, start, "end",
               filing_accn, filed) VALUES ('SPGI',?,'Q',?,?,?,?)""",
            (fp, s, e, acc, filings[acc][0]),
        )
    return filing_tieout(conn, tmp_path / "cache", "SPGI", "0000064040", None, None, exclusions)


def test_verify_ties_an_excluded_quarter_to_the_year_to_date_figures(tmp_path):
    ex = load_company(ROOT / "companies" / "SPGI").config.fact_exclusions
    rows = _tieout(tmp_path, 459, ex)  # H1 898 less Q1 439
    assert [r.status for r in rows] == ["pass"]
    assert "1 whose three-month value company.yaml excludes" in rows[0].detail


def test_verify_still_fails_a_quarter_off_the_year_to_date_figures(tmp_path):
    ex = load_company(ROOT / "companies" / "SPGI").config.fact_exclusions
    rows = _tieout(tmp_path / "a", 452, ex)  # the excluded value itself is not what we build
    bad = [r for r in rows if r.period == "2019Q2"]
    assert bad and bad[0].status == "fail" and bad[0].expected == 459_000_000
    # with no exclusion the build's 459 does not match the filing's 452
    rows = _tieout(tmp_path / "b", 459, [])
    assert any(r.period == "2019Q2" and r.status == "fail" for r in rows)
