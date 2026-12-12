"""AVGO's AI revenue pattern (companies/AVGO/kpis.yaml) against the CEO-quote sentences read in
Broadcom's earnings releases (8-K Ex. 99.1, Q1 FY2025 to Q4 FY2026), as html_text gives them.
Only the quarter's figure is read, never the next quarter's guidance."""

from pathlib import Path

import pytest
import yaml

from terminal.metrics.textkpis import TextMetric, extract

ROOT = Path(__file__).resolve().parents[1]


def _ai() -> TextMetric:
    cfg = yaml.safe_load((ROOT / "companies/AVGO/kpis.yaml").read_text())
    return next(TextMetric(**m) for m in cfg["text_metrics"] if m["id"] == "ai_revenue")


@pytest.mark.parametrize(
    ("sentence", "revenue", "yoy"),
    [
        ("Q1 AI revenue grew 77% year-over-year to $4.1 billion", 4.1e9, 77),
        ("Q2 AI revenue grew 46% year-over-year to over $4.4 billion", 4.4e9, 46),
        ("Q3 AI revenue growth accelerated to 63% year-over-year to $5.2 billion", 5.2e9, 63),
        ("Q1 AI revenue of $8.4 billion grew 106% year-over-year", 8.4e9, 106),
        ("Q2 semiconductor revenue from AI of $10.8 billion grew 143% year-over-year", 10.8e9, 143),
        ("Q3 AI semiconductor revenue of $16.7 billion grew 221% year-over-year", 16.7e9, 221),
        (
            "In Q4, AI semiconductor revenue of $22.3 billion increased 245% year-over-year",
            22.3e9,
            245,
        ),
    ],
)
def test_quarter_figure(sentence, revenue, yoy):
    got = extract(f"... {sentence}, driven by ... ", _ai())
    assert got, sentence
    assert got[0] == {"ai_revenue": pytest.approx(revenue), "ai_revenue_yoy": yoy}


def test_q4_fy2025_gives_growth_only():
    got = extract("... with AI semiconductor revenue increasing 74% year-over-year ...", _ai())
    assert got and got[0] == {"ai_revenue_yoy": 74}


def test_guidance_is_not_read():
    guide = (
        "We expect AI semiconductor revenue of $26.0 billion in Q1, up from $4.1 billion a year "
        "ago, and expect AI revenue to be $10.7 billion in Q2."
    )
    assert extract(guide, _ai()) is None


def test_quarter_wins_over_guidance_in_the_same_release():
    text = (
        "In Q4, AI semiconductor revenue of $22.3 billion increased 245% year-over-year. ... "
        "We expect AI semiconductor revenue of $26.0 billion in Q1."
    )
    assert extract(text, _ai())[0]["ai_revenue"] == pytest.approx(22.3e9)
