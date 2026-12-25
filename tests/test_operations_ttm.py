"""`transform: ttm`: a flow over the last four quarters (NFLX, cash after stock pay)."""

from terminal.metrics.operations import Pt, _twelve_months

ENDS = {"2024Q4": "2024-12-31", "2025Q1": "2025-03-31", "2025Q2": "2025-06-30"}
ENDS |= {"2025Q3": "2025-09-30", "2025Q4": "2025-12-31"}


def test_four_quarters_are_added_and_a_missing_one_leaves_a_gap():
    pts = {p: Pt(end, float(i + 1), "filed") for i, (p, end) in enumerate(ENDS.items())}
    got = _twelve_months(pts)
    assert {p: x.value for p, x in got.items()} == {"2025Q3": 10.0, "2025Q4": 14.0}
    assert got["2025Q4"].end == "2025-12-31" and got["2025Q4"].src == "derived"
    del pts["2025Q2"]
    assert not _twelve_months(pts)
