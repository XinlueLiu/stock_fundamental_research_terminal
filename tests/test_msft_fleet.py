"""Independent tests for the MSFT short equipment fleet proxy."""

from __future__ import annotations

import pytest

from scripts.msft_fleet import FleetYear, fleet, retiring

YEARS = range(27, 33)
DEMAND = {year: 220.0 for year in YEARS}


def _fails(fn, *args, **kwargs):
    with pytest.raises(ValueError):
        fn(*args, **kwargs)


def test_interface_rollforward_and_renewal():
    out = fleet([float(i + 1) for i in range(48)], DEMAND)
    assert list(out) == list(YEARS)
    assert all(isinstance(row, FleetYear) for row in out.values())
    fy27 = out[27]
    assert (fy27.opening, fy27.commissioned, fy27.retiring, fy27.renewal,
            fy27.closing, fy27.average) == pytest.approx((275, 102, 14, 14, 363, 330))
    previous = None
    for row in out.values():
        assert row.opening + row.commissioned - row.retiring == pytest.approx(row.closing)
        assert row.renewal == pytest.approx(min(row.commissioned, row.retiring))
        if previous is not None:
            assert row.opening == pytest.approx(previous.closing)
        previous = row
    for row in fleet([1.0] * 48, DEMAND).values():
        assert (row.commissioned, row.retiring, row.renewal) == pytest.approx((4, 4, 4))
        assert (row.renewal_excess, row.renewal_deficit) == (0.0, 0.0)


def test_opening_rollover_and_commissioning_lag():
    values = [0.0] * 48
    values[22], values[23], values[24], values[47] = 10.0, 20.0, 30.0, 100.0
    out = fleet(values, DEMAND, life=8)
    assert (out[27].opening, out[27].commissioned, out[27].closing,
            out[27].average, out[27].retiring) == pytest.approx((10, 50, 60, 52.5, 0))
    assert out[32].commissioned == out[32].closing == out[32].average == out[32].utilization == 0.0


@pytest.mark.parametrize(("life", "retire_year", "avg27", "avg32", "ret32"),
                         [(2, 27, 25.0, 0.0, 0.0), (6, 28, 100.0, 0.0, 0.0),
                          (22, 32, 100.0, 25.0, 100.0)])
def test_life_moves_retirement(life, retire_year, avg27, avg32, ret32):
    values = [0.0] * 48
    values[22] = 100.0
    out = fleet(values, DEMAND, life=life)
    assert out[27].opening == pytest.approx(100.0)
    assert out[27].average == pytest.approx(avg27)
    assert out[32].average == pytest.approx(avg32)
    assert out[32].retiring == pytest.approx(ret32)
    assert out[retire_year].retiring == pytest.approx(100.0)
    assert out[retire_year].renewal == 0.0


def test_ceiling_yield_and_required_yield():
    demand = {27: 220.0, 28: 200.0, 29: 300.0, 30: 250.0, 31: 180.0, 32: 400.0}
    out = fleet([1.0] * 48, demand, yield_change=0.05)
    for year, row in out.items():
        ceiling = 220.0 * 1.05 ** (year - 27)
        realized = min(demand[year], ceiling)
        assert row.average == pytest.approx(22.0)
        assert row.ceiling == pytest.approx(ceiling)
        assert row.realized == pytest.approx(realized)
        assert row.utilization == pytest.approx(realized / ceiling)
        assert row.realized_per_stock == pytest.approx(realized / 22.0)
        if year == 27:
            assert row.required_yield == 0.0
        else:
            expected = (demand[year] / 220.0) ** (1 / (year - 27)) - 1
            assert row.required_yield == pytest.approx(expected)
            assert 220.0 * (1 + row.required_yield) ** (year - 27) == pytest.approx(demand[year])
    same = fleet([1.0] * 48, demand)
    assert same[28].ceiling == pytest.approx(220.0)
    assert out[28].ceiling > same[28].ceiling
    assert out[28].required_yield == pytest.approx(same[28].required_yield)
    assert fleet([1.0] * 48, demand, yield_change=-0.1)[28].ceiling == pytest.approx(198.0)


def test_demand_cap_no_topups_and_idle_capacity():
    low_d = {27: 220.0, **{year: 100.0 for year in range(28, 33)}}
    high_d = {27: 220.0, **{year: 1000.0 for year in range(28, 33)}}
    low, high = fleet([1.0] * 48, low_d), fleet([1.0] * 48, high_d)
    for year in YEARS:
        for name in ("opening", "commissioned", "retiring", "closing", "average", "ceiling"):
            assert getattr(low[year], name) == pytest.approx(getattr(high[year], name))
        if year > 27:
            assert high[year].realized == pytest.approx(high[year].ceiling)
            assert high[year].utilization == 1.0
            assert high[year].idle_capacity == 0.0
            assert low[year].realized == pytest.approx(100.0)
            assert low[year].utilization == pytest.approx(100.0 / 220.0)
            assert low[year].idle_capacity == pytest.approx(120.0)
            assert low[year].required_yield < 0 < high[year].required_yield


def test_renewal_deficit_and_zero_demand_edge():
    values = [0.0] * 48
    values[22] = 100.0
    row = fleet(values, DEMAND, life=2)[27]
    assert (row.retiring, row.renewal, row.renewal_deficit) == pytest.approx((100, 0, 100))
    zero = fleet([1.0] * 48, {**DEMAND, 28: 0.0})[28]
    assert (zero.realized, zero.utilization, zero.required_yield) == pytest.approx(
        (0.0, 0.0, -1.0))


def test_retiring_helper_fy33_to_35_and_missing_vintages():
    values = [float(i + 1) for i in range(48)]
    assert retiring(values, 27) == pytest.approx(14.0)
    assert retiring(values, 33) == pytest.approx(26 + 27 + 28 + 29)
    assert retiring(values, 34) == pytest.approx(30 + 31 + 32 + 33)
    assert retiring(values, 35) == pytest.approx(34 + 35 + 36 + 37)
    assert retiring(values, 27, life=30) == 0.0
    assert retiring(values, 27, life=25) == pytest.approx(3.0)
    _fails(retiring, values, 35, life=8)
    _fails(retiring, values, 38, life=22)


def test_invalid_inputs_rejected():
    good = [1.0] * 48
    bad_purchases = ([0.0] * 47, [0.0] * 49, [-1.0] + [0.0] * 47,
                     [float("nan")] + [0.0] * 47, [float("inf")] + [0.0] * 47)
    for bad in bad_purchases:
        _fails(fleet, bad, DEMAND)
    for life in (0, -1, 1.5, True):
        _fails(fleet, good, DEMAND, life=life)
    for change in (-1.0, -2.0, float("nan"), float("inf")):
        _fails(fleet, good, DEMAND, yield_change=change)
    bad_demand = ({year: 220.0 for year in range(27, 32)}, {**DEMAND, 33: 220.0},
                  {**DEMAND, 28: -1.0}, {**DEMAND, 28: float("nan")}, {**DEMAND, 27: 0.0})
    for demand in bad_demand:
        _fails(fleet, good, demand)
    _fails(fleet, [0.0] * 48, DEMAND)
    _fails(retiring, good, 20)
    _fails(retiring, good, 33, life=0)
