"""The Dec 23 AMZN research model: opening tie-outs, cash roll and published results."""

import pytest

from scripts import amzn_dec2026 as model


def test_opening_ties_to_the_filings():
    sales = model.AWS + model.ADS + model.STORES
    assert sales == pytest.approx(model.SALES)
    cash_profit = (model.AWS_CASH + model.ADS * model.ADS_MARGIN
                   + model.STORES * model.STORES_MARGIN)
    assert cash_profit == pytest.approx(model.FY26_OI + model.FY26_DA)
    aws_margin = model.AWS_CASH / model.AWS
    assert aws_margin == pytest.approx(0.578, abs=0.0005)
    assert sum(share for share, _ in model.MIX.values()) == pytest.approx(1)
    # With no new assets, the legacy schedule charges exactly the opening net book.
    empty = model.replace(model.CASES["Base"], spend=(0,) * 5)
    pending = model.PENDING + model.Q4_SPEND
    total = sum(model.depreciation(empty, y) for y in range(2027, 2080))
    book = model.NET_PPE - model.PENDING
    assert total == pytest.approx(pending + book - model.LEGACY_RUN / 4)  # less Q4 2026


@pytest.mark.parametrize(
    ("case", "eps", "at_22", "at_25", "entry"),
    [("Bear", 4.02, -0.200, -0.179, 50), ("Base", 12.61, 0.006, 0.032, 157),
     ("Bull", 21.01, 0.114, 0.143, 261)],
)
def test_published_results(case, eps, at_22, at_25, entry):
    end = model.simulate(model.CASES[case])[2031]["owner"]
    assert end == pytest.approx(eps, abs=0.005)
    assert model.irr(end, 22) == pytest.approx(at_22, abs=0.0005)
    assert model.irr(end) == pytest.approx(at_25, abs=0.0005)
    assert model.pv(end) == pytest.approx(entry, abs=0.5)


def test_cash_rolls_and_never_falls_below_the_floor():
    for case in model.CASES.values():
        rows = model.simulate(case)
        for year in model.YEARS[1:]:
            now, prev = rows[year], rows[year - 1]
            assert now["cash"] == pytest.approx(
                prev["cash"] + now["fcf"] + now["debt"] - prev["debt"])
            assert now["cash"] >= model.FLOOR - 1e-9
