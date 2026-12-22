"""Accounting and capacity invariants for the research-only December revision."""

import pytest

from scripts import msft_dec2026 as model


@pytest.mark.parametrize("case", ["bear", "base", "bull"])
def test_frozen_control_and_cash_roll(case):
    old = model.load_old()
    original = old.run(case)
    control = model.run_case(case, margin="old", long_life=15, q1_actual_dep=False)
    result = model.run_case(case)
    cash = old.FY26["cash_sti"]
    debt = old.FY26["debt_face"]
    leases = old.FY26["fl_liab"]
    for y, r in result.rows.items():
        for key in ("owner_eps", "rev", "dep", "cash_end"):
            assert control.rows[y][key] == pytest.approx(original[y][key])
        assert r["azure"] == pytest.approx(result.fleet[y - 2000].realized)
        assert r["fcf_sbc"] == pytest.approx(r["ocf"] - r["capex_cash"] - r["sbc"])
        assert r["capex"] == pytest.approx(r["capex_cash"] + r["fl_add"])
        if y > 2027:
            assert r["owner_eps"] * r["shares"] == pytest.approx(
                r["ni"] + r["amort"] * (1 - r["tax"])
            )
            assert r["owner_ni"] - r["fcf_sbc"] == pytest.approx(sum(r["bridge"].values()))
        borrowing = r["debt_issued"] + r["new_debt"] - r["debt_repaid"]
        debt += borrowing
        leases += r["fl_add"] - r["fl_principal"]
        cash += (
            r["fcf"] + r["other_inv"] + borrowing + r["espp"] + r["other_fin"]
            - r["fl_principal"] - r["dividends"] - r["buybacks"]
        )
        assert (cash, debt, leases) == pytest.approx((r["cash_end"], r["debt_end"], r["fl_end"]))
        assert r["net_cash_leases"] == pytest.approx(cash - debt - leases)
    eps = model.cy31(result.rows)
    for multiple in model.MULTIPLES:
        price = model.pv(eps, multiple)
        assert model.irr(price, eps, multiple) == pytest.approx(0.15)
        assert price == pytest.approx(
            sum(3.92 / 1.15**t for t in range(1, 6)) + eps * multiple / 1.15**5
        )


def test_building_life_only_affects_new_long_assets_after_service_lag():
    old = model.load_old()
    vintages = old.vintages(old.SCEN["base"])
    before = old.depreciation(vintages)
    after = model.adjusted_long_life(before, vintages)
    assert all(after[t] == before[t] for t in before if t < (2028, 2))
    first = (old.Q1["capex_cash"] + old.Q1["fl_add"]) * (1 - old.FY27_SHORT)
    assert before[2028, 2] - after[2028, 2] == pytest.approx(first * (1 / 15 - 1 / 25) / 4)
    base = model.run_case("base").rows
    assert base[2027]["q"]["dep"][0] == old.Q1["dep"]
    margins = [(r["oi"] + r["dep"] + r["amort"]) / r["rev"] for r in base.values()]
    assert margins == pytest.approx([margins[0]] * 6)


def test_capacity_limits_sales_but_never_changes_the_budget():
    tight = model.run_case("base", yield_change=-0.1)
    free = model.run_case("base", yield_change=-0.1, use_ceiling=False)
    assert tight.rows[2032]["azure"] == pytest.approx(tight.fleet[32].ceiling)
    assert tight.rows[2032]["azure"] < free.rows[2032]["azure"]
    assert tight.purchases == free.purchases
    loss = model.run_case("base", azure_loss=40)
    for y in range(2028, 2033):
        assert free.rows[y]["azure"] - loss.rows[y]["azure"] == pytest.approx(40)
    with pytest.raises(ValueError):
        model.run_case("base", azure_loss=1000)


def test_funding_stress_and_discipline():
    flat = model.run_case("base", capex_flat=True)
    assert len({round(r["capex"], 6) for r in flat.rows.values()}) == 1
    stress = model.run_case("bear", bull_budgets=True)
    assert any(r["new_debt"] > 0 for r in stress.rows.values())
    assert stress.rows[2032]["cash_end"] == pytest.approx(model.load_old().CASH_FLOOR)
    assert stress.demand == model.run_case("bear").demand


def test_report_runs(capsys):
    model.main()
    text = capsys.readouterr().out
    assert "Phase 3 valuation" in text and "Minimum utilization headroom" in text
