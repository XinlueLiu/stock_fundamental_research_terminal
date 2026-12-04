"""Golden regression tests: NFLX Q4 2021 to Q3 2026 must match the frozen values exactly
(to the precision of the golden file). A failure here means stop and look at the raw
facts, never adjust the code to hit the number."""

from __future__ import annotations

import pytest

from terminal.checks.rules import load_golden
from tests.conftest import ROOT

GOLD = load_golden(ROOT / "tests" / "golden" / "nflx.yaml")


def test_second_fetch_uses_cache_only(nflx):
    assert nflx["fetched"]["network_calls"] == 0
    assert nflx["fetched"]["cache_hits"] == 1


def test_every_golden_value_checked(nflx):
    golden = [
        r for r in nflx["results"] if r.check == "golden" and r.period not in ("phase4", "phase5")
    ]
    expected = sum(
        sum(1 for k in g if k != "filing") + ("filing" in g) for g in GOLD["quarters"].values()
    ) + sum(len(g) for g in GOLD["annual"].values())
    p3 = GOLD["phase3"]
    expected += (
        sum(len(g) for g in p3["buybacks"].values())
        + len(p3["trend_tripwire"]["readings"])
        + 1  # trend tripwire status
        + len(p3["owner_eps_fy"])
        + 1  # FCF / net income
    )
    assert len(golden) == expected


def test_phase3_golden(nflx):
    """Phase 3 values from the spec pass; entries awaiting Lue's input are flags, never
    fails and never back-solved."""
    p3 = [r for r in nflx["results"] if r.check == "golden" and "phase 3" in r.detail]
    assert p3 and all(r.status == "pass" for r in p3)
    pending = [
        r
        for r in nflx["results"]
        if r.check == "golden"
        and "awaiting input" in r.detail
        and r.period not in ("phase4", "phase5")
    ]
    assert {r.metric for r in pending} == {"owner_eps", "fcf_to_net_income"}
    assert all(r.status == "flag" for r in pending)


@pytest.mark.parametrize("period", sorted(GOLD["quarters"]))
def test_golden_quarter(nflx, period):
    bad = [
        r
        for r in nflx["results"]
        if r.check == "golden" and r.period == period and r.status != "pass"
    ]
    assert not bad, "\n".join(
        f"{r.metric} [{r.view}]: expected {r.expected}, got {r.actual} ({r.detail})" for r in bad
    )


def test_golden_annual(nflx):
    bad = [
        r
        for r in nflx["results"]
        if r.check == "golden" and r.period in GOLD["annual"] and r.status != "pass"
    ]
    assert not bad


def test_all_checks_pass(nflx):
    fails = [r for r in nflx["results"] if r.status == "fail"]
    assert not fails, fails


def test_company_reported_fcf_matches(nflx):
    rows = [r for r in nflx["results"] if r.check == "company_reported_fcf"]
    assert len(rows) == 5 and all(r.status == "pass" for r in rows)


def test_qualtrim_convention_b(nflx):
    """Qualtrim divides TTM by current cover-page shares: about $2.64 at Q3 2026."""
    from terminal.metrics.series import Store, ttm

    pts = {
        p.fiscal_period: p.value
        for p in ttm(Store(nflx["ctx"].conn, "NFLX"), "fcf_ex_sbc_per_share", convention="b")
    }
    assert round(pts["2026Q3"], 2) == 2.64


def test_report_written(nflx):
    text = nflx["report"].read_text(encoding="utf-8")
    assert "Verdict: **PASS**" in text
