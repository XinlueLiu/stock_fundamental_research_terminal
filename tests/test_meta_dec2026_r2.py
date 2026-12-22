"""Offline checks for the Dec 22 scenario revision, not the site."""

from importlib import import_module
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]


@pytest.fixture
def model(monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "scripts"))
    return import_module("meta_dec2026_r2")


def test_report_reproduces_every_table(model):
    report = (ROOT / "companies/phase_research/Group-1-Hyperscalers"
              / "META-Phases-1-4-Dec22-2026-r2.md").read_text()
    for block in "\n".join(model.tables()).strip().split("\n\n"):
        assert block in report


@pytest.mark.parametrize("label", ["Prior", "Stock", "High"])
@pytest.mark.parametrize("case", ["Bear", "Base", "Bull"])
def test_refresh_and_funding_bridge(model, label, case):
    old = model.old
    mix = old.MIXES[label]
    rows = model.simulate(case, mix)
    prior = old.forecast(case, mix=mix)
    assert rows[0] == prior[0]
    for prev, now, plan, original in zip(rows[:-1], rows[1:], model.PLAN[case], prior[1:],
                                         strict=True):
        assert now["spend"] == pytest.approx(plan + now["top"])
        assert now["spend"] == pytest.approx(
            old.LEASE + now["long_build"] + now["refresh"] + now["expansion"]
        )
        assert now["refresh"] == pytest.approx(now["due"])
        assert now["top"] * now["expansion"] == 0
        assert now["cash"] == pytest.approx(
            prev["cash"] + now["fcf"] + now["equity"] + now["draw"] - now["dividends"]
            - now["withheld"] - now["preferred_cash"]
        )
        assert now["debt"] == pytest.approx(prev["debt"] + now["draw"])
        assert now["after_sbc"] == pytest.approx(
            now["net"] + now["da"] - now["legal"] - now["spend"]
        )
        delta = sum(now[k] - original[k] for k in ("da", "interest"))
        assert now["owner"] == pytest.approx(
            original["owner"] - delta * (1 - old.TAX) / now["shares"]
        )
    value = 22 * rows[-1]["owner"]
    assert old.pv(value, old.irr(value, old.TERMINAL_CLOSE)) == pytest.approx(722.49)
    assert old.irr(value, old.pv(value)) == pytest.approx(.15)
    if case == "Base":
        assert not old.gate(rows, old.pv(value))[2]
        assert not old.gate(rows, old.pv(old.terminal(rows[-1], old.ceiling(rows))))[2]


def test_renewal_wave_and_construction_lags(model):
    old = model.old
    mix = old.STOCK_MIX
    _, orders = model.schedule(model.PLAN["Bull"], mix, model.Economics())
    assert orders[4]["due"] == pytest.approx(58.74 + (89.499 + old.Q4_SPEND - .964) * mix)
    assert orders[5]["due"] == pytest.approx((230 - old.LEASE) * mix)
    assert orders[6]["due"] == pytest.approx((245 - old.LEASE) * mix)
    rows = model.simulate("Bull", mix)
    for i in range(3, 6):
        capital, _, nopat, rate, cash, years = model.productivity(rows, i)
        assert capital == pytest.approx(rows[i-1]["server_plan"] + rows[i-2]["long_build"])
        assert nopat == pytest.approx((rows[i]["oi"] - rows[i-1]["oi"]) * .84)
        assert rate * capital / 100 == pytest.approx(nopat)
        assert cash * years == pytest.approx(capital)
    assert model.recovery_factor(5.5, 0) == pytest.approx(1 / 5.5)
    assert model.recovery_factor(5, .15) > model.recovery_factor(5.5, .15)


def test_service_displaces_owned_assets_and_refresh_efficiency_changes_cash_first(model):
    mix = model.old.STOCK_MIX
    base = model.simulate("Base", mix)
    service = model.simulate("Base", mix, model.Economics(rent=True))
    swap = service[1]["swap"]
    assert swap == pytest.approx(base[1]["expansion"] * .1)
    assert service[1]["fcf"] - base[1]["fcf"] == pytest.approx(swap)
    assert service[2]["da"] == pytest.approx(base[2]["da"] - swap / 5.5)
    assert service[2]["ex_da"] == pytest.approx(base[2]["ex_da"] + swap * .25)
    reuse = model.simulate("Base", mix, model.Economics(reuse=.2))
    assert reuse[-1]["top"] == 0
    assert reuse[-1]["owner"] == pytest.approx(base[-1]["owner"])
    assert reuse[-1]["fcf"] - base[-1]["fcf"] == pytest.approx(base[-1]["top"])
