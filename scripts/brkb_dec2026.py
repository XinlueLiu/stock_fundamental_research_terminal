"""Berkshire Hathaway (BRK-B) Bear, Base and Bull, December 24, 2026 (decision 302).

Run uv run python scripts/brkb_dec2026.py. US$ billions and US$ per class B share, calendar years.
EPS is profit from operations without the dividends of the share holdings, which are added to the
exit at $145 a share. [filed] = Berkshire's 10-Ks for 2009, 2016 and 2020 and its Q3 2026 10-Q;
[est] = assumption.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

from ordinary_bears_dec2026 import Case, Company

PRICE, LATEST = 576.17, 584.17
OWNER_2026, STAKES = 21.88, 145
STEP = 1.05 * 1.01  # Base: profit grows 5% a year, 1% fewer shares [est, Dec 14 report]
SHARES, TAX = 2.128, 0.21
# Profit from operations after tax, nine months of 2026 [filed]
SEGMENTS = {"insuring": 4.800, "investing": 8.472, "railroad": 4.664, "utilities": 3.617,
            "makers and shops": 11.711, "other": 3.770}
# Falls in an ordinary bad year [filed]: insuring 2008; railroad, average of 2016 and 2020;
# makers and shops 2020. Utilities rose in 2020.
FALLS = {"insuring": 1 - 1805 / 2184,
         "railroad": ((1 - 3569 / 4248) + (1 - 5161 / 5481)) / 2,
         "makers and shops": 1 - 8300 / 9372}
OPERATING_2026 = 23.26 - 0.11  # a share, before the holdings' dividends come off, less currency
BILLS = 352.3  # cash and Treasury bills [filed]
RATE_CUT = (2, 2, 1)  # points lower than Base in 2029-31; bills fell 2.06 to 0.36% in 2020 [FRED]


def path(bear):
    base = [OWNER_2026 * STEP**i for i in range(1, 6)]
    if not bear:
        return tuple(base)
    drop = sum(SEGMENTS[k] * f for k, f in FALLS.items()) / sum(SEGMENTS.values())
    low = (base[1] - OPERATING_2026 * STEP**2 * drop) * 1.01  # buybacks go on
    point = BILLS * 0.01 * (1 - TAX) / SHARES  # one point on the bills, a share
    after = [low * STEP**i - cut * point * 1.01 ** (i + 3) for i, cut in enumerate(RATE_CUT)]
    return (*base[:2], *after)


BEAR = path(True)
CASES = {
    "Bear": Case(17, BEAR[-1], BEAR),
    "Base": Case(19, 29.35, path(False)),
    "Bull": Case(19, 33.84),
}


def stress():
    return {
        "Slow growth for five years, no recession (the old Bear)": Case(17, 25.38),
        "Base's profit, but buyers pay less after the succession": Case(17, 29.35),
    }


MODEL = Company(OWNER_2026, PRICE, LATEST, CASES, stress, stakes=STAKES)
result, stress_rows = MODEL.result, MODEL.stress_rows

if __name__ == "__main__":
    MODEL.show((15, 17, 19, 22))
