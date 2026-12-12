"""ROAD's text patterns (companies/ROAD/kpis.yaml) against sentences read in its earnings
releases (8-K Ex. 99.1), as html_text gives them (tags become spaces). Where only part of a
sentence was read, "..." stands for the rest. The adjusted EBITDA wording is not read yet: its
cases test the pattern only (confirm with `terminal textscan ROAD`)."""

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
    q2_fy25 = (
        "The mix of total revenue growth for the quarter was approximately 7% organic and "
        "approximately 47% from recent acquisitions."
    )
    assert _val("growth_mix", q2_fy25) == {"organic_growth": 7, "acquired_growth": 47}
    # the year's outlook in the Q1 FY2026 release is not a quarter's split
    outlook = "... anticipate organic growth of approximately 7% to 8% ..."
    assert extract(outlook, _metrics()["growth_mix"]) is None


def test_acquired_revenue_and_existing_markets():
    q1_fy25 = (
        "... included $120.9 million of revenues attributable to acquisitions ... and an "
        "increase of approximately $44.2 million of revenues in the Company’s existing markets"
    )
    assert _val("acquired_revenue", q1_fy25) == {"acq_revenue": 120.9e6}
    assert _val("existing_markets", q1_fy25) == {"existing_change": 44.2e6}
    down = "a decrease of approximately $5.0 million of revenues in the Company's existing markets"
    assert _val("existing_markets", down) == {"existing_change": -5.0e6}


def test_adj_ebitda():
    assert _val(
        "adj_ebitda", "Adjusted EBITDA (1) in the second quarter of fiscal 2025 was $69.3 million"
    ) == {"adj_ebitda": 69.3e6}
    assert _val("adj_ebitda", "Adjusted EBITDA of $112.2 million, up 63%") == {
        "adj_ebitda": 112.2e6
    }
