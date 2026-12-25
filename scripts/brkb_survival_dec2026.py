"""Could Berkshire get through its worst downturn, 2007-09, again? December 24, 2026 (decision 306).

Run uv run python scripts/brkb_survival_dec2026.py. US$ billions. Cash sums beside the cases, not
forecasts, with no return. No new borrowing, share sales or buybacks; capital spending is not cut.
The script also measures Bear's fall. September 30, 2026 [filed] unless noted.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

import brkb_dec2026 as brkb
from mlm_dec2026 import fall
from steady_survival_dec2026 import Sum

# Falls in profit from operations, interest and dividends included [filed]
ORDINARY, WORST = 1 - 44.486 / 47.437, 1 - 7.569 / 9.639  # 2025 and 2007-09
CASH = 352.3  # cash and Treasury bills less unsettled purchases
YEAR = (33.9 * (1 - WORST) - 16.1) * 4 / 3  # nine months of cash flow and spending, to a year
DEBT, RAIL_AND_POWER_DEBT = 45.767, 85.016  # the parent does not guarantee the second
CLAIMS = 124.210 + 28.104  # every property and casualty claim not yet paid
DISASTER = 3 * 15  # three times the most it says one event could cost, before tax
CAPITAL = 333  # the insurers' own capital, end of 2025
SHARE_FALL = 0.38  # the S&P 500 in 2008 [est]

SLUMP = Sum(CASH, YEAR, 3, due=DEBT)  # all that debt is repaid at once
LEFT = {
    "Three years of 2008-09 profit": SLUMP.left,
    "The same, plus a $45B insurance disaster": SLUMP.left - DISASTER,
    "Today's cash less every debt": CASH - DEBT - RAIL_AND_POWER_DEBT - CLAIMS,
}
CAPITAL_LEFT = CAPITAL - (SHARE_FALL * brkb.STOCKS + DISASTER) * (1 - brkb.TAX)


def size(name):
    """The fall in all profit, the year of its low and the recovery by 2031."""
    rows = brkb.forecast(brkb.CASES[name])
    drop, low, back = fall([r["profit"] + r["income"] for r in rows])
    return -drop, low + 1, back  # fall() counts its first year as 2026; these rows start in 2027


def main():
    for name, left in LEFT.items():
        print(f"{name}: {left:.1f} left")
    print(f"The insurers' capital after both and a {SHARE_FALL:.0%} share fall: {CAPITAL_LEFT:.1f}")
    drop, low, back = size("Bear")
    print(f"Bear: all profit falls {drop:.1%}, low {low}, 2031 {back:+.1%}; "
          f"ordinary {ORDINARY:.1%}, worst {WORST:.1%}")


if __name__ == "__main__":
    main()
