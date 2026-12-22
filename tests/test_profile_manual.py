"""The cited company.yaml profile: a fallback for what EDGAR leaves blank, never an override."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from terminal.company import ManualProfile, load_company
from terminal.judgment import news
from terminal.metrics.profile import with_manual

COMPANIES = Path(__file__).resolve().parent.parent / "companies"

DOC = {"source": "Annual Report 2025, p. 3", "url": "https://example.com/ar2025.pdf"}


def manual(**kw) -> ManualProfile:
    return ManualProfile.model_validate({"website": "https://example.com"} | kw)


FULL = manual(
    ceo={"name": "A. Person", "role": "Chief Executive Officer", "as_of": "2026-03-01"} | DOC,
    hq={"value": "1 Main St, Paris, France", "as_of": "2026-03-01"} | DOC,
    exchanges={"value": ["Euronext Paris (SAF)"], "as_of": "2026-03-01"} | DOC,
    industry={"value": "Aerospace and defense", "as_of": "2026-03-01"} | DOC,
    incorporated={"value": "France", "as_of": "2026-03-01"} | DOC,
    headcount={"value": 100_000, "as_of": "2025-12-31"} | DOC,
)


def blank_view() -> dict:
    """What profile.view builds for a company with no EDGAR data (not an SEC filer)."""
    return {"ceo": [], "headcount": None, "headcount_reason": "not an SEC filer"}


def test_manual_fills_every_blank_with_its_citation():
    p = with_manual(blank_view(), FULL)
    ceo = {"insider": "A. Person", "insider_filed": None, "role": "Chief Executive Officer"}
    assert p["ceo"] == [ceo | {"filed": None}]
    assert p["address"] == "1 Main St, Paris, France"
    assert p["exchanges"] == ["Euronext Paris (SAF)"]
    assert p["industry"] == "Aerospace and defense" and "sic" not in p
    assert p["state_of_incorporation"] == "France"
    assert p["headcount"] == {
        "value": 100_000,
        "as_of": "2025-12-31",
        "as_of_filed": None,  # a manual count's date is already ISO
        "qualifier": None,
        "source": "[L] Annual Report 2025, p. 3",
    }
    assert p["headcount_reason"] is None
    s = p["sources"]
    assert set(s) == {
        "ceo",
        "address",
        "exchanges",
        "industry",
        "state_of_incorporation",
        "headcount",
    }
    assert s["ceo"] == {"label": "[L] Annual Report 2025, p. 3, 2026-03-01", "url": DOC["url"]}
    assert s["headcount"]["label"] == "[L] Annual Report 2025, p. 3"  # count date is in the value


def test_edgar_values_win_and_carry_no_manual_citation():
    filed_hc = {"value": 16_000, "as_of": "December 31, 2025", "source": "[filed] 10-K x"}
    edgar = {
        "ceo": [{"insider": "Peters Gregory K", "role": "Co-CEO", "filed": "2026-01-01"}],
        "industry": "Services-Video Tape Rental",
        "sic": "7841",
        "exchanges": ["Nasdaq"],
        "address": "121 ALBRIGHT WAY, LOS GATOS, CA, 95032",
        "state_of_incorporation": "DE",
        "headcount": filed_hc,
        "headcount_reason": None,
    }
    p = with_manual(dict(edgar), FULL)
    assert {k: p[k] for k in edgar} == edgar
    assert p["sources"] == {}


def test_manual_fills_only_the_blanks_beside_edgar():
    # ASML: a 20-F filer with an EDGAR identity but no Form 4 CEO and an empty state.
    view = {
        "ceo": [],
        "headcount": None,
        "headcount_reason": "files no 10-K (foreign issuer)",
        "industry": "Special Industry Machinery, NEC",
        "state_of_incorporation": "",
    }
    p = with_manual(view, FULL)
    assert p["industry"] == "Special Industry Machinery, NEC" and "industry" not in p["sources"]
    assert p["state_of_incorporation"] == "France"  # "" from EDGAR is blank
    assert p["ceo"][0]["insider"] == "A. Person" and "ceo" in p["sources"]


def test_empty_manual_profile_changes_nothing():
    p = with_manual(blank_view(), ManualProfile())
    assert p == blank_view() | {"sources": {}}


@pytest.mark.parametrize(
    "bad",
    [
        {"ceo": {"name": "A", "role": "CEO", "as_of": "2026-01-01", "source": "AR"}},  # no url
        {"ceo": {"name": "A", "role": "CEO", "as_of": "2026-01-01"} | DOC | {"url": "ar.pdf"}},
        {"ceo": {"name": "", "role": "CEO", "as_of": "2026-01-01"} | DOC},
        {"hq": {"value": "Paris", "as_of": "soon"} | DOC},  # not a date
        {"hq": {"value": "Paris"} | DOC},  # no as_of
        {"exchanges": {"value": [], "as_of": "2026-01-01"} | DOC},
        {"headcount": {"value": 0, "as_of": "2025-12-31"} | DOC},
        {"headcount": {"value": "about 100k", "as_of": "2025-12-31"} | DOC},
        {"industry": {"value": "x", "as_of": "2026-01-01", "sic": "1"} | DOC},  # unknown key
        {"chief": "A. Person"},  # unknown field
    ],
)
def test_bad_manual_profile_is_rejected(bad):
    with pytest.raises(ValidationError):
        ManualProfile.model_validate(bad)


def test_every_company_profile_and_news_file_loads():
    """Each company.yaml profile passes the strict model (extra keys fail), and each
    news.yaml item has a date, publisher, headline and link."""
    dirs = sorted(p.parent for p in COMPANIES.glob("*/company.yaml"))
    assert dirs
    for d in dirs:
        load_company(d)
        assert all(n.url and n.title for n in news.load_manual(d))
