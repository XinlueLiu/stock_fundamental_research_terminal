"""History from 2016 (decision 270): a year built from its annual figures only, facts read
from a second CIK of the same reporting entity, and the EPS check honoring a mis-tag."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from terminal.checks.rules import eps_numerators
from terminal.company import Company, CompanyConfig, ThesisFile, load_company
from terminal.normalize.build import Builder, FactIndex
from terminal.pipeline import Context, fetch
from terminal.sec.facts import store_facts
from terminal.store import connect
from tests.conftest import payload

BN = Path(__file__).resolve().parent.parent / "companies" / "BN"


def row(start, end, val, accn, filed, form="10-Q"):
    r = {"end": end, "val": val, "accn": accn, "filed": filed, "form": form}
    if start:
        r["start"] = start
    return r


def company(**extra) -> Company:
    cfg = CompanyConfig(
        ticker="TST",
        name="Test",
        cik="1",
        fiscal_year_end="06-30",
        coverage_start="2024Q1",
        **extra,
    )
    return Company(config=cfg, adjustments=[], manual_kpis=[], thesis=ThesisFile())


def test_annual_only_year_keeps_the_restated_year_and_blanks_its_quarters(tmp_path):
    """MSFT/ISRG FY2016: the 10-K re-files the year on a new basis, the quarters exist only
    as first filed. The year is the re-filed figure; quarters are empty slots; the year-end
    balance sheet stays."""
    conn = connect(tmp_path / "t.db")
    rev = [row("2023-07-01", "2023-09-30", 100, "q1", "2023-10-20")]
    rev += [row("2023-07-01", "2023-12-31", 200, "q2", "2024-01-20")]
    rev += [row("2023-07-01", "2024-06-30", 400, "k1", "2024-08-01", "10-K")]
    rev += [row("2023-07-01", "2024-06-30", 450, "k2", "2025-08-01", "10-K")]  # restated
    assets = [
        row(None, "2023-09-30", 9, "q1", "2023-10-20"),
        row(None, "2024-06-30", 11, "k1", "2024-08-01", "10-K"),
    ]
    store_facts(conn, "TST", payload({"Revenues": rev, "Assets": assets}))
    why = "restated for a new standard; quarters never re-filed"
    res = Builder(FactIndex(conn, "TST"), company(annual_only={2024: why})).build()
    labels = [q.label for q in res.quarters]
    assert labels == ["2024Q1", "2024Q2", "2024Q3", "2024Q4"]
    assert [q.end for q in res.quarters][:2] == [date(2023, 9, 30), date(2023, 12, 31)]
    assert res.values[("reported", "2024FY", "revenue")].value == 450
    q1 = res.values[("reported", "2024Q1", "revenue")]
    assert q1.value is None and why in q1.null_reason
    assert res.values[("reported", "2024Q1", "total_assets")].value is None
    assert res.values[("reported", "2024Q4", "total_assets")].value == 11
    # a line the restatement left alone keeps its quarters
    kept = company(annual_only={2024: why}, annual_only_unchanged=["revenue"])
    kept = Builder(FactIndex(conn, "TST"), kept).build()
    assert kept.values[("reported", "2024Q1", "revenue")].value == 100
    assert kept.values[("reported", "2024Q1", "total_assets")].value is None
    with pytest.raises(ValueError, match="unknown metric sales"):
        company(annual_only_unchanged=["sales"])
    # without the key the same facts give the first-filed quarter
    plain = Builder(FactIndex(conn, "TST"), company()).build()
    assert plain.values[("reported", "2024Q1", "revenue")].value == 100


class FakeClient:
    """companyfacts per CIK, as SecClient.get_json returns them."""

    network_calls = cache_hits = 0

    def __init__(self, docs: dict[str, dict]):
        self.docs = docs

    def get_json(self, url, key, refresh=False):
        return self.docs[next(c for c in self.docs if f"CIK{int(c):010d}" in url)]


def test_fact_ciks_read_the_successor_on_the_same_basis_only(tmp_path):
    """BN's new parent: an IFRS fact it files for a period wins as the later filing (one
    value per period, no double count); a US GAAP fact under it is not read at all, even
    one whose name an IFRS concept shares (ProfitLoss), so bases never mix."""
    conn = connect(tmp_path / "t.db")
    old = {
        "facts": {
            "ifrs-full": {
                "Revenue": {
                    "units": {
                        "USD": [
                            row("2025-01-01", "2025-12-31", 75_100, "old-40f", "2026-03-20", "40-F")
                        ]
                    }
                }
            }
        }
    }
    new = {
        "facts": {
            "ifrs-full": {
                "Revenue": {
                    "units": {
                        "USD": [
                            row(
                                "2025-01-01", "2025-12-31", 75_200, "new-20f", "2027-03-20", "20-F"
                            ),
                            row(
                                "2026-01-01", "2026-12-31", 80_000, "new-20f", "2027-03-20", "20-F"
                            ),
                        ]
                    }
                }
            },
            "us-gaap": {
                "ProfitLoss": {
                    "units": {
                        "USD": [
                            row("2026-01-01", "2026-12-31", 9_999, "new-10k", "2027-03-20", "10-K")
                        ]
                    }
                }
            },
            "ffd": {
                "FeeAmt": {"units": {"USD": [row(None, "2026-12-09", 1, "fee", "2026-12-09")]}}
            },
        }
    }
    cfg = company(taxonomy="ifrs-full", fact_ciks=["0002161815"])
    ctx = Context(paths=None, company=cfg, conn=conn)
    fetch(ctx, client=FakeClient({"1": old, "0002161815": new}))
    idx = FactIndex(conn, "TST")
    fy25 = idx.get("Revenue", "USD", date(2025, 1, 1), date(2025, 12, 31))
    assert (fy25.value, fy25.original_value) == (75_200, 75_100)
    assert idx.get("Revenue", "USD", date(2026, 1, 1), date(2026, 12, 31)).value == 80_000
    assert idx.of_concept("ProfitLoss") == []
    assert conn.execute("SELECT COUNT(*) FROM facts WHERE ticker='TST'").fetchone()[0] == 3


def test_eps_check_divides_the_numerator_the_build_reads(tmp_path):
    """BN 2017: the 2019 40-F re-tags 2018's profit on 2017 ($3,328M); company.yaml keeps the
    first-filed $1,317M, and eps_rebuild's numerator follows it."""
    conn = connect(tmp_path / "t.db")
    c = "ProfitLossAttributableToOrdinaryEquityHoldersOfParentEntity"
    rows = [
        row("2017-01-01", "2017-12-31", 1_317e6, "0001001085-19-000012", "2019-03-29", "40-F"),
        row("2017-01-01", "2017-12-31", 3_328e6, "0001001085-20-000009", "2020-03-27", "40-F"),
    ]
    store_facts(conn, "BN", payload({c: rows}))
    key = ("2017-01-01", "2017-12-31")
    assert eps_numerators(conn, "BN")[key] == 3_328e6
    ex = load_company(BN).config.fact_exclusions
    assert eps_numerators(conn, "BN", ex)[key] == 1_317e6
