"""A company with nothing on EDGAR (decision 121): `cik: null`, every figure typed in
filed_quarters.yaml from its own reports (QR quarters, AR years). The SEC steps make no
network call, and the typed figures build like TSMC's."""

from __future__ import annotations

import pytest
import yaml
from pydantic import ValidationError

from terminal import pipeline
from terminal.company import Company, CompanyConfig, ConceptSum, ThesisFile
from terminal.config import Paths
from terminal.normalize.build import Builder, FactIndex
from terminal.sec.typed import store_typed_facts
from terminal.store import connect


class NoNetwork:
    """A client that fails if anything asks it for a document."""

    network_calls = 0
    cache_hits = 0

    def __getattr__(self, name):
        raise AssertionError(f"SEC client used: {name}")


def config(**kw) -> CompanyConfig:
    base = dict(
        ticker="CSX1",
        name="Test serial acquirer",
        cik=None,
        fiscal_year_end="12-31",
        coverage_start="2026Q1",
        taxonomy="ifrs-full",
        concept_sums={
            "short_term_debt": ConceptSum(
                concepts=["CurrentDebtWithRecourse", "CurrentDebtWithoutRecourse"], reason="t"
            ),
            "stockholders_equity": ConceptSum(
                concepts=[
                    "IssuedCapital",
                    "AccumulatedOtherComprehensiveIncome",
                    "RetainedEarnings",
                ],
                reason="t",
            ),
        },
    )
    return CompanyConfig(**(base | kw))


DOC = {
    "scale": 1000000,
    "form": "QR",
    "reports": [
        {
            "period": "FY2025",
            "end": "2025-12-31",
            "filed": "2026-03-01",
            "form": "AR",  # an AR year anchors the calendar (FOREIGN_ANNUAL_FORMS)
            "source": "test",
            "year_to_date": {"revenue": 380},
        },
        {
            "period": "2026Q1",
            "end": "2026-03-31",
            "filed": "2026-05-08",
            "source": "test",
            "instant": {
                "cash": 10,
                "debt_with_recourse_current": 0,
                "debt_without_recourse_current": 4,
                "issued_capital": 1,
                "aoci": -2,
                "retained_earnings": 30,
            },
            "three_months": {"revenue": 100, "pretax_income": 12},
        },
    ],
}


def ctx_for(tmp_path) -> pipeline.Context:
    (tmp_path / "pyproject.toml").write_text("")
    d = tmp_path / "companies" / "CSX1"
    d.mkdir(parents=True)
    (d / "filed_quarters.yaml").write_text(yaml.safe_dump(DOC))
    company = Company(config=config(), adjustments=[], manual_kpis=[], thesis=ThesisFile())
    return pipeline.Context(Paths(tmp_path), company, connect(tmp_path / "t.db"))


def test_config_takes_a_null_cik():
    assert config().sec_filer is False
    assert config(cik="1").sec_filer is True
    with pytest.raises(ValidationError, match="cik"):  # null is said, never left out
        CompanyConfig(ticker="A", name="A", fiscal_year_end="12-31", coverage_start="2026Q1")


def test_sec_steps_make_no_call(tmp_path):
    ctx = ctx_for(tmp_path)
    assert pipeline.fetch(ctx, client=NoNetwork())["network_calls"] == 0
    assert pipeline.filings(ctx, client=NoNetwork())["filings"] == 0
    assert pipeline.archive(ctx, client=NoNetwork())["documents"] == 0


def test_typed_lines_sum_to_debt_and_equity(tmp_path):
    ctx = ctx_for(tmp_path)
    store_typed_facts(
        ctx.conn,
        "CSX1",
        tmp_path / "companies" / "CSX1" / "filed_quarters.yaml",
        "USD",
        "12-31",
    )
    form = ctx.conn.execute("SELECT DISTINCT form FROM facts WHERE ticker='CSX1'").fetchall()
    assert sorted(tuple(r) for r in form) == [("AR",), ("QR",)]
    res = Builder(FactIndex(ctx.conn, "CSX1"), ctx.company).build()
    got = {(k[1], k[2]): v.value for k, v in res.values.items() if k[0] == "reported"}
    assert got[("2026Q1", "revenue")] == 100e6
    assert got[("2026Q1", "short_term_debt")] == 4e6
    assert got[("2026Q1", "stockholders_equity")] == 29e6
