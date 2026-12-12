"""AAPL dividends paid: Apple's FY2017 filings re-filed FY2016 and the first half of FY2017
on a larger basis, but never the three-month values. company.yaml leaves those three-month
values out (decision 112), so each year's quarters add up to its filed total."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from terminal.company import load_company
from terminal.normalize.build import Builder, FactIndex
from terminal.normalize.concepts import FILED_METRICS
from terminal.normalize.periods import FiscalYear
from terminal.sec.facts import store_facts
from terminal.store import connect
from tests.conftest import payload

ROOT = Path(__file__).resolve().parents[1]

# PaymentsOfDividends as filed (SEC companyconcept, CIK 0000320193), $M:
# (start, end, value, accession, filed, form)
ROWS = [
    ("2015-09-27", "2015-12-26", 2898, "16-439878", "2016-01-27", "10-Q"),
    ("2015-09-27", "2016-03-26", 5777, "16-559625", "2016-04-27", "10-Q"),
    ("2015-12-27", "2016-03-26", 2879, "16-559625", "2016-04-27", "10-Q"),
    ("2015-09-27", "2016-06-25", 8894, "16-017809", "2016-07-27", "10-Q"),
    ("2016-03-27", "2016-06-25", 3117, "16-017809", "2016-07-27", "10-Q"),
    ("2015-09-27", "2016-09-24", 11965, "16-020309", "2016-10-26", "10-K"),
    ("2016-06-26", "2016-09-24", 3071, "16-020309", "2016-10-26", "10-K"),
    ("2016-09-25", "2016-12-31", 3042, "17-000717", "2017-02-01", "10-Q"),
    ("2016-09-25", "2017-04-01", 6030, "17-004790", "2017-05-03", "10-Q"),
    ("2017-01-01", "2017-04-01", 2988, "17-004790", "2017-05-03", "10-Q"),
    ("2015-09-27", "2016-06-25", 9058, "17-000009", "2017-08-02", "10-Q"),
    ("2016-09-25", "2017-07-01", 9499, "17-000009", "2017-08-02", "10-Q"),
    ("2015-09-27", "2016-09-24", 12150, "17-000070", "2017-11-03", "10-K"),
    ("2016-09-25", "2017-09-30", 12769, "17-000070", "2017-11-03", "10-K"),
    ("2016-09-25", "2016-12-31", 3130, "18-000007", "2018-02-02", "10-Q"),
    ("2016-09-25", "2017-04-01", 6134, "18-000070", "2018-05-02", "10-Q"),
]


def _ends(year: int) -> list[date]:
    ends = {
        2016: ["2015-12-26", "2016-03-26", "2016-06-25"],
        2017: ["2016-12-31", "2017-04-01", "2017-07-01"],
    }
    return [date.fromisoformat(e) for e in ends[year]]


def test_aapl_dividend_quarters_add_up_on_the_later_basis(tmp_path):
    conn = connect(tmp_path / "t.db")
    facts = [
        {"start": s, "end": e, "val": v * 1_000_000, "accn": a, "filed": f, "form": fm}
        for s, e, v, a, f, fm in ROWS
    ]
    store_facts(conn, "AAPL", payload({"PaymentsOfDividends": facts}))
    company = load_company(ROOT / "companies" / "AAPL")
    b = Builder(FactIndex(conn, "AAPL", company.config.fact_exclusions), company)
    mdef = FILED_METRICS["dividends"]
    years = {
        2016: (FiscalYear(2016, date(2015, 9, 27), date(2016, 9, 24), _ends(2016)), 12150),
        2017: (FiscalYear(2017, date(2016, 9, 25), date(2017, 9, 30), _ends(2017)), 12769),
    }
    got = {}
    for label, (fy, total) in years.items():
        qs = fy.quarters()
        vals = [
            b.quarter_value(mdef, fy, q, qs[i - 1].end if i else None, None)
            for i, q in enumerate(qs)
        ]
        got[label] = [round(v.value / 1e6) for v in vals]
        assert b.fy_value(mdef, fy, vals[-1]).value == total * 1_000_000
        assert sum(got[label]) == total
    # FY2016 Q1-Q2 were never re-filed; Q3 (9M re-filed - H1 first filed) carries their change.
    assert got[2016] == [2898, 2879, 3281, 3092]
    assert got[2017] == [3130, 3004, 3365, 3270]
