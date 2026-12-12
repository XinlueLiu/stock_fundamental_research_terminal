"""A later filing that prints the same figure coarser is not a restatement to review
(decision 181): Martin Marietta's FY2019 10-K gives 2017 net income as $713.3M where the
FY2017 10-K gave $713,342K."""

from __future__ import annotations

from terminal.checks.rules import coarser_precision, restatements
from terminal.store import connect

INSERT = """INSERT INTO restatements (ticker, concept, unit, start, "end",
    original_value, original_accn, latest_value, latest_accn, kind, logged_at)
    VALUES ('MLM', ?, 'USD', '2017-01-01', '2017-12-31', ?, 'a', ?, 'b', 'restatement', 't')"""


def test_same_figure_printed_coarser():
    assert coarser_precision(713_342_000, 713_300_000) == 5  # thousands -> $0.1M
    assert coarser_precision(713_342_000, 713_000_000) == 6  # thousands -> whole $M
    assert coarser_precision(63_861_000, 63_900_000) == 5  # shares, thousands -> 0.1M
    assert coarser_precision(713_300_000, 713_000_000) == 6  # $0.1M -> whole $M (2024 on)


def test_a_real_change_is_still_a_restatement():
    assert coarser_precision(713_342_000, 713_400_000) is None  # not a rounding of it
    assert coarser_precision(713_300_000, 714_000_000) is None  # rounds to 713, not 714
    assert coarser_precision(1_234_567, 1_300_000) is None
    assert coarser_precision(600_000, 1_000_000) is None  # rounding would keep one figure
    assert coarser_precision(5.0, 5.0) is None


def test_check_passes_precision_only_and_flags_the_rest(tmp_path):
    conn = connect(tmp_path / "t.db")
    conn.execute(INSERT, ("NetIncomeLoss", 713_342_000, 713_300_000))
    conn.execute(INSERT, ("Revenues", 4_000_000_000, 3_900_000_000))
    got = {r.metric: (r.status, r.detail) for r in restatements(conn, "MLM")}
    assert got["NetIncomeLoss"][0] == "pass"
    assert got["NetIncomeLoss"][1].startswith("same figure rounded to 100,000")
    assert got["Revenues"] == ("flag", "a -> b; latest is used")
