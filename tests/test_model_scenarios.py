"""Approved December cases (decisions 291–302): the site matches each model, selected levers
point one way, and the reports' tables match the models. TSM and AVGO have their own files."""

import re
from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from scripts import aapl_dec2026 as aapl
from scripts import asml_dec2026 as asml
from scripts import avgo_dec2026 as avgo
from scripts import axon_dec2026 as axon
from scripts import bam_dec2026 as bam
from scripts import bn_dec2026 as bn
from scripts import brkb_dec2026 as brkb
from scripts import capital_survival_dec2026 as capital
from scripts import cdns_dec2026 as cdns
from scripts import ceg_dec2026 as ceg
from scripts import chips_survival_dec2026 as chips
from scripts import cloud_survival_dec2026 as cloud
from scripts import cnswf_dec2026 as cnswf
from scripts import gfl_dec2026 as gfl
from scripts import intc_dec2026 as intc
from scripts import isrg_dec2026 as isrg
from scripts import ma_dec2026 as ma
from scripts import mlm_dec2026 as mlm
from scripts import nflx_dec2026 as nflx
from scripts import qcom_dec2026 as qcom
from scripts import road_dec2026 as road
from scripts import safry_dec2026 as safry
from scripts import snps_dec2026 as snps
from scripts import spgi_dec2026 as spgi
from scripts import steady_survival_dec2026 as steady
from scripts import tsm_dec2026 as tsm
from scripts import v_dec2026 as v
from scripts import vmc_dec2026 as vmc
from scripts import wm_dec2026 as wm
from terminal.company import load_company
from terminal.prices.provider import Bar
from terminal.prices.store import save_prices
from terminal.store import connect
from terminal.valuation.scenarios import irr, load_scenarios, run

ROOT = Path(__file__).resolve().parents[1] / "companies"
# ticker: model, exits, dividends a share in 2027, levers that are better when higher
MODELS = {
    "ASML": (
        asml,
        (20, 25, 25),
        None,
        ("tsmc", "memory", "price", "installed", "before_depreciation", "spend"),
    ),
    "SNPS": (snps, (18, 25, 25), 0, ("ai", "ansys", "ip", "margin")),
    "CDNS": (cdns, (18, 25, 25), 0, ("budgets", "agents", "upfront", "china")),
    "QCOM": (
        qcom,
        (12, 17, 20),
        3.68,
        ("android", "auto", "iot", "share", "dc_margin", "core_margin", "licensing"),
    ),
    "INTC": (
        intc,
        (None, 13, 17),
        0,
        ("content", "enterprise", "client", "new", "before_depreciation", "spend"),
    ),
    "MA": (
        ma,
        (20, 25, 25),
        None,
        ("linked", "alone", "routing", "rebates", "agents"),
    ),
    "V": (v, (20, 25, 25), None, ("services", "rest", "margin")),
    "SPGI": (
        spgi,
        (20, 25, 25),
        None,
        ("four", "recurring", "indices", "energy", "data"),
    ),
    "NFLX": (nflx, (15, 20, 25), 0, ("members", "price", "ads")),
    "CNSWF": (cnswf, (15, 20, 25), None, ("organic", "returns")),
    "AAPL": (
        aapl,
        (18, 22, 25),
        None,
        (
            *("iphone", "mac", "ipad", "wearables"),
            *("google", "app_store", "other", "product_margin", "other_margin"),
        ),
    ),
    "ISRG": (
        isrg,
        (20, 25, 25),
        0,
        (
            *("us", "europe", "asia", "other", "ion"),
            *("per_procedure", "trade_ins", "per_service", "margin"),
        ),
    ),
    "AXON": (
        axon,
        (20, 25, 25),
        0,
        ("software", "taser", "sensors", "platform", "software_margin", "device_margin"),
    ),
    "WM": (wm, (18, 25, 25), None, ("price", "volume", "margin", "recycling", "renewable")),
    "GFL": (gfl, (18, 25, 25), None, ("price", "us_volume", "canada_volume", "secure", "margin")),
    "MLM": (mlm, (18, 22, 25), None, ("price", "other", "heritage", "lhoist")),
    "VMC": (vmc, (18, 22, 25), None, ("price", "asphalt", "concrete")),
    "ROAD": (road, (15, 20, 22), 0, ("price", "private", "public", "margin")),
}
FOLDERS = (
    dict.fromkeys(("ASML", "SNPS", "CDNS", "QCOM", "INTC"), "Group-6-Semis-and-EDA")
    | dict.fromkeys(("MA", "V", "SPGI"), "Group-2-Payments-and-Benchmarks")
    | {"NFLX": "Group-7-China-and-Attention"}
    | dict.fromkeys(("CNSWF", "AAPL", "ISRG", "AXON"), "Group-8-Standalones")
    | dict.fromkeys(("WM", "GFL", "MLM", "VMC", "ROAD"), "Group-4-Physical-Infrastructure")
)
RECESSION = {t: MODELS[t][0] for t in ("MLM", "VMC", "ROAD", "WM", "GFL")}  # decision 298
CHIPS = {"TSM": tsm, "ASML": asml, "AVGO": avgo, "QCOM": qcom, "INTC": intc,
         "SNPS": snps, "CDNS": cdns}
STEADY = {"MA": ma, "V": v, "SPGI": spgi, "CNSWF": cnswf, "ISRG": isrg, "AXON": axon}
REPORT_DATE = dict.fromkeys((*RECESSION, *CHIPS, *STEADY, "AAPL", "NFLX"), "Dec24")
# These models are in millions, their reports in billions.
SALES_UNIT = dict.fromkeys(("SPGI", "CNSWF", "ISRG", *RECESSION), 1000)


@pytest.mark.parametrize("ticker", list(MODELS))
def test_site_cases_match_the_model(tmp_path, ticker):
    model, exits, dividend, _ = MODELS[ticker]
    sf = load_scenarios(ROOT / ticker)
    fx = getattr(model, "FX", 1)
    starting = gfl.result("Base")[0][0]["eps"] if ticker == "GFL" else model.OWNER_2026 * fx
    assert sf.base.owner_eps == pytest.approx(starting)
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(conn, ticker, [Bar(sf.as_of, model.PRICE, model.PRICE)], "test")
        v = run(conn, load_company(ROOT / ticker), sf, {})
    assert v["weighted_irr"] is None and v["missing_cases"] == []
    assert [c["id"] for c in v["scenarios"]] == ["bear", "base", "bull"]
    for case, multiple in zip(v["scenarios"], exits, strict=True):
        name = case["id"].title()
        rows, rate, _ = model.result(name)
        assert case["applied_multiple"] == model.CASES[name].exit == multiple
        assert case["fy_end_owner_eps"] == pytest.approx(rows[-1]["eps"], rel=1e-12)
        # GFL's model starts dividends at each case's 2027 cash; the site uses one FY0.
        assert case["irr"] == pytest.approx(rate, abs=0.001 if ticker == "GFL" else 1e-6)
        if dividend is not None:
            assert sum(case["dividends"]) == pytest.approx(5 * dividend)


@pytest.mark.parametrize(("ticker", "model"), list(RECESSION.items()))
def test_infrastructure_cases_at_december_22(tmp_path, ticker, model):
    sf = load_scenarios(ROOT / ticker)
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(conn, ticker, [
            Bar(sf.as_of, model.PRICE, model.PRICE),
            Bar(date(2026, 12, 22), model.LATEST, model.LATEST),
        ], "test")
        value = run(conn, load_company(ROOT / ticker), sf, {})
    for case in value["scenarios"]:
        name = case["id"].title()
        exit_price = (
            case["applied_multiple"] * case["fy_end_owner_eps"] + case["non_core_per_share"]
        )
        # The site changes the entry price without refitting forecast buybacks.
        site_rate = irr(model.LATEST, exit_price, 5, case["dividends"])
        assert site_rate == pytest.approx(model.result(name, model.LATEST)[1], abs=0.001), name


def test_waste_bears_share_the_slump():
    g, w = gfl.CASES["Bear"], wm.CASES["Bear"]
    assert g.us_volume == g.canada_volume == w.volume
    assert g.price[1:] == w.price[1:]


def test_construction_bears_share_the_slump():
    """Half of 2008-11 from 2028: Martin Marietta's and Vulcan's tons, ROAD's private work."""
    m, x, r = (RECESSION[t].CASES["Bear"] for t in ("MLM", "VMC", "ROAD"))
    assert m.volume[1:] == x.volume[1:] == r.private == (-6, -11.5, 2.5, 2.5)
    assert m.price[1:] == x.price[1:] == r.price == (3, 2.5, 1, 3)


# Filed falls in operating profit (GFL: EBITDA, WM's record), ordinary and worst, %, decision 296.
# Vulcan's and the peers' worst was a loss. ROAD has no ordinary downturn of its own.
@pytest.mark.parametrize(
    ("ticker", "ordinary", "worst", "fall", "low", "recovery"),
    [
        ("MLM", 20.4, 55.1, 24.7, 2029, 16.6),
        ("VMC", 9.6, 100, 31.0, 2029, 18.8),
        ("ROAD", 0, 50.8, 31.5, 2030, 7.8),
        ("WM", 7.0, 19.7, 13.4, 2029, 3.3),
        ("GFL", 8.3, 11.7, 9.2, 2030, 0.6),
    ],
)
def test_recession_bears_are_ordinary_and_recover(ticker, ordinary, worst, fall, low, recovery):
    model = RECESSION[ticker]
    drop, year, rebound = model.fall(model.operating(model.result("Bear")[0]))
    assert ordinary < -100 * drop < worst
    assert (round(-100 * drop, 1), year, round(100 * rebound, 1)) == (fall, low, recovery)


def test_recession_bears_pay_more_on_debt_that_falls_due():
    for ticker in ("MLM", "VMC", "WM"):
        case = RECESSION[ticker].CASES["Bear"]
        assert case.dearer and not RECESSION[ticker].CASES["Base"].dearer
        cheap = RECESSION[ticker].forecast(replace(case, dearer=False))
        assert cheap[-1]["eps"] > RECESSION[ticker].result("Bear")[0][-1]["eps"]
    for model in (road, gfl):
        bear, base = (model.CASES[n].rate for n in ("Bear", "Base"))
        assert bear[-1] > base[-1]


def test_survival_of_a_full_2008_to_2011():
    """Debt over EBITDA against each loan limit, as decision 298 states it; no return."""
    m = mlm.forecast(replace(mlm.FULL_REPEAT, sell_shares=False))[2]
    assert m["loan_leverage"] == pytest.approx(4.52, abs=0.005) and mlm.COVENANT == 3.75
    short = m["debt"] - mlm.RECEIVABLES - mlm.COVENANT * (m["ebitda"] + mlm.STOCK_PAY)
    assert short == pytest.approx(1478, abs=1)
    peaks = {
        name: max(r["leverage"] for r in rows)
        for name, rows in {
            "VMC on MLM's tons": vmc.forecast(vmc.FULL_REPEAT),
            "VMC on its own": vmc.forecast(vmc.OWN_REPEAT),
            "ROAD": road.forecast(road.FULL_REPEAT),
            "WM": wm.result("Bear")[0],
            "GFL": gfl.forecast(gfl.FULL_REPEAT),
        }.items()
    }
    assert peaks == pytest.approx(
        {"VMC on MLM's tons": 3.20, "VMC on its own": 5.92, "ROAD": 4.07, "WM": 2.98, "GFL": 3.48},
        abs=0.005,
    )
    limits = (vmc.COVENANT, road.LIMITS[3], wm.COVENANT, gfl.LIMIT)
    assert limits == (3.50, 4.00, 3.75, 4.50)


@pytest.mark.parametrize("ticker", list(MODELS))
def test_every_lever_points_one_way(ticker):
    model, _, _, levers = MODELS[ticker]
    bear, base, bull = (model.CASES[n] for n in model.NAMES)
    for field in levers:
        years = zip(getattr(bear, field), getattr(base, field), getattr(bull, field), strict=True)
        assert all(low <= mid <= high for low, mid, high in years), field
    ends = [model.result(n)[0][-1]["eps"] for n in model.NAMES]
    assert ends == sorted(ends)


@pytest.mark.parametrize("model", [mlm, vmc])
def test_tons_stay_in_order_while_bear_recovers(model):
    """Bear's tons grow faster than Base's after the slump, so the level is compared."""
    bear, base, bull = (model.result(n)[0] for n in model.NAMES)
    for low, mid, high in zip(bear, base, bull, strict=True):
        assert low["tons"] < mid["tons"] < high["tons"]


def test_shared_inputs_agree():
    assert snps.TAX == cdns.TAX and snps.CASES["Bear"].exit == cdns.CASES["Bear"].exit
    for name in asml.NAMES:
        assert asml.CASES[name].tsmc == tsm.CASES[name].spend
        four = [round(x) for x in tsm.published_spending(name)]
        assert list(spgi.CASES[name].four) == four


def test_chip_downturn_leaves_the_cloud_cases_unchanged():
    published = tsm.published_spending("Bear")
    shared = tsm.big4_spending("Bear")
    assert shared == pytest.approx((*published[:2], 808, 808, 888.8))
    for model in (avgo, qcom.avgo, intc.avgo_dec2026):
        assert model.big4_spending("Bear") == shared
    for name in ("Base", "Bull"):
        assert tsm.big4_spending(name) == tsm.published_spending(name)


@pytest.mark.parametrize(
    ("ticker", "fall", "recovery", "eps", "dec18", "dec22"),
    [
        ("TSM", 38.9, 14.2, 14.22, -4.8, -4.3),
        ("ASML", 45.8, 11.8, 39.68, -10.4, -9.2),
        ("AVGO", 24.3, 8.7, 21.69, -2.8, -2.7),
        ("QCOM", 61.6, 24.1, 3.25, -21.3, -20.5),
        ("INTC", 31.7, 10.0, -0.18, -19.4, -18.9),
        ("SNPS", 6.7, 9.0, 14.23, -11.8, -9.5),
        ("CDNS", 8.0, 8.8, 7.69, -15.7, -12.9),
    ],
)
def test_chip_bear_size_recovery_and_approved_returns(ticker, fall, recovery, eps, dec18, dec22):
    model = CHIPS[ticker]
    drop, low, rebound = mlm.fall(chips.operating(ticker))
    assert (round(-100 * drop, 1), low, round(100 * rebound, 1)) == (fall, 2030, recovery)
    rows, rate, _ = model.result("Bear")
    assert round(rows[-1]["eps"], 2) == eps
    assert round(100 * rate, 1) == dec18
    assert round(100 * model.result("Bear", model.LATEST)[1], 1) == dec22


@pytest.mark.parametrize(
    ("ticker", "exits"),
    [
        ("TSM", (18,)), ("ASML", (20,)), ("AVGO", (12, 15, 15, 12)),
        ("QCOM", (12, 12, 12, 12)), ("INTC", (20, 20)),
        ("SNPS", (15, 18, 15)), ("CDNS", (15, 18, 15)),
    ],
)
def test_stress_tables_show_the_applied_exits(ticker, exits):
    model = CHIPS[ticker]
    path = ROOT / f"phase_research/Group-6-Semis-and-EDA/{ticker}-Phases-1-4-Dec24-2026.md"
    text = path.read_text(encoding="utf-8")
    assert "—" not in text
    report = text.split("## Stress tests, not cases", 1)[1].split("\n## ", 1)[0]
    for (label, multiple, eps, rate), expected in zip(model.stress_rows(), exits, strict=True):
        assert multiple == expected
        assert _cells(report, f"| {label} |") == pytest.approx(
            [multiple, round(eps, 2), round(100 * rate, 1)]
        )


@pytest.mark.parametrize("model", [snps, cdns])
def test_eda_stress_exit_also_prices_buybacks(model):
    tests = zip(model.stress(), model.stress_rows(), strict=True)
    for (_, case), (_, multiple, eps, rate) in tests:
        rows = model.forecast(case)
        opposite = model.forecast(replace(case, exit=18 if multiple == 15 else 15))
        assert rows[-1]["eps"] != opposite[-1]["eps"]
        assert eps == rows[-1]["eps"]
        assert rate == model.outcome(eps, multiple)[0]


def test_chip_survival_sums_include_the_alternative_cases():
    assert round(chips.tsm_sum().left, 1) == 28.5
    assert round(chips.asml_sum().left, 1) == 6.9
    assert round(chips.asml_sum(refund=9.3).left, 1) == 3.3
    assert round(chips.avgo_sum(0.85).left, 1) == 31.8
    assert round(chips.avgo_sum(0.5).with_line, 1) == -16.3
    assert round(chips.qcom_sum().left, 1) == 10.7
    assert round(chips.intc_sum().left, 1) == 22.9
    assert round(chips.intc_sum(25).with_line, 1) == -4.5
    assert round(chips.snps_sum().left, 1) == 10.8
    assert round(chips.cdns_sum("profit down 66%").left, 1) == 2.6
    assert round(chips.cdns_sum("sales down 47%").left, 1) == 0.1
    assert chips.cdns_leverage("profit down 66%") < chips.CDNS_LIMIT == 3.5
    assert round(chips.cdns_leverage("sales down 47%"), 1) == 6.3


def test_gfl_return_grid_uses_short_base_and_bull_labels():
    base, bull = load_scenarios(ROOT / "GFL").scenarios[1:]
    assert (base.id, base.label) == ("base", "Steady prices, C$1B deals/yr")
    assert (bull.id, bull.label) == ("bull", "Faster pricing, strong SECURE")


def test_intel_bear_is_valued_on_book_because_it_loses_money():
    rows, rate, _ = intc.result("Bear")
    assert rows[-1]["eps"] < 0 and intc.bear_worth(rows) == 20
    assert load_scenarios(ROOT / "INTC").scenarios[0].exit_price == 20
    assert rate == pytest.approx((20 / intc.PRICE) ** 0.2 - 1)


def test_mastercard_and_visa_share_their_bear():
    """One recession in 2029; the old problems are stress tests with the same points (301)."""
    bear, visa, base = ma.CASES["Bear"], v.CASES["Bear"], v.CASES["Base"]
    assert bear.linked[2] == bear.alone[2] == visa.services[2] == 10
    assert (bear.conversion, bear.exit) == (100 * visa.cash, visa.exit)
    assert ma.BEAR_DEBT_RATE == v.BEAR_DEBT_RATE == 100 * avgo.BEAR_DEBT_RATE
    assert not any((*bear.routing, *bear.rebates, *bear.agents, *visa.law, *visa.agents))
    assert visa.services[:2] + visa.services[3:] == base.services[:2] + base.services[3:]
    old, old_visa = ma.OLD_BEAR, v.OLD_BEAR
    assert [-x for x in old.rebates] == list(old_visa.banks)
    assert [-x for x in old.agents] == list(old_visa.agents)
    assert -sum(old.routing) < sum(old_visa.law)  # more of Visa's sales are in the US


@pytest.mark.parametrize(
    ("ticker", "fall", "slowest", "eps", "dec18", "dec22"),
    [
        ("MA", 0, 2.4, 33.88, 1.4, 0.9),
        ("V", 0, 1.9, 22.24, 1.6, 1.1),
        ("SPGI", 14.7, -14.7, 20.06, -1.8, -2.0),
        ("CNSWF", 0, 7.4, 168.67, 5.2, 6.1),
        ("ISRG", 17.3, -17.3, 14.25, -7.4, -8.0),
        ("AXON", 6.2, -6.2, 8.31, -17.7, -17.4),
    ],
)
def test_steady_bear_size_and_approved_returns(ticker, fall, slowest, eps, dec18, dec22):
    model, path = STEADY[ticker], steady.operating(ticker)
    assert round(-100 * mlm.fall(path)[0], 1) == fall
    growth, year = steady.slowest(path)
    assert (round(100 * growth, 1), year) == (slowest, 2029)
    rows, rate, _ = model.result("Bear")
    assert round(rows[-1]["eps"], 2) == eps
    assert round(100 * rate, 1) == dec18
    assert round(100 * model.result("Bear", model.LATEST)[1], 1) == dec22


@pytest.mark.parametrize(
    ("ticker", "exits"),
    [
        ("MA", (20,) * 4), ("V", (20,) * 4), ("CNSWF", (12,)), ("ISRG", (18, 18)),
        ("AXON", (20, 18, 18)),
    ],
)
def test_steady_stress_tables_match_the_models(ticker, exits):
    """Tests that break the moat keep the old exit, and each exit prices its buybacks too."""
    model = STEADY[ticker]
    path = ROOT / f"phase_research/{FOLDERS[ticker]}/{ticker}-Phases-1-4-Dec24-2026.md"
    text = path.read_text(encoding="utf-8")
    report = text.split("## Stress tests, not cases", 1)[1].split("\n## ", 1)[0]
    for (label, multiple, eps, rate), expected in zip(model.stress_rows(), exits, strict=True):
        assert multiple == expected
        assert _cells(report, f"| {label} |") == pytest.approx(
            [multiple, round(eps, 2), round(100 * rate, 1)]
        )


def test_steady_survival_sums():
    left = {name: round(s.left, 1) for name, s in steady.SUMS.items()}
    assert left == {
        "MA, 2019-20 for three years": 35.7,
        "MA, and lawsuits on the scale of 2008": 17.2,
        "V, 2019-20 for three years": 57.9,
        "V, and lawsuits on the scale of 2012": 39.8,
        "SPGI, 2007-09 for three years": 5.0,
        "SPGI, and CME sells its 27%": -0.3,
        "CNSWF, first year": 0.9,
        "CNSWF, five years": 5.7,
        "CNSWF, five years, cash flow down as in 2020-22": 4.3,
        "ISRG, 2012-14 for three years": 9.5,
        "AXON, 2015-17, to the 2030 notes": 0.5,
        "AXON, 2015-17, to March 2031": -0.5,
        "AXON, profit gone, to the 2030 notes": -1.8,
        "AAPL, 2015-16 for three years": 362.4,
        "NFLX, 2011-12's lost margin for three years": 15.8,
        "NFLX, 2011-12's 87% fall for three years": -6.4,
    }
    assert round(steady.SUMS["SPGI, and CME sells its 27%"].with_line, 1) == 1.0
    assert steady.spgi_leverage() < steady.SPGI_LIMIT


def test_cloud_bear_falls_and_recoveries():
    """Decision 300: the approved falls, and the falls without the extra depreciation."""
    expected = {
        "MSFT": (21.9, 8.4),
        "GOOGL": (24.6, 7.7),
        "AMZN": (42.9, 14.1),
        "META": (63.4, 19.2),
        "TCEHY": (37.5, 12.6),
    }
    for ticker, falls in expected.items():
        _, (drop, _, rebound), (steady_drop, _, _) = cloud.falls(ticker)
        assert (round(-100 * drop, 1), round(-100 * steady_drop, 1)) == falls, ticker
        assert rebound > 0.2, ticker


def test_cloud_survival_sums():
    ends = {name: [round(x, 1) for x in s.balances] for name, s in cloud.SUMS.items()}
    assert ends["MSFT, FY2008-09 again"][-1] == 144.5
    assert ends["GOOGL, 2021-22 again"][-1] == 69.1
    assert ends["GOOGL, Meta's 28%"][-1] == -3.2
    assert min(ends["AMZN, 2010-14 again"]) == 128.7
    assert ends["META, 2021-22 again"] == [95.0, 41.3, -21.7]
    assert min(ends["TCEHY, 2021-22 again"]) == 488.5


def test_axon_growth_check_is_no_reason_to_buy():
    """Ten-year returns stay under 15% although no margin assumed for 2036 beats the peers'."""
    assert all(goal <= max(axon.PEERS.values()) for _, goal in axon.LATER.values())
    top_exit = max(case.exit for case in axon.CASES.values())
    for price in (axon.PRICE, axon.LATEST):
        assert axon.mature_multiple(price) > 2 * top_exit
        base, bull = (axon.ten_years(name, price)[1] for name in ("Base", "Bull"))
        assert 0 < base < bull < 0.15


def test_sp_global_bear_rebounds_but_stays_below_base():
    bear, base, bull = (spgi.result(n)[0] for n in spgi.NAMES)
    assert bear[2]["transaction"] < 0.7 * bear[1]["transaction"]
    for low, mid, high in zip(bear, base, bull, strict=True):
        assert low["transaction"] < mid["transaction"] < high["transaction"]


def _cells(report, start):
    (row,) = [x for x in report.splitlines() if x.startswith(start)]
    cells = [re.sub(r"[^\d.\-]", "", c.replace("−", "-")) for c in row.strip("|").split("|")[1:]]
    return [float(c) if c else None for c in cells]


@pytest.mark.parametrize("ticker", list(MODELS))
def test_report_tables_match_the_model(ticker):
    model, day = MODELS[ticker][0], REPORT_DATE.get(ticker, "Dec23")
    path = ROOT / f"phase_research/{FOLDERS[ticker]}/{ticker}-Phases-1-4-{day}-2026.md"
    report = path.read_text(encoding="utf-8")
    latest = []
    for name in model.NAMES:
        rows, rate, price = model.result(name)
        eps, multiple = rows[-1]["eps"], model.CASES[name].exit
        shown = "**Base** | **" if name == "Base" else f"{name} | "
        first = f"{multiple}×" if multiple else "$20 a share"
        if ticker == "GFL":
            at_20 = 100 * gfl.outcome(rows, 20, gfl.CASES[name].stakes)[0]
        elif ticker == "ROAD":
            at_20 = 100 * road.outcome(rows, 20)[0]
        else:
            at_20 = 100 * model.outcome(eps, 20)[0] if eps > 0 else None
        assert _cells(report, f"| {shown}{first}") == [
            multiple or 20,
            pytest.approx(eps, abs=0.0051),
            pytest.approx(100 * rate, abs=0.051),
            pytest.approx(price, abs=0.51),
            at_20 if at_20 is None else pytest.approx(at_20, abs=0.051),
        ], name
        assert _cells(report, f"| Sales, {name} |") == pytest.approx(
            [r["sales"] / SALES_UNIT.get(ticker, 1) for r in rows], abs=0.051
        )
        assert _cells(report, f"| EPS, {name} |") == pytest.approx(
            [r["eps"] for r in rows], abs=0.0051
        )
        latest.append(f"{100 * model.result(name, model.LATEST)[1]:.1f}%".replace("-", "−"))
    assert " / ".join(latest) in report
    assert path.name in load_scenarios(ROOT / ticker).source
    if ticker in CHIPS:
        # A single-driver sensitivity can share its label with a stress applied to Bear.
        report = report.split("## What moves the answer [calc]", 1)[1].split("\n## ", 1)[0]
    base = 0
    for label, eps, rate in model.check_rows():
        start = f"| {label} |"
        if label == "Base":
            start = "| **Base** | " + f"{100 * rate:.1f}%".replace("-", "−")
            base += 1
        elif label == "Bear":
            start = "| **Bear** | " + f"{100 * rate:.1f}%".replace("-", "−")
        assert _cells(report, start) == [
            pytest.approx(100 * rate, abs=0.051),
            pytest.approx(eps, abs=0.0051),
        ], label
    assert base == 1


# ---- Decision 302: only Bear (and BAM's dividend) is new; Base and Bull are older research -----
CAPITAL = {
    "BAM": (bam, "Group-3-Brookfield/BAM"),
    "BN": (bn, "Group-3-Brookfield/BN"),
    "CEG": (ceg, "Group-8-Standalones/CEG"),
    "BRK-B": (brkb, "Group-8-Standalones/BRKB"),
    "SAFRY": (safry, "Group-5-Aerospace-Aftermarket/SAFRY"),
}


def _capital_report(ticker):
    path = ROOT / f"phase_research/{CAPITAL[ticker][1]}-Phases-1-4-Dec24-2026.md"
    return path, path.read_text(encoding="utf-8")


def _shown(rate):
    return f"{100 * rate:.1f}%".replace("-", "−")


@pytest.mark.parametrize("ticker", list(CAPITAL))
def test_capital_site_cases_match_the_model(tmp_path, ticker):
    """The scripts solve the return without engine code; both closes agree."""
    model = CAPITAL[ticker][0]
    sf = load_scenarios(ROOT / ticker)
    assert sf.base.owner_eps == model.OWNER_2026
    day = date(2026, 12, 22)
    with connect(tmp_path / "terminal.db") as conn:
        save_prices(conn, ticker, [Bar(sf.as_of, model.PRICE, model.PRICE),
                                   Bar(day, model.LATEST, model.LATEST)], "test")
        v = run(conn, load_company(ROOT / ticker), sf, {})
    assert v["weighted_irr"] is None
    cases = {c["id"]: c for c in v["scenarios"] if c["id"] in ("bear", "base", "bull")}
    assert [k.title() for k in cases] == list(model.CASES)
    for name, case in cases.items():
        mine = model.CASES[name.title()]
        assert (case["applied_multiple"], case["fy_end_owner_eps"]) == (mine.exit, mine.eps)
        assert case["dividends"] == pytest.approx(list(model.MODEL.dividends(mine)) if
                                                  case["dividends"] else [])
        assert case["irr"] == pytest.approx(model.result(name.title())[1], abs=1e-9)
        worth = mine.exit * mine.eps + case["non_core_per_share"]
        assert irr(model.LATEST, worth, 5, case["dividends"]) == pytest.approx(
            model.result(name.title(), model.LATEST)[1], abs=1e-9
        )


@pytest.mark.parametrize(
    ("ticker", "bear", "base", "bull"),
    [
        ("BAM", (20, 3.04, 8.3, 7.9), (22, 3.39, 12.6, 12.1), (22, 3.90, 15.4, 15.0)),
        ("BN", (14, 3.61, 4.8, 4.6), (15.3, 4.00, 8.9, 8.7), (15.3, 4.74, 12.6, 12.5)),
        ("CEG", (18, 15.59, 1.2, 0.8), (19.2, 21.19, 9.0, 8.5), None),
        ("BRK-B", (17, 24.44, -0.6, -0.8), (19, 29.35, 4.0, 3.8), (19, 33.84, 6.5, 6.2)),
        ("SAFRY", (20, 4.03, 1.0, 0.2), (25, 5.01, 10.0, 9.1), (25, 5.46, 12.0, 11.0)),
    ],
)
def test_capital_approved_returns(ticker, bear, base, bull):
    model = CAPITAL[ticker][0]
    approved = {"Bear": bear, "Base": base, "Bull": bull}
    for name, case in model.CASES.items():
        rates = [round(100 * model.result(name, p)[1], 1) for p in (model.PRICE, model.LATEST)]
        assert (case.exit, round(case.eps, 2), *rates) == approved[name]
    assert ("Bull" in model.CASES) == (bull is not None)


@pytest.mark.parametrize("ticker", list(CAPITAL))
def test_capital_bear_is_base_until_2028_and_never_above_it(ticker):
    model = CAPITAL[ticker][0]
    bear, base = (model.CASES[n].path for n in ("Bear", "Base"))
    assert bear[:2] == base[:2]
    assert all(low < high for low, high in zip(bear[2:], base[2:], strict=True))
    assert bear[4] > min(bear[2:4])
    # Base's path is rebuilt from the older report's formulas and ends at its published figure.
    assert base[4] == pytest.approx(model.CASES["Base"].eps, abs=0.0055)


@pytest.mark.parametrize(
    ("ticker", "ordinary", "worst", "fall", "low", "recovery"),
    [
        ("BN", 2.1, 25.4, 3.4, 2029, 21.7),
        ("CEG", 11.3, 20.5, 11.7, 2030, 8.0),
        ("BRK-B", 6.2, 21.5, 17.7, 2029, 20.6),
        ("SAFRY", 4.1, 15.8, 9.9, 2029, 12.6),
    ],
)
def test_capital_bears_are_ordinary_and_recover(ticker, ordinary, worst, fall, low, recovery):
    drop, year, back, *_ = capital.size(ticker)
    assert ordinary < -100 * drop < worst
    assert (round(-100 * drop, 1), year, round(100 * back, 1)) == (fall, low, recovery)


def test_bam_bear_grows_as_slowly_as_its_slowest_filed_year():
    drop, _, _, pace, year = capital.size("BAM")
    assert drop == 0 and (round(100 * pace, 1), year) == (6.3, 2029)
    assert pace == pytest.approx(2241 / 2108 - 1, abs=0.001)


def test_bam_dividends_follow_the_report_and_bear_pays_what_it_earns():
    bear, base, bull = (bam.CASES[n] for n in bam.CASES)
    assert bear.dividends == bear.path
    assert base.dividends == bull.dividends == (2.19, 2.39, 2.60, 2.84, 3.09)
    assert base.dividends == pytest.approx([2.01 * 1.09**y for y in range(1, 6)], abs=0.006)


def test_bam_bear_flows_into_bn():
    share = bam.cash_before_carry(True)[4] / bam.cash_before_carry(False)[4]
    lines, base = bn.lines(True), bn.lines(False)
    assert lines["BAM"][4] / base["BAM"][4] == pytest.approx(share)
    assert lines["Carried interest"] == bam.bn_carry(True)


@pytest.mark.parametrize("ticker", list(CAPITAL))
def test_capital_report_tables_match_the_model(ticker):
    model = CAPITAL[ticker][0]
    path, report = _capital_report(ticker)
    assert "—" not in report
    assert path.name in load_scenarios(ROOT / ticker).source
    for name, case in model.CASES.items():
        rows, rate, price = model.result(name)
        shown = "**Base** | **" if name == "Base" else f"{name} | "
        at_bear_exit = model.MODEL.rate(case, model.CASES["Bear"].exit)[0]
        assert _cells(report, f"| {shown}{case.exit}×") == [
            case.exit,
            pytest.approx(case.eps, abs=0.0051),
            pytest.approx(100 * rate, abs=0.051),
            pytest.approx(100 * model.result(name, model.LATEST)[1], abs=0.051),
            pytest.approx(price, abs=0.51),
            pytest.approx(100 * at_bear_exit, abs=0.051),
        ], name
        years = [x for x in _cells(report, f"| EPS, {name} |") if x is not None]
        assert years == pytest.approx([r["eps"] for r in rows], abs=0.0051)


@pytest.mark.parametrize("ticker", list(CAPITAL))
def test_capital_stress_tables_match_the_models(ticker):
    """None of these tests breaks the moat, so each uses Bear's exit (decisions 301, 302)."""
    model = CAPITAL[ticker][0]
    report = _capital_report(ticker)[1]
    text = report.split("## Stress tests, not cases", 1)[1].split("\n## ", 1)[0]
    pairs = zip(model.stress_rows(), model.stress_rows(model.LATEST), strict=True)
    for (label, multiple, eps, rate), (*_, latest) in pairs:
        assert multiple == model.CASES["Bear"].exit
        assert _cells(text, f"| {label} |") == pytest.approx(
            [multiple, round(eps, 2), round(100 * rate, 1), round(100 * latest, 1)]
        )


@pytest.mark.parametrize("ticker", list(CAPITAL))
def test_capital_exit_tables_match_the_models(ticker):
    model = CAPITAL[ticker][0]
    report = _capital_report(ticker)[1]
    (head,) = [x for x in report.splitlines() if x.startswith("| Bear at each exit")]
    exits = _cells(report, "| Bear at each exit")
    assert model.CASES["Bear"].exit in exits and f"**{model.CASES['Bear'].exit}×**" in head
    for day, price in (("December 18", model.PRICE), ("December 22", model.LATEST)):
        rates = [model.MODEL.rate(model.CASES["Bear"], x, price)[0] for x in exits]
        (row,) = [x for x in report.splitlines() if x.startswith(f"| Return a year, {day} close |")]
        assert [c.strip(" *") for c in row.strip("|").split("|")[1:]] == [_shown(r) for r in rates]


def test_capital_survival_sums():
    """Left before and with the credit line, US$ billions (Safran in euros)."""
    left = {name: (round(s.left, 2), round(s.with_line, 2)) for name, s in capital.SUMS.items()}
    assert left == {
        "BAM, 2008 for three years, dividend kept": (-3.39, -2.04),
        "BAM, 2008 for three years, dividend cut to what it earns": (-0.19, 1.16),
        "BN, 2008 for three years": (5.15, 8.41),
        "BN, and the $2.0B promised to the insurer": (3.15, 6.41),
        "BN, and the insurer's own parent debt": (0.48, 3.74),
        "CEG, 2009-11 to the end of 2028": (-6.40, 0.48),
        "CEG, and a cut to junk": (-10.05, -3.17),
        "BRK-B, 2008-09 for three years": (348.61, 348.61),
        "SAFRY, 2020 for two years": (1.78, 1.78),
        "SAFRY, no free cash for two years": (-2.44, -2.44),
    }
    assert round(capital.bam_dividend_cut(), 2) == 0.33


@pytest.mark.parametrize(
    ("ticker", "names"),
    [
        ("BAM", ("BAM, 2008 for three years, dividend kept",
                 "BAM, 2008 for three years, dividend cut to what it earns")),
        ("BN", ("BN, 2008 for three years", "BN, and the $2.0B promised to the insurer",
                "BN, and the insurer's own parent debt")),
        ("CEG", ("CEG, 2009-11 to the end of 2028", "CEG, and a cut to junk")),
        ("BRK-B", ("BRK-B, 2008-09 for three years",)),
        ("SAFRY", ("SAFRY, 2020 for two years", "SAFRY, no free cash for two years")),
    ],
)
def test_capital_survival_tables_match_the_sums(ticker, names):
    report = _capital_report(ticker)[1]
    sums = [capital.SUMS[n] for n in names]
    for start, values in {
        "| Cash and equivalents today": [s.cash for s in sums],
        "| Cash made or used over the slump": [s.yearly * s.years for s in sums],
        "| Payments due": [-s.due for s in sums],
        "| **Left, before the credit line**": [s.left for s in sums],
    }.items():
        assert _cells(report, start) == pytest.approx(values, abs=0.0051), start
    if any(s.line for s in sums):
        assert _cells(report, "| Left, with the unused credit line") == pytest.approx(
            [s.with_line for s in sums], abs=0.0051
        )


def test_safran_report_sources_the_2020_fall():
    """Its survival sum rests on 2020: the filed profit and the link stay beside it."""
    path = ROOT / "phase_research/Group-5-Aerospace-Aftermarket/SAFRY-Phases-1-4-Dec24-2026.md"
    text = " ".join(path.read_text(encoding="utf-8").split())
    assert "integrated-report-2020-safran-group" in text
    assert "operating profit fell 55.9% to €1,686M" in text
