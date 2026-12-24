"""Scenario files rebuilt Dec 20 (Lue): CNSWF's first cases (FCFA2S basis); it, MA, V and SPGI
have bear / base / bull weighted 25/50/25 with the other cases at probability 0. CNSWF's returns
are checked against the report's (3.3) from the engine's own math. TSM's headquarters chart
bridges its never-typed fourth quarters."""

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
    CASES,
    NO_PROBABILITIES,
    NOT_IN_RESEARCH,
    Scenario,
    ScenarioFile,
    ScenarioPresentationBasis,
    dividends,
    eps_path,
    irr,
    load_scenarios,
    missing_cases,
    ordered,
    run,
    weights,
)

COMPANIES = Path(__file__).resolve().parent.parent / "companies"


def _cases(t):
    sf = load_scenarios(COMPANIES / t)
    return sf, {s.id: s for s in sf.scenarios}


@pytest.mark.parametrize(
    ("ticker", "eps"),
    [
        ("CNSWF", {"bear": 151, "base": 202, "bull": 259, "ai_erosion": 127}),
        ("MA", {"bear": 30.29, "base": 37.71, "bull": 41.43}),
        ("V", {"bear": 19.26, "base": 23.37, "bull": 24.56}),
        ("SPGI", {"bear": 25.14, "base": 29.98, "bull": 35.52}),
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
    assert {
        p.parent.name
        for p in COMPANIES.glob("*/scenarios.yaml")
        if load_scenarios(p.parent).presentation_basis is not None
    } == {"CNSWF", "TCEHY"}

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


def test_tsm_headquarters_chart_bridges_q4_only_where_never_typed():
    spec = yaml.safe_load((COMPANIES / "TSM" / "kpis.yaml").read_text())
    chart = next(c for c in spec["charts"] if c["id"] == "customer_regions")
    geo = [t for t in chart["traces"] if t["series"].startswith("manual:geo_")]
    assert len(geo) == 6 and all(t.get("bridge") == "q4" for t in geo)
    typed = yaml.safe_load((COMPANIES / "TSM" / "manual_kpis.yaml").read_text())
    assert not [k for k in typed if k["metric"].startswith("geo_") and k["period"].endswith("Q4")]


# ---- decision 259: one case set, placeholders, research-only weights, close on as_of ------
def _case(id_, p=None, eps=4.0, m=20.0):
    return {
        "id": id_,
        "label": id_.title(),
        "probability": p,
        "exit_multiple": m,
        "fy_end_owner_eps": eps,
    }


def test_cases_run_bear_base_bull_by_id_then_extras_in_file_order(tmp_path):
    sf = ScenarioFile.model_validate(
        {
            "as_of": "2026-12-11",
            "entry_price": 50.0,
            "treasury_10y": 4.0,
            "base_year": 2026,
            "base": {"owner_eps": 2.0},
            "scenarios": [_case("base"), _case("x_path"), _case("bull"), _case("bear"), _case("a")],
        }
    )
    assert [s.id for s in ordered(sf.scenarios)] == ["bear", "base", "bull", "x_path", "a"]
    company = load_company(COMPANIES / "CNSWF")
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(conn, "CNSWF", [Bar(sf.as_of, 50.0, 50.0)], "test")
        v = run(conn, company, sf, {})
    ids = ["bear", "base", "bull", "x_path", "a"]
    assert [s["id"] for s in v["scenarios"]] == ids
    assert [r["id"] for r in v["today"]["scenarios"]] == ids
    assert [s["case"] for s in v["scenarios"]] == ["Bear", "Base", "Bull", None, None]


def test_every_company_lists_its_cases_bear_base_bull_first():
    for p in sorted(COMPANIES.glob("*/scenarios.yaml")):
        ids = [s.id for s in ordered(load_scenarios(p.parent).scenarios)]
        top = [i for i in ids if i in CASES]
        assert ids[: len(top)] == [i for i in CASES if i in top], p.parent.name


def test_missing_standard_cases_are_placeholders_without_numbers():
    expected = {
        "CEG": ["bull"],
    }
    got = {}
    for p in sorted(COMPANIES.glob("*/scenarios.yaml")):
        miss = missing_cases(load_scenarios(p.parent).scenarios)
        assert all(
            m == {"id": m["id"], "label": CASES[m["id"]], "note": NOT_IN_RESEARCH} for m in miss
        )
        if miss:
            got[p.parent.name] = [m["id"] for m in miss]
    assert got == expected


def test_placeholders_stay_out_of_cases_and_weighting(tmp_path):
    sf = ScenarioFile.model_validate(
        {
            "as_of": "2026-12-11",
            "entry_price": 50.0,
            "treasury_10y": 4.0,
            "base_year": 2026,
            "base": {"owner_eps": 2.0},
            "scenarios": [_case("base")],
        }
    )
    company = load_company(COMPANIES / "CNSWF")
    with connect(tmp_path / "terminal.db") as conn:
        v = run(conn, company, sf, {})
    assert [s["id"] for s in v["scenarios"]] == ["base"]
    assert [m["id"] for m in v["missing_cases"]] == ["bear", "bull"]
    assert v["weighted_irr"] is None and v["probability_note"] == NO_PROBABILITIES


def test_weights_only_from_the_research():
    def scen(*cases):
        return [{"id": i, "label": i.title(), "probability": p} for i, p in cases]

    assert weights(scen(("bear", None), ("base", None), ("bull", None))) == (None, NO_PROBABILITIES)
    # An extra case without a weight counts 0 (decision 248), as SAFRY's management floor.
    w, note = weights(scen(("base", 0.5), ("bull", 0.25), ("normalizes", 0.25), ("floor", None)))
    assert note is None and w == {"base": 0.5, "bull": 0.25, "normalizes": 0.25, "floor": 0.0}
    # A standard case without one, while others have one, is never given a guessed share.
    assert weights(scen(("bear", None), ("base", 0.6), ("bull", 0.4))) == (
        None,
        "No probability in research for Bear",
    )
    assert weights(scen(("bear", 0.5), ("base", 0.5), ("bull", 0.25)))[1] == (
        "scenario probabilities sum to 1.250, not 1"
    )


@pytest.mark.parametrize("probability", [0.0, 0.25])
def test_exclusion_cannot_also_supply_probability(probability):
    with pytest.raises(ValidationError, match="cannot specify probability when excluded"):
        Scenario.model_validate({**_case("bear", probability), "excluded_from_weighting": True})


def test_excluded_case_does_not_supply_a_probability_or_mask_missing_weights():
    bear = {**_case("bear"), "excluded_from_weighting": True}
    assert weights([bear, _case("base", 1.0)]) == ({"base": 1.0}, None)
    assert weights([bear, _case("base", 1.0), _case("bull")]) == (
        None,
        "No probability in research for Bull",
    )
    assert weights([bear, _case("base")]) == (None, NO_PROBABILITIES)


def test_weighted_return_at_today_matches_the_tiles(tmp_path):
    sf = ScenarioFile.model_validate(
        {
            "as_of": "2026-12-11",
            "entry_price": None,
            "treasury_10y": 4.0,
            "base_year": 2026,
            "base": {"owner_eps": 2.0, "dividend_payout": 0.0},
            "scenarios": [
                _case("bear", 0.25, 3.0, 16),
                _case("base", 0.5, 4.0, 20),
                _case("bull", 0.25, 5.0, 22),
                _case("extra", 0.0, 1.0, 10),
            ],
        }
    )
    company = load_company(COMPANIES / "CNSWF")
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(
            conn, "CNSWF", [Bar(sf.as_of, 50.0, 50.0), Bar(date(2026, 12, 18), 60.0, 60.0)], "test"
        )
        v = run(conn, company, sf, {})
    assert v["entry_price"] == 50.0 and v["entry_source"] == "close 2026-12-11"
    at = {"bear": 48, "base": 80, "bull": 110}
    assert v["weighted_irr"] == pytest.approx(
        0.25 * irr(50, at["bear"], 5) + 0.5 * irr(50, at["base"], 5) + 0.25 * irr(50, at["bull"], 5)
    )
    assert v["today"]["weighted_irr"] == pytest.approx(
        0.25 * irr(60, at["bear"], 5) + 0.5 * irr(60, at["base"], 5) + 0.25 * irr(60, at["bull"], 5)
    )


def test_entry_price_is_the_close_on_as_of_everywhere():
    quoted = {
        p.parent.name: load_scenarios(p.parent).entry_price
        for p in COMPANIES.glob("*/scenarios.yaml")
    }
    assert {t: e for t, e in quoted.items() if e is not None} == {}


def test_standard_labels_replace_central():
    for t in ("GFL", "ROAD"):
        assert _cases(t)[1]["base"].label == "Base"


def test_a_loss_case_can_state_its_exit_value(tmp_path):
    """INTC's Bear loses money in 2031, so it exits at a value a share, not a multiple."""
    loss = {"id": "bear", "fy_end_owner_eps": -0.5, "exit_price": 20.0}
    with pytest.raises(ValidationError, match="not both"):
        Scenario.model_validate({**loss, "exit_multiple": 13})
    with pytest.raises(ValidationError):
        Scenario.model_validate({**loss, "exit_price": 0})
    sf = load_scenarios(COMPANIES / "INTC")
    sf.scenarios = [Scenario.model_validate(loss)]
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(conn, "INTC", [Bar(sf.as_of, 60.0, 60.0)], "test")
        v = run(conn, load_company(COMPANIES / "INTC"), sf, {})
    (case,) = v["scenarios"]
    assert case["irr"] == pytest.approx((20 / 60) ** 0.2 - 1)
    assert case["applied_multiple"] is None and set(case["irr_grid"].values()) == {None}
    (today,) = v["today"]["scenarios"]
    assert (today["total"], today["exit_price"]) == (case["irr"], 20.0)
    assert "no_exit" not in today
