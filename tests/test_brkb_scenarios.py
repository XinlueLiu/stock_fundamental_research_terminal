"""Berkshire's cases (decision 306): the site matches the model, nothing is counted twice, Bear is
an ordinary downturn, and the report's tables match the scripts."""

import re
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from scripts import brkb_dec2026 as brkb
from scripts import brkb_multiple_history as history
from scripts import brkb_survival_dec2026 as survival
from terminal.company import load_company
from terminal.metrics.framework import load_framework
from terminal.metrics.technicals import buy_zone
from terminal.prices.provider import Bar
from terminal.prices.store import save_prices
from terminal.store import connect
from terminal.valuation.scenarios import ScenarioFile, load_scenarios, run

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "companies" / "BRK-B"
NAME = "BRKB-Phases-1-4-Dec24-2026-r2.md"
REPORT = (FOLDER.parent / "phase_research/Group-8-Standalones" / NAME).read_text("utf-8")
DAYS = (date(2026, 12, 18), date(2026, 12, 22), date(2026, 12, 24))


def _shown(rate):
    return f"{100 * rate:.1f}%".replace("-", "−")


def _row(start):
    (row,) = [x for x in REPORT.splitlines() if x.startswith(start)]
    return [c.strip(" *") for c in row.strip("|").split("|")]


def _numbers(start):
    cells = [re.sub(r"[^\d.\-]", "", c.replace("−", "-")) for c in _row(start)[1:]]
    return [float(c) for c in cells]


def test_scenario_file_holds_the_model():
    sf = load_scenarios(FOLDER)
    assert sf.source.endswith(NAME) and sf.as_of == DAYS[0]
    assert sf.base.owner_eps == pytest.approx(brkb.OWNER_2026, rel=1e-12)
    assert sf.base.non_core_grows and sf.base.dividend_payout == 0
    assert sf.base.non_core_per_share == pytest.approx(brkb.today(), rel=1e-12)
    assert [s.id.title() for s in sf.scenarios] == list(brkb.CASES)
    for case in sf.scenarios:
        last = brkb.result(case.id.title())[0][-1]
        assert case.probability is None
        assert case.exit_multiple == brkb.CASES[case.id.title()].exit
        assert case.fy_end_owner_eps == pytest.approx(last["eps"], rel=1e-12)
        assert case.non_core_per_share == pytest.approx(last["investments"], rel=1e-12)


def test_approved_returns():
    """Exit, 2031 EPS and investments, returns at the three closes, and the 15% price."""
    approved = {
        "Bear": (15, 18.50, 368, 2.3, 2.0, 1.9, 321),
        "Base": (19, 19.70, 423, 6.7, 6.4, 6.3, 396),
        "Bull": (22, 25.70, 421, 11.3, 11.0, 10.9, 490),
    }
    for name, figures in approved.items():
        rows, _, entry = brkb.result(name)
        rates = [round(100 * brkb.result(name, p)[1], 1) for p in brkb.CLOSES]
        assert (brkb.CASES[name].exit, round(rows[-1]["eps"], 2), round(rows[-1]["investments"]),
                *rates, round(entry)) == figures


@pytest.mark.parametrize(("day", "price"), list(zip(DAYS, brkb.CLOSES, strict=True)))
def test_site_engine_gives_the_approved_returns(tmp_path, day, price):
    sf = load_scenarios(FOLDER)
    framework = load_framework(ROOT / "config" / "framework.yaml")
    with connect(tmp_path / "terminal.db") as conn:
        bars = {DAYS[0]: brkb.DEC18, day: price}
        save_prices(conn, "BRK-B", [Bar(d, p, p) for d, p in bars.items()], "test")
        v = run(conn, load_company(FOLDER), sf, framework)
    assert v["weighted_irr"] is None and v["missing_cases"] == []
    today = {c["id"]: c for c in v["today"]["scenarios"]}
    # Today's multiple and the gate use today's investments, not the 2031 figure.
    now = (price - brkb.today()) / brkb.OWNER_2026
    for case in v["scenarios"]:
        name = case["id"].title()
        _, rate, entry = brkb.result(name, price)
        row = today[case["id"]]
        assert row["total"] == pytest.approx(rate, abs=1e-9)
        assert row["current_multiple"] == pytest.approx(now)
        assert row["eps_growth"] + row["multiple_effect"] == pytest.approx(row["total"])
        assert case["entry_for_target"][str(brkb.CASES[name].exit)] == pytest.approx(entry)
    assert v["today"]["gate"]["owner_pe"] == pytest.approx(now)
    assert v["non_core_today_per_share"] == sf.base.non_core_per_share
    assert "at the exit" in " ".join(v["notes"]) and "held flat" not in " ".join(v["notes"])
    entry = brkb.result("Base")[2]
    assert buy_zone(v, [], [], day)["top"] == pytest.approx(entry)


def test_growing_investments_must_be_stated_for_every_case():
    raw = load_scenarios(FOLDER).model_dump()
    raw["scenarios"][0]["non_core_per_share"] = None
    with pytest.raises(ValueError, match="non_core_grows"):
        ScenarioFile.model_validate(raw)


def test_nothing_is_counted_twice():
    """EPS is the businesses only; interest, dividends and share prices move investments only."""
    for case in brkb.CASES.values():
        rows = brkb.forecast(case)
        for row in rows:
            parts = sum(row[k] for k in ("rail", "power", "shops", "insuring"))
            assert row["profit"] == pytest.approx(parts + row["bought"])
        cash = brkb.CASH
        for row in rows:
            cash += row["profit"] + row["income"] - row["spent"]
            assert row["cash"] == pytest.approx(cash)
    base = brkb.forecast(brkb.BASE)[-1]
    for change in ({"bills": (0.0,) * 5}, {"stock_prices": (0.0,) * 5}, {"wildfire": 9.0}):
        last = brkb.forecast(replace(brkb.BASE, **change))[-1]
        assert last["eps"] == pytest.approx(base["eps"])
        assert last["investments"] < base["investments"]
    parts = brkb.price_paid(brkb.DEC22)
    assert sum(parts[:3]) == pytest.approx(brkb.DEC22)


def test_levers_move_the_right_way():
    def worth(**change):
        return brkb.rate(replace(brkb.BASE, **change))[0]

    base = worth()
    more = (0.10,) * 5
    assert min(worth(rail=more), worth(power=more), worth(shops=more),
               worth(premiums=0.05), worth(deal_yield=0.08), worth(stock_prices=more)) > base
    assert max(worth(combined=(0.97,) * 5), worth(capex=12), worth(wildfire=10)) < base


def test_bear_is_an_ordinary_downturn_that_recovers():
    drop, low, back = survival.size("Bear")
    assert survival.ORDINARY < drop < survival.WORST and low == 2029 and back > 0
    assert round(100 * drop, 1) == 16.9 and "falls 16.9% in 2029" in REPORT
    bear, base, bull = (brkb.forecast(c) for c in brkb.CASES.values())
    assert [r["eps"] for r in bear[:2]] == [r["eps"] for r in base[:2]]
    for low, mid, high in zip(bear[2:], base[2:], bull[2:], strict=True):
        assert low["eps"] < mid["eps"] < high["eps"]
    assert brkb.BEAR.exit < brkb.BASE.exit < brkb.BULL.exit


def test_report_case_tables_match_the_model():
    assert "—" not in REPORT and "–" not in REPORT and "draft" not in REPORT
    for name, case in brkb.CASES.items():
        rows, _, entry = brkb.result(name)
        last = rows[-1]
        bold = "**" if name == "Base" else ""
        start = f"| {bold}{name}{bold} | {bold}{case.exit}×{bold} |"
        assert _row(start) == [
            name, f"{case.exit}×", f"${last['eps']:.2f}", f"${last['investments']:.0f}",
            *(_shown(brkb.rate(case, p)[0]) for p in brkb.CLOSES), f"${entry:.0f}"]
        assert _numbers(f"| EPS, {name} |") == [round(r["eps"], 2) for r in rows]
        assert _numbers(f"| Investments a share, {name} |") == [
            round(r["investments"]) for r in rows]
        grid = [_shown(brkb.rate(case, multiple=m)[0]) for m in (13.4, 15, 17, 19, 22)]
        assert any(re.sub(r"\*", "", x) == f"| {name} | " + " | ".join(grid) + " |"
                   for x in REPORT.splitlines()), name
    assert f"2026 EPS on this measure is ${brkb.OWNER_2026:.2f}" in REPORT


def test_report_checks_beside_base_match_the_model():
    for start, change in (("| **Base, 19×**", {}), ("| Base at 17×", {"multiple": 17}),
                          ("| Base if buyers give 70 cents", {"cash_worth": 0.7})):
        assert _row(start)[1:] == [
            _shown(brkb.rate(brkb.BASE, p, **change)[0]) for p in brkb.CLOSES]
    checks = {k: _shown(r) for k, r in brkb.checks().items()}
    text = re.sub(r"\s+", " ", REPORT)
    for claim in (
        f"lowers Base only to {checks['Nothing spent on deals or shares']}",
        f"At 4%, Base returns {checks['New deals earn 4%']}",
        f"Base would be {checks['Apple follows our own Base']}",
        f"({100 * brkb.pace():.1f}% a year with deals), Base returns "
        f"{checks['Pace of 2019-26 goes on']}",
        f"returns {checks['Old method, 19x interest too']} a year at the December 22 close",
        "ends at {1:.2f}× book value; today is {0:.2f}×".format(*brkb.price_to_book()),
    ):
        assert claim in text, claim


def test_report_price_parts_and_past_multiples_match_the_model():
    cash, shares, business, multiple = brkb.price_paid(brkb.DEC22)
    for start, part in (("| Cash, bills and bonds", cash), ("| Shares it owns, after tax", shares),
                        ("| The operating businesses |", business)):
        assert _numbers(start) == [round(part), round(100 * part / brkb.DEC22)]
    assert f"cost {multiple:.1f}× a normal year's profit** (${brkb.NORMAL:.1f}B)" in REPORT
    past = [f"{history.multiple(*row):.1f}" for row in history.DATES.values()]
    assert past == ["7.6", "16.7", "13.4"]
    text = re.sub(r"\s+", " ", REPORT)
    assert ("paid 13.4× on September 30, 2026, 16.7× at the end of 2025 and 7.6× at the end of "
            "2020") in text


def test_report_stress_table_matches_the_model():
    for label, case in brkb.stress().items():
        eps = brkb.forecast(case)[-1]["eps"]
        assert _row(f"| {label} |")[1:] == [f"${eps:.2f}", _shown(brkb.rate(case)[0])], label


def test_report_survival_table_matches_the_sums():
    for start, left in survival.LEFT.items():
        assert _numbers(f"| {start}") == [round(left, 1)]
    assert min(survival.LEFT.values()) > 0
    assert f"$333B to about ${survival.CAPITAL_LEFT:.0f}B" in REPORT
