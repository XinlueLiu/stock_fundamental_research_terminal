"""Constellation's typed figures (decisions 120, 121): the file cross-foots, the two debt
layouts give the same totals, and the built fourth quarters match the releases' headlines."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from terminal.checks import rules
from terminal.company import load_company
from terminal.normalize.build import Builder, FactIndex, write
from terminal.sec.typed import CONCEPTS, store_typed_facts
from terminal.store import connect

DIR = Path(__file__).resolve().parent.parent / "companies" / "CNSWF"
DOC = yaml.safe_load((DIR / "filed_quarters.yaml").read_text())
FIRST = [r for r in DOC["reports"] if "comparative_of" not in r]
BY = {r["period"]: r for r in FIRST}
LATER = {r["period"]: r for r in DOC["reports"] if "comparative_of" in r}
FLOWS = [
    "revenue",
    "operating_income",
    "pretax_income",
    "income_tax",
    "ni_parent",
    "cfo",
    "capex",
    "dividends_paid",
]
SHARES = 21.19153  # millions


def test_every_period_is_there_with_known_figures():
    want = [f"{y}Q{q}" for y in (2024, 2025, 2026) for q in (1, 2, 3)] + ["2024FY", "2025FY"]
    assert sorted(BY) == sorted(want)
    for r in DOC["reports"]:
        for block in ("instant", "three_months", "year_to_date"):
            assert set(r.get(block) or {}) <= set(CONCEPTS), r["period"]


@pytest.mark.parametrize(
    "r", DOC["reports"], ids=lambda r: r["accession"] if "accession" in r else r["period"]
)
def test_eps_times_shares_is_net_income_to_owners(r):
    for block in ("three_months", "year_to_date"):
        b = r.get(block) or {}
        if "diluted_eps" in b:
            assert b["diluted_shares"] == SHARES
            # EPS printed to the cent, net income to the million
            assert abs(b["diluted_eps"] * SHARES - b["ni_parent"]) <= 0.005 * SHARES + 0.5


def test_quarters_add_up_to_year_to_date():
    """Within rounding, with the restated Q1 2025 (the first-printed one is 21M short)."""
    q1 = {**BY, **{p: r for p, r in LATER.items() if p.endswith("Q1")}}  # restated Q1 2025
    for y in (2024, 2025, 2026):
        for f in FLOWS:
            h1 = BY[f"{y}Q2"]["year_to_date"][f]
            # each period is rounded to the million on its own (2024: 2,353 + 2,468 = 4,821
            # against 4,822 printed for six months)
            assert abs(q1[f"{y}Q1"]["three_months"][f] + BY[f"{y}Q2"]["three_months"][f] - h1) <= 2
            assert abs(h1 + BY[f"{y}Q3"]["three_months"][f] - BY[f"{y}Q3"]["year_to_date"][f]) <= 2


def test_the_q1_2025_restatement_is_the_one_the_six_months_used():
    first, later = BY["2025Q1"]["three_months"], LATER["2025Q1"]["three_months"]
    assert (first["ni_parent"], later["ni_parent"]) == (115, 136)
    assert (
        later["ni_parent"]
        == BY["2025Q2"]["year_to_date"]["ni_parent"] - BY["2025Q2"]["three_months"]["ni_parent"]
    )


def test_both_debt_layouts_give_the_same_dec_2024_totals():
    old, new = BY["2024FY"]["instant"], LATER["2024FY"]["instant"]
    assert (
        old["debt_with_recourse_incl_irga_current"]
        == new["debt_with_recourse_current"] + new["irga_liability_current"]
    )
    assert (
        old["debt_with_recourse_incl_irga_noncurrent"]
        == new["debt_with_recourse_noncurrent"] + new["irga_liability_noncurrent"]
    )


@pytest.fixture(scope="module")
def store(tmp_path_factory):
    conn = connect(tmp_path_factory.mktemp("cnswf") / "t.db")
    store_typed_facts(conn, "CNSWF", DIR / "filed_quarters.yaml", "USD", "12-31")
    company = load_company(DIR)
    res = Builder(FactIndex(conn, "CNSWF"), company).build()
    write(conn, "CNSWF", res)
    return conn, company, res


@pytest.fixture(scope="module")
def built(store):
    _, _, res = store
    return {(k[1], k[2]): v for k, v in res.values.items() if k[0] == "reported"}


def test_eps_rebuilds_within_net_income_rounding(store):
    """Lue's Mac run, Dec 12: FY2024, FY2025, 2025Q2 and 2025Q3 missed $0.01 by up to
    $0.018, because net income is printed in whole millions (decision 160)."""
    conn, company, _ = store
    tight = {r.period: r.status for r in rules.eps_rebuild(conn, "CNSWF")}
    assert tight["2025Q2"] == "fail"  # 56 / 21.19 = 2.643 against 2.66
    checked = rules.eps_rebuild(conn, "CNSWF", rounding=company.config.rounding_tolerances)
    assert {r.status for r in checked} == {"pass"}
    assert len(checked) == 11  # nine quarters and two years (Q4 EPS is derived)


def test_fourth_quarters_match_the_release_headlines(built):
    # Q4 headlines printed in the FY2024 and FY2025 releases (US$M; EPS in US$)
    for p, rev, ni, cfo, eps in (
        ("2024Q4", 2703, 285, 678, 13.44),
        ("2025Q4", 3177, 110, 788, 5.19),
    ):
        assert built[(p, "revenue")].value == rev * 1e6
        assert built[(p, "net_income")].value == ni * 1e6
        assert built[(p, "operating_cash_flow")].value == cfo * 1e6
        assert built[(p, "eps_diluted")].value == pytest.approx(eps, abs=0.02)


def test_debt_and_equity_totals(built):
    # 2024Q1: earlier layout (276 incl. the liability + 348); 2026Q3: split layout
    assert built[("2024Q1", "short_term_debt")].value == 624e6
    assert built[("2026Q3", "short_term_debt")].value == (0 + 741 + 433) * 1e6
    assert built[("2026Q3", "long_term_debt")].value == (1472 + 554 + 2094) * 1e6
    assert built[("2024Q4", "short_term_debt")].value == 622e6  # the later, split figures
    assert built[("2026Q3", "stockholders_equity")].value == (99 + 72 + 4136) * 1e6
    assert built[("2026Q3", "shares_outstanding")].value == pytest.approx(21_191_530)
