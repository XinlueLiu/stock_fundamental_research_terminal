"""Decision 229: a restatement with `balance_first_filed` takes cash and the debt lines as
first filed where no balance sheet on its basis was filed (MLM, SNPS); without it they stay
blank, as for every other line of a restated period."""

from __future__ import annotations

import pytest

from terminal.company import Company, CompanyConfig, Restatement, ThesisFile
from terminal.normalize.build import Builder, FactIndex
from terminal.sec.facts import store_facts
from terminal.store import connect
from tests.conftest import payload
from tests.test_basis import bases, facts, row

# Mar 31, 2023, filed only before the restatement (May 15, 2024): the old basis.
BALANCE = {
    "CashAndCashEquivalentsAtCarryingValue": [
        row(None, "2023-03-31", 70_000_000, "q1old", "2023-05-10"),
        row(None, "2023-06-30", 60_000_000, "q2r", "2024-05-15"),
    ],
    "LongTermDebtNoncurrent": [row(None, "2023-03-31", 500_000_000, "q1old", "2023-05-10")],
    "Assets": [row(None, "2023-03-31", 900_000_000, "q1old", "2023-05-10")],
    "DepreciationDepletionAndAmortization": [
        row("2023-01-01", "2023-03-31", 10_000_000, "q1old", "2023-05-10")
    ],
}


def _built(tmp_path, first_filed: bool, **restatement):
    b = bases()
    b.restatements[0] = Restatement.model_validate(
        b.restatements[0].model_dump() | {"balance_first_filed": first_filed} | restatement
    )
    cfg = CompanyConfig(
        ticker="TST",
        name="Test",
        cik="1",
        fiscal_year_end="12-31",
        coverage_start="2022Q1",
        history_start=2022,
        bases=b,
    )
    doc = facts()
    doc["facts"]["us-gaap"].update(payload(BALANCE)["facts"]["us-gaap"])
    conn = connect(tmp_path / "t.db")
    store_facts(conn, "TST", doc)
    company = Company(config=cfg, adjustments=[], manual_kpis=[], thesis=ThesisFile())
    return Builder(FactIndex(conn, "TST"), company).build()


def v(res, fp, metric):
    return res.values[("reported", fp, metric)]


def test_restated_balance_sheet_lines_are_blank_by_default(tmp_path):
    res = _built(tmp_path, False)
    assert v(res, "2023Q1", "cash").value is None
    assert v(res, "2023Q1", "cash").null_reason == "no value on the continuing_ops basis"
    assert v(res, "2023Q2", "cash").value == 60_000_000  # filed on the new basis


def test_balance_first_filed_takes_cash_and_debt_as_first_filed(tmp_path):
    res = _built(tmp_path, True)
    cash = v(res, "2023Q1", "cash")
    assert cash.value == 70_000_000
    assert "as first filed" in cash.formula and "decision 229" in cash.formula
    assert v(res, "2023Q1", "long_term_debt").value == 500_000_000
    # no current debt on that balance sheet: zero by the absent-line rule (decision 203)
    assert v(res, "2023Q1", "short_term_debt").value == 0.0
    assert v(res, "2023Q1", "total_debt").value == 500_000_000
    # other lines of the period keep the basis rule
    assert v(res, "2023Q1", "total_assets").value is None
    assert v(res, "2023Q2", "cash").value == 60_000_000


def test_unchanged_lines_take_the_first_filed_value(tmp_path):
    """A disposal does not move total assets or the cash flow statement (SNPS)."""
    res = _built(tmp_path, True, unchanged_lines=["total_assets", "depreciation_amortization"])
    assert v(res, "2023Q1", "total_assets").value == 900_000_000
    assert v(res, "2023Q1", "depreciation_amortization").value == 10_000_000
    assert v(res, "2023Q1", "operating_income").value is None  # not listed: still blank


def test_discontinued_da_comes_off_the_cash_flow_line(tmp_path):
    lines = ["depreciation_amortization"]
    known = {"2023Q1": {"usd": 3_000_000, "source": "Note 3"}}
    da = v(
        _built(tmp_path, True, unchanged_lines=lines, discontinued_da=known),
        "2023Q1",
        "depreciation_amortization",
    )
    assert da.value == 7_000_000 and "Note 3" in da.formula


def test_unknown_discontinued_da_leaves_the_quarter_blank_with_its_reason(tmp_path):
    unknown = {"2023Q1": {"usd": None, "source": "half-year only"}}
    da = v(
        _built(
            tmp_path,
            True,
            unchanged_lines=["depreciation_amortization"],
            discontinued_da=unknown,
        ),
        "2023Q1",
        "depreciation_amortization",
    )
    assert da.value is None and da.null_reason == "half-year only"


def test_unchanged_lines_must_be_known_metrics(tmp_path):
    with pytest.raises(ValueError, match="unknown metric"):
        _built(tmp_path, True, unchanged_lines=["cashflow"])
