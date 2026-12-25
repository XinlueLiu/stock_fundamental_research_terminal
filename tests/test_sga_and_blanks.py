"""Decision 310: one combined SG&A line, operating income worked out from filed cost lines, and
a reason on every empty Financials card."""

from pathlib import Path

import pytest
import yaml

from terminal.checks import rules
from terminal.company import CompanyConfig, OperatingIncomeFromCosts, load_company
from terminal.normalize.build import V
from terminal.site import gaps
from terminal.site.export import sga_once

ROOT = Path(__file__).resolve().parents[1]
GE = ROOT / "companies" / "GE"

# GE's statement of operations as printed, $M: 2026Q3 (10-Q 0000040545-26-000064), 2024Q3 (its
# last goodwill impairment; 10-Q -25-000132) and the year 2025 (10-K -26-000008).
LINES = (
    "revenue", "cost_of_revenue", "SellingGeneralAndAdministrativeExpense",
    "RestructuringAndRelatedCostIncurredCost", "ResearchAndDevelopmentExpense",
    "GoodwillImpairmentLoss", "ge:InterestAndOtherFinancialCharges",
    "ge:BenefitCostIncomeNonoperating", "NonoperatingIncomeExpense", "pretax_income",
)  # fmt: skip
PRINTED = {
    "2026Q3": (14118, 3951 + 5145 + 1020, 1114, 3, 458, None, 231, -178, 432, 2805, 2427),
    "2024Q3": (9842, 2625 + 3601 + 714, 1330, 74, 331, 251, 251, -207, 1021, 1893, 916),
    "2025FY": (45855, 12382 + 16586 + 2449, 4088, 202, 1580, 0, 843, -788, 1487, 10000, 8568),
}


def _worked_out(period: str, **changes) -> V:
    from terminal.normalize.build import Builder

    b = Builder.__new__(Builder)
    b.cfg = load_company(GE).config
    lines = dict(zip(LINES, PRINTED[period], strict=False)) | changes
    val = {
        k: V(v, "filed", k, None, [k]) if v is not None else V.null("x") for k, v in lines.items()
    }
    filed = {m: val[m] for m in ("revenue", "cost_of_revenue", "pretax_income")}
    filed["operating_income"] = val.get("operating_income", V.null("not printed"))
    b._operating_income_from_costs(filed, val.__getitem__)
    return filed["operating_income"]


@pytest.mark.parametrize("period", PRINTED)
def test_ge_operating_income_from_its_cost_lines(period):
    v = _worked_out(period)
    assert v.value == PRINTED[period][-1] and v.status == "derived"
    assert abs(v.alt - v.value) <= 2  # the same figure from pre-tax income, whole millions
    assert v.formula.startswith("revenue - cost_of_revenue - SellingGeneral")
    assert ("GoodwillImpairmentLoss" in v.formula) == (period != "2026Q3")
    assert "GoodwillImpairmentLoss" in v.refs or period == "2026Q3"


def test_a_printed_operating_income_wins_and_a_missing_line_leaves_it_blank():
    assert _worked_out("2026Q3", operating_income=2500).value == 2500
    v = _worked_out("2026Q3", RestructuringAndRelatedCostIncurredCost=None)
    assert v.value is None and "RestructuringAndRelatedCostIncurredCost" in v.null_reason
    assert _worked_out("2026Q3", pretax_income=None).value is None  # nothing to check it against


@pytest.mark.parametrize("missed, status", [(0, "pass"), (40e6, "fail")])
def test_a_cost_line_the_rule_does_not_know_fails_the_check(tmp_path, missed, status):
    from terminal.store import connect

    conn = connect(tmp_path / "t.db")
    conn.execute(
        "INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start, "
        "\"end\", value, unit, status, alt_value) VALUES ('GE', 'operating_income', "
        "'reported', 'Q', '2026Q4', '2026-10-01', '2026-12-31', ?, 'USD', 'derived', ?)",
        (2427e6, 2426e6 - missed),
    )
    (r,) = rules.decumulation(conn, "GE", load_company(GE).config.rounding_tolerances)
    assert r.status == status and r.detail.startswith("rebuilt from pre-tax income")


def test_archive_reads_the_rules_company_concepts():
    names = load_company(GE).config.archive_concepts()
    assert {"ge:InterestAndOtherFinancialCharges", "ge:BenefitCostIncomeNonoperating"} <= set(names)
    with pytest.raises(ValueError):
        OperatingIncomeFromCosts(costs=[], nonoperating_costs=["x"], reason="t")


def _rows(**v):
    return [{"p": p, "v": x, "yoy": 0.1} for p, x in v.items()]


def test_sga_is_never_shown_beside_marketing_or_g_and_a():
    """A company that starts to split the line (Apple from FY2025): the split wins where it has
    a value, and a TTM window with no split total yet keeps the combined line."""
    series = {
        "sga": {
            "reported.quarterly": _rows(Q1=7.0, Q2=8.0),
            "reported.ttm": _rows(Q1=28.0, Q2=29.0),
        },
        "marketing": {"reported.quarterly": _rows(Q1=None, Q2=5.0)},
        "g_and_a": {"reported.quarterly": _rows(Q1=None, Q2=3.0)},
    }
    sga_once(series)
    q1, q2 = series["sga"]["reported.quarterly"]
    assert q1["v"] == 7.0 and q2["v"] is None and "shown instead" in q2["null"]
    assert [r["v"] for r in series["sga"]["reported.ttm"]] == [28.0, 29.0]
    sga_once({"revenue": {}})  # a company built before the metric existed


def _config(**extra) -> CompanyConfig:
    doc = yaml.safe_load((GE / "company.yaml").read_text(encoding="utf-8"))
    return CompanyConfig.model_validate(doc | extra)


def test_card_notes_name_known_cards_and_say_something():
    notes = {"revenue": "The whole group's.", "cash_debt": "Debt is its own."}
    assert _config(card_notes=notes).card_notes == notes
    with pytest.raises(ValueError, match="unknown card stock_pay"):
        _config(card_notes={"stock_pay": "note"})
    with pytest.raises(ValueError, match="no text for sbc"):
        _config(card_notes={"sbc": " "})


def test_blank_reasons_name_known_metrics_and_say_something():
    assert "10-K" in _config().blank_reasons["sbc"]
    with pytest.raises(ValueError, match="unknown metric stock_pay"):
        _config(blank_reasons={"stock_pay": "why"})
    with pytest.raises(ValueError, match="no text"):
        _config(blank_reasons={"sbc": " "})


# Cards still empty without a reason, to review company by company (05). Only ever shorten it.
TO_REVIEW = {
    "BRK-B": {"operating_income", "ebitda", "total_debt"},
    "CNSWF": {"sbc", "fcf_ex_sbc"},
    "GFL": {"ebitda"},
    "SAFRY": {"sbc", "fcf_ex_sbc"},
}


def test_every_empty_financials_card_says_why():
    files = sorted((ROOT / "data" / "site" / "data").glob("*.js"))
    found = {}
    for f in files:
        if f.stem in ("manifest", "summary"):
            continue
        if blank := gaps.unexplained_blanks(gaps.load_payload(f)):
            found[f.stem] = set(blank)
    if not files:
        pytest.skip("no built site on this machine")
    assert found == TO_REVIEW  # a new blank needs blank_reasons; a filled one leaves the list
