"""Normalization on a synthetic company with a June fiscal year and a 2-for-1 split."""

from __future__ import annotations

from datetime import date

import pytest

from terminal.checks import rules
from terminal.company import Company, CompanyConfig, ConceptSum, ThesisFile
from terminal.judgment.adjustments import Adjustment
from terminal.normalize.build import Builder, FactIndex, write
from terminal.normalize.periods import build_calendar, months
from terminal.normalize.shares import q4_from_fy_and_9m, split_factor
from terminal.sec.facts import store_facts
from terminal.store import connect
from tests.conftest import payload

PRE, POST = "2024-05-01", "2024-08-20"  # filing dates around the split (2024-08-01)


def row(start, end, val, accn, filed, form="10-Q"):
    r = {"end": end, "val": val, "accn": accn, "filed": filed, "form": form}
    if start:
        r["start"] = start
    return r


def company(adjustments=()):
    cfg = CompanyConfig(
        ticker="TST",
        name="Test",
        cik="1",
        fiscal_year_end="06-30",
        coverage_start="2024Q1",
        splits=[{"ratio": 2, "effective": "2024-08-01", "source": "test"}],
    )
    return Company(config=cfg, adjustments=list(adjustments), manual_kpis=[], thesis=ThesisFile())


FY = ("2023-07-01", "2024-06-30")
Q_ENDS = ["2023-09-30", "2023-12-31", "2024-03-31"]
Q_STARTS = ["2023-07-01", "2023-10-01", "2024-01-01", "2024-04-01"]


def facts():
    a = ["a1", "a2", "a3"]
    filed = ["2023-10-20", "2024-01-20", "2024-04-20"]
    ocf = [
        row(FY[0], e, v, a[i], filed[i])
        for i, (e, v) in enumerate(zip(Q_ENDS, [10, 25, 45], strict=True))
    ]
    ocf.append(row(*FY, 70, "k1", POST, "10-K"))
    ocf.append(row("2024-07-01", "2024-09-30", 12, "a4", "2024-10-20"))  # open FY2025
    capex = [
        row(FY[0], e, v, a[i], filed[i])
        for i, (e, v) in enumerate(zip(Q_ENDS, [1, 2, 3], strict=True))
    ]
    capex.append(row(*FY, 4, "k1", POST, "10-K"))
    rev = []
    for i, e in enumerate(Q_ENDS):
        rev.append(row(Q_STARTS[i], e, 100, a[i], filed[i]))  # tagged 3-month
        rev.append(row(FY[0], e, 100 * (i + 1), a[i], filed[i]))
    rev.append(row(*FY, 400, "k1", POST, "10-K"))
    shares = [row(Q_STARTS[i], e, 100, a[i], filed[i]) for i, e in enumerate(Q_ENDS)]
    shares.append(row(FY[0], Q_ENDS[2], 100, "a3", "2024-04-20"))  # 9M, pre-split
    shares.append(row(*FY, 202, "k1", POST, "10-K"))  # FY, post-split
    return payload(
        {
            "NetCashProvidedByUsedInOperatingActivities": ocf,
            "PaymentsToAcquirePropertyPlantAndEquipment": capex,
            "Revenues": rev,
            "WeightedAverageNumberOfDilutedSharesOutstanding": shares,
        },
        unit_map={"WeightedAverageNumberOfDilutedSharesOutstanding": "shares"},
    )


@pytest.fixture
def built(tmp_path):
    def _run(doc=None, adjustments=()):
        conn = connect(tmp_path / "t.db")
        store_facts(conn, "TST", doc or facts())
        c = company(adjustments)
        res = Builder(FactIndex(conn, "TST"), c).build()
        write(conn, "TST", res)
        return conn, res

    return _run


def v(res, fp, m, view="reported"):
    return res.values[(view, fp, m)]


def test_months_buckets():
    assert months(date(2024, 1, 1), date(2024, 3, 31)) == 3
    assert months(date(2023, 7, 1), date(2024, 6, 30)) == 12
    assert months(date(2024, 1, 1), date(2024, 2, 15)) is None


def test_calendar_june_year_and_open_year(built):
    _, res = built()
    labels = [(fy.label, fy.complete) for fy in res.years]
    assert labels == [(2024, True), (2025, False)]
    assert [q.label for q in res.quarters] == ["2024Q1", "2024Q2", "2024Q3", "2024Q4", "2025Q1"]


def test_52_53_week_calendar():
    # Fiscal year ending on the last Saturday of September.
    d = [
        (date(2023, 10, 1), date(2024, 9, 28), "10-K"),
        (date(2023, 10, 1), date(2023, 12, 30), "10-Q"),
        (date(2024, 9, 29), date(2024, 12, 28), "10-Q"),
    ]
    fys = build_calendar(d)
    assert [(f.label, f.end) for f in fys] == [(2024, date(2024, 9, 28)), (2025, None)]


def test_52_53_week_year_ending_early_january():
    # Saturday nearest Dec 31 (Cadence): fiscal 2020 ended Jan 2, 2021, fiscal 2021 Jan 1, 2022.
    d = [
        (date(2019, 12, 29), date(2021, 1, 2), "10-K"),
        (date(2021, 1, 3), date(2022, 1, 1), "10-K"),
        (date(2022, 1, 2), date(2022, 12, 31), "10-K"),
        (date(2023, 1, 1), date(2023, 4, 1), "10-Q"),
    ]
    fys = build_calendar(d)
    assert [f.label for f in fys] == [2020, 2021, 2022, 2023]


def test_same_line_concepts_q4_across_tags(tmp_path):
    # The 10-Qs tag R&D one way, the 10-K another (CDNS): Q4 = 10-K year - 10-Q nine months,
    # only when company.yaml says the two tags are one line (decision 102).
    doc = facts()
    rd_q = "ResearchAndDevelopmentExpense"
    rd_k = "ResearchAndDevelopmentExpenseSoftwareExcludingAcquiredInProcessCost"
    filed = ["2023-10-20", "2024-01-20", "2024-04-20"]
    ytd = [row(FY[0], e, 30 * (i + 1), f"a{i + 1}", filed[i]) for i, e in enumerate(Q_ENDS)]
    doc["facts"]["us-gaap"][rd_q] = {"units": {"USD": ytd}}
    doc["facts"]["us-gaap"][rd_k] = {"units": {"USD": [row(*FY, 130, "k1", POST, "10-K")]}}

    def q4(same_line):
        conn = connect(tmp_path / f"t{same_line}.db")
        store_facts(conn, "TST", doc)
        c = company()
        c.config.concept_overrides = {"tech_dev": [rd_q, rd_k]}
        c.config.same_line_concepts = {"tech_dev": "test"} if same_line else {}
        return Builder(FactIndex(conn, "TST"), c).build().values[("reported", "2024Q4", "tech_dev")]

    assert q4(True).value == 40 and q4(True).status == "derived"
    assert q4(False).value is None


def test_concept_sums_add_lines_and_blank_when_a_part_is_missing(tmp_path):
    # CDNS amortization: operating-expense line + cost-of-revenue line (decision 102).
    doc = facts()
    opex, cor = "AmortizationOfIntangibleAssets", "CostOfGoodsAndServicesSoldAmortization"
    filed = ["2023-10-20", "2024-01-20", "2024-04-20"]
    doc["facts"]["us-gaap"][opex] = {
        "units": {
            "USD": [row(Q_STARTS[i], e, 3, f"a{i + 1}", filed[i]) for i, e in enumerate(Q_ENDS)]
        }
    }
    doc["facts"]["us-gaap"][cor] = {  # not tagged in Q1
        "units": {"USD": [row(Q_STARTS[i], Q_ENDS[i], 5, f"a{i + 1}", filed[i]) for i in (1, 2)]}
    }
    conn = connect(tmp_path / "t.db")
    store_facts(conn, "TST", doc)
    c = company()
    c.config.concept_sums = {
        "intangible_amortization": ConceptSum(concepts=[opex, cor], reason="t")
    }
    res = Builder(FactIndex(conn, "TST"), c).build()
    assert v(res, "2024Q2", "intangible_amortization").value == 8
    assert v(res, "2024Q1", "intangible_amortization").value is None


def test_concept_sums_fall_back_to_an_earlier_presentation(tmp_path):
    # Constellation (decision 122): the membership liability is its own line in the later
    # reports and inside "debt with recourse" in the earlier ones.
    doc = facts()
    a, b, combined = "LineA", "LineB", "LineAInclB"
    filed = ["2023-10-20", "2024-01-20", "2024-04-20"]
    doc["facts"]["us-gaap"][a] = {  # split presentation from Q2 on
        "units": {"USD": [row(Q_STARTS[i], Q_ENDS[i], 3, f"a{i + 1}", filed[i]) for i in (1, 2)]}
    }
    doc["facts"]["us-gaap"][b] = {
        "units": {"USD": [row(Q_STARTS[i], Q_ENDS[i], 4, f"a{i + 1}", filed[i]) for i in (1, 2)]}
    }
    doc["facts"]["us-gaap"][combined] = {  # earlier presentation, Q1 and Q2
        "units": {"USD": [row(Q_STARTS[i], Q_ENDS[i], 9, f"a{i + 1}", filed[i]) for i in (0, 1)]}
    }
    conn = connect(tmp_path / "t.db")
    store_facts(conn, "TST", doc)
    c = company()
    c.config.concept_sums = {
        "intangible_amortization": ConceptSum(concepts=[a, b], or_concepts=[combined], reason="t")
    }
    res = Builder(FactIndex(conn, "TST"), c).build()
    assert v(res, "2024Q1", "intangible_amortization").value == 9  # earlier presentation
    assert v(res, "2024Q2", "intangible_amortization").value == 7  # split lines win
    assert v(res, "2024Q3", "intangible_amortization").value == 7


def test_a_debt_line_printed_only_when_there_is_an_amount(tmp_path):
    """MSFT: commercial paper and the current part of its notes are two lines; the build took the
    first and lost the other. The paper's tag changed, and a note repeats it rounded."""
    doc, us = facts(), {}
    filed = ["2023-10-20", "2024-01-20", "2024-04-20"]
    for concept, vals in {
        "ShortTermBorrowings": (4, 5, None),
        "CommercialPaper": (4.1, None, None),
        "LongTermDebtCurrent": (1, None, 2),
    }.items():
        us[concept] = {
            "units": {
                "USD": [
                    row(None, Q_ENDS[i], x, f"a{i + 1}", filed[i])
                    for i, x in enumerate(vals)
                    if x is not None
                ]
            }
        }
    doc["facts"]["us-gaap"].update(us)
    conn = connect(tmp_path / "t.db")
    store_facts(conn, "TST", doc)
    c = company()
    paper, current = ["ShortTermBorrowings", "CommercialPaper"], "LongTermDebtCurrent"
    lines = {"concepts": [paper[0], current], "or_concepts": [paper[1], current], "reason": "t"}

    def built(**kw):
        c.config.concept_sums = {"short_term_debt": ConceptSum(**lines, **kw)}
        res = Builder(FactIndex(conn, "TST"), c).build()
        return [v(res, f"2024Q{q}", "short_term_debt").value for q in (1, 2, 3)]

    assert built() == [5, None, None]
    assert built(if_printed=[*paper, current]) == [5, 5, 2]
    with pytest.raises(ValueError, match="not a part of the sum"):
        ConceptSum(concepts=["A"], reason="t", if_printed=["B"])


def test_decumulation(built):
    _, res = built()
    assert [v(res, f"2024Q{i}", "operating_cash_flow").value for i in range(1, 5)] == [
        10,
        15,
        20,
        25,
    ]
    q4 = v(res, "2024Q4", "operating_cash_flow")
    assert q4.status == "derived" and "YTD" in q4.formula
    assert v(res, "2024Q1", "operating_cash_flow").status == "filed"


def test_tagged_three_month_preferred_and_checked(built):
    _, res = built()
    r = v(res, "2024Q2", "revenue")
    assert r.status == "filed" and r.value == 100 and r.alt == 100


def test_q4_diluted_shares_split_adjusted(built):
    _, res = built()
    assert v(res, "2024Q1", "diluted_shares").value == 200  # 100 x 2, pre-split filing
    q4 = v(res, "2024Q4", "diluted_shares")
    assert q4.status == "derived"
    assert q4.value == q4_from_fy_and_9m(202, 200) == 208


def _shares_rows(doc):
    return doc["facts"]["us-gaap"]["WeightedAverageNumberOfDilutedSharesOutstanding"]["units"][
        "shares"
    ]


def test_unrestated_repeat_after_split_keeps_first_basis(built):
    """A post-split filing that repeats the pre-split number unchanged has not restated it
    (decision 152, Intuitive's 2021 10-K): still x2. A restated repeat is taken as is."""
    doc = facts()
    rows = _shares_rows(doc)
    rows.append(row(Q_STARTS[0], Q_ENDS[0], 100, "k1", POST, "10-K"))  # Q1 repeated as filed
    rows.append(row(Q_STARTS[1], Q_ENDS[1], 200, "k1", POST, "10-K"))  # Q2 restated (x2)
    _, res = built(doc)
    assert v(res, "2024Q1", "diluted_shares").value == 200
    assert v(res, "2024Q2", "diluted_shares").value == 200


def test_split_factor():
    from terminal.company import Split

    s = [Split(ratio=10, effective=date(2025, 11, 14), source="x")]
    assert split_factor(date(2025, 10, 22), s) == 10
    assert split_factor(date(2025, 11, 14), s) == 1


def test_fy_and_derived(built):
    _, res = built()
    assert v(res, "2024FY", "fcf").value == 66
    assert v(res, "2024Q4", "fcf").formula == "operating_cash_flow - capex"


def test_missing_value_is_null_with_reason(built):
    _, res = built()
    sbc = v(res, "2024Q1", "sbc")
    assert sbc.value is None and "ShareBasedCompensation" in sbc.null_reason
    assert v(res, "2024Q1", "fcf_ex_sbc").null_reason == "input missing: sbc"


def test_clean_view(built):
    adj = Adjustment(
        id="fee",
        period="2024Q2",
        item="fee",
        amount_pretax_musd=5e-6,
        in_line_items=["operating_cash_flow"],
        exclude_from=["fcf"],
        provenance="test",
    )
    _, res = built(adjustments=[adj])
    assert v(res, "2024Q2", "fcf", "clean").value == pytest.approx(
        v(res, "2024Q2", "fcf").value - 5
    )
    assert v(res, "2024Q2", "operating_cash_flow", "clean").value == 15  # not excluded
    assert v(res, "2024FY", "fcf", "clean").value == pytest.approx(61)
    assert v(res, "2024Q3", "fcf", "clean").value == v(res, "2024Q3", "fcf").value


def test_decumulation_check_catches_mismatch(built):
    doc = facts()
    rev = doc["facts"]["us-gaap"]["Revenues"]["units"]["USD"]
    for r in rev:  # tagged Q2 3-month value disagrees with YTD difference
        if r.get("start") == "2023-10-01":
            r["val"] = 101
    conn, _ = built(doc)
    res = rules.decumulation(conn, "TST")
    bad = [r for r in res if r.status == "fail"]
    assert [(r.metric, r.period) for r in bad] == [("revenue", "2024Q2")]


def test_quarter_sum_fails_and_holds(built):
    conn, _ = built()
    conn.execute("""UPDATE quarters SET value = value + 5e6 WHERE metric='capex'
                    AND fiscal_period='2024Q1' AND view='reported'""")
    res = rules.quarter_sum(conn, "TST")
    bad = [r for r in res if r.status == "fail"]
    assert {(r.metric, r.period) for r in bad} == {("capex", "2024FY")}
    held = rules.held(bad)
    assert {m for (_, m) in held} == {
        "capex",
        "fcf",
        "fcf_ex_sbc",
        "fcf_per_share",
        "fcf_ex_sbc_per_share",
    }


def test_40f_year_is_a_foreign_annual_year_with_calendar_quarters():
    # A Canadian issuer files a 40-F (BN, decision 116): read like a 20-F, its year has the
    # three calendar quarter ends, not one 12-month "Q1".
    d = [(date(2025, 1, 1), date(2025, 12, 31), "40-F")]
    fys = build_calendar(d)
    assert [(f.label, f.end) for f in fys] == [(2025, date(2025, 12, 31))]
    assert fys[0].ytd_ends == [date(2025, 3, 31), date(2025, 6, 30), date(2025, 9, 30)]


def test_40f_facts_feed_the_series():
    from terminal.sec.facts import PERIODIC_FORMS

    assert {"40-F", "40-F/A", "20-F", "6-K"} <= set(PERIODIC_FORMS)


def test_40f_half_year_6k_keeps_calendar_quarters():
    # Brookfield furnishes its half year in a 6-K with XBRL: six months and three months to
    # June 30. The June 30 end must be Q2 of three calendar quarters, not the end of a
    # six-month "Q1" (decision 118). The open year after it runs to its last filed quarter.
    d = [
        (date(2023, 1, 1), date(2023, 6, 30), "6-K"),
        (date(2023, 4, 1), date(2023, 6, 30), "6-K"),
        (date(2023, 1, 1), date(2023, 12, 31), "40-F"),
        (date(2024, 1, 1), date(2024, 6, 30), "6-K"),
    ]
    y23, y24 = build_calendar(d)
    assert y23.ytd_ends == [date(2023, 3, 31), date(2023, 6, 30), date(2023, 9, 30)]
    assert [(q.start, q.end) for q in y23.quarters()][1] == (date(2023, 4, 1), date(2023, 6, 30))
    assert y24.end is None
    assert [q.end for q in y24.quarters()] == [date(2024, 3, 31), date(2024, 6, 30)]


def test_unit_tolerance_follows_the_precision_a_company_files_at():
    # Meta files in whole millions and its PP&E depreciation in tens of millions: each rounded
    # figure can be off half a unit, so a check comparing n figures allows n half-units.
    rnd = {
        "default": {"unit_usd": 1e6, "reason": "whole millions"},
        "depreciation": {"unit_usd": 1e7, "reason": "tens of millions"},
    }
    assert rules.rounding_tolerance(rnd, "revenue", "2015Q2", figures=3)["usd"] == 1.5e6
    assert rules.rounding_tolerance(rnd, "depreciation", "2019FY", figures=5)["usd"] == 2.5e7
    # share counts and per-share figures are not dollars: the default does not reach them
    assert rules.rounding_tolerance(rnd, "diluted_shares", "2019FY", figures=5) is None
    assert rules.rounding_tolerance(rnd, "eps_diluted", "2019FY", figures=5) is None
    # a built metric adds its parts' tolerances (gross profit: revenue and cost of revenue)
    gp = rules.sum_tolerance(rnd, "gross_profit", "2024FY")
    assert gp["usd"] == 5e6 and "whole millions" in gp["reason"]
    # without a default, a built metric whose part has no entry keeps the plain check
    assert (
        rules.sum_tolerance({"revenue": {"usd": 3e6, "reason": "r"}}, "gross_profit", "x") is None
    )
    # companies without the entries are unchanged
    assert rules.rounding_tolerance({}, "revenue", "2015Q2", figures=3) is None


def test_quarter_sum_default_unit_tolerance(built):
    conn, _ = built()
    conn.execute("""UPDATE quarters SET value = value + 2e6 WHERE metric='capex'
                    AND fiscal_period='2024Q1' AND view='reported'""")
    assert [r.metric for r in rules.quarter_sum(conn, "TST") if r.status == "fail"]
    rnd = {"default": {"unit_usd": 1e6, "reason": "whole millions"}}
    assert not [r for r in rules.quarter_sum(conn, "TST", rnd) if r.status == "fail"]
    conn.execute("""UPDATE quarters SET value = value + 1e6 WHERE metric='capex'
                    AND fiscal_period='2024Q1' AND view='reported'""")  # now $3M: too far
    bad = [r for r in rules.quarter_sum(conn, "TST", rnd) if r.status == "fail"]
    assert {r.metric for r in bad} >= {"capex"}


def test_unit_tolerance_can_change_with_the_period():
    # decision 168: a company that moved from thousands to whole millions; before the first
    # step, or for a period that is not a quarter or year, the plain check stands
    rnd = {"default": {"unit_usd_from": {"2016Q1": 1000, "2020Q3": 1e6}, "reason": "r"}}
    assert rules.rounding_tolerance(rnd, "revenue", "2015Q4", figures=3) is None
    assert rules.rounding_tolerance(rnd, "revenue", "2020Q2", figures=3)["usd"] == 1500
    assert rules.rounding_tolerance(rnd, "revenue", "2020Q3", figures=3)["usd"] == 1.5e6
    # Q1-Q2 in thousands, Q3-Q4 in millions: the year's sum takes the coarser
    assert rules.rounding_tolerance(rnd, "revenue", "2020FY", figures=5)["usd"] == 2.5e6
    assert rules.rounding_tolerance(rnd, "revenue", "2020H1") is None
