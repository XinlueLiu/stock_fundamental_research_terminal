"""Brookfield Asset Management (BAM) Bear, Base and Bull, December 24, 2026 (decision 302).

Run uv run python scripts/bam_dec2026.py. US$ billions and US$ per share, calendar years. EPS is
distributable earnings after stock pay. BN's Bear reads this file.
[filed] = BAM's 10-Ks for 2024 and 2025 and its Q3 2026 10-Q; [est] = assumption.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

from ordinary_bears_dec2026 import RENEWAL, Case, Company, grow

PRICE, LATEST = 50.42, 51.29
OWNER_2026 = 1.77
SHARES, STOCK_PAY = 1.6127, 0.035  # filed; after tax, a share
KEPT = 0.82  # part of fee earnings left as cash [est, Dec 13 report]
FEES_2027, BASE_GROWTH = 3.90, 0.125  # [est, Dec 13 report]
# Fee earnings grew 6.3% in 2023 and 9.6% in 2024 (2,108, 2,241, 2,456) [filed], after the rate
# rise of 2022. Bear repeats them in 2029 and 2030.
BEAR_GROWTH = (BASE_GROWTH, 0.063, 0.096, BASE_GROWTH)
# Notes renewed at 7.6% instead of 4.8%: 600 due 2030 [filed], 550 more due 2031
OLD_RATE, RENEWED = 0.048, (0, 0, 0, 0.600, 1.150)
CARRY = (0.03, 0.05, 0.15, 0.20, 0.25)  # BAM's own carried interest a share [est, Dec 13 report]
# BN's net carried interest fell from 715 (2021) to 403 (2024) and was 560 in 2025 [filed]
CARRY_FALL, CARRY_BACK = 403 / 715, 560 / 403
BN_CARRY = (0.80, 0.85, 0.90, 0.95, 1.00)  # BN's Base, US$ billions [est, Dec 13 report]
# The Dec 13 report grows the 2.01 of 2026 by 9% a year; Base and Bull pay it.
DIVIDENDS = (2.19, 2.39, 2.60, 2.84, 3.09)


def bn_carry(bear):
    """BN's net carried interest; BAM's own part moves with it."""
    if not bear:
        return list(BN_CARRY)
    low = BN_CARRY[1] * CARRY_FALL
    back = low * CARRY_BACK
    return [*BN_CARRY[:2], low, back, back * BN_CARRY[4] / BN_CARRY[3]]


def fees(bear):
    return grow(FEES_2027, BEAR_GROWTH if bear else (BASE_GROWTH,) * 4)


def cash_before_carry(bear):
    extra = [d * (RENEWAL - OLD_RATE) if bear else 0 for d in RENEWED]
    return [f * KEPT - e for f, e in zip(fees(bear), extra, strict=True)]


def path(bear):
    share = [a / b for a, b in zip(bn_carry(bear), BN_CARRY, strict=True)]
    return tuple(c / SHARES - STOCK_PAY + own * s
                 for c, own, s in zip(cash_before_carry(bear), CARRY, share, strict=True))


BEAR = path(True)
CASES = {
    # Bear pays out what it earns and no more.
    "Bear": Case(20, BEAR[-1], BEAR, dividends=BEAR),
    "Base": Case(22, 3.39, path(False), dividends=DIVIDENDS),
    "Bull": Case(22, 3.90, dividends=DIVIDENDS),
}


def stress():
    """Paid out in full, like Bear. The site's own stress rows keep Base's dividends."""
    slump = grow(OWNER_2026, ((2.40 / OWNER_2026) ** 0.2 - 1,) * 5)[1:]
    no_carry = BEAR[-1] - CARRY[-1] * bn_carry(True)[-1] / BN_CARRY[-1]
    return {
        "Weak fundraising for five years, no carried interest (the old Bear)":
            Case(20, 2.40, dividends=tuple(slump)),
        "No carried interest at all": Case(20, no_carry, dividends=tuple(
            e - own * a / b for e, own, a, b
            in zip(BEAR, CARRY, bn_carry(True), BN_CARRY, strict=True))),
    }


MODEL = Company(OWNER_2026, PRICE, LATEST, CASES, stress)
result, stress_rows = MODEL.result, MODEL.stress_rows

if __name__ == "__main__":
    MODEL.show((16, 18, 20, 22, 25))
    print("\nFee earnings, Bear", [round(f, 2) for f in fees(True)], "Base",
          [round(f, 2) for f in fees(False)])
    print("Cash before carry, Bear", [round(c, 2) for c in cash_before_carry(True)])
