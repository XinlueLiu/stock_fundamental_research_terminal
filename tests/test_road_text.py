"""ROAD's text patterns (companies/ROAD/kpis.yaml) against sentences read in its earnings
releases (8-K Ex. 99.1), 10-Qs and 10-Ks, as html_text gives them (tags become spaces). Where
only part of a sentence was read, "..." stands for the rest."""

from pathlib import Path

import yaml

from terminal.judgment.kpis import ManualKpi
from terminal.metrics.textkpis import TextMetric, extract

ROOT = Path(__file__).resolve().parents[1]


def _metrics() -> dict[str, TextMetric]:
    cfg = yaml.safe_load((ROOT / "companies/ROAD/kpis.yaml").read_text())
    return {m["id"]: TextMetric(**m) for m in cfg["text_metrics"]}


def _val(metric: str, text: str) -> dict[str, float]:
    got = extract(text, _metrics()[metric])
    assert got, f"{metric}: no match in {text[:60]!r}"
    return got[0]


def _typed(metric: str) -> dict[str, float]:
    rows = yaml.safe_load((ROOT / "companies/ROAD/manual_kpis.yaml").read_text())
    typed = [ManualKpi(**r) for r in rows if r["metric"] == metric]
    return {r.period: r.value_in_base_units() for r in typed}


def test_backlog_reads_the_quarter_end_first():
    q1_fy25 = (
        "Project backlog was a record $2.66 billion at December 31, 2024, compared to $1.62 "
        "billion at December 31, 2023 and $1.96 billion at September 30, 2024."
    )
    assert _val("backlog", q1_fy25) == {"backlog": 2.66e9}
    q1_fy26 = (
        "Project backlog was a record $3.09 billion at December 31, 2025 ... and $3.0 billion "
        "at September 30, 2025."
    )
    assert _val("backlog", q1_fy26) == {"backlog": 3.09e9}
    q4_fy25 = "Project backlog was approximately $3.03 billion at September 30, 2025 ..."
    assert _val("backlog", q4_fy25) == {"backlog": 3.03e9}


def test_growth_in_dollars_reads_the_quarter_not_the_year_to_date():
    q3_fy26 = (
        "Revenues for the three months ended June 30, 2026 increased $220.1 million, or 28.2%, to "
        "$999.4 million from $779.3 million for the three months ended June 30, 2025. The increase "
        "included $151.0 million of revenues attributable to acquisitions completed during or "
        "subsequent to the three months ended June 30, 2025 and $69.1 million of revenues in our "
        "existing markets from contract work and sales of HMA and aggregates to third parties."
    )
    want = {"acq_revenue": 151.0e6, "existing_change": 69.1e6}
    assert _val("growth_dollars", q3_fy26) == want
    nine = q3_fy26.replace("three months", "nine months").replace("$151.0", "$514.1")
    assert _val("growth_dollars", f"{q3_fy26} {nine}") == want
    assert extract(nine, _metrics()["growth_dollars"]) is None
    q3_fy21 = (
        "Revenues for the three months ended June 30, 2021 increased $44.7 million, or 20.6%, to "
        "$261.7 million from $217.0 million for the three months ended June 30, 2020. The increase "
        "included $31.4 million of revenues attributable to acquisitions completed subsequent to "
        "June 30, 2020 and an increase of approximately $13.3 million of revenues in our remaining "
        "markets from contract work"
    )
    assert _val("growth_dollars", q3_fy21) == {"acq_revenue": 31.4e6, "existing_change": 13.3e6}


def test_growth_worded_otherwise_is_typed_not_read():
    q2_fy21 = (
        "Revenues for the three months ended March 31, 2021 increased $10.4 million, or 6.2%, to "
        "$179.1 million from $168.7 million for the three months ended March 31, 2020. The "
        "increase included $14.9 million of revenues attributable to acquisitions completed "
        "subsequent to March 31, 2020. The increase was offset by a $4.5 million decrease in "
        "revenue in markets we served on March 31, 2020"
    )
    assert extract(q2_fy21, _metrics()["growth_dollars"]) is None
    assert _typed("existing_change")["2021Q2"] == -4_500_000


def test_leverage_is_the_ratio_at_the_filing_date_not_the_limit():
    q3_fy26 = (
        "the Company’s consolidated net leverage ratio was 3.17 -to-1.00 and 3.10 -to-1.00, "
        "respectively."
    )
    assert _val("leverage", q3_fy26) == {"leverage": 3.17}
    fy19 = (
        "Prior to the August 2019 amendment, the maximum consolidated leverage ratio was "
        "2.00-to-1.00. ... and our consolidated leverage ratio was 0.66-to-1.00 and"
    )
    assert _val("leverage", fy19) == {"leverage": 0.66}


def test_backlog_due_within_a_year():
    fy26 = (
        "At September 30, 2026, we expected approximately 77% of our contract backlog to be "
        "completed during the next 12 months."
    )
    assert _val("backlog_due", fy26) == {"backlog_due_share": 77}


def test_adj_ebitda_reads_the_quarter():
    cases = {
        "Adjusted EBITDA (1) in the second quarter of fiscal 2025 was $69.3 million": 69.3e6,
        "Adjusted EBITDA (1) for the second fiscal quarter of 2021, which includes the "
        "nonrecurring legal and settlement expenses described above, was $11.0 million": 11.0e6,
        "Adjusted EBITDA (1) was $73.2 million in the third quarter of fiscal 2024": 73.2e6,
        "Fourth quarter Adjusted EBITDA (1) was $77.0 million, an increase of 11.8%": 77.0e6,
        "In the fourth quarter, revenue grew 41 percent to a record $393.1 million, and "
        "Adjusted EBITDA was a record $39.4 million": 39.4e6,
        "Results for the quarter included revenues of $217.0 million, gross profit of $36.5 "
        "million, net income of $15.7 million, and adjusted EBITDA (1) of $31.9 million": 31.9e6,
        "Highlights – 3Q FY 2018 vs. 3Q FY 2017 • Revenue was $195.1 million, up 32% • Net "
        "income was $13.4 million, up 109% • Adjusted EBITDA (1) was $22.7 million, up 29%": 22.7e6,
    }
    for text, want in cases.items():
        assert _val("adj_ebitda", text) == {"adj_ebitda": want}, text


def test_adj_ebitda_skips_years_half_years_and_outlooks():
    m = _metrics()["adj_ebitda"]
    texts = [
        # Q2 FY2018: six months; Q4 FY2020: the fiscal year; Q3 FY2021: next year's outlook
        "FY2018 Six Month Highlights • Revenue was $269.3 million • Adjusted EBITDA (2) was "
        "$24.5 million",
        "– Net income was $40.3 million, down 6.5% – Adjusted EBITDA (1) was $98.4 million, "
        "up 6.6%",
        "• Adjusted EBITDA (1) of $105.0 million to $108.3 million, compared to the prior range",
        "we reported record Adjusted EBITDA of $111.2 million, up 23 percent",
        "Adjusted EBITDA (1) in fiscal 2026 was $523.5 million, an increase of 24%",
    ]
    for text in texts:
        assert extract(text, m) is None, text


def test_adj_ebitda_chart_reads_the_tables_first():
    # The Q2 FY2018 release's sentence gives the six months only; its table gives the quarter.
    assert _typed("adj_ebitda")["2018Q2"] == 8_016_000
    charts = yaml.safe_load((ROOT / "companies/ROAD/kpis.yaml").read_text())["charts"]
    margin = next(c for c in charts if c["id"] == "margins")["traces"][0]
    assert margin["ratio"][0] == ["manual:adj_ebitda", "text:adj_ebitda"]


def test_customer_split_follows_the_printed_table_not_the_swapped_tags():
    # The 10-Ks tag private and public the wrong way round: private is the smaller part.
    private, public = _typed("private_revenue"), _typed("public_revenue")
    assert set(private) == set(public) == {f"{y}Q4" for y in range(2019, 2027)}
    assert all(private[q] < public[q] for q in private)
