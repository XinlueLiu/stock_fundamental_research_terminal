"""A first quarter tagged only inside the half-year (decision 213): the half-year less the
second quarter, both filed in the same concept. ROAD tags its October-December D&A only
inside the six months; BAM tags its Q1 2024 earnings for common stockholders only inside
the half-year of the next year's 10-Q."""

from __future__ import annotations

from terminal.checks.rules import leading_numerators
from terminal.company import Company, CompanyConfig, ThesisFile
from terminal.normalize.build import Builder, FactIndex
from terminal.sec.facts import store_facts
from terminal.store import connect
from tests.conftest import payload


def _row(start, end, val, accn="0000000001-26-000002", filed="2026-07-28", form="10-Q"):
    return {"start": start, "end": end, "val": val, "accn": accn, "filed": filed, "form": form}


def _build(tmp_path, dda: list[dict]):
    conn = connect(tmp_path / "t.db")
    fy25 = _row("2025-01-01", "2025-12-31", 20_000, "0000000001-26-000000", "2026-01-29", "10-K")
    q1 = _row("2026-01-01", "2026-03-31", 6_000, "0000000001-26-000001", "2026-04-28")
    revenues = [fy25, q1, _row("2026-04-01", "2026-06-30", 6_000)]
    revenues.append(_row("2026-01-01", "2026-06-30", 12_000))
    store_facts(
        conn, "TFQ", payload({"Revenues": revenues, "DepreciationDepletionAndAmortization": dda})
    )
    cfg = CompanyConfig(
        ticker="TFQ",
        name="Test first quarter",
        cik="1",
        fiscal_year_end="12-31",
        coverage_start="2026Q1",
        history_start=2025,
    )
    company = Company(config=cfg, adjustments=[], manual_kpis=[], thesis=ThesisFile())
    res = Builder(FactIndex(conn, "TFQ"), company).build()
    return res.values.get(("reported", "2026Q1", "depreciation_amortization"))


def test_q1_is_the_half_year_less_q2_when_only_those_are_tagged(tmp_path):
    v = _build(
        tmp_path,
        [_row("2026-01-01", "2026-06-30", 44.1e6), _row("2026-04-01", "2026-06-30", 23.1e6)],
    )
    assert v.status == "derived"
    assert abs(v.value - 21.0e6) < 1


def test_a_tagged_q1_is_kept(tmp_path):
    v = _build(
        tmp_path,
        [
            _row("2026-01-01", "2026-03-31", 20.0e6, "0000000001-26-000001", "2026-04-28"),
            _row("2026-01-01", "2026-06-30", 44.1e6),
            _row("2026-04-01", "2026-06-30", 23.1e6),
        ],
    )
    assert v.status == "filed"
    assert v.value == 20.0e6


def test_q1_stays_blank_without_the_q2_three_month(tmp_path):
    v = _build(tmp_path, [_row("2026-01-01", "2026-06-30", 44.1e6)])
    assert v.value is None


def test_eps_numerator_for_a_first_quarter_tagged_only_inside_the_half_year(tmp_path):
    conn = connect(tmp_path / "t.db")
    c = "NetIncomeLossAvailableToCommonStockholdersBasic"
    rows = [
        _row("2024-01-01", "2024-06-30", 936e6, "0001937926-25-000025", "2025-08-08"),
        _row("2024-04-01", "2024-06-30", 495e6, "0001937926-25-000025", "2025-08-08"),
        _row("2024-01-01", "2024-09-30", 1_480e6, "0001628280-25-050749", "2025-11-10"),
        _row("2024-07-01", "2024-09-30", 544e6, "0001628280-25-050749", "2025-11-10"),
    ]
    store_facts(conn, "TFQ", payload({c: rows}))
    got = leading_numerators(conn, "TFQ")
    assert abs(got[("2024-01-01", "2024-03-31")] - 441e6) < 1
    # the nine months less Q3 is the half-year, which is also tagged: same figure
    assert abs(got[("2024-01-01", "2024-06-30")] - 936e6) < 1
