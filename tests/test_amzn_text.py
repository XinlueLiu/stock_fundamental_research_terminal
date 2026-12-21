"""AMZN's text pattern (companies/AMZN/kpis.yaml): remaining performance obligations from the
revenue note, in each wording Amazon has used (as html_text gives them)."""

from pathlib import Path

import yaml

from terminal.metrics.textkpis import TextMetric, extract

ROOT = Path(__file__).resolve().parents[1]
CFG = yaml.safe_load((ROOT / "companies/AMZN/kpis.yaml").read_text())
RPO = TextMetric(**next(m for m in CFG["text_metrics"] if m["id"] == "rpo_text"))


def test_rpo_wordings():
    lead = "For contracts with original terms that exceed one year, those commitments not yet"
    for tail, want in [
        ("recognized were $19.3 billion as of December 31, 2018.", 19.3e9),  # FY2018 10-K
        ("recognized were $ 41.0 billion as of June 30, 2020.", 41.0e9),  # Q2 2020 10-Q
        ("recognized were approximately $ 164 billion as of September 30, 2024.", 164e9),
        (
            "recognized were estimated to be approximately $ 578 billion as of September 30, 2026.",
            578e9,
        ),
    ]:
        got = extract(f"{lead} {tail}", RPO)
        assert got and got[0] == {"rpo_text": want}, tail
    assert RPO.instant  # a 10-K's figure is the Q4 balance
