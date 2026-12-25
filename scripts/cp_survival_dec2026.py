"""Could CPKC get through its worst downturn, 2007-09, again? December 24, 2026 (decision 305).

Run uv run python scripts/cp_survival_dec2026.py. C$ millions. A cash sum beside the cases, not a
forecast, with no return. Profit falls by the worst filed amount at once and stays there for
2027-29. No new notes, share sales or buybacks; capital spending is not cut. The script also
measures Bear's fall. [filed] = company filing; [calc] = arithmetic; [est] = assumption.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

import cp_dec2026 as cp
from mlm_dec2026 import fall
from steady_survival_dec2026 import Sum

WORST, ORDINARY = 1 - 900 / 1161, 1 - 730 / 844  # 2007-09 and 2002-03 [filed]
RATE = 2179 / 1535  # C$ per US$, September 30 [filed]
CASH = 399 + 1800 + 700  # September 30, October notes, November bank loan [filed]
# Debt within a year of September 30, with 2,179 of commercial paper; the bank loan, due mid-2027;
# the rest of 2027, 2028 and 2029 [filed]
DUE = 3613 + 700 + 7 + 1893 + 990 + 600 * RATE
LINE = 2200 * RATE  # unused; half ends in June 2028 and half in June 2031 [filed]
DIVIDEND = 0.268 * 4 * 870.8  # today's rate and shares [filed]
LIMIT = 4.0  # funded net debt to EBITDA, November bank loan [filed]
OPERATING = cp.start()["operating"]


def year(drop=WORST, dividend=True):
    profit = (OPERATING * (1 - drop) - cp.INTEREST) * (1 - cp.TAX)  # the pension credit is no cash
    # Half of the model's 280 of deferred tax [est], and its 200 of other cash costs.
    return profit + cp.DEPRECIATION + 140 - 200 - cp.CAPEX_2026 - (DIVIDEND if dividend else 0)


SUMS = {
    "Dividend kept": Sum(CASH, year(), 3, DUE, LINE),
    "Dividend paused": Sum(CASH, year(dividend=False), 3, DUE, LINE),
}


def leverage(drop=WORST):
    """Net debt to EBITDA if 2026 profit fell by `drop` at once."""
    return cp.NET_DEBT / (OPERATING * (1 - drop) + cp.DEPRECIATION + cp.EXTRA_EBITDA)


def limit_reached():
    """The fall in 2026 profit that takes net debt to the bank loan's limit."""
    return 1 - (cp.NET_DEBT / LIMIT - cp.DEPRECIATION - cp.EXTRA_EBITDA) / OPERATING


def size(case):
    """The fall in profit, the year of its low and the recovery by 2031."""
    return fall([row["operating"] for row in cp.forecast(case).rows])


def main():
    for name, s in SUMS.items():
        print(f"{name}: cash {s.cash:,.0f}, over the slump {s.yearly * s.years:+,.0f}, due "
              f"{s.due:,.0f}, left {s.left:,.0f}, with the credit line {s.with_line:,.0f}")
    print(f"Net debt to EBITDA {leverage():.2f}x against {LIMIT:.2f}x; the limit is reached when "
          f"profit falls {limit_reached():.1%}")
    print(f"\nProfit falls: ordinary {ORDINARY:.1%}, worst {WORST:.1%}")
    for name, case in (("Bear", cp.CASES["Bear"]), ("Every line as in 2009", cp.FULL_2009)):
        drop, low, back = size(case)
        print(f"{name}: falls {-drop:.1%}, low {low}, 2031 {back:+.1%}")


if __name__ == "__main__":
    main()
