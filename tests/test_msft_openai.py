"""Microsoft's OpenAI marks and its gains on other stakes, in USD millions."""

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


def test_gains_on_other_stakes_tie_to_the_yearly_note():
    """Investments note, "Net recognized gains (losses) on equity investments". Two years do not:
    the 2017 quarters have bonds in them, and the printed 2023Q3 is $15M under nine months less six.
    """
    rows = [a for a in load_company(DIR).adjustments if a.label == "Gains on stakes"]
    assert len(rows) == len({a.period for a in rows}) == 41
    years = {
        y: sum(a.amount_pretax_musd for a in rows if a.period[:4] == str(y))
        for y in range(2017, 2027)
    }
    assert years == {2017: 2583, 2018: 3365, 2019: 745, 2020: 36, 2021: 1169, 2022: 518,
                     2023: 358 - 15, 2024: -65, 2025: -332, 2026: 4364}  # fmt: skip
    assert {a.tax_rate for a in rows if a.period <= "2018Q2"} == {0.35}
    assert {a.tax_rate for a in rows if a.period > "2018Q2"} == {0.21}
