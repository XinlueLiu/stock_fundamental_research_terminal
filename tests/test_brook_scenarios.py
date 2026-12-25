"""BAM and BN's shared cases (decision 308): the site matches each model, the reports' tables match
the scripts, BN follows BAM's path case by case, and nothing in BN is counted twice."""

import re
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from scripts import bam_dec2026 as bam
from scripts import bn_dec2026 as bn
from scripts import brook_survival_dec2026 as survival
from terminal.company import load_company
from terminal.prices.provider import Bar
from terminal.prices.store import save_prices
from terminal.store import connect
from terminal.valuation.scenarios import load_scenarios, run

ROOT = Path(__file__).resolve().parents[1] / "companies"
REPORTS = ROOT / "phase_research/Group-3-Brookfield"
MODELS = {"BAM": bam, "BN": bn}
CASES = ("Bear", "Base", "Bull")
BOTH = pytest.mark.parametrize("ticker", list(MODELS))
NAMED = pytest.mark.parametrize("name", CASES)


def _report(ticker):
    return (REPORTS / f"{ticker}-Phases-1-4-Dec24-2026-r2.md").read_text(encoding="utf-8")


def _cells(report, start):
    (row,) = [x for x in report.splitlines() if x.startswith(start)]
    cells = [re.sub(r"[^\d.\-]", "", c) for c in row.strip("|").split("|")[1:]]
    return [float(c) if c not in ("", "-") else None for c in cells]


def _percent(rate):
    return pytest.approx(100 * rate, abs=0.051)


def _exit(ticker, name):
    """BAM's exits are chosen; BN's come out of its sum of the parts."""
    return bam.CASES[name].exit if ticker == "BAM" else bn.run(bn.CASES[name], bn.PRICE)["multiple"]


def _at(ticker, case, price, multiple=None):
    """2031 EPS, the return a year and the price for 15%."""
    if ticker == "BAM":
        rows, rate, entry = bam.run(case, price, multiple)
        return rows[-1]["eps"], rate, entry
    out = bn.run(case, price, multiple)
    return out["rows"][-1]["eps"], out["rate"], out["entry"]


@BOTH
def test_scenario_file_holds_the_model(ticker):
    model, sf = MODELS[ticker], load_scenarios(ROOT / ticker)
    assert sf.source.endswith(f"{ticker}-Phases-1-4-Dec24-2026-r2.md")
    assert sf.as_of == date(2026, 12, 18) and sf.entry_price is None
    assert sf.base.owner_eps == pytest.approx(model.OWNER_2026, rel=1e-12)
    assert (sf.rules.own_history_cap, sf.rules.dead_anchor_cap) == (None, None)
    assert [s.id.title() for s in sf.scenarios] == list(model.CASES) == list(CASES)
    for case in sf.scenarios:
        rows, multiple = model.result(case.id.title())[0], _exit(ticker, case.id.title())
        assert case.probability is None
        assert case.exit_multiple == (multiple if ticker == "BAM" else round(multiple, 2))
        assert case.fy_end_owner_eps == pytest.approx(rows[-1]["eps"], rel=1e-12)
        assert sf.cash_dividends(case) == pytest.approx([r["dividend"] for r in rows], rel=1e-12)
        if ticker == "BN":  # the page says that the multiple is a result, and of what
            worth = bn.run(bn.CASES[case.id.title()], bn.PRICE)["worth"]
            assert "exit from parts" in case.label
            assert f"{case.exit_multiple}x is a result" in case.source
            assert f"${worth:.2f} a share" in case.source


APPROVED = {  # exit, 2031 EPS, returns at the December 18, 22 and 24 closes, 15% price
    ("BAM", "Bear"): (20, 2.98, 7.8, 7.4, 6.9, 37),
    ("BAM", "Base"): (22, 3.28, 11.7, 11.3, 10.8, 44),
    ("BAM", "Bull"): (25, 3.96, 18.6, 18.1, 17.6, 58),
    ("BN", "Bear"): (12.9, 3.95, 5.1, 4.9, 4.4, 27),
    ("BN", "Base"): (15.0, 4.41, 10.6, 10.4, 9.9, 34),
    ("BN", "Bull"): (17.2, 5.57, 19.0, 18.8, 18.2, 49),
}


@pytest.mark.parametrize(("ticker", "name"), list(APPROVED))
def test_approved_returns(ticker, name):
    model = MODELS[ticker]
    results = [model.result(name, p) for p in model.CLOSES]
    rates = [round(100 * r[1], 1) for r in results]
    eps, entry = results[0][0][-1]["eps"], results[0][2]
    figures = (round(_exit(ticker, name), 1), round(eps, 2), *rates, round(entry))
    assert figures == APPROVED[ticker, name]


@BOTH
def test_site_engine_gives_the_approved_returns(tmp_path, ticker):
    """At all three closes. BN's exits are stored to two decimals, which moves a return by less
    than 0.01 points and never changes the figure shown."""
    model, sf = MODELS[ticker], load_scenarios(ROOT / ticker)
    company = load_company(ROOT / ticker)
    close = 1e-9 if ticker == "BAM" else 1e-4
    days = [sf.as_of, date(2026, 12, 22), date(2026, 12, 24)]
    bars = [Bar(d, p, p) for d, p in zip(days, model.CLOSES, strict=True)]
    with connect(tmp_path / "terminal.db") as conn:
        for i, price in enumerate(model.CLOSES):
            save_prices(conn, ticker, bars[: i + 1], "test")
            v = run(conn, company, sf, {})
            assert v["weighted_irr"] is None and v["missing_cases"] == []
            assert v["today"]["price"] == price
            today = {c["id"]: c["total"] for c in v["today"]["scenarios"]}
            for case in v["scenarios"]:
                name = case["id"].title()
                assert case["irr"] == pytest.approx(model.result(name)[1], abs=close)
                rate = today[case["id"]]
                assert rate == pytest.approx(model.result(name, price)[1], abs=close)
                assert round(100 * rate, 1) == APPROVED[ticker, name][2 + i]


# ---- One BAM path, and nothing counted twice --------------------------------------------------
@NAMED
def test_bn_uses_bams_path_case_by_case(name):
    assert bn.CASES[name].bam == bn.bam.CASES[name]
    assert bn.CASES[name].parts.bam == bam.CASES[name].exit
    fund, out = bam.result(name)[0], bn.run(bn.CASES[name], bn.PRICE)
    table = out["table"]
    for i, row in enumerate(fund):
        assert table["BAM"][i] == pytest.approx(bn.OWNED * row["before_carry"] - bn.LOAN_COST)
        assert table["Royalty"][i] == pytest.approx(row["carry"])
        assert table["Share of BAM's carry"][i] == pytest.approx(bn.OWNED * row["carry"])
    stake = bam.CASES[name].exit * fund[-1]["eps"] * bam.SHARES * bn.OWNED - bn.LOAN
    assert out["parts"]["BAM stake"] == pytest.approx(stake)


@NAMED
def test_nothing_is_counted_twice(name):
    case, fund = bn.CASES[name], bam.result(name)[0]
    out = bn.run(case, bn.PRICE)
    table, parts, rows = out["table"], out["parts"], out["rows"]
    # The insurer's own BAM shares are in BN's 74%, so their dividends leave the insurer's profit.
    dividends = [bn.INSURER_OWNED * r["dividend"] * bam.SHARES for r in fund]
    assert table["BAM dividends counted twice"] == pytest.approx([-d for d in dividends])
    others = [a - d for a, d in zip(table["Insurer"], dividends, strict=True)]
    assert parts["Insurer"] == pytest.approx(case.parts.insurer * others[-1])
    # BAM's own part of the gains is inside BAM's EPS, so it is not a part of its own.
    assert "Share of BAM's carry" not in parts
    # BBUC has its own value, so its dividends leave the line that is valued on what it pays.
    paid = table["Property and other"][-1] - bn.BBUC_PAID
    assert parts["Property and other"] == pytest.approx(case.parts.property * paid)
    # The insurer keeps its profit: it never becomes BN's cash.
    cash = 0.0
    for i, row in enumerate(rows):
        shares = row["earned"] / (row["eps"] + bn.STOCK_PAY)
        spent = (bn.STOCK_PAY + row["dividend"]) * shares + bn.BUYBACKS
        cash += row["earned"] - others[i] - spent
        assert row["cash"] == pytest.approx(cash)
    # Its interest is in EPS, so leftover cash is worth 4% at 15x and no more.
    assert bn.CASH_RATE * 15 == case.cash_value == pytest.approx(0.60)
    assert parts["Leftover cash"] == pytest.approx(0.60 * cash)
    # Everything adds up: the lines to EPS, and the parts to the exit.
    total = sum(line[-1] for line in table.values()) + rows[-1]["interest"]
    assert rows[-1]["earned"] == pytest.approx(total)
    assert out["worth"] == pytest.approx(sum(parts.values()) / rows[-1]["shares"], rel=1e-6)
    assert out["multiple"] * rows[-1]["eps"] == pytest.approx(out["worth"])


def test_carried_interest_is_half_in_base_and_never_above_the_plan():
    assert sum(bam.CASES["Base"].carry[2:]) == pytest.approx(3.0 / 2)
    assert sum(bam.CASES["Bull"].carry[2:]) == pytest.approx(3.0 * 0.92, abs=0.02)
    assert sum(bn.CASES["Base"].old_funds[:2]) + bn.DELIVERED_2026 == pytest.approx(6.0 * 0.50)
    assert sum(bn.CASES["Bull"].old_funds[:2]) + bn.DELIVERED_2026 == pytest.approx(6.0 * 0.92)
    # Management's 2031 plan: almost $11B of fees and $3.99 of distributable earnings a share.
    assert bam.fees(bam.CASES["Bull"])[-1] < 11 and bam.result("Bull")[0][-1]["eps"] < 3.99


@BOTH
def test_bear_is_base_until_2029_and_the_cases_stay_in_order(ticker):
    bear, base, bull = ([r["eps"] for r in MODELS[ticker].result(n)[0]] for n in CASES)
    # BN's Bear buys its shares a little cheaper, so its first years differ by a hair.
    assert bear[:2] == pytest.approx(base[:2], abs=1e-9 if ticker == "BAM" else 0.003)
    assert all(b < m < u for b, m, u in zip(bear[2:], base[2:], bull[2:], strict=True))


def test_bears_are_ordinary():
    """BAM repeats its slowest filed years. BN falls less than the 25% of 2008."""
    drop, _, pace, year = survival.size("BAM")
    assert drop == 0 and (round(100 * pace, 1), year) == (6.3, 2029)
    drop, low, *_ = survival.size("BN")
    assert (round(-100 * drop, 1), low) == (8.2, 2029) and -drop < 1 - survival.SLUMP
    bear, base = (bn.run(bn.CASES[n], bn.PRICE)["table"] for n in ("Bear", "Base"))
    gains = bn.GAINS * (1 - 403 / 715)  # the insurer's gains fall as carried interest does
    assert bear["Insurer"][2] == pytest.approx(base["Insurer"][2] * (1 - gains))


# ---- The reports ------------------------------------------------------------------------------
@BOTH
def test_report_tables_match_the_model(ticker):
    model, report = MODELS[ticker], _report(ticker)
    assert not re.search("[—–]|[Dd]raft", report)
    exits = {"BAM": (16, 18, 20, 22, 25), "BN": (12, 14, 15, 17, 20)}[ticker]
    assert load_scenarios(ROOT / ticker).rules.exit_multiples == list(exits)
    first = report.split("| First December 24 report [calc] |", 1)[0]
    grid = report.split("| Return at the Dec 24 close [calc] |", 1)[1]
    for name, case in model.CASES.items():
        multiple = _exit(ticker, name)
        shown = f"{multiple}×" if ticker == "BAM" else f"{multiple:.1f}×"
        start = f"| **Base** | **{shown}" if name == "Base" else f"| {name} | {shown}"
        eps, _, entry = _at(ticker, case, model.PRICE)
        assert _cells(first, start) == [
            pytest.approx(multiple, abs=0.051), pytest.approx(eps, abs=0.0051),
            *(_percent(_at(ticker, case, p)[1]) for p in model.CLOSES),
            pytest.approx(entry, abs=0.51),
        ], name
        start = f"| **{name} (own" if (ticker, name) == ("BN", "Base") else f"| {name} "
        rates = [_percent(_at(ticker, case, model.NEWEST, x)[1]) for x in exits]
        assert _cells(grid.split("\n\n", 1)[0], start) == rates, name


def test_eps_rows_match_the_models():
    rows = {(t, n): [r["eps"] for r in MODELS[t].result(n)[0]] for t in MODELS for n in CASES}
    text = _report("BAM")
    base = [bam.OWNER_2026, *rows["BAM", "Base"]]
    assert _cells(text, "| EPS |") == pytest.approx(base, abs=0.0051)
    yearly = text.split("| EPS in the other cases [calc] |", 1)[1].split("\n\n", 1)[0]
    for name in ("Bear", "Bull"):
        assert _cells(yearly, f"| {name} |") == pytest.approx(rows["BAM", name], abs=0.0051)
    for name, start in zip(CASES, ("| EPS, Bear |", "| **EPS** |", "| EPS, Bull |"), strict=True):
        assert _cells(_report("BN"), start) == pytest.approx(rows["BN", name], abs=0.0051)


def test_bn_parts_table_adds_up():
    text = _report("BN").split("| 2031, US$ billions [calc] |", 1)[1].split("\n\n", 1)[0]
    labels = {
        "BAM stake, less": "BAM stake", "Insurer": "Insurer", "BIP and BEP": "BIP and BEP",
        "BBUC": "BBUC", "Property and other": "Property and other",
        "Direct investments": "Direct investments", "Old funds": "Old funds' carry",
        "BN's third": "Royalty", "Overhead": "Overhead", "Debt and": "Debt and preferred",
        "Leftover cash": "Leftover cash",
    }
    outs = [bn.run(bn.CASES[n], bn.PRICE) for n in CASES]
    assert set(labels.values()) == set(outs[0]["parts"])
    for start, part in labels.items():
        shown = _cells(text, f"| {start}")[:3]
        assert shown == pytest.approx([o["parts"][part] for o in outs], abs=0.051), part
    worth = [o["worth"] for o in outs]
    assert _cells(text, "| **A share**")[:3] == pytest.approx(worth, abs=0.51)


@BOTH
def test_report_stress_tables_match_the_models(ticker):
    model = MODELS[ticker]
    text = _report(ticker).split("## Stress tests, not cases", 1)[1].split("\n## ", 1)[0]
    starts = {
        "BAM": ("No carried interest", "Weak fundraising", "Money for AI and power",
                "Fee rates 10% lower", "A 2008-size fall"),
        "BN": ("Insurer's credit losses", "Property pays nothing", "No carried interest",
               "BAM worth 18×", "A 2008-size fall"),
    }[ticker]
    for start, case in zip(starts, model.stress().values(), strict=True):
        eps, rate, _ = _at(ticker, case, model.NEWEST)
        first, second = ((case.exit, eps) if ticker == "BAM"
                         else (eps, bn.run(case, bn.PRICE)["worth"]))
        assert _cells(text, f"| {start}") == [
            pytest.approx(first, abs=0.0051), pytest.approx(second, abs=0.51), _percent(rate),
        ], start


def test_leftover_cash_and_cross_checks_match_the_report():
    text, checks = " ".join(_report("BN").split()), bn.checks()
    full = bn.run(checks["Leftover cash counted in full"], bn.NEWEST)["rate"]
    none = bn.run(checks["Leftover cash counted as nothing"], bn.NEWEST)["rate"]
    assert f"Counted in full, Base returns {full:.1%}; counted as nothing, {none:.1%}" in text
    assert "4% at 15× is 60 cents a dollar" in text
    rates = [bn.run(c, bn.NEWEST, c.check)["rate"] for c in bn.CASES.values()]
    assert "the returns are " + " / ".join(f"{r:.1%}" for r in rates) in text


def test_survival_tables_match_the_sums():
    left = {name: (round(s.left, 2), round(s.with_line, 2)) for name, s in survival.SUMS.items()}
    assert left == {
        "BAM, dividend kept": (-3.36, -2.01),
        "BAM, dividend cut to what it earns": (-0.04, 1.31),
        "BAM, dividend cut, and a tenth of the promises must be paid": (-0.92, 0.43),
        "BAM, dividend cut, and a quarter of the promises must be paid": (-2.24, -0.89),
        "BN": (5.10, 8.35),
        "BN, and the $2.0B promised to the insurer": (3.10, 6.35),
        "BN, and also the insurer's parent debt and BAM's line": (0.13, 3.38),
        "BN, and also no cash from property": (-1.33, 1.93),
    }
    tables = {
        "BAM": (["BAM, dividend kept", "BAM, dividend cut to what it earns"],
                "| Cash on September 30", "| Cash made or used", "| Left with unused"),
        "BN": (["BN", "BN, and also the insurer's parent debt and BAM's line"],
               "| Cash and financial assets", "| Cash made after dividends",
               "| Left with the unused"),
    }
    for ticker, (names, cash, made, with_line) in tables.items():
        sums, report = [survival.SUMS[n] for n in names], _report(ticker)
        for start, values in {
            cash: [s.cash for s in sums],
            made: [s.yearly * s.years for s in sums],
            "| **Left**": [s.left for s in sums],
            with_line: [s.with_line for s in sums],
        }.items():
            assert _cells(report, start) == pytest.approx(values, abs=0.0051), start


def test_levers_move_bn_through_bam():
    """A better BAM lifts BN, and a lost line lowers it."""
    base = bn.run(bn.BASE, bn.PRICE)["worth"]
    better = replace(bn.BASE, bam=replace(bn.BASE.bam, margin=0.01))
    assert bn.run(better, bn.PRICE)["worth"] > base
    for case in bn.stress().values():
        assert bn.run(case, bn.PRICE)["worth"] < base
