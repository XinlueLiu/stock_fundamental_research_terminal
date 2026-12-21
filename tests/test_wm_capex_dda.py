"""WM: capex from the cash flow tag (the FY2016-2022 10-Ks also tag a different annual-only
figure as PaymentsToAcquirePropertyPlantAndEquipment), and 2025 depreciation kept as first
filed while the 2026 10-Qs re-file 2025's year-to-date figures with accretion and the
FY2025 10-K has none (company.yaml, decision 136)."""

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

# SEC companyconcept, CIK 0000823768, $M: (start, end, value, accession, filed, form).
# Filing dates are approximate except the order, which is what the build reads.
DDA = [
    ("2025-01-01", "2025-03-31", 656, "0001558370-25-005805", "2025-04-29", "10-Q"),
    ("2025-01-01", "2025-06-30", 1364, "0001558370-25-009726", "2025-07-29", "10-Q"),
    ("2025-04-01", "2025-06-30", 708, "0001558370-25-009726", "2025-07-29", "10-Q"),
    ("2025-01-01", "2025-09-30", 2093, "0001104659-25-103136", "2025-10-28", "10-Q"),
    ("2025-07-01", "2025-09-30", 729, "0001104659-25-103136", "2025-10-28", "10-Q"),
    ("2025-01-01", "2025-12-31", 2863, "0001104659-26-012049", "2026-02-10", "10-K"),
    ("2025-01-01", "2025-03-31", 691, "0001104659-26-051283", "2026-04-28", "10-Q"),
    ("2026-01-01", "2026-03-31", 735, "0001104659-26-051283", "2026-04-28", "10-Q"),
    ("2025-01-01", "2025-06-30", 1435, "0001104659-26-088016", "2026-07-28", "10-Q"),
    ("2026-01-01", "2026-06-30", 1512, "0001104659-26-088016", "2026-07-28", "10-Q"),
    ("2025-01-01", "2025-09-30", 2199, "0001628280-26-067830", "2026-10-28", "10-Q"),
    ("2026-01-01", "2026-09-30", 2304, "0001628280-26-067830", "2026-10-28", "10-Q"),
]
CAPEX_PPE = [("2022-01-01", "2022-12-31", 2809, "0001558370-23-000964", "2023-02-02", "10-K")]
CAPEX = [
    ("2022-01-01", "2022-09-30", 1725, "0001558370-22-015389", "2022-10-26", "10-Q"),
    ("2022-01-01", "2022-12-31", 2587, "0001558370-23-000964", "2023-02-02", "10-K"),
]
OPERATING_COSTS = [
    ("2025-01-01", "2025-03-31", 3647, "0001558370-25-005805", "2025-04-29", "10-Q"),
    ("2025-01-01", "2025-06-30", 7486, "0001558370-25-009726", "2025-07-29", "10-Q"),
    ("2025-04-01", "2025-06-30", 3839, "0001558370-25-009726", "2025-07-29", "10-Q"),
    ("2025-01-01", "2025-09-30", 11319, "0001104659-25-103136", "2025-10-28", "10-Q"),
    ("2025-07-01", "2025-09-30", 3833, "0001104659-25-103136", "2025-10-28", "10-Q"),
    ("2025-01-01", "2025-12-31", 15012, "0001104659-26-012049", "2026-02-09", "10-K"),
    ("2025-01-01", "2025-03-31", 3612, "0001104659-26-051283", "2026-04-29", "10-Q"),
    ("2025-01-01", "2025-06-30", 7415, "0001104659-26-088016", "2026-07-29", "10-Q"),
    ("2025-04-01", "2025-06-30", 3803, "0001104659-26-088016", "2026-07-29", "10-Q"),
    ("2025-01-01", "2025-09-30", 11213, "0001628280-26-067830", "2026-10-28", "10-Q"),
    ("2025-07-01", "2025-09-30", 3798, "0001628280-26-067830", "2026-10-28", "10-Q"),
]


def _facts(rows):
    return [
        {"start": s, "end": e, "val": v * 1_000_000, "accn": a, "filed": f, "form": fm}
        for s, e, v, a, f, fm in rows
    ]


def _year(conn, company, metric, y):
    b = Builder(FactIndex(conn, "WM", company.config.fact_exclusions), company)
    ends = [date(y, 3, 31), date(y, 6, 30), date(y, 9, 30)]
    fy = FiscalYear(y, date(y, 1, 1), date(y, 12, 31), ends)
    qs = fy.quarters()
    mdef = FILED_METRICS[metric]
    vals = [
        b.quarter_value(mdef, fy, q, qs[i - 1].end if i else None, None) for i, q in enumerate(qs)
    ]
    total = b.fy_value(mdef, fy, vals[-1]).value
    return [None if v.value is None else round(v.value / 1e6) for v in vals], (
        None if total is None else round(total / 1e6)
    )


def test_wm_2025_depreciation_stays_as_first_filed(tmp_path):
    conn = connect(tmp_path / "t.db")
    store_facts(conn, "WM", payload({"DepreciationDepletionAndAmortization": _facts(DDA)}))
    company = load_company(ROOT / "companies" / "WM")
    qs, total = _year(conn, company, "depreciation_amortization", 2025)
    assert qs == [656, 708, 729, 770]
    assert total == 2863 == sum(qs)
    # 2026 is on the new basis (with accretion), from the year-to-date figures
    assert _year(conn, company, "depreciation_amortization", 2026)[0][:3] == [735, 777, 792]


def test_wm_capex_is_the_cash_flow_line(tmp_path):
    conn = connect(tmp_path / "t.db")
    store_facts(
        conn,
        "WM",
        payload(
            {
                "PaymentsToAcquirePropertyPlantAndEquipment": _facts(CAPEX_PPE),
                "PaymentsToAcquireProductiveAssets": _facts(CAPEX),
            }
        ),
    )
    company = load_company(ROOT / "companies" / "WM")
    qs, total = _year(conn, company, "capex", 2022)
    assert total == 2587
    assert qs[3] == 2587 - 1725  # Q4 = FY - nine months, both from the cash flow line


def test_wm_2025_operating_costs_stay_on_same_basis_as_depreciation(tmp_path):
    conn = connect(tmp_path / "t.db")
    store_facts(conn, "WM", payload({"CostOfGoodsAndServicesSold": _facts(OPERATING_COSTS)}))
    company = load_company(ROOT / "companies" / "WM")
    qs, total = _year(conn, company, "cost_of_revenue", 2025)
    # Q4 cross-check: operations statement in Form 8-K 0001104659-26-007476, Ex. 99.1.
    assert qs == [3647, 3839, 3833, 3693]
    assert total == 15012 == sum(qs)
