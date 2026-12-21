"""ASML's 20-F years from 2016 (decision 262): the minus-signed effective tax rates of the
FY2016-FY2017 20-Fs are left out in both vintages, so tax_rate_tieout skips those years."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from terminal.checks.framework_checks import tax_rate_tieout
from terminal.company import load_company
from terminal.normalize.build import FactIndex
from terminal.sec.facts import store_facts
from terminal.store import connect
from tests.conftest import payload

DIR = Path(__file__).resolve().parent.parent / "companies" / "ASML"

# The stated FY2016 rate as companyfacts holds it: -0.13 first filed (2017 and 2018 20-Fs),
# -0.131 as restated for ASC 606 in the 2018 20-F.
TAX_RATE = [
    ("2016-01-01", "2016-12-31", -0.13, "0000937966-17-000007", "2017-02-08"),
    ("2016-01-01", "2016-12-31", -0.13, "0000937966-18-000007", "2018-02-07"),
    ("2016-01-01", "2016-12-31", -0.131, "0000937966-19-000007", "2019-02-06"),
]


def _db(tmp_path):
    conn = connect(tmp_path / "t.db")
    rows = [
        {"start": s, "end": e, "val": v, "accn": a, "filed": f, "form": "20-F"}
        for s, e, v, a, f in TAX_RATE
    ]
    c = "EffectiveIncomeTaxRateContinuingOperations"
    store_facts(conn, "ASML", payload({c: rows}, {c: "pure"}))
    conn.execute(
        """INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start,
           "end", value, unit) VALUES ('ASML','tax_rate','reported','FY','2016FY','2016-01-01',
           '2016-12-31',?,'pure')""",
        (234.4 / 1792.2,),
    )
    return conn


def test_both_vintages_of_a_signed_rate_are_left_out(tmp_path):
    conn = _db(tmp_path)
    ex = load_company(DIR).config.fact_exclusions
    idx = FactIndex(conn, "ASML", ex)
    fy16 = [e.value for e, _ in idx.excluded if e.end == date(2016, 12, 31)]
    assert sorted(fy16) == [-0.131, -0.13]  # one exclusion per vintage, both matched
    assert tax_rate_tieout(conn, "ASML", None, ex) == []
    assert [r.status for r in tax_rate_tieout(conn, "ASML")] == ["fail"]
