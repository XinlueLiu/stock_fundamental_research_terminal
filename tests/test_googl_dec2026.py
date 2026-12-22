"""The Dec 22 GOOGL research model: opening tie-outs, cash roll and published results."""

import pytest

from scripts import googl_dec2026 as model


def test_opening_ties_to_the_filing():
    services = sum(model.SERVICES.values())
    assert services == pytest.approx(385.25, abs=0.01)
    assert model.cash_margin() == pytest.approx(0.428, abs=0.0005)
    # With no new assets, the legacy schedule charges exactly the opening net book.
    empty = model.replace(model.CASES["Base"], spend=(0,) * 5)
    pending = model.PENDING + model.Q4_SPEND
    new = sum(
        pending * (0.6 * model.overlap(y, 2027, 6) + 0.4 * model.overlap(y, 2028, 25))
        for y in range(2027, 2080)
    )
    total = sum(model.depreciation(empty, y) for y in range(2027, 2080))
    book = model.IN_SERVICE - model.ACCUMULATED
    assert new == pytest.approx(pending)
    assert total - new == pytest.approx(book - model.LEGACY_RUN / 4)  # less Q4 2026


@pytest.mark.parametrize(
    ("case", "eps", "rate", "entry"),
    [("Bear", 7.05, -0.1138, 80.04), ("Base", 14.77, 0.0258, 164.47),
     ("Bull", 23.64, 0.1263, 261.57)],
)
def test_published_results(case, eps, rate, entry):
    end = model.simulate(model.CASES[case])[2031]["owner"]
    assert end == pytest.approx(eps, abs=0.005)
    assert model.irr(end) == pytest.approx(rate, abs=0.0001)
    assert model.pv(end) == pytest.approx(entry, abs=0.01)
    assert model.pv(end, rate=model.irr(end)) == pytest.approx(model.PRICE)


def test_cash_rolls_and_never_falls_below_the_floor():
    for case in model.CASES.values():
        rows = model.simulate(case)
        sbc = 31.5 * 1.12
        for year in model.YEARS[1:]:
            sbc *= 1.12
            now, prev = rows[year], rows[year - 1]
            preferred = model.PREFERRED * (4.5 / 12 if year == 2029 else year < 2029)
            expected = (prev["cash"] + now["fcf"] + now["debt"] - prev["debt"]
                        - 0.75 * sbc - model.DPS * now["shares"] - preferred)
            assert now["cash"] == pytest.approx(expected)
            assert now["cash"] >= model.FLOOR - 1e-9
