"""Construction Partners' typed quarters (companies/ROAD/filed_quarters.yaml): the figures its
XBRL does not carry, stored under the tags the terminal reads."""

from pathlib import Path

import pytest

from terminal.sec.typed import store_typed_facts
from terminal.store import connect

DIR = Path(__file__).resolve().parents[1] / "companies" / "ROAD"


@pytest.fixture(scope="module")
def facts(tmp_path_factory):
    conn = connect(tmp_path_factory.mktemp("road") / "t.db")
    store_typed_facts(conn, "ROAD", DIR / "filed_quarters.yaml", "USD", "09-30", "us-gaap")
    return {(r[0], r[1]): r[2] for r in conn.execute('SELECT concept, "end", value FROM facts')}


def test_december_2017_debt_has_both_lines_of_the_balance_sheet(facts):
    # 424B4 0001193125-18-152793, page F-38: $10,000K due within a year, $39,655K after it
    assert facts["LongTermDebtCurrent", "2017-12-31"] == 10_000_000
    assert facts["LongTermDebtNoncurrent", "2017-12-31"] == 39_655_000
