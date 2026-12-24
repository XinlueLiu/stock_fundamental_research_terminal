"""Approved December cases (decisions 291–298): the site matches each model, selected levers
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
from scripts import cdns_dec2026 as cdns
from scripts import cnswf_dec2026 as cnswf
from scripts import gfl_dec2026 as gfl
from scripts import intc_dec2026 as intc
from scripts import isrg_dec2026 as isrg
from scripts import ma_dec2026 as ma
from scripts import mlm_dec2026 as mlm
from scripts import nflx_dec2026 as nflx
from scripts import qcom_dec2026 as qcom
from scripts import road_dec2026 as road
from scripts import snps_dec2026 as snps
from scripts import spgi_dec2026 as spgi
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
    "SNPS": (snps, (15, 25, 25), 0, ("ai", "ansys", "ip", "margin")),
    "CDNS": (cdns, (15, 25, 25), 0, ("budgets", "agents", "upfront", "china")),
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
    "CNSWF": (cnswf, (12, 20, 25), None, ("organic", "returns")),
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
        (18, 25, 25),
        0,
        (
            *("us", "europe", "asia", "other", "ion"),
            *("per_procedure", "trade_ins", "per_service", "margin"),
        ),
    ),
    "AXON": (
        axon,
        (18, 25, 25),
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
REPORT_DATE = dict.fromkeys(RECESSION, "Dec24")  # the others are Dec23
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
        four = [round(x) for x in avgo.big4_spending(name)]
        assert list(spgi.CASES[name].four) == four


def test_intel_bear_is_valued_on_book_because_it_loses_money():
    rows, rate, _ = intc.result("Bear")
    assert rows[-1]["eps"] < 0 and intc.bear_worth(rows) == 20
    assert load_scenarios(ROOT / "INTC").scenarios[0].exit_price == 20
    assert rate == pytest.approx((20 / intc.PRICE) ** 0.2 - 1)


def test_mastercard_and_visa_share_their_bear():
    bear, visa = ma.CASES["Bear"], v.CASES["Bear"]
    assert [-x for x in bear.rebates] == list(visa.banks)
    assert [-x for x in bear.agents] == list(visa.agents)
    assert (bear.conversion, bear.exit) == (100 * visa.cash, visa.exit)
    assert -sum(bear.routing) < sum(visa.law)  # more of Visa's sales are in the US
    # Visa's margin falls about four points from 2026; Mastercard's comes out of its cost lines.
    assert 100 * (1 - v.ADJUSTED_COSTS / v.SALES) - visa.margin[-1] == pytest.approx(4, abs=0.2)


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
