"""ROAD's text patterns (companies/ROAD/kpis.yaml) against sentences read in its earnings
releases (8-K Ex. 99.1), as html_text gives them (tags become spaces). Where only part of a
sentence was read, "..." stands for the rest."""

from pathlib import Path

import yaml

from terminal.metrics.textkpis import TextMetric, extract

ROOT = Path(__file__).resolve().parents[1]


def _metrics() -> dict[str, TextMetric]:
    cfg = yaml.safe_load((ROOT / "companies/ROAD/kpis.yaml").read_text())
    return {m["id"]: TextMetric(**m) for m in cfg["text_metrics"]}


def _val(metric: str, text: str) -> dict[str, float]:
    got = extract(text, _metrics()[metric])
    assert got, f"{metric}: no match in {text[:60]!r}"
    return got[0]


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


def test_growth_mix():
    q1_fy25 = (
        "The mix of total revenue growth for the quarter was approximately 11.2% organic and "
        "approximately 30.4% from recent acquisitions."
    )
    assert _val("growth_mix", q1_fy25) == {"organic_growth": 11.2, "acquired_growth": 30.4}
    q1_fy23 = (
        "The mix of total revenue growth for the quarter was approximately 8.7 percent organic "
        "revenue and approximately 11.3 percent from recent acquisitions."
    )
    assert _val("growth_mix", q1_fy23) == {"organic_growth": 8.7, "acquired_growth": 11.3}
    q1_fy24 = (
        "The mix of total revenue growth for the quarter was approximately 7.3% organic revenue "
        "and approximately 8.7% from these recent acquisitions."
    )
    assert _val("growth_mix", q1_fy24) == {"organic_growth": 7.3, "acquired_growth": 8.7}
    q3_fy22 = (
        "Our mix of growth for the quarter consisted of approximately 25 percent organic revenue "
        "and approximately 20 percent from recent acquisitions."
    )
    assert _val("growth_mix", q3_fy22) == {"organic_growth": 25, "acquired_growth": 20}
    q2_fy23 = (
        "The mix of total revenue growth for the quarter was approximately 16.4% of revenue "
        "attributable to acquisitions completed subsequent to March 31, 2022 and approximately "
        "17.1% of organic revenue in the Company’s existing markets from contract work ..."
    )
    assert _val("growth_mix", q2_fy23) == {"organic_growth": 17.1, "acquired_growth": 16.4}
    q2_fy22 = (
        "We are pleased with the mix of growth for the quarter, with organic revenue growth of "
        "approximately 19 percent and acquisitive growth of approximately 17 percent."
    )
    assert _val("growth_mix", q2_fy22) == {"organic_growth": 19, "acquired_growth": 17}


def test_growth_mix_organic_only():
    q3_fy24 = "... as evidenced by our 13% organic growth for the quarter."
    assert _val("growth_mix", q3_fy24) == {"organic_growth": 13}
    q2_fy26 = (
        "Strong financial performance in the quarter led to 35 percent growth in both revenue "
        "and Adjusted EBITDA, including 11 percent organic revenue growth."
    )
    assert _val("growth_mix", q2_fy26) == {"organic_growth": 11}


def test_growth_mix_skips_the_year_and_the_outlook():
    m = _metrics()["growth_mix"]
    fy22 = (
        "... the mix of growth for the year, which consisted of approximately 24 percent organic "
        "revenue and approximately 19 percent from recent acquisitions."
    )
    fy26 = "... supported 7% organic revenue growth for the year."
    outlook = "... anticipate organic growth of approximately 7% to 8% ..."
    fy27 = "... including approximately 6% to 8% organic revenue growth, as we continue ..."
    for text in (fy22, fy26, outlook, fy27):
        assert extract(text, m) is None, text


def test_acquired_revenue_and_existing_markets():
    q1_fy25 = (
        "... included $120.9 million of revenues attributable to acquisitions ... and an "
        "increase of approximately $44.2 million of revenues in the Company’s existing markets"
    )
    assert _val("acquired_revenue", q1_fy25) == {"acq_revenue": 120.9e6}
    assert _val("existing_markets", q1_fy25) == {"existing_change": 44.2e6}
    down = "a decrease of approximately $5.0 million of revenues in the Company's existing markets"
    assert _val("existing_markets", down) == {"existing_change": -5.0e6}
    q3_fy25 = (
        "The $261.5 million revenue increase included $235.7 million attributable to "
        "acquisitions completed during or subsequent to the three months ended June 30, 2024, "
        "and $25.8 million in the Company’s existing markets."
    )
    assert _val("acquired_revenue", q3_fy25) == {"acq_revenue": 235.7e6}
    assert _val("existing_markets", q3_fy25) == {"existing_change": 25.8e6}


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


def test_q2_fy2018_adj_ebitda_comes_from_the_table_entry():
    # The release's sentence gives the six months only; the quarter is typed from its table.
    from terminal.judgment.kpis import ManualKpi

    rows = [
        ManualKpi(**r)
        for r in yaml.safe_load((ROOT / "companies/ROAD/manual_kpis.yaml").read_text())
    ]
    (q2,) = [r for r in rows if r.metric == "adj_ebitda"]
    assert (q2.period, q2.value_in_base_units()) == ("2018Q2", 8_016_000)
    assert "0001193125-18-182534" in q2.source
    charts = yaml.safe_load((ROOT / "companies/ROAD/kpis.yaml").read_text())["charts"]
    margin = next(c for c in charts if c["id"] == "margins")["traces"][0]
    assert margin["ratio"][0] == ["text:adj_ebitda", "manual:adj_ebitda"]  # a stated sentence wins
