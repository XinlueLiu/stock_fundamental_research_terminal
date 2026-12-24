"""Chip cases (decision 291), V and SPGI (292), and NFLX, CNSWF, AAPL, ISRG, AXON and MA (293):
the site matches each model, every lever points one way, and the reports' tables match the models.
TSM and AVGO have their own files."""

import re
from pathlib import Path

import pytest

from scripts import aapl_dec2026 as aapl
from scripts import asml_dec2026 as asml
from scripts import avgo_dec2026 as avgo
from scripts import axon_dec2026 as axon
from scripts import cdns_dec2026 as cdns
from scripts import cnswf_dec2026 as cnswf
from scripts import intc_dec2026 as intc
from scripts import isrg_dec2026 as isrg
from scripts import ma_dec2026 as ma
from scripts import nflx_dec2026 as nflx
from scripts import qcom_dec2026 as qcom
from scripts import snps_dec2026 as snps
from scripts import spgi_dec2026 as spgi
from scripts import tsm_dec2026 as tsm
from scripts import v_dec2026 as v
from terminal.company import load_company
from terminal.prices.provider import Bar
from terminal.prices.store import save_prices
from terminal.store import connect
from terminal.valuation.scenarios import load_scenarios, run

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
}
FOLDERS = (
    dict.fromkeys(("ASML", "SNPS", "CDNS", "QCOM", "INTC"), "Group-6-Semis-and-EDA")
    | dict.fromkeys(("MA", "V", "SPGI"), "Group-2-Payments-and-Benchmarks")
    | {"NFLX": "Group-7-China-and-Attention"}
    | dict.fromkeys(("CNSWF", "AAPL", "ISRG", "AXON"), "Group-8-Standalones")
)
# These models are in millions, their reports in billions.
SALES_UNIT = dict.fromkeys(("SPGI", "CNSWF", "ISRG"), 1000)


@pytest.mark.parametrize("ticker", list(MODELS))
def test_site_cases_match_the_model(tmp_path, ticker):
    model, exits, dividend, _ = MODELS[ticker]
    sf = load_scenarios(ROOT / ticker)
    fx = getattr(model, "FX", 1)
    assert sf.base.owner_eps == pytest.approx(model.OWNER_2026 * fx)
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
        assert case["irr"] == pytest.approx(rate, abs=1e-6)
        if dividend is not None:
            assert sum(case["dividends"]) == pytest.approx(5 * dividend)


@pytest.mark.parametrize("ticker", list(MODELS))
def test_every_lever_points_one_way(ticker):
    model, _, _, levers = MODELS[ticker]
    bear, base, bull = (model.CASES[n] for n in model.NAMES)
    for field in levers:
        years = zip(getattr(bear, field), getattr(base, field), getattr(bull, field), strict=True)
        assert all(low <= mid <= high for low, mid, high in years), field
    ends = [model.result(n)[0][-1]["eps"] for n in model.NAMES]
    assert ends == sorted(ends)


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
    model = MODELS[ticker][0]
    path = ROOT / f"phase_research/{FOLDERS[ticker]}/{ticker}-Phases-1-4-Dec23-2026.md"
    report = path.read_text(encoding="utf-8")
    latest = []
    for name in model.NAMES:
        rows, rate, price = model.result(name)
        eps, multiple = rows[-1]["eps"], model.CASES[name].exit
        shown = "**Base** | **" if name == "Base" else f"{name} | "
        first = f"{multiple}×" if multiple else "$20 a share"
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
    base = 0
    for label, eps, rate in model.check_rows():
        start = f"| {label} |"
        if label == "Base":
            start = "| **Base** | " + f"{100 * rate:.1f}%".replace("-", "−")
            base += 1
        assert _cells(report, start) == [
            pytest.approx(100 * rate, abs=0.051),
            pytest.approx(eps, abs=0.0051),
        ], label
    assert base == 1
