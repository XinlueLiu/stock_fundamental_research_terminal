"""ASML's typed quarters (decisions 110, 128): a 20-F filer under US GAAP in euros whose
13-week quarters end on a Sunday. The file ties to the 20-F years, and the loader and the
calendar turn it into quarters with ASML's own start and end dates."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

import pytest
import yaml

from terminal.company import Company, CompanyConfig, ThesisFile
from terminal.normalize.build import Builder, FactIndex
from terminal.normalize.periods import build_calendar
from terminal.sec.facts import store_facts
from terminal.sec.typed import US_GAAP_CONCEPTS, rows_of, store_typed_facts
from terminal.store import connect

DIR = Path(__file__).resolve().parent.parent / "companies" / "ASML"
DOC = yaml.safe_load((DIR / "filed_quarters.yaml").read_text())
BY = {r["period"]: r for r in DOC["reports"]}
MANUAL = yaml.safe_load((DIR / "manual_kpis.yaml").read_text())

# ASML's 20-F years in companyfacts (us-gaap, EUR millions), read Dec 12, 2026 through
# companyconcept: the quarters must add up to these exactly (to the printed 0.1M).
FY = {
    2023: dict(revenue=27558.5, net_income=7839.0, operating_income=9042.3,
               cost_of_revenue=13422.4, income_tax=1435.8, pretax_income=9083.5, rd=3980.6,
               cfo=5443.4, capex=2155.6, sbc=134.8, depreciation_amortization=739.8,
               treasury_purchase=1000.0),
    2024: dict(revenue=28262.9, net_income=7571.6, operating_income=9022.6,
               cost_of_revenue=13770.9, income_tax=1680.6, pretax_income=9042.4, rd=4303.7,
               cfo=11166.2, capex=2067.2, sbc=172.6, depreciation_amortization=918.6,
               treasury_purchase=500.0),
    2025: dict(revenue=32667.3, net_income=9609.4, operating_income=11301.4,
               cost_of_revenue=15409.3, income_tax=2013.4, pretax_income=11406.1, rd=4698.8,
               cfo=12658.5, capex=1573.6, sbc=202.3, depreciation_amortization=1025.9,
               treasury_purchase=5950.0),
}  # fmt: skip


def test_every_quarter_from_2023_is_there_and_the_quarters_join_up():
    want = [f"{y}Q{q}" for y in (2023, 2024, 2025) for q in (1, 2, 3, 4)]
    assert list(BY) == want + ["2026Q1", "2026Q2", "2026Q3"]
    prev_end = None
    for p, r in BY.items():
        start, end = date.fromisoformat(str(r["start"])), date.fromisoformat(str(r["end"]))
        if p.endswith("Q1"):
            assert start == date(int(p[:4]), 1, 1), p
        else:
            assert start == prev_end + timedelta(days=1), p
        if p.endswith("Q4"):
            assert end == date(int(p[:4]), 12, 31) and "instant" not in r, p
        else:
            assert end.weekday() == 6, p  # a Sunday
        assert 80 <= (end - start).days + 1 <= 100, p
        for block in ("instant", "three_months"):
            assert set(r.get(block) or {}) <= set(US_GAAP_CONCEPTS), p
        prev_end = end


@pytest.mark.parametrize("year", sorted(FY))
def test_quarters_add_up_to_the_20f_year(year):
    for k, want in FY[year].items():
        got = sum(BY[f"{year}Q{q}"]["three_months"][k] for q in (1, 2, 3, 4))
        assert got == pytest.approx(want, abs=0.15), (year, k)


@pytest.mark.parametrize("period", list(BY))
def test_eps_is_net_income_over_diluted_shares(period):
    t = BY[period]["three_months"]
    # shares are printed to 0.1M, so EPS from the printed figures is good to about 0.02
    assert t["net_income"] / t["diluted_shares"] == pytest.approx(t["diluted_eps"], abs=0.02)


def test_statement_lines_hang_together():
    for p, r in BY.items():
        t = r["three_months"]
        assert t["income_tax"] < t["pretax_income"] and t["rd"] < t["revenue"], p
        if "instant" in r:
            i = r["instant"]
            assert i["cash"] < i["current_assets"] < i["total_assets"], p
            assert i["equity"] < i["total_assets"], p


def test_system_and_service_sales_add_up_to_total_sales():
    by = {(m["metric"], m["period"]): m["value"] for m in MANUAL}
    for p, r in BY.items():
        total = by[("system_sales", p)] + by[("ibm_sales", p)]
        assert total == pytest.approx(r["three_months"]["revenue"], abs=0.15), p


def test_the_mistral_gain_is_inside_q3_2026_pretax_income():
    """Q3 2026: income from operations EUR5,172.8M + gain on equity investments EUR509.7M +
    interest and other EUR68.2M = income before income taxes EUR5,750.7M (ASML Q3 2026 US
    GAAP statements); adjustments.yaml takes the gain out of owner EPS."""
    t = BY["2026Q3"]["three_months"]
    assert t["operating_income"] + 509.7 + 68.2 == pytest.approx(t["pretax_income"], abs=0.05)
    adj = yaml.safe_load((DIR / "adjustments.yaml").read_text())
    assert [(a["period"], a["amount_pretax_musd"]) for a in adj] == [("2026Q3", 509.7)]


def test_us_gaap_rows_take_the_quarter_start_from_the_file():
    doc = {
        "scale": 1e6,
        "reports": [
            {
                "period": "2026Q2",
                "start": "2026-03-30",
                "end": "2026-06-28",
                "filed": "2026-07-15",
                "instant": {"cash": 2},
                "three_months": {"revenue": 9, "diluted_eps": 7.58, "diluted_shares": 384.9},
            }
        ],
    }
    rows = {(r[2], r[4], r[5]): r for r in rows_of(doc, "ASML", "EUR", "12-31", "us-gaap")}
    rev = rows[("RevenueFromContractWithCustomerExcludingAssessedTax", "2026-03-30", "2026-06-28")]
    assert (rev[1], rev[3], rev[6], rev[7]) == ("us-gaap", "EUR", 9e6, "6-K")
    eps = rows[("EarningsPerShareDiluted", "2026-03-30", "2026-06-28")]
    assert (eps[3], eps[6]) == ("EUR/shares", 7.58)
    assert rows[("CashAndCashEquivalentsAtCarryingValue", None, "2026-06-28")][6] == 2e6
    with pytest.raises(ValueError, match="unknown figure"):  # an IFRS key in a us-gaap file
        rows_of({"reports": [doc["reports"][0] | {"instant": {"equity_parent": 1}}]},
                "ASML", "EUR", "12-31", "us-gaap")  # fmt: skip


def test_three_month_ends_inside_a_20f_year_are_its_quarter_ends():
    """A 20-F year with Sunday quarter ends (only Q1 starts on the year's first day): the
    calendar has ASML's four quarters, not one Q1 and a nine-month Q2."""
    durations = [
        (date(2025, 1, 1), date(2025, 12, 31), "20-F"),
        (date(2025, 1, 1), date(2025, 3, 30), "6-K"),
        (date(2025, 3, 31), date(2025, 6, 29), "6-K"),
        (date(2025, 6, 30), date(2025, 9, 28), "6-K"),
        (date(2025, 9, 29), date(2025, 12, 31), "6-K"),
        (date(2026, 1, 1), date(2026, 3, 29), "6-K"),
        (date(2026, 3, 30), date(2026, 6, 28), "6-K"),
    ]
    fy25, fy26 = build_calendar(durations)
    assert [(q.start, q.end) for q in fy25.quarters()] == [
        (date(2025, 1, 1), date(2025, 3, 30)),
        (date(2025, 3, 31), date(2025, 6, 29)),
        (date(2025, 6, 30), date(2025, 9, 28)),
        (date(2025, 9, 29), date(2025, 12, 31)),
    ]
    assert fy26.end is None and [q.end for q in fy26.quarters()] == [
        date(2026, 3, 29),
        date(2026, 6, 28),
    ]


def config() -> CompanyConfig:
    return CompanyConfig(
        ticker="ASML",
        name="ASML",
        cik="937966",
        fiscal_year_end="12-31",
        coverage_start="2023Q1",
        currency="EUR",
        taxonomy="us-gaap",
        fx_series="DEXUSEU",
        fx_inverted=True,
        adr_ratio=1,
    )


def _years() -> dict:
    """The three 20-F years as companyfacts carries them (revenue and net income only)."""
    rows = {"RevenueFromContractWithCustomerExcludingAssessedTax": "revenue",
            "NetIncomeLoss": "net_income"}  # fmt: skip
    gaap = {
        concept: {
            "units": {
                "EUR": [
                    {
                        "start": f"{y}-01-01",
                        "end": f"{y}-12-31",
                        "val": FY[y][k] * 1e6,
                        "accn": f"f{y}",
                        "filed": f"{y + 1}-02-20",
                        "form": "20-F",
                    }  # fmt: skip
                    for y in FY
                ]
            }
        }
        for concept, k in rows.items()
    }
    return {"facts": {"us-gaap": gaap, "dei": {}}}


def test_the_build_has_asmls_quarters_from_the_real_file(tmp_path):
    conn = connect(tmp_path / "t.db")
    store_facts(conn, "ASML", _years())
    store_typed_facts(conn, "ASML", DIR / "filed_quarters.yaml", "EUR", "12-31", "us-gaap")
    company = Company(config=config(), adjustments=[], manual_kpis=[], thesis=ThesisFile())
    res = Builder(FactIndex(conn, "ASML"), company).build()
    q = res.periods["2026Q3"]
    assert (q.start, q.end) == (date(2026, 6, 29), date(2026, 9, 27))
    assert (res.periods["2025Q4"].start, res.periods["2025Q4"].end) == (
        date(2025, 9, 29),
        date(2025, 12, 31),
    )
    val = res.values
    assert val[("reported", "2026Q3", "revenue")].value == pytest.approx(11_662.0e6)
    assert val[("reported", "2025Q4", "revenue")].value == pytest.approx(9_718.1e6)
    assert val[("reported", "2025FY", "revenue")].value == pytest.approx(32_667.3e6)
    assert val[("reported", "2024Q3", "eps_diluted")].value == 5.28
    assert val[("reported", "2026Q2", "cash")].value == pytest.approx(6_671.9e6)
