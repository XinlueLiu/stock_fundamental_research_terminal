"""AVGO's filed figures that do not combine (companies/AVGO/company.yaml fact_exclusions) and
the basic numerator for diluted EPS (decisions 150, 151). Values as in SEC companyfacts for
CIK 0001730168 ($M, shares M, read Dec 12, 2026). Filing days are approximate; their order
is EDGAR's."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from terminal.checks.rules import eps_numerators
from terminal.company import load_company
from terminal.normalize.build import Builder, FactIndex
from terminal.normalize.concepts import FILED_METRICS
from terminal.normalize.periods import FiscalYear
from terminal.sec.facts import store_facts
from terminal.store import connect
from tests.conftest import payload

ROOT = Path(__file__).resolve().parents[1]
FILED = {
    "18-000019": ("2018-06-14", "10-Q"),  # Q2 FY2018
    "18-000039": ("2018-09-13", "10-Q"),  # Q3 FY2018
    "18-000084": ("2018-12-21", "10-K"),  # FY2018
    "19-000036": ("2019-03-14", "10-Q"),  # Q1 FY2019
    "19-000101": ("2019-06-13", "10-Q"),  # Q2 FY2019
    "19-000118": ("2019-09-12", "10-Q"),  # Q3 FY2019
    "19-000144": ("2019-12-20", "10-K"),  # FY2019: FY2017 restated for ASU 2017-07
}
FY17 = FiscalYear(
    2017,
    date(2016, 10, 31),
    date(2017, 10, 29),
    [date(2017, 1, 29), date(2017, 4, 30), date(2017, 7, 30)],
)
FY18 = FiscalYear(
    2018,
    date(2017, 10, 30),
    date(2018, 11, 4),
    [date(2018, 2, 4), date(2018, 5, 6), date(2018, 8, 5)],
)


def _rows(rows, scale=1_000_000):
    return [
        {
            "start": s,
            "end": e,
            "val": v * scale,
            "accn": f"0001730168-{a}",
            "filed": FILED[a][0],
            "form": FILED[a][1],
        }
        for s, e, v, a in rows
    ]


def _builder(tmp_path, facts, units=None):
    conn = connect(tmp_path / "t.db")
    store_facts(conn, "AVGO", payload(facts, units))
    company = load_company(ROOT / "companies" / "AVGO")
    return conn, Builder(FactIndex(conn, "AVGO", company.config.fact_exclusions), company)


def _quarters(b, metric, fy):
    qs = fy.quarters()
    vals = [
        b.quarter_value(FILED_METRICS[metric], fy, q, qs[i - 1].end if i else None, None)
        for i, q in enumerate(qs)
    ]
    return vals, b.fy_value(FILED_METRICS[metric], fy, vals[-1])


def test_fy2017_keeps_its_first_filed_operating_income(tmp_path):
    oi = [
        ("2016-10-31", "2017-01-29", 506, "18-000084"),
        ("2016-10-31", "2017-04-30", 980, "18-000019"),
        ("2017-01-30", "2017-04-30", 474, "18-000019"),
        ("2016-10-31", "2017-07-30", 1628, "18-000039"),
        ("2017-05-01", "2017-07-30", 648, "18-000039"),
        ("2017-07-31", "2017-10-29", 755, "18-000084"),
        ("2016-10-31", "2017-10-29", 2383, "18-000084"),
        ("2016-10-31", "2017-10-29", 2371, "19-000144"),
    ]
    _, b = _builder(tmp_path, {"OperatingIncomeLoss": _rows(oi)})
    qs, fy = _quarters(b, "operating_income", FY17)
    assert [round(v.value / 1e6) for v in qs] == [506, 474, 648, 755]
    assert fy.value == 2383e6 == sum(v.value for v in qs)


def test_q2_fy2018_amortization_from_the_refiled_half_year(tmp_path):
    am = [
        ("2017-10-30", "2018-02-04", 1058, "19-000036"),
        ("2017-10-30", "2018-05-06", 406, "18-000019"),
        ("2017-10-30", "2018-05-06", 1894, "19-000101"),
        ("2018-02-05", "2018-05-06", 67, "18-000019"),
        ("2017-10-30", "2018-08-05", 2730, "18-000039"),
        ("2017-10-30", "2018-08-05", 2730, "19-000118"),
        ("2017-10-30", "2018-11-04", 3566, "18-000084"),
    ]
    _, b = _builder(tmp_path, {"AmortizationOfIntangibleAssets": _rows(am)})
    qs, fy = _quarters(b, "intangible_amortization", FY18)
    assert [round(v.value / 1e6) for v in qs] == [1058, 836, 836, 836]
    assert fy.value == 3566e6


def test_q4_fy2017_diluted_shares_not_derived_across_bases(tmp_path):
    sh = [
        ("2016-10-31", "2017-04-30", 440, "18-000019"),
        ("2017-01-30", "2017-04-30", 442, "18-000019"),
        ("2016-10-31", "2017-07-30", 442, "18-000039"),
        ("2017-05-01", "2017-07-30", 445, "18-000039"),
        ("2016-10-31", "2017-10-29", 421, "18-000084"),
    ]
    _, b = _builder(
        tmp_path,
        {"WeightedAverageNumberOfDilutedSharesOutstanding": _rows(sh)},
        {"WeightedAverageNumberOfDilutedSharesOutstanding": "shares"},
    )
    qs, _ = _quarters(b, "diluted_shares", FY17)
    assert qs[2].value == 4450e6  # x10 for the July 2024 split
    assert qs[3].value is None


def test_basic_numerator_where_only_basic_is_filed(tmp_path):
    # Q1 FY2020: net income $385M, preferred dividends $74M, basic to common $311M; the diluted
    # line is not tagged. Q3 FY2022 tags both (the preferred converted and became dilutive).
    conn = connect(tmp_path / "t.db")
    rows = {
        "NetIncomeLossAvailableToCommonStockholdersBasic": [
            {
                "start": "2019-11-04",
                "end": "2020-02-02",
                "val": 311e6,
                "accn": "a1",
                "filed": "2020-03-13",
                "form": "10-Q",
            },
            {
                "start": "2022-05-02",
                "end": "2022-07-31",
                "val": 2999e6,
                "accn": "a2",
                "filed": "2022-09-08",
                "form": "10-Q",
            },
        ],
        "NetIncomeLossAvailableToCommonStockholdersDiluted": [
            {
                "start": "2022-05-02",
                "end": "2022-07-31",
                "val": 3074e6,
                "accn": "a2",
                "filed": "2022-09-08",
                "form": "10-Q",
            },
        ],
    }
    store_facts(conn, "AVGO", payload(rows))
    nums = eps_numerators(conn, "AVGO")
    assert nums[("2019-11-04", "2020-02-02")] == 311e6
    assert nums[("2022-05-02", "2022-07-31")] == 3074e6
