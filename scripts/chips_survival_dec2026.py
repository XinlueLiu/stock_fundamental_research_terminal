"""Could each of the seven chip companies get through its own worst downturn? December 24, 2026.

Run uv run python scripts/chips_survival_dec2026.py. US$ billions; ASML in EUR billions. These are
simple cash sums beside the cases (decision 299), not forecasts, and they carry no return. Each
assumes today's balance sheet, no fresh financing, no share sales and no buybacks. Available credit
lines are shown separately. TSMC, Broadcom and Qualcomm keep paying dividends; the other sums do
not count dividends. The script also measures how far each Bear's profit falls.
"""

import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

import asml_dec2026 as asml
import avgo_dec2026 as avgo
import cdns_dec2026 as cdns
import intc_dec2026 as intc
import qcom_dec2026 as qcom
import snps_dec2026 as snps
import tsm_dec2026 as tsm
from mlm_dec2026 import fall

# 2026 operating profit after stock pay, before acquisition amortization [calc from filed].
AVGO_OPERATING, QCOM_OPERATING, SNPS_OPERATING = 63.0, 9.563, 2.70
INTC_CASH_PROFIT = intc.OPERATING_2026 + intc.DEPRECIATION_2026  # before depreciation


@dataclass(frozen=True)
class Sum:
    cash: float  # cash and short-term investments today
    yearly: tuple[float, ...]  # cash made or used in each year of the slump
    due: float  # debt, refunds and guarantees that must be paid over it
    line: float = 0.0  # unused bank credit line

    @property
    def left(self):
        return self.cash + sum(self.yearly) - self.due

    @property
    def with_line(self):
        return self.left + self.line


def tsm_sum():
    worst = 0.79  # 2000-01 fall in operating profit [filed]
    depreciation, spending = 45, 55  # [est]; spending as in Bear
    dividends = 28.3  # $5.45 an ADR on 5,186M ADRs [filed, calc]
    year = tsm.OPERATING * (1 - worst) * (1 - tsm.TAX) + depreciation - spending - dividends
    # Q3 2026 [filed]: cash alone, without $12.4B of marketable securities; bonds, bank loans and
    # what is due within a year. No credit line counted.
    cash, all_debt = 113.7, 32.4
    return Sum(cash, (year,) * 3, due=all_debt)


def asml_sum(refund=5.7):
    """2008-09, not 2000-01: that fall, from EUR 542M to a loss, does not scale to today."""
    peak, other = asml.OPERATING_2026, 0.1  # other cash costs a year [est]
    profit_left, loss = 0.33, 0.19  # down 67%, then a loss of 19% of the peak [filed]
    first = peak * profit_left * (1 - asml.TAX) - other
    second = -loss * peak - other
    # Q3 2026 cash 8.0 and short-term investments 4.7 [filed]. Notes of 0.75 fall due in 2027 and
    # 2029; the credit line is 1.5 [filed].
    cash, notes_due, line = 8.0 + 4.7, 0.75 + 0.75, 1.5
    return Sum(cash, (first, second), due=notes_due + refund, line=line)


def avgo_sum(profit_left, guarantees=1.0):
    """0.85 is its own worst, 2008-09; 0.5 is Qualcomm's, 2014-19 [filed]."""
    interest, depreciation, capex = 2.4, 0.7, 2.0  # [calc], [filed], [filed] FY2026
    dividends = 14.1  # $2.88 on 4,883M shares [filed, calc]
    year = (AVGO_OPERATING * profit_left - interest) * (1 - avgo.TAX)
    year += depreciation - capex - dividends
    cash, notes, line = 28.6, 7.5, 7.5  # cash, FY2028–29 notes and untapped line [filed]
    return Sum(cash, (year,) * 3, due=notes + avgo.GUARANTEES * guarantees, line=line)


def qcom_sum():
    stock_pay, interest, capex = 3.45, 0.7, 2.5  # FY2026 [filed]; stock pay is not cash
    dividends = 3.95  # $3.68 on 1,073M shares [filed, calc]
    profit_left = 0.5  # down 50%, 2014-19 [filed]
    year = QCOM_OPERATING * profit_left * (1 - qcom.TAX) - interest + stock_pay
    year += qcom.DEPRECIATION - capex - dividends
    # Notes to fiscal 2030 plus commercial paper, and the credit line [filed].
    cash, notes, commercial_paper, line = 7.6, 4.66, 0.5, 4.0
    return Sum(cash, (year,) * 5, due=notes + commercial_paper, line=line)


def intc_sum(net_spending=14.4):
    """Profit before depreciation falls 81% over four years, as in 2020-24 [filed]."""
    stock_pay = 2.4  # not cash; 2025 [filed]
    partners, interest = 1.1, 1.0  # [est]
    fall_total, duration = 0.81, 4  # filed fall, spread evenly [est]
    years = tuple(INTC_CASH_PROFIT * (1 - fall_total * k / duration) + stock_pay - net_spending
                  - partners - interest
                  for k in range(1, duration + 1))
    # Senior notes due 2027-30 [filed]. $1.4B of tax-exempt bonds could also be handed back.
    cash, lines = 54.0, 15.0  # liquidity [mgmt], credit lines [filed]
    return Sum(cash, years, due=sum(intc.NOTES_DUE[:4]), line=lines)


def snps_sum():
    free_cash = 3.04  # FY2026 [filed]; stock pay is not cash
    downturn = 0.108  # down 10.8%, 2008-10 [filed]
    lost = downturn * SNPS_OPERATING * (1 - snps.TAX)
    line = 0.85  # available through December 2027 [filed]
    return Sum(snps.CASH, (free_cash - lost,) * 4, due=sum(snps.NOTES_DUE), line=line)


CDNS_COSTS = cdns.SALES - cdns.OPERATING - cdns.DEPRECIATION  # before depreciation
CDNS_DEBT, CDNS_LIMIT = 2.5 + 0.15, 3.5  # notes plus credit drawn; debt to EBITDA limit [filed]
CDNS_PROFIT_LEFT = 0.34  # 2001-03 operating profit fell 66% [filed]
CDNS_PROFIT = {  # profit before depreciation in each test
    "profit down 66%": cdns.OPERATING * CDNS_PROFIT_LEFT + cdns.DEPRECIATION,
    # Sales fell 47% in 2007-09; costs fell 25% [filed, calc].
    "sales down 47%": cdns.SALES * 0.53 - CDNS_COSTS * 0.75,
}


def cdns_sum(test):
    interest, capex = 0.1, cdns.CAPEX_2026  # rounded interest [est], capex as in the model
    if test == "profit down 66%":
        stock_pay = 0.5  # not cash [est]
        year = (cdns.OPERATING * CDNS_PROFIT_LEFT - interest) * (1 - cdns.TAX)
        year += cdns.DEPRECIATION + stock_pay - capex
    else:  # no profit left to tax
        year = CDNS_PROFIT[test] - interest - capex
    cash, notes, drawn = 1.45, 1.5, 0.15  # Q3 cash, notes to 2029 and the drawn balance [filed]
    return Sum(cash, (year,) * 3, due=notes + drawn)  # no unused credit counted


def cdns_leverage(test):
    return CDNS_DEBT / CDNS_PROFIT[test]


SUMS = {
    "TSM, 2000-01 again": tsm_sum(),
    "ASML, 2008-09 again": asml_sum(),
    "ASML, every long-term prepayment refunded": asml_sum(refund=9.3),
    "AVGO, its own worst, all guarantees paid": avgo_sum(0.85),
    "AVGO, profit halves, all guarantees paid": avgo_sum(0.5),
    "QCOM, 2014-19 again": qcom_sum(),
    "INTC, 2020-24 again": intc_sum(),
    "INTC, net factory spending of $25B a year": intc_sum(25.0),
    "SNPS, 2008-10 again": snps_sum(),
    "CDNS, 2001-03 again": cdns_sum("profit down 66%"),
    "CDNS, 2007-09 again": cdns_sum("sales down 47%"),
}


def operating(ticker, name="Bear"):
    """Operating profit after stock pay, 2026-31. Intel's is before depreciation, because its 2026
    profit is too small to measure a fall from."""
    if ticker == "INTC":
        return [INTC_CASH_PROFIT, *(r["margin"] * r["sales"] + r["da"]
                                    for r in intc.forecast(name))]
    model, key, first = {
        "TSM": (tsm, "margin", tsm.OPERATING), "ASML": (asml, "op", asml.OPERATING_2026),
        "AVGO": (avgo, "op", AVGO_OPERATING), "QCOM": (qcom, "op", QCOM_OPERATING),
        "SNPS": (snps, "after_pay", SNPS_OPERATING), "CDNS": (cdns, "op", cdns.OPERATING),
    }[ticker]
    return [first, *(r[key] * r["sales"] for r in model.result(name)[0])]


def main():
    for name, s in SUMS.items():
        print(f"{name}: cash {s.cash:.1f}, over the slump {sum(s.yearly):+.1f}, due {s.due:.1f}, "
              f"left {s.left:.1f}, with the credit line {s.with_line:.1f}")
    for test in CDNS_PROFIT:
        print(f"CDNS, {test}: debt {cdns_leverage(test):.1f}x profit before depreciation, limit "
              f"{CDNS_LIMIT}x")
    print("\nBear's fall in operating profit")
    for ticker in ("TSM", "ASML", "AVGO", "QCOM", "INTC", "SNPS", "CDNS"):
        path = operating(ticker)
        drop, low, back = fall(path)
        print(f"{ticker}: {[round(x, 1) for x in path]}, {drop:.1%}, low {low}, 2031 {back:+.1%}")


if __name__ == "__main__":
    main()
