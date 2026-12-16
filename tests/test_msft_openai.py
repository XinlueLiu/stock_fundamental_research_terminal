"""Microsoft's signed OpenAI net income effects, in USD millions."""

from pathlib import Path

from terminal.company import load_company

DIR = Path(__file__).resolve().parent.parent / "companies" / "MSFT"


def test_fy26_openai_quarters_tie_to_annual_release():
    marks = [
        a
        for a in load_company(DIR).adjustments
        if a.period.startswith("2026") and a.label == "OpenAI investment marks"
    ]
    # The annual total alone cannot detect swapped quarters. The $583M loss is FY25 Q3.
    assert sorted((a.period, a.amount_after_tax_musd) for a in marks) == [
        ("2026Q1", -3086),
        ("2026Q2", 7583),
        ("2026Q3", -14),
        ("2026Q4", 480),
    ]
    # 8-K 0001193125-26-323632 Ex. 99.1, twelve months ended June 30, 2026.
    assert sum(a.amount_after_tax_musd for a in marks) == 4963
