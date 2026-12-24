"""Phase 4 valuation engine. Synthetic inputs test the arithmetic; NFLX's cases
(decision 293) are the basis for the golden values in tests/golden/nflx.yaml."""

from __future__ import annotations

import pytest

from terminal import pipeline
from terminal.valuation.scenarios import (
    Drivers,
    Scenario,
    ScenarioFile,
    implied_growth,
    irr,
    price_for_return,
    project,
    run,
)


def test_irr_and_prices():
    assert irr(63.95, 20 * 7.13, 5) == pytest.approx(0.17396, abs=1e-5)
    assert price_for_return(20 * 7.13, 0.15, 5) == pytest.approx(70.90, abs=0.005)
    assert implied_growth(63.95, 0.10, 20, 3.07, 5) == pytest.approx(0.1090, abs=1e-4)
    assert irr(0, 10, 5) is None and irr(10, -1, 5) is None


def test_projection_moves_drivers_together():
    d = Drivers(
        revenue_growth=0.10,
        operating_margin=[0.30, 0.30, 0.30, 0.30, 0.30],
        ni_to_oi=0.8,
        fcf_to_ni=1.0,
        buyback_pct_fcf=0.5,
        buyback_price_drift=0.0,
        sbc_dilution=0.01,
    )
    path = project(d, base_rev=100.0, base_shares=10.0, entry=10.0, n=5)
    y1 = path[0]
    assert y1["revenue"] == pytest.approx(110.0)
    assert y1["net_income"] == pytest.approx(110 * 0.3 * 0.8)
    # shares: 10 x 1.01 minus (0.5 x FCF) / price 10
    assert y1["shares"] == pytest.approx(10 * 1.01 - 0.5 * 26.4 / 10)
    assert y1["owner_eps"] == pytest.approx(26.4 / y1["shares"])
    assert len(path) == 5 and path[-1]["revenue"] == pytest.approx(100 * 1.1**5)


def test_driver_path_length_is_checked():
    d = Drivers(revenue_growth=[0.1, 0.1], operating_margin=0.3, ni_to_oi=0.8, fcf_to_ni=1)
    with pytest.raises(ValueError, match="2 values for 5 years"):
        project(d, 100, 10, 10, 5)


def test_scenario_needs_drivers_or_eps():
    with pytest.raises(ValueError, match="give drivers or fy_end_owner_eps"):
        Scenario(id="x")


def _sf(**kw):
    base = {
        "as_of": "2026-11-10",
        "entry_price": 50.0,
        "treasury_10y": 4.0,
        "base_year": 2026,
        "base": {"owner_eps": 2.0, "revenue_musd": 40_000, "diluted_shares_m": 4_000},
        "rules": {"own_history_cap": 25, "dead_anchor_cap": 18, "re_rating_test": 16},
        "scenarios": [
            {"id": "bear", "probability": 0.25, "exit_multiple": 16, "fy_end_owner_eps": 3.0},
            {"id": "base", "probability": 0.5, "exit_multiple": 22, "fy_end_owner_eps": 4.0},
            {"id": "bull", "probability": 0.25, "exit_multiple": 30, "fy_end_owner_eps": 5.0},
        ],
        "stress": [
            {"id": "flat", "label": "EPS flat", "eps_change": 0.0},
            {"id": "s", "label": "stress", "scenario": "bear"},
        ],
    }
    base.update(kw)
    return ScenarioFile.model_validate(base)


def test_engine_caps_weights_lines_and_stress(nflx):
    ctx = nflx["ctx"]  # NFLX trend tripwire is met, so the dead-anchor cap applies
    v = run(ctx.conn, ctx.company, _sf(), pipeline.framework(ctx))
    s = {x["id"]: x for x in v["scenarios"]}
    assert s["bull"]["applied_multiple"] == 18 and "dead-anchor" in s["bull"]["cap"]
    assert s["base"]["applied_multiple"] == 18
    assert s["bear"]["applied_multiple"] == 16 and s["bear"]["cap"] == ""
    expected = 0.25 * irr(50, 48, 5) + 0.5 * irr(50, 72, 5) + 0.25 * irr(50, 90, 5)
    assert v["weighted_irr"] == pytest.approx(expected)
    assert v["lines"]["18"]["trim"] == pytest.approx(72 / 1.07**5)
    assert v["lines"]["18"]["sell_most"] == pytest.approx(72 / 1.04**5)
    st = {x["id"]: x for x in v["stress"]}
    assert st["flat"]["irr"]["18"] == pytest.approx(irr(50, 36, 5))
    assert st["s"]["fy_end_owner_eps"] == 3.0


def test_probabilities_must_sum_to_one(nflx):
    ctx = nflx["ctx"]
    sf = _sf()
    sf.scenarios[0].probability = 0.5
    v = run(ctx.conn, ctx.company, sf, pipeline.framework(ctx))
    assert v["weighted_irr"] is None and any("sum to 1.250" in n for n in v["notes"])


def test_driver_scenario_runs(nflx):
    ctx = nflx["ctx"]
    sf = _sf(
        scenarios=[
            {
                "id": "base",
                "exit_multiple": 20,
                "drivers": {
                    "revenue_growth": 0.1,
                    "operating_margin": 0.3,
                    "ni_to_oi": 0.8,
                    "fcf_to_ni": 1.0,
                },
            }
        ]
    )
    v = run(ctx.conn, ctx.company, sf, pipeline.framework(ctx))
    b = v["scenarios"][0]
    rev5 = 40_000e6 * 1.1**5
    assert b["eps_source"] == "drivers"
    assert b["fy_end_owner_eps"] == pytest.approx(rev5 * 0.3 * 0.8 / 4_000e6)


def test_phase4_golden(nflx):
    rows = [r for r in nflx["results"] if r.check == "golden" and r.period == "phase4"]
    assert rows and not [r for r in rows if r.status == "fail"]
    pending = {r.metric for r in rows if r.status == "flag"}
    assert pending == {"base_fy31_owner_eps"}


def test_nflx_cases_basis(nflx):
    v = pipeline.valuation_view(nflx["ctx"])
    assert v["as_of"].isoformat() == "2026-12-18"
    assert (v["entry_price"], v["entry_source"]) == (61.53, "close 2026-12-18")
    assert v["treasury"] == pytest.approx(0.0498)
    assert v["treasury_source"] == "FRED DGS10 2026-12-18"
    assert v["eps0"] == pytest.approx(3.1324, abs=5e-5)
    assert v["weighted_irr"] is None and v["probability_note"] == "No probabilities in research"

    # The trend tripwire is met, but the approved exits already count slower growth.
    assert v["trend_status"] == "met"
    cases = v["scenarios"]
    assert [
        (s["id"], round(s["fy_end_owner_eps"], 2), s["exit_multiple"], s["applied_multiple"])
        for s in cases
    ] == [("bear", 3.55, 15, 15), ("base", 6.66, 20, 20), ("bull", 8.73, 25, 25)]
    assert all(s["path"] is None and s["cap"] == "" for s in cases)

    exit_15 = 15 * 6.662854
    base = cases[1]
    assert base["re_rating_irr"] == pytest.approx((exit_15 / 61.53) ** 0.2 - 1)
    assert base["entry_for_target"]["15"] == pytest.approx(exit_15 / 1.15**5)
    assert v["lines"]["15"] == pytest.approx(
        {"trim": exit_15 / 1.0798**5, "sell_most": exit_15 / 1.0498**5}
    )
    stress = {s["id"]: s for s in v["stress"]}
    for name, eps in (("eps_flat", v["eps0"]), ("eps_minus_20", v["eps0"] * 0.8)):
        assert stress[name]["fy_end_owner_eps"] == pytest.approx(eps)
        assert stress[name]["irr"] == pytest.approx(
            {m: (int(m) * eps / 61.53) ** 0.2 - 1 for m in ("15", "20")}
        )


def test_non_core_per_share_is_held_flat_in_every_exit(nflx):
    """Decision 125: exit price = multiple x owner EPS + non_core_per_share; 0 is unchanged."""
    ctx = nflx["ctx"]
    fw = pipeline.framework(ctx)
    plain = run(ctx.conn, ctx.company, _sf(), fw)
    base = {"owner_eps": 2.0, "revenue_musd": 40_000, "diluted_shares_m": 4_000}
    v = run(ctx.conn, ctx.company, _sf(base={**base, "non_core_per_share": 10.0}), fw)
    s = {x["id"]: x for x in v["scenarios"]}
    assert v["non_core_per_share"] == 10.0 and plain["non_core_per_share"] == 0.0
    assert s["bear"]["irr"] == pytest.approx(irr(50, 16 * 3.0 + 10, 5))
    assert v["lines"]["18"]["trim"] == pytest.approx((72 + 10) / 1.07**5)
    st = {x["id"]: x for x in v["stress"]}
    assert st["flat"]["irr"]["18"] == pytest.approx(irr(50, 18 * 2.0 + 10, 5))
    assert any("held flat" in n for n in v["notes"])
    assert not any("held flat" in n for n in plain["notes"])
    # implied growth: the stakes carry part of the price, so less EPS growth is needed
    g = implied_growth(50, 0.10, 20, 2.0, 5, non_core=10.0)
    assert 20 * 2.0 * (1 + g) ** 5 + 10 == pytest.approx(50 * 1.1**5)
    assert implied_growth(50, 0.10, 20, 2.0, 5) == implied_growth(50, 0.10, 20, 2.0, 5, 0, 0)
    assert implied_growth(50, 0.10, 20, 2.0, 5, non_core=1000.0) is None
