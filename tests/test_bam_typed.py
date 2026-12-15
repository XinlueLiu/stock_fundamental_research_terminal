"""BAM's typed balance-sheet lines (decision 232): they load as us-gaap facts under the
filings' own accessions, and the debt is the three borrowing lines Qualtrim also adds."""

from __future__ import annotations

from pathlib import Path

import yaml

from terminal.sec.typed import rows_of

DOC = yaml.safe_load(
    (
        Path(__file__).resolve().parent.parent / "companies" / "BAM" / "filed_quarters.yaml"
    ).read_text()
)


def test_rows_are_us_gaap_instants_under_the_filings_accessions():
    rows = rows_of(DOC, "BAM", "USD", "12-31", "us-gaap")
    got = {(r[2], r[5]): (r[6], r[7], r[8]) for r in rows}
    assert got[("StockholdersEquity", "2026-09-30")] == (9_426e6, "10-Q", "0001628280-26-071827")
    assert got[("LongTermDebtNoncurrent", "2025-12-31")] == (
        2_940e6,
        "10-K",
        "0001628280-26-013098",
    )
    assert all(r[4] is None for r in rows)  # instants only


def test_sep_2026_debt_is_corporate_subsidiary_and_fund_borrowings():
    q3 = next(r for r in DOC["reports"] if r["period"] == "2026Q3")
    assert q3["instant"]["long_term_debt"] == 3_466 + 845 + 1_676
