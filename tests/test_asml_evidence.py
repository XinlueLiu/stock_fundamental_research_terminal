"""ASML's dated Q3 review: SEC exhibits, euro inputs and gated site rows."""

import json
import re
from pathlib import Path

import pytest
import yaml

from terminal.company import load_company
from terminal.metrics import kpis
from terminal.sec.filings import html_text
from terminal.site.export import _research

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "companies" / "ASML"
ACCESSION = "0001628280-26-065813"
CACHE = ROOT / "data/cache/sec/archives/937966" / ACCESSION
BASE = "https://www.sec.gov/Archives/edgar/data/937966/000162828026065813/"
RELEASE = "pressreleasefinancialresul.htm"
STATEMENTS = "financial_statementsxusx.htm"
ANNUAL = "https://www.sec.gov/Archives/edgar/data/937966/000162828026011378/asml-20251231.htm"
Q3 = "2026Q3"


@pytest.fixture
def review():
    return kpis.load_config(DIR).research


def test_public_review_scope_and_provenance(review):
    assert review.quarter == Q3 and review.reviewed.isoformat() == "2026-12-16"
    assert set(review.sources.values()) == {BASE + RELEASE, BASE + STATEMENTS, ANNUAL}
    assert "service and field options" in review.business.drivers
    assert "upgrades" in review.business.drivers
    assert "Q4 2025" in review.business.peer_scope
    assert "not new orders" in review.business.peer_scope
    assert "nil tax assumed" in review.clean_label
    assert "EUR" in review.definitions and "USD" in review.definitions
    assert "PP&E purchases only" in review.definitions
    assert "ASML also deducts intangible purchases" in review.definitions
    assert "current debt" in review.definitions and "cash advances" in review.definitions
    assert "neither attributes" in review.scenario_warning
    assert "September 27, 2026" in review.scenario_warning
    assert "FY2026" in review.scenario_warning and "estimated Q4" in review.scenario_warning
    assert "FY2026E bridge" in review.scenario_warning
    assert "after-tax SBC" in review.scenario_warning
    assert "SBC treatment is unknown" in review.scenario_warning
    assert "FY2031 targets are direct inputs" in review.scenario_warning
    public = json.dumps(_research(review, {})["research"], ensure_ascii=False)
    private = r"phase_research|framework-dec|write-up|/Users/|\.md\b|portfolio"
    assert not re.search(private, public, re.I)
    # Dates and exhibit numbers are allowed; monetary values belong in the gated rows.
    prose = review.model_dump_json(exclude={"sources"})
    assert not re.search(r"[$€%]|\d[.,]\d|(?:EUR|USD)\s*\d", prose)


def test_cached_6k_exhibits_match_review_and_filed_inputs(review):
    files = (f"{ACCESSION}-index.htm", RELEASE, STATEMENTS)
    if not all((CACHE / name).is_file() for name in files):
        pytest.skip("ASML Q3 2026 SEC index or exhibits not cached")
    index = (CACHE / f"{ACCESSION}-index.htm").read_text()
    for url in set(review.sources.values()) - {ANNUAL}:
        assert f'href="{url.removeprefix("https://www.sec.gov")}"' in index
    release = html_text((CACHE / RELEASE).read_bytes())
    assert "Management sales equals our net service and field option sales" in release
    assert "strong demand for productivity upgrades" in release
    text = html_text((CACHE / STATEMENTS).read_bytes())
    reports = yaml.safe_load((DIR / "filed_quarters.yaml").read_text())["reports"]
    report = next(row for row in reports if row["period"] == Q3)
    assert report["accession"] == ACCESSION and report["end"] == "2026-09-27"
    q = report["three_months"]
    manual = yaml.safe_load((DIR / "manual_kpis.yaml").read_text())
    m = {r["metric"]: r["value"] for r in manual if r["period"] == Q3}
    assert "net_bookings" not in m
    assert f"Net system sales 5,553.8 {m['system_sales']:,.1f}" in text
    assert f"Net service and field option sales 1,962.2 {m['ibm_sales']:,.1f}" in text
    assert m["system_sales"] + m["ibm_sales"] == pytest.approx(q["revenue"])
    assert f"Contract liabilities 3,572.3 3,366.3 3,585.7 3,570.3 {m['down_payments']:,.1f}" in text
    assert f"operating activities 559.1 {q['cfo']:,.1f}" in text
    assert "Changes in assets and liabilities (1,903.3) 7,009.0" in text
    assert f"Purchase of property, plant and equipment (295.9) ({q['capex']:,.1f})" in text
    assert "Purchase of intangible assets (19.5) (33.9)" in text
    assert q["cfo"] - q["capex"] - 33.9 == pytest.approx(11_350.4)
    assert f"Share-based compensation expense 57.7 {q['sbc']:,.1f}" in text
    assert q["cfo"] - q["capex"] - q["sbc"] == pytest.approx(11_311.1)
    gain = next(a for a in load_company(DIR).adjustments if a.period == Q3)
    assert f"Gain (loss) on equity investments — {gain.amount_pretax_musd}" in text
    assert gain.amount_after_tax_musd == gain.amount_pretax_musd
    assert f"Diluted net income per ordinary share 5.48 {q['diluted_eps']}" in text
    assert f"Diluted 387.6 {q['diluted_shares']}" in text


def test_snapshot_uses_only_gated_q3_rows_even_when_stale(review):
    q3 = {"p": Q3, "end": "2026-09-27"}
    later = {"p": "2026Q4", "end": "2026-12-31", "v": 99}
    series = {
        "owner_eps": {
            "reported.quarterly": [q3 | {"v": 13.352309}, later],
            "reported.ttm": [q3 | {"v": 39.087164}, later],
        },
        "fcf": {"reported.quarterly": [q3 | {"v": None, "held": "failed check"}, later]},
        "owner_eps_full": {"reported.quarterly": [], "reported.ttm": [later]},
    }
    r = _research(review, series)["research"]
    assert r["stale"] and r["end"] == q3["end"]
    assert r["quarterly"]["owner_eps"] == 13.352309
    assert r["ttm"]["owner_eps"] == 39.087164
    assert r["quarterly"]["fcf"] is None and r["quarterly"]["sbc"] is None
    assert r["ttm"]["owner_eps_full"] is None
    missing = _research(review, {})["research"]
    assert missing["end"] is None and not missing["stale"]
    assert all(v is None for v in (*missing["quarterly"].values(), *missing["ttm"].values()))
