"""BAM's typed balance-sheet lines (decision 232): the common stockholders' equity loads as
us-gaap facts under the filings' own accessions."""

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
    assert got[("StockholdersEquity", "2025-12-31")] == (8_118e6, "10-K", "0001628280-26-013098")
    assert all(r[4] is None for r in rows)  # instants only


def test_debt_is_read_from_the_tagged_lines_not_typed():
    # decision 232's three lines are concept_sums since Dec 25, 2026 (test_bam_filings.py)
    assert all(set(r["instant"]) == {"equity"} for r in DOC["reports"])
