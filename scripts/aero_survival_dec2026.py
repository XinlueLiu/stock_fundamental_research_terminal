"""Could GE Aerospace and Safran get through another 2020? December 24, 2026 (decision 304).

Run uv run python scripts/aero_survival_dec2026.py. GE in US$ billions, Safran in euros. These are
simple cash sums beside the cases, not forecasts, and they carry no return. Both repeat 2020 on
today's company for two years, with no new borrowing, share sales or buybacks. Unused credit lines
are shown separately. The script also measures how far each Bear's profit falls. [filed] = company
filing; [mgmt] = said by management; [est] = assumption.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

import ge_dec2026 as ge
import safry_dec2026 as safry
from mlm_dec2026 import fall
from steady_survival_dec2026 import Sum

# GE Aviation's segment profit, 2019 to 2021 [filed]
AVIATION = (6.812, 1.229, 2.882)
GE_OPERATING = 10.95  # 2026 [mgmt, est]
GE_DIVIDEND = 1.95  # a year at today's rate [filed]


def ge_sum(dividend=True, cpp=True, insurance=0.0):
    interest = ge.INTEREST + ((ge.CPP_PRICE - ge.CPP_CASH) * 0.055 if cpp else 0)
    # Capital spending is taken as equal to depreciation.
    made = [(GE_OPERATING * p / AVIATION[0] - interest) * (1 - 0.17) for p in AVIATION[1:]]
    cash = 8.764 + 1.500  # cash and time deposits, September 30 [filed]
    due = 2.335 + 1.693 + 0.480  # short-term debt, 2027 and 2028 notes [filed]
    due += 1.658 - 0.732 - 0.344  # Polish bank losses less money already there [filed]
    due += insurance * 2 + (ge.CPP_CASH if cpp else 0)
    paid = GE_DIVIDEND if dividend else 0
    return Sum(cash, sum(made) / 2 - paid, 2, due, line=3.0)  # the line has a debt limit [filed]


SAFRAN_OPERATING = 6.45  # 2026 [mgmt, est]
# 2020: operating profit fell 55.9% to 1,686M [filed]; free cash flow of 1,073M plus the 8M that
# working capital took [calc from filed]
SAFRAN_FALL, SAFRAN_CASH = 0.559, 1.081 / 1.686
CUSTOMERS_LEFT = 0.982 / 10.923  # customers' advances and prepayments used up in 2020 [filed]
CUSTOMERS = 20.960  # the same money at June 30, 2026 [filed]
HEDGE_DEPOSITS, HEDGE_PEAK = 0.400, 4.235  # tied to bank hedge agreements, now and 2022 [filed]
SOLD_BILLS = 0.521 / 1.1394  # Safran's half; back on its books if the banks stop [filed]
SAFRAN_DIVIDEND = 1.53  # a year [est]


def safran_sum(dividend=True, hedge_deposits=HEDGE_DEPOSITS):
    made = SAFRAN_OPERATING * (1 - SAFRAN_FALL) * SAFRAN_CASH
    due = 2.239 + safry.THEON_PRICE + safry.TRIUMPH_PRICE  # debt within a year; deals [filed, mgmt]
    due += CUSTOMERS * CUSTOMERS_LEFT + SOLD_BILLS + hedge_deposits
    # Falling stock brought in as much as customers took in 2020; it is not counted here.
    paid = SAFRAN_DIVIDEND if dividend else 0
    return Sum(6.507, made - paid, 2, due, line=2.0)  # line to May 2029 [filed]


SUMS = {
    "GE, 2020-21 again": ge_sum(),
    "GE, and the dividend is paused": ge_sum(dividend=False),
    "GE, dividend paused, insurance needs $2B a year": ge_sum(dividend=False, insurance=2.0),
    "GE, without CPP": ge_sum(cpp=False),
    "SAFRY, 2020 for two years": safran_sum(),
    "SAFRY, and the dividend is paused": safran_sum(dividend=False),
    "SAFRY, dividend paused, hedge deposits as in 2022": safran_sum(
        dividend=False, hedge_deposits=HEDGE_PEAK),
}


def size(model):
    """Bear's fall in profit of all businesses, the year of its low and the recovery by 2031."""
    return fall([row["segments"] for row in model.forecast(model.CASES["Bear"]).rows])


def main():
    for name, s in SUMS.items():
        print(f"{name}: cash {s.cash:.2f}, over the slump {s.yearly * s.years:+.2f}, due "
              f"{s.due:.2f}, left {s.left:.2f}, with the credit line {s.with_line:.2f}")
    print("\nProfit of all businesses, Bear")
    for name, model in (("GE", ge), ("SAFRY", safry)):
        drop, low, back = size(model)
        print(f"{name}: falls {-drop:.1%}, low {low}, 2031 {back:+.1%}")


if __name__ == "__main__":
    main()
