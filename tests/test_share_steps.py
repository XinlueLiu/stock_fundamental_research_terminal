"""Declared share steps (decision 166) and thousands rounding in decumulation (decision 119).
The figures are KKR's from its Dec 12 2026 Mac run, kept as a fixture after KKR was removed
from the terminal: a share step at a May 31, 2022 reorganization, which is neither a split
nor an acquisition, and a $1,000 gap from figures filed in thousands."""

from __future__ import annotations

import datetime as dt

from terminal.checks.rules import decumulation, split_continuity
from terminal.company import Bases, ShareStep
from terminal.store import connect

BASES = Bases(
    share_steps=[
        ShareStep(
            id="kkr_holdings_reorganization",
            label="Reorganization: holding partnership units become common stock",
            date=dt.date(2022, 5, 31),
            source="test fixture",
        )
    ]
)
ROUNDING = {"default": {"unit_usd": 1000, "reason": "statements in thousands"}}


def _shares_db(tmp_path):
    conn = connect(tmp_path / "t.db")
    for fp, s, e, v in [
        ("2022Q1", "2022-01-01", "2022-03-31", 592_607_251.0),
        ("2022Q2", "2022-04-01", "2022-06-30", 859_833_444.0),
        ("2022Q3", "2022-07-01", "2022-09-30", 859_900_000.0),
    ]:
        conn.execute(
            """INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start,
               "end", value, unit) VALUES ('KKR','shares_outstanding','reported','Q',?,?,?,?,
               'shares')""",
            (fp, s, e, v),
        )
        conn.execute(
            """INSERT INTO periods (ticker, fiscal_period, period_type, start, "end",
               acquisitions) VALUES ('KKR',?,'Q',?,?,'{}')""",
            (fp, s, e),
        )
    return conn


def test_reorganization_share_step_is_flagged_not_failed(tmp_path):
    conn = _shares_db(tmp_path)
    bases = BASES
    rows = {r.period: r for r in split_continuity(conn, "KKR", bases)}
    assert rows["2022Q2"].status == "flag"
    assert "kkr_holdings_reorganization" in rows["2022Q2"].detail
    assert rows["2022Q3"].status == "pass"
    # the same step with no declared share step still fails
    assert {r.period: r.status for r in split_continuity(conn, "KKR")}["2022Q2"] == "fail"


def test_share_step_counts_only_between_its_two_points(tmp_path):
    conn = _shares_db(tmp_path)
    bases = BASES.model_copy(deep=True)
    bases.share_steps[0].date = bases.share_steps[0].date.replace(year=2021)
    # dated outside the 2022Q1 -> 2022Q2 window, it does not excuse that step
    assert {r.period: r.status for r in split_continuity(conn, "KKR", bases)}["2022Q2"] == "fail"


def test_sbc_one_thousand_gap_passes_only_within_thousands_rounding(tmp_path):
    conn = connect(tmp_path / "t.db")
    for metric, value, alt in [("sbc", 184_668_000.0, 184_669_000.0), ("revenue", 1e9, 1.002e9)]:
        conn.execute(
            """INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start,
               "end", value, alt_value, unit) VALUES ('KKR',?,'reported','Q','2024Q3',
               '2024-07-01','2024-09-30',?,?,'USD')""",
            (metric, value, alt),
        )
    rounding = ROUNDING
    rows = {r.metric: r for r in decumulation(conn, "KKR", rounding)}
    assert rows["sbc"].status == "pass"
    assert rows["revenue"].status == "fail"  # a $2M gap is not rounding
    assert {r.metric: r.status for r in decumulation(conn, "KKR")}["sbc"] == "fail"
