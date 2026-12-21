"""Scenario files rebuilt Dec 20 (Lue): CNSWF's first cases (FCFA2S basis), SNPS re-based to
FY2026, AMZN from the Dec 12 report; each has bear / base / bull weighted 25/50/25 with the
other cases at probability 0. CNSWF's returns are checked against the report's (3.3) from
the engine's own math. TSM's headquarters chart bridges its never-typed fourth quarters."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from terminal.valuation.scenarios import dividends, eps_path, irr, load_scenarios

COMPANIES = Path(__file__).resolve().parent.parent / "companies"


def _cases(t):
    sf = load_scenarios(COMPANIES / t)
    return sf, {s.id: s for s in sf.scenarios}


@pytest.mark.parametrize(
    ("ticker", "eps"),
    [
        ("CNSWF", {"bear": 151, "base": 202, "bull": 259, "ai_erosion": 127}),
        ("SNPS", {"bear": 23.83, "base": 31.78, "bull": 35.68}),
        (
            "AMZN",
            {
                "bear": 12.98,
                "base": 17.31,
                "bull": 19.49,
                "aws_leverage": 19.26,
                "street_capex": 17.86,
                "ads_slower": 16.65,
                "ai_lab_stress": 11.03,
            },
        ),
    ],
)
def test_bear_base_bull_weighted_25_50_25(ticker, eps):
    _, by = _cases(ticker)
    assert {k: s.fy_end_owner_eps for k, s in by.items()} == eps
    assert [by[k].probability for k in ("bear", "base", "bull")] == [0.25, 0.5, 0.25]
    assert all(s.probability == 0.0 for k, s in by.items() if k not in ("bear", "base", "bull"))


def test_cnswf_returns_match_the_report():
    # report 3.3 at $2,049.95 and 20.5x: bear 8.7%, base 15.2%, bull 21.1%, AI erosion 5.1%.
    # The engine grows the dividend with FCFA2S where the report holds $85M flat: <= 0.15 pt.
    sf, by = _cases("CNSWF")
    assert sf.base.owner_eps == 100.1 and sf.as_of.isoformat() == "2026-12-15"
    report = {"bear": 0.087, "base": 0.152, "bull": 0.211, "ai_erosion": 0.051}
    for k, r in report.items():
        s = by[k]
        divs = dividends(sf.base.dividend_payout, eps_path(100.1, s.fy_end_owner_eps, 5))
        got = irr(2049.95, s.exit_multiple * s.fy_end_owner_eps, 5, divs)
        assert got == pytest.approx(r, abs=0.0015), k


def test_snps_rebased_to_fy2026():
    sf, _ = _cases("SNPS")
    assert sf.base.owner_eps == 10.464 and sf.as_of.isoformat() == "2026-12-17"
    assert sf.entry_price is None  # the Dec 17 close from terminal.db


def test_tsm_headquarters_chart_bridges_q4_only_where_never_typed():
    spec = yaml.safe_load((COMPANIES / "TSM" / "kpis.yaml").read_text())
    chart = next(c for c in spec["charts"] if c["id"] == "customer_regions")
    geo = [t for t in chart["traces"] if t["series"].startswith("manual:geo_")]
    assert len(geo) == 6 and all(t.get("bridge") == "q4" for t in geo)
    typed = yaml.safe_load((COMPANIES / "TSM" / "manual_kpis.yaml").read_text())
    assert not [k for k in typed if k["metric"].startswith("geo_") and k["period"].endswith("Q4")]
