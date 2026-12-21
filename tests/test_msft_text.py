"""MSFT's text patterns (companies/MSFT/kpis.yaml): seat growth and cloud gross margin in the
wordings the review of 2026-12-20 added (as html_text gives them)."""

from pathlib import Path

import yaml

from terminal.metrics.textkpis import TextMetric, extract

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "companies/MSFT/kpis.yaml").read_text())


def metric(id_: str) -> TextMetric:
    return TextMetric(**next(m for m in CFG["text_metrics"] if m["id"] == id_))


def test_seat_growth_wordings():
    seats = metric("m365_seat_growth_old")
    for text, want in [
        # FY2022 Q1 10-Q
        ("Office 365 Commercial revenue grew 23% driven by seat growth, up 17% with continued", 17),
        # FY2021 10-K
        ("Office 365 Commercial revenue grew 22% driven by seat growth of 17% and higher", 17),
        ("Microsoft 365 Commercial seats grew 6% driven by small and medium businesses", 6),
    ]:
        got = extract(text, seats)
        assert got and got[0] == {"m365_seat_growth_old": want}, text
    # seats are counted at the period end: a 10-K's growth is the fourth quarter's
    assert seats.instant and metric("m365_seat_growth").instant


def test_cloud_gross_margin_wordings():
    gm = metric("ms_cloud_gm")
    # FY2024 Q2 10-Q: the quarter's sentence gives the level without a change
    got = extract("• Microsoft Cloud gross margin percentage of 72% was relatively unchanged.", gm)
    assert got and got[0] == {"ms_cloud_gm": 72}
    # the six months' sentence after it is not read (the anchor takes the first sentence)
    text = (
        "Microsoft Cloud gross margin percentage of 72% was relatively unchanged. Microsoft Cloud"
        " gross margin percentage increased slightly to 73%."
    )
    assert extract(text, gm)[0] == {"ms_cloud_gm": 72}
    # fourth quarters from the earnings release (FY2022 Q4, FY2021 Q4)
    q4 = metric("ms_cloud_gm_q4")
    got = extract("• Microsoft Cloud gross margin percentage decreased slightly to 69%.", q4)
    assert got and got[0] == {"ms_cloud_gm": 69} and q4.forms == ["8-K"]
    old = metric("commercial_cloud_gm_q4")
    got = extract("Commercial cloud gross margin percentage increased 4 points to 70% despite", old)
    assert got and got[0] == {"commercial_cloud_gm": 70} and old.last == "2021Q4"
