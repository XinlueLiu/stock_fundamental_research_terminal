"""BN's typed quarters (Q1, Q3 and 2026 Q2 from the 6-K interim reports) and the yearly lines
its XBRL lacks (the annual reports): the file cross-foots with the half years, and
the build reads it, split-adjusting the pre-split reports."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from terminal.checks import rules
from terminal.company import load_company
from terminal.normalize.build import Builder, FactIndex, write
from terminal.sec.typed import CONCEPTS, store_typed_facts
from terminal.store import connect

DIR = Path(__file__).resolve().parent.parent / "companies" / "BN"
DOC = yaml.safe_load((DIR / "filed_quarters.yaml").read_text())
BY = {r["period"]: r for r in DOC["reports"]}

# The six months of 2023-2025 come from companyfacts (the half-year 6-Ks' XBRL), not this
# file: revenue, profit to shareholders and operating cash flow as the half-year reports print
# them (0001001085-23-000018, -24-000017, -25-022), so Q3 = nine months - six months is
# checked against the filed half year.
H1 = {
    2023: {"revenue": 46965, "ni_parent": 201, "cfo": 1524},
    2024: {"revenue": 45957, "ni_parent": 145, "cfo": 1016},
    2025: {"revenue": 36027, "ni_parent": 345, "cfo": 3705},
}


def test_every_period_is_there_with_known_figures():
    want = [f"{y}Q{q}" for y in (2023, 2024, 2025) for q in (1, 2, 3, 4)]
    want += [f"2026Q{q}" for q in (1, 2, 3)]
    want += [f"{y}FY" for y in range(2016, 2026)]
    want += [f"{y}Q4 release" for y in (2023, 2024, 2025)]
    assert sorted(BY) == sorted(want)
    for r in DOC["reports"]:
        for block in ("instant", "three_months", "year_to_date"):
            assert set(r.get(block) or {}) <= set(CONCEPTS), r["period"]


def test_only_the_own_report_carries_a_filing_accession():
    """Dec 31 balances are the next Q1 report's comparative column, under a typed accession;
    2023-2025 Q2 add only what the half-year XBRL lacks: common equity (tagged with a dimension)
    and stock pay. The years add buybacks, stock pay and 2016's net income to common
    and corporate borrowings."""
    for p, r in BY.items():
        if p.endswith("Q4"):
            assert r["accession"] == f"typed:BN:{int(p[:4]) + 1}Q1:prior-year", p
            assert "three_months" not in r and "year_to_date" not in r, p
        else:
            assert r["accession"].replace("-", "") in r["source"], p
        if p.endswith("Q2") and p != "2026Q2":
            assert set(r["three_months"]) == set(r["year_to_date"]) == {"sbc"}, p
            assert set(r["instant"]) == {"equity_parent", "corporate_cash"}, p
        if p.endswith("FY"):
            assert "three_months" not in r, p
            # BN's own cash at Dec 31; before 2022 the line covered another group of companies
            own = {"corporate_cash"} if int(p[:4]) >= 2022 else set()
            own |= (
                {"short_term_loans", "lt_bank_loans"} if p == "2016FY" else set()
            )  # tagged from 2017
            assert set(r.get("instant") or {}) == own, p
            assert set(r["year_to_date"]) <= {"treasury_purchase", "sbc", "ni_common"}, p


def test_third_quarter_is_nine_months_less_the_half_year():
    for y, h1 in H1.items():
        q3, m9 = BY[f"{y}Q3"]["three_months"], BY[f"{y}Q3"]["year_to_date"]
        for f, v in h1.items():
            assert m9[f] - v == q3[f], (y, f)
    h1, q1 = BY["2026Q2"]["year_to_date"], BY["2026Q1"]["three_months"]
    assert q1["revenue"] + BY["2026Q2"]["three_months"]["revenue"] == h1["revenue"]
    assert BY["2026Q3"]["year_to_date"]["revenue"] - h1["revenue"] == 20691


# Six months as the half-year 6-Ks tag them: net income to common, direct costs, common dividends.
H1_COMMON = {
    2023: {"ni_common": 119, "direct_costs": 39726, "common_dividends": 220},
    2024: {"ni_common": 61, "direct_costs": 38198, "common_dividends": 248},
    2025: {"ni_common": 263, "direct_costs": 27365, "common_dividends": 276},
}


def test_net_income_to_common_costs_and_dividends_cross_foot():
    for y, h1 in H1_COMMON.items():
        q3, m9 = BY[f"{y}Q3"]["three_months"], BY[f"{y}Q3"]["year_to_date"]
        for f in ("ni_common", "direct_costs"):
            assert m9[f] - h1[f] == q3[f], (y, f)
        # printed year to date only; a quarter is about half of the half year
        assert m9["common_dividends"] - h1["common_dividends"] == pytest.approx(
            h1["common_dividends"] / 2, abs=2
        )
    for p, r in BY.items():
        for block in ("three_months", "year_to_date"):
            b = r.get(block) or {}
            if "ni_common" in b and "ni_parent" in b:
                assert b["ni_common"] == pytest.approx(
                    b["ni_parent"] - b["preferred_dividends"], abs=1
                ), (p, block)


def test_stock_pay_adds_up():
    for y in (2023, 2024, 2025, 2026):
        q = [BY[f"{y}Q{n}"]["three_months"]["sbc"] for n in (1, 2, 3)]
        assert sum(q) == BY[f"{y}Q3"]["year_to_date"]["sbc"], y
        if y < 2026:
            assert BY[f"{y}FY"]["year_to_date"]["sbc"] > sum(q), y


@pytest.mark.parametrize(
    "r",
    [r for r in DOC["reports"] if "ni_parent" in (r.get("three_months") or {})],
    ids=lambda r: r["period"],
)
def test_eps_times_diluted_shares_is_profit_less_preferred_plus_exchangeable(r):
    for block in ("three_months", "year_to_date"):
        b = r.get(block) or {}
        if "diluted_eps" in b:
            # EPS printed to the cent; shares in millions
            assert b["diluted_eps"] * b["diluted_shares"] == pytest.approx(
                b["ni_parent"] - b["preferred_dividends"] + b.get("dilutive_effect_on_profit", 0),
                abs=0.005 * b["diluted_shares"] + 0.5,
            )


def test_the_fourth_quarter_releases_give_eps_and_shares():
    """Four times the year less three times nine months gave 2,577.2M shares for Q4 2024, against
    1,589.4M x 1.5 = 2,384.1M: the exchangeable shares dilute the year, not the nine months."""
    for y in (2023, 2024, 2025):
        b = BY[f"{y}Q4 release"]["three_months"]
        per_share = (b["ni_common"] + b["dilutive_effect_on_profit"]) / b["diluted_shares"]
        assert per_share == pytest.approx(b["diluted_eps"], abs=0.005), y


# The build anchors BN's calendar on a 40-F year (decision 118), so the store gets the 2025
# 40-F's own figures (0001001085-26-000006, as companyfacts has them) beside the typed file.
FY2025 = {
    "Revenue": ("USD", 75100e6),
    "ProfitLossAttributableToOwnersOfParent": ("USD", 1307e6),
    "AdjustmentToProfitLossForPreferenceShareDividends": ("USD", 167e6),
    "DilutedEarningsLossPerShare": ("USD/shares", 0.49),
    "AdjustedWeightedAverageShares": ("shares", 2367.8e6),
    "CashFlowsFromUsedInOperatingActivities": ("USD", 10958e6),
}


@pytest.fixture(scope="module")
def store(tmp_path_factory):
    conn = connect(tmp_path_factory.mktemp("bn") / "t.db")
    conn.executemany(
        """INSERT INTO facts (ticker, taxonomy, concept, unit, start, "end", value, form,
           accession, filed) VALUES ('BN', 'ifrs-full', ?, ?, '2025-01-01', '2025-12-31', ?,
           '40-F', '0001001085-26-000006', '2026-03-18')""",
        [(c, u, v) for c, (u, v) in FY2025.items()],
    )
    store_typed_facts(conn, "BN", DIR / "filed_quarters.yaml", "USD", "12-31")
    res = Builder(FactIndex(conn, "BN"), load_company(DIR)).build()
    write(conn, "BN", res)
    return conn, {(k[1], k[2]): v for k, v in res.values.items() if k[0] == "reported"}


def test_eps_rebuilds_from_the_typed_preferred_and_exchangeable_amounts(store):
    conn, _ = store
    results = rules.eps_rebuild(conn, "BN")
    assert results and {r.status for r in results} == {"pass"}


def test_the_build_reads_the_quarters_on_the_post_split_basis(store):
    _, built = store
    assert built[("2026Q3", "revenue")].value == pytest.approx(20691e6)
    # after preferred dividends, the figure EPS is built on; every operating cost in one line
    assert built[("2026Q3", "net_income")].value == pytest.approx(1263e6)
    assert built[("2026Q3", "cost_of_revenue")].value == pytest.approx(16211e6)
    assert built[("2026Q3", "dividends")].value == pytest.approx(160e6)
    # the release, not four times the year less three times nine months
    assert built[("2025Q4", "diluted_shares")].value == pytest.approx(2367.0e6)
    assert built[("2025Q4", "eps_diluted")].value == pytest.approx(0.30)
    assert built[("2025Q4", "buybacks")].value == pytest.approx((1009 - 905) * 1e6)
    assert built[("2026Q3", "operating_cash_flow")].value == pytest.approx((3805 - 2090) * 1e6)
    # Q1 2025 report (filed before the Oct 2025 3-for-2 split): 1,543.5M shares, $0.02
    assert built[("2025Q1", "diluted_shares")].value == pytest.approx(1543.5e6 * 1.5)
    assert built[("2025Q1", "eps_diluted")].value == pytest.approx(0.02 / 1.5, abs=0.005)
    assert built[("2026Q3", "stockholders_equity")].value == pytest.approx(42991e6)
    # BN's own cash beside BN's own debt, never the group's $14,238M (decision 311)
    assert built[("2026Q3", "cash")].value == pytest.approx(2148e6)
    assert built[("2025Q4", "cash")].value == pytest.approx(2712e6)
    assert built[("2026Q3", "net_cash")].value == pytest.approx((2148 - 16056) * 1e6)
    assert built[("2026Q3", "shares_outstanding")].value == pytest.approx(2346.9e6)
