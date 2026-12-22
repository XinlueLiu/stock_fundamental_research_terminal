"""Research snapshot only: no dependence on the live database or company settings."""

from pathlib import Path
from runpy import run_path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).parents[1]
model = SimpleNamespace(**run_path(str(ROOT / "scripts/meta_dec2026.py")))


def test_report_tables_match_model():
    report = (ROOT / "companies/phase_research/Group-1-Hyperscalers"
              / "META-Phases-1-4-Dec22-2026.md").read_text()
    assert "\n".join(model.annual()) in report
    assert "\n".join(model.terminal_tables()) in report
    assert "\n".join(model.valuation()) in report


def test_filed_anchor_and_post_quarter_funding():
    row = model.forecast()[0]
    assert sum([32.226, 31.862, 32.786]) == pytest.approx(96.873, abs=.0011)
    assert row["fcf"] - (row["cfo"] - 96.873 - model.Q4_SPEND) == pytest.approx(11.049)
    assert sum([39.100, 96.873, -114.309, 2.682, .008]) == pytest.approx(24.354)
    assert row["debt"] - model.NEW_FACE - .331 == pytest.approx(80.922 + 2.747)
    assert row["debt"] == pytest.approx(59 + 25 + 15 + 9 * 1.12)
    assert round(model.COUPON, 6) == pytest.approx(.990125 + 1.12 * .47875)
    q4_fcf = row["fcf"] - 11.049
    assert row["cash"] == pytest.approx(
        82.449 + q4_fcf + 14.9 + 8.96 * 1.12 + 14.3 - 1.361 - 4.064
    )
    assert row["sales"] - row["oi"] == pytest.approx(177)
    assert row["other"] == pytest.approx(-1.342)
    assert row["oi"] - row["interest"] + row["other"] - row["tax"] == pytest.approx(row["net"])
    assert row["owner"] * row["shares"] == pytest.approx(
        row["net"] - row["pref"] - 8.03 + 3.57 * 2.573
    )


def test_depreciation_capped_at_cost_and_delayed():
    server = model.Vintage("server", 55, 2027, 5.5)
    assert [server.charge(y) for y in range(2026, 2034)] == [0, 10, 10, 10, 10, 10, 5, 0]
    legacy = list(model.opening())
    assert sum(v.charge(2027) for v in legacy) == pytest.approx(6.81 * 4)
    remaining = sum(v.charge(y) for v in legacy for y in range(2027, 2050))
    assert remaining + 6.81 == pytest.approx(253.222 - 89.499 - 3.764)
    base, cuts = model.forecast(), model.forecast(capex="Bull")
    assert base[2]["da"] == cuts[2]["da"]
    assert base[2]["fcf"] - cuts[2]["fcf"] == pytest.approx(-23)
    assert base[3]["da"] - cuts[3]["da"] == pytest.approx(23 * model.HIGH_MIX / 5.5)
    assert cuts[-1]["budget"] < cuts[-1]["due"]
    other = model.Vintage("legacy_other", 50, 2027, 5)
    assert model.depreciation([other], 2031)["due"] == 0


@pytest.mark.parametrize("fixed", [False, True])
def test_terminal_comparison_excludes_stakes(fixed):
    cases = list(model.terminal_cases(fixed))
    assert len(cases) == 9
    for label, case, da, eps, rate, budget, due, gap in cases:
        mix = model.MIXES[label]
        end = model.forecast("Base" if fixed else case, capex=case, mix=mix)[-1]
        assert (da, eps) == (end["da"], end["owner"])
        assert model.pv(22 * eps, rate / 100) == pytest.approx(722.49)
        assert due == pytest.approx(58.74 + (89.499 + 54.176 - .964) * mix)
        assert gap == pytest.approx(budget - due)


@pytest.mark.parametrize("name", model.CASES)
def test_cash_debt_earnings_and_returns(name):
    rows = model.forecast(name)
    for prev, row in zip(rows[:-1], rows[1:], strict=True):
        assert row["da"] == pytest.approx(sum(
            row[k] for k in ("legacy", "server", "long", "rou", "amort")
        ))
        assert row["oi"] == pytest.approx(
            row["sales"] - row["cash_cost"] - row["sbc"] - row["da"]
        )
        assert row["owner"] * row["shares"] == pytest.approx(row["net"] - row["pref"])
        assert row["fcf"] == pytest.approx(
            row["net"] + row["da"] + row["sbc"] - 1.27 - row["spend"]
        )
        assert row["cash"] == pytest.approx(
            prev["cash"] + row["fcf"] + row["draw"] + row["equity"]
            - row["dividends"] - row["preferred_cash"] - row["withheld"]
        )
        assert row["debt"] == pytest.approx(prev["debt"] + row["draw"])
        assert row["cash"] >= model.FLOOR - 1e-10
    assert sum(r["equity"] for r in rows[1:]) == pytest.approx(.046 * 622.91875)
    assert rows[-1]["pref"] == 0
    for multiple in (model.ceiling(rows), 22):
        value = model.terminal(rows[-1], multiple)
        rate = model.irr(value)
        assert model.pv(value, rate) == pytest.approx(model.QUOTE)
        assert model.irr(value, model.pv(value)) == pytest.approx(.15)
    assert model.ceiling(rows) <= min(20, model.QUOTE / rows[1]["owner"])


def test_loss_stress_has_no_pe_return():
    stress = model.forecast("Bear", capex="Stress")[-1]
    assert stress["tax"] == 0
    with pytest.raises(ValueError):
        model.irr(model.terminal(stress, 22))


def test_entry_does_not_reprice_exit_or_rescue_negative_growth():
    rows = model.forecast()
    price = model.pv(model.terminal(rows[-1], model.ceiling(rows)))
    for quote in (price, model.QUOTE):
        assert model.gate(rows, quote) == (quote / rows[1]["owner"], None, False)
    assert model.ceiling(rows) == 20
