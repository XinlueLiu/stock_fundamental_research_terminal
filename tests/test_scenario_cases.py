"""Scenario files rebuilt Dec 20 (Lue): CNSWF's first cases (FCFA2S basis), SNPS re-based to
FY2026, AMZN from the Dec 12 report; each has bear / base / bull weighted 25/50/25 with the
other cases at probability 0. CNSWF's returns are checked against the report's (3.3) from
the engine's own math. TSM's headquarters chart bridges its never-typed fourth quarters."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from terminal.company import load_company
from terminal.metrics.technicals import buy_zone
from terminal.prices.provider import Bar
from terminal.prices.store import save_prices, save_treasury
from terminal.store import connect
from terminal.valuation.scenarios import (
    ScenarioPresentationBasis,
    dividends,
    eps_path,
    irr,
    load_scenarios,
    run,
)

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


@pytest.mark.parametrize(
    "basis",
    [
        {"per_share": "FCFA2S"},
        {"per_share": "  ", "multiple": "price-to-FCFA2S"},
        {"per_share": 42, "multiple": "price-to-FCFA2S"},
        {"per_share": "FCFA2S", "multiple": "P/FCFA2S", "unexpected": "label"},
    ],
)
def test_presentation_basis_requires_two_nonblank_text_labels(basis):
    with pytest.raises(ValidationError):
        ScenarioPresentationBasis.model_validate(basis)


def test_cnswf_presentation_basis_changes_only_labels(tmp_path):
    assert [
        p.parent.name
        for p in COMPANIES.glob("*/scenarios.yaml")
        if load_scenarios(p.parent).presentation_basis is not None
    ] == ["CNSWF"]

    sf = load_scenarios(COMPANIES / "CNSWF")
    company = load_company(COMPANIES / "CNSWF")
    rules = yaml.safe_load((COMPANIES.parent / "config/framework.yaml").read_text(encoding="utf-8"))
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(conn, "CNSWF", [Bar(sf.as_of, 2049.95, 2049.95)], "test")
        save_treasury(conn, "DGS10", [(sf.as_of, 4.84)], "test")
        labelled = run(conn, company, sf, rules)
        default = run(conn, company, sf.model_copy(update={"presentation_basis": None}), rules)

    assert labelled["presentation_basis"] == {
        "per_share": "normalized FCFA2S/share",
        "multiple": "price-to-FCFA2S",
    }
    labelled_zone = buy_zone(labelled, [], [], date(2026, 12, 21))
    default_zone = buy_zone(default, [], [], date(2026, 12, 21))
    assert "presentation_basis" not in default
    assert [r["label"] for r in labelled["today"]["gate"]["rows"]] == [
        "price-to-FCFA2S",
        "Multiple / growth",
    ]
    assert [r["label"] for r in default["today"]["gate"]["rows"]] == ["Owner P/E", "PEG"]
    for payload in (labelled, default):
        payload.pop("presentation_basis", None)
        for row in payload["today"]["gate"]["rows"]:
            del row["label"]
    assert labelled == default  # includes returns, price lines, sensitivity, stress, and gate

    for entry, plain in zip(labelled_zone["entries"], default_zone["entries"], strict=True):
        multiple = entry["multiple"]
        assert entry.pop("label") == (
            f"15% entry at {multiple:g}x price-to-FCFA2S "
            "(base FY2031 normalized FCFA2S/share 202.00)"
        )
        assert plain.pop("label") == f"15% entry at {multiple:g}x (base FY2031 owner EPS 202.00)"
    assert labelled_zone == default_zone
    assert labelled_zone["top"] > 0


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
