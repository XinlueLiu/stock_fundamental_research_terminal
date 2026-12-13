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


FY21 = FiscalYear(
    2021,
    date(2020, 11, 2),
    date(2021, 10, 31),
    [date(2021, 1, 31), date(2021, 5, 2), date(2021, 8, 1)],
)
FY22 = FiscalYear(
    2022,
    date(2021, 11, 1),
    date(2022, 10, 30),
    [date(2022, 1, 30), date(2022, 5, 1), date(2022, 7, 31)],
)


def _f(s, e, v, accn, filed, form="10-Q"):
    return {"start": s, "end": e, "val": v, "accn": accn, "filed": filed, "form": form}


def test_q4_eps_divides_net_income_to_common(tmp_path):
    """Q4 FY2021 has no tagged EPS; the preferred was anti-dilutive, so the numerator is
    FY $6,437M - nine months $4,523M to common, not net income (decision 205)."""
    k, q = ("21-000148", "2021-12-17"), ("21-000120", "2021-09-09")
    facts = {
        "NetIncomeLoss": [
            _f("2020-11-02", "2021-08-01", 4747e6, q[0], q[1]),
            _f("2020-11-02", "2021-10-31", 6736e6, k[0], k[1], "10-K"),
        ],
        "NetIncomeLossAvailableToCommonStockholdersBasic": [
            _f("2020-11-02", "2021-08-01", 4523e6, q[0], q[1]),
            _f("2020-11-02", "2021-10-31", 6437e6, k[0], k[1], "10-K"),
        ],
        "WeightedAverageNumberOfDilutedSharesOutstanding": [
            _f("2020-11-02", "2021-08-01", 429e6, q[0], q[1]),
            _f("2020-11-02", "2021-10-31", 429e6, k[0], k[1], "10-K"),
        ],
    }
    _, b = _builder(tmp_path, facts, {"WeightedAverageNumberOfDilutedSharesOutstanding": "shares"})
    qs = FY21.quarters()
    q4, prev = qs[3], qs[2].end
    filed = {
        m: b.quarter_value(FILED_METRICS[m], FY21, q4, prev, None)
        for m in ("net_income", "eps_diluted", "diluted_shares")
    }
    assert filed["net_income"].value == 1989e6
    assert filed["eps_diluted"].value is None
    b._eps_to_common(filed, FY21, q4, prev, None)
    eps = filed["eps_diluted"]
    assert eps.status == "derived"
    assert abs(eps.value * 10 - 1914 / 429) < 1e-9  # $4.46 before the 10-for-1 split
    assert "NetIncomeLossAvailableToCommonStockholdersBasic" in eps.formula


def test_q4_fy2022_diluted_shares_not_derived_across_bases(tmp_path):
    """The nine months FY2022 (435M) count the preferred as converted, the year (423M)
    does not: no Q4 is derived from the pair (company.yaml fact_exclusions)."""
    facts = {
        "WeightedAverageNumberOfDilutedSharesOutstanding": [
            _f("2021-11-01", "2022-07-31", 435e6, "0001730168-22-000094", "2022-09-08"),
            _f("2021-11-01", "2022-10-30", 423e6, "0001730168-22-000118", "2022-12-16", "10-K"),
        ]
    }
    _, b = _builder(tmp_path, facts, {"WeightedAverageNumberOfDilutedSharesOutstanding": "shares"})
    qs, _ = _quarters(b, "diluted_shares", FY22)
    assert qs[3].value is None


def test_owner_eps_rebuild_takes_the_derived_q4_claim(tmp_path):
    """Lue's Dec 13 run: owner EPS for Q4 FY2021 rebuilt $0.4743 against $0.4568 once
    diluted EPS divided the numerator to common (decision 205). The check now takes the
    same $75M preferred claim off owner net income (decision 208). Shares after the 10-for-1
    split, as the run printed them."""
    from terminal.checks import framework_checks
    from terminal.checks.rules import derived_numerators

    conn = connect(tmp_path / "t.db")
    s, e = "2021-08-02", "2021-10-31"
    conn.execute(
        'INSERT INTO periods (ticker, fiscal_period, period_type, start, "end") '
        "VALUES ('AVGO', '2021Q4', 'Q', ?, ?)",
        (s, e),
    )
    vals = {  # metric -> (value, status, refs)
        "net_income": (1989e6, "filed", "[]"),
        "diluted_shares": (4290e6, "derived", "[]"),
        "eps_diluted": (1914 / 4290, "derived", "[]"),
        "owner_net_income": (2034.76e6, "derived", '["adj:x"]'),
        "owner_eps": (0.45682051282051284, "derived", '["adj:x"]'),
    }
    for m, (v, st, refs) in vals.items():
        conn.execute(
            "INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start, "
            '"end", value, unit, status, input_refs) VALUES '
            "('AVGO', ?, 'reported', 'Q', '2021Q4', ?, ?, ?, 'USD', ?, ?)",
            (m, s, e, v, st, refs),
        )
    for end, v, accn in (("2021-08-01", 4523e6, "21-000120"), ("2021-10-31", 6437e6, "21-000148")):
        conn.execute(
            'INSERT INTO facts (ticker, taxonomy, concept, unit, start, "end", value, form, '
            "accession, filed, is_original, is_latest) VALUES ('AVGO', 'us-gaap', "
            "'NetIncomeLossAvailableToCommonStockholdersBasic', 'USD', '2020-11-02', ?, ?, "
            "'10-Q', ?, '2021-12-17', 1, 1)",
            (end, v, f"0001730168-{accn}"),
        )
    conn.commit()
    assert derived_numerators(conn, "AVGO")[(s, e)] == 1914e6
    (r,) = framework_checks.owner_eps_rebuild(conn, "AVGO")
    assert r.status == "pass" and abs(r.actual - 0.45682) < 1e-4
    # a filed EPS quarter keeps the old rule: no derived claim is taken
    conn.execute("UPDATE quarters SET status='filed' WHERE metric='eps_diluted'")
    (r,) = framework_checks.owner_eps_rebuild(conn, "AVGO")
    assert r.status == "fail"
