"""Accounting-basis breaks (docs/DECISIONS.md 99): a restatement changes the basis, the
build keeps first-filed periods as first filed, and no growth or sum crosses the break."""

from __future__ import annotations

from datetime import date
from types import SimpleNamespace

import pytest

from terminal.checks import rules
from terminal.company import (
    Acquisition,
    Bases,
    Bridge,
    Company,
    CompanyConfig,
    Restatement,
    ThesisFile,
)
from terminal.metrics import basis, growth
from terminal.metrics.series import Store, ttm
from terminal.normalize.build import Builder, FactIndex, write
from terminal.onboard import report_markdown
from terminal.sec.facts import store_facts
from terminal.site.export import _bases, _keystr
from terminal.store import connect
from tests.conftest import payload

RESTATED = date(2024, 5, 15)


def row(start, end, val, accn, filed, form="10-Q"):
    r = {"end": end, "val": val, "accn": accn, "filed": filed, "form": form}
    if start:
        r["start"] = start
    return r


def bases() -> Bases:
    return Bases(
        restatements=[
            Restatement(
                id="continuing_ops",
                label="Continuing operations",
                first_filing=RESTATED,
                annual_from=2022,
                quarterly_from="2023Q1",
                reason="divested business",
                bridge=[
                    Bridge(metric="revenue", period="2022FY", usd=40_000_000, source="test note"),
                    Bridge(metric="revenue", period="2023FY", usd=40_000_000, source="test note"),
                ],
            )
        ],
        acquisitions=[
            Acquisition(id="acq", label="Acquired", closed=date(2023, 8, 15), source="test 8-K")
        ],
    )


def company() -> Company:
    cfg = CompanyConfig(
        ticker="TST",
        name="Test",
        cik="1",
        fiscal_year_end="12-31",
        coverage_start="2022Q1",
        history_start=2022,
        bases=bases(),
    )
    return Company(config=cfg, adjustments=[], manual_kpis=[], thesis=ThesisFile())


def facts():
    rev = []
    # 2022, as first filed: 100 a quarter and 400 for the year.
    for i, (s, e) in enumerate(
        [
            ("2022-01-01", "2022-03-31"),
            ("2022-04-01", "2022-06-30"),
            ("2022-07-01", "2022-09-30"),
            ("2022-10-01", "2022-12-31"),
        ]
    ):
        rev.append(
            row(
                s,
                e,
                100_000_000,
                f"q{i + 1}",
                ["2022-05-10", "2022-08-10", "2022-11-10", "2023-02-15"][i],
            )
        )
    rev += [
        row("2022-01-01", "2022-06-30", 200_000_000, "h1", "2022-08-10"),
        row("2022-01-01", "2022-09-30", 300_000_000, "m9", "2022-11-10"),
        row("2022-01-01", "2022-12-31", 400_000_000, "fy22", "2023-02-15", "10-K"),
    ]
    # 2022 annual restated (the divested business was 40).
    rev.append(row("2022-01-01", "2022-12-31", 360_000_000, "fy22r", "2024-05-15", "10-K"))
    # 2023: Q1 is not restated in a filing (the restating 10-Q reports H1 and Q2), so the
    # build derives it from H1 - Q2. Q2/Q3 are restated three-month values; Q4 is FY - 9M.
    rev += [
        row("2023-01-01", "2023-03-31", 100_000_000, "q1old", "2023-05-10"),
        row("2023-01-01", "2023-06-30", 190_000_000, "h1r", "2024-05-15"),
        row("2023-04-01", "2023-06-30", 95_000_000, "q2r", "2024-05-15"),
        row("2023-01-01", "2023-09-30", 285_000_000, "m9r", "2024-08-15"),
        row("2023-07-01", "2023-09-30", 95_000_000, "q3r", "2024-08-15"),
        row("2023-01-01", "2023-12-31", 420_000_000, "fy23old", "2024-02-15", "10-K"),
        row("2023-01-01", "2023-12-31", 380_000_000, "fy23r", "2024-11-15", "10-K"),
    ]
    return payload({"Revenues": rev})


@pytest.fixture
def built(tmp_path):
    conn = connect(tmp_path / "t.db")
    store_facts(conn, "TST", facts())
    res = Builder(FactIndex(conn, "TST"), company()).build()
    write(conn, "TST", res)
    return conn, res


def v(res, fp, metric="revenue"):
    return res.values[("reported", fp, metric)]


def test_period_basis_uses_the_latest_restatement_covering_the_period():
    b = Bases(
        restatements=[
            Restatement(
                id="old",
                label="old",
                first_filing=date(2024, 1, 1),
                annual_from=2022,
                quarterly_from="2023Q1",
                reason="",
            ),
            Restatement(
                id="new",
                label="new",
                first_filing=date(2025, 1, 1),
                annual_from=2024,
                quarterly_from="2025Q1",
                reason="",
            ),
        ]
    )
    assert basis.period_basis(b, "2023FY") == "old"
    assert basis.period_basis(b, "2024FY") == "new"
    assert basis.period_basis(b, "2024Q4") == "old"
    assert basis.period_basis(b, "2025Q1") == "new"
    assert basis.period_basis(None, "2024FY") == "as_first_filed"


def test_combine_and_comparable():
    a = basis.key("as_first_filed")
    b = basis.key("continuing_ops")
    assert basis.combine([a, a]) == a
    assert basis.combine([a, b]) is None
    none = ("as_first_filed", {"acq": "none"})
    partial = ("as_first_filed", {"acq": "partial"})
    assert basis.combine([none, none]) == basis.key("as_first_filed", {"acq": "none"})
    assert basis.combine([none, partial]) == basis.key("as_first_filed", {"acq": "partial"})
    assert basis.comparable(a, a) and not basis.comparable(a, b)


def test_growth_does_not_cross_a_basis_break():
    keys = [("as_first_filed", ()), ("continuing_ops", ())]
    assert growth.yoy([100, 95], "annual", keys) == [None, None]
    same = [("continuing_ops", ()), ("continuing_ops", ())]
    assert growth.yoy([100, 95], "annual", same)[1] == pytest.approx(-0.05)


def test_build_keeps_first_filed_periods_and_restates_the_year(built):
    _, res = built
    assert v(res, "2022FY").value == 360_000_000  # restated annual
    assert v(res, "2022Q1").value == 100_000_000  # quarter as first filed
    assert v(res, "2023Q1").value == 95_000_000  # H1 restated - Q2 restated
    assert "Q2 3-month" in v(res, "2023Q1").formula
    assert v(res, "2023Q4").value == 95_000_000  # FY restated - 9M restated
    assert v(res, "2023FY").value == 380_000_000
    assert res.periods["2022FY"].basis == "continuing_ops"
    assert res.periods["2022Q1"].basis == "as_first_filed"
    assert res.periods["2023Q1"].basis == "continuing_ops"
    # the acquisition footprint: before, the quarter containing the close, after
    assert res.periods["2022Q1"].acquisitions["acq"] == "none"
    assert res.periods["2023Q3"].acquisitions["acq"] == "partial"
    assert res.periods["2023Q4"].acquisitions["acq"] == "full"


def test_quarter_sum_skips_a_year_that_crosses_the_break(built):
    conn, _ = built
    results = {(r.metric, r.period): r for r in rules.quarter_sum(conn, "TST")}
    skipped = results[("revenue", "2022FY")]
    assert skipped.status == "flag" and "basis break" in skipped.detail
    passed = results[("revenue", "2023FY")]
    assert passed.status == "pass"


def test_restatement_bridge_ties_the_first_filed_to_the_restated_value(built):
    conn, _ = built
    results = rules.restatement_bridge(conn, "TST", company().config.bases)
    assert [(r.period, r.status) for r in results] == [
        ("2022FY", "pass"),
        ("2023FY", "pass"),
    ]
    assert "40.000M" in results[0].detail


def test_site_keys_and_company_bases(built):
    _conn, _res = built
    cfg = company().config
    assert _bases(cfg)["restatements"][0]["id"] == "continuing_ops"
    assert _bases(cfg)["acquisitions"][0]["closed"] == "2023-08-15"
    assert _keystr(("as_first_filed", ())) == "as_first_filed"
    assert _keystr(("continuing_ops", (("acq", "partial"),))) == "continuing_ops|acq:partial"


def test_onboarding_report_lists_bases_and_the_bridge(built):
    conn, _ = built
    ctx = SimpleNamespace(conn=conn, ticker="TST", company=company())
    results = rules.restatement_bridge(conn, "TST", company().config.bases)
    text, _ = report_markdown(ctx, results)
    assert "## Bases" in text
    assert "bridge revenue 2022FY: pass" in text
    assert "Acquisition **acq**" in text


def _built_with(tmp_path, across: bool):
    co = company()
    co.config.bases.restatements[0].ttm_across = across
    conn = connect(tmp_path / f"t{across}.db")
    store_facts(conn, "TST", facts())
    write(conn, "TST", Builder(FactIndex(conn, "TST"), co).build())
    return conn


def test_ttm_across_a_restatement_is_blank_by_default(tmp_path):
    conn = _built_with(tmp_path, False)
    pts = {p.fiscal_period: p for p in ttm(Store(conn, "TST"), "revenue")}
    assert pts["2023Q1"].value is None and pts["2023Q1"].null_reason == "basis break"
    assert pts["2023Q4"].value == 380_000_000  # all four on the new basis


def test_ttm_across_sums_both_bases_marked_mixed(tmp_path):
    # SPGI's Mobility spin (decision 215): first-filed 2022Q2-Q4 (100 each) + 2023Q1 (95).
    conn = _built_with(tmp_path, True)
    pts = {p.fiscal_period: p for p in ttm(Store(conn, "TST"), "revenue")}
    p = pts["2023Q1"]
    assert p.value == 395_000_000 and p.basis == "mixed"
    assert "mixed basis: as_first_filed then continuing_ops" in p.formula
    assert pts["2023Q4"].basis == "continuing_ops"  # a window wholly on one basis is not mixed
    # growth never compares a mixed TTM with a single-basis one
    assert growth.yoy([380, 395], "ttm", [pts["2023Q4"].key, p.key]) == [None, None]


def test_mixed_window_needs_the_later_quarters_to_allow_it():
    a, c = "as_first_filed", "continuing_ops"
    assert basis.mixed_window([(a, None), (a, None), (c, a), (c, a)]) == f"{a} then {c}"
    assert basis.mixed_window([(a, None), (a, None), (c, None), (c, None)]) is None
    assert basis.mixed_window([(c, a), (a, None), (c, a), (c, a)]) is None  # out of order
    assert basis.mixed_window([(a, None)] * 4) is None


def test_site_yoy_crosses_a_break_flagged_while_gates_do_not(tmp_path):
    # Decision 243: the site shows YoY across a restatement, flagged `yx`; growth.yoy with keys
    # (what gates and scores use) still leaves the pair out.
    from terminal.site import export

    conn = _built_with(tmp_path, True)
    rows = export._series(Store(conn, "TST"), {}, "revenue", "quarterly", False, "a")
    crossed = [r for r in rows if r.get("yx")]
    assert crossed, "a quarter compared across the restatement is flagged"
    assert all(r["yoy"] is not None for r in crossed)
    same = [r for r in rows if r["yoy"] is not None and not r.get("yx")]
    assert all("yx" not in r for r in same)
    keys = [("as_first_filed", ()), ("continuing_ops", ())]
    assert growth.yoy([100, 95], "annual", keys) == [None, None]


def test_overview_yoy_crosses_a_break_marked(built):
    # Overview follows the Financials rule (decision 243): the quarterly YoY across a
    # restatement or acquisition is the reported one, flagged, never blanked by the break.
    from terminal.metrics import valuation

    conn, _ = built
    bases_ = {b.fiscal_period: b for b in valuation.quarter_bases(conn, "TST")}
    q2 = bases_["2023Q2"]  # continuing_ops, acq none, against 2022Q2 as first filed
    assert q2.values["revenue_yoy_q"] == pytest.approx(95 / 100 - 1)
    assert q2.yoy_crossed == {"revenue"}
    assert "revenue_yoy_q" not in bases_["2022Q2"].values  # nothing a year earlier


def _revenue(tmp_path, cfg: dict, rows: list[dict]):
    """Revenue as built from `rows` for the test company, with config fields replaced."""
    conn = connect(tmp_path / "t.db")
    store_facts(conn, "TST", payload({"Revenues": rows}))
    co = company()
    co.config = CompanyConfig.model_validate(co.config.model_dump() | cfg)
    return Builder(FactIndex(conn, "TST", co.config.fact_exclusions), co).build()


def test_a_recast_filing_counts_as_the_restated_basis(tmp_path):
    """SPGI: an 8-K/A recast 2025 by quarter before the first 10-Q on the new basis."""
    rows = facts()["facts"]["us-gaap"]["Revenues"]["units"]["USD"]
    rows = [r for r in rows if r["accn"] not in ("h1r", "q2r", "m9r", "q3r", "fy23r")]
    rows += [
        row("2023-01-01", "2023-06-30", 200_000_000, "h1old", "2023-08-10"),
        row("2023-04-01", "2023-06-30", 95_000_000, "recast8k", "2024-05-01"),
    ]
    one = bases().model_dump()
    without = _revenue(tmp_path / "a", {"bases": one}, rows)
    assert v(without, "2023Q2").value is None
    one["restatements"][0]["recast_filings"] = ["recast8k"]
    assert v(_revenue(tmp_path / "b", {"bases": one}, rows), "2023Q2").value == 95_000_000


def test_last_filed_puts_a_year_on_the_basis_of_its_quarters(tmp_path):
    """SPGI 2016: the tag's quarters were first filed a year later, restated; as first filed, the
    fourth quarter was the old year less the new nine months."""
    rows = [
        row("2022-01-01", "2022-03-31", 110_000_000, "q1", "2023-05-10"),
        row("2022-01-01", "2022-06-30", 220_000_000, "h1", "2023-08-10"),
        row("2022-01-01", "2022-09-30", 330_000_000, "m9", "2023-11-10"),
        row("2022-01-01", "2022-12-31", 400_000_000, "fy", "2023-02-15", "10-K"),
        row("2022-01-01", "2022-12-31", 440_000_000, "fyr", "2024-02-15", "10-K"),
    ]
    old = bases().model_dump()
    old["restatements"][0] |= {"annual_from": 2023, "bridge": []}
    assert v(_revenue(tmp_path / "a", {"bases": old}, rows), "2022Q4").value == 70_000_000
    out = {
        "concept": "Revenues",
        "start": "2022-01-01",
        "end": "2022-12-31",
        "value": 400_000_000,
        "last_filed": True,
        "accessions": ["fy"],
        "reason": "restated",
        "decided": "test",
    }
    res = _revenue(tmp_path / "b", {"bases": old, "fact_exclusions": [out]}, rows)
    assert (v(res, "2022FY").value, v(res, "2022Q4").value) == (440_000_000, 110_000_000)
