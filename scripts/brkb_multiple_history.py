"""What buyers have paid for Berkshire's operating businesses, its investments counted at market.

Run uv run python scripts/brkb_multiple_history.py. US$ billions. The multiple is the price less the
investments, over the profit of the railroad, utilities and shops plus a normal insurance year. The
December 24, 2026 report compares it with today's 19.3x (decision 306). Balance sheets, profit and
shares [filed]; normal underwriting [est]; prices are the closes in the terminal's price table.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

from brkb_dec2026 import BONDS, DEBT, HELD, POWER, RAIL, SHARES, SHOPS, STOCKS, TAX

# price, class B equivalent shares, cash and bills, bonds, stocks, their cost, Kraft Heinz and
# Occidental common shares, parent debt, railroad + utilities + shops, normal underwriting
DATES = {
    "end of 2020": (231.87, 2.316, 135.0, 20.4, 281.2, 108.6, 11.3, 22.7,
                    5.161 + 3.091 + 8.300, 3.0),
    "end of 2025": (502.65, 2.157, 369.0, 17.8, 297.8, 85.4, 7.897 + 10.894, 22.7,
                    5.476 + 3.979 + 13.647, 3.7),
    "September 30, 2026": (497.95, SHARES, 352.3, BONDS, STOCKS, 108.5, HELD, DEBT,
                           RAIL + POWER + SHOPS, 3.7),
}


def multiple(price, shares, cash, bonds, stocks, cost, held, debt, profit, insuring):
    investments = cash + bonds + stocks - TAX * (stocks - cost) + held - debt
    return (price * shares - investments) / (profit + insuring)


if __name__ == "__main__":
    for day, row in DATES.items():
        print(f"{day}: {multiple(*row):.1f}x")
