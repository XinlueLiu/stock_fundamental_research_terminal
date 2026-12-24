"""Brookfield Corporation (BN) Bear, Base and Bull, December 24, 2026 (decision 302).

Run uv run python scripts/bn_dec2026.py. US$ billions and US$ per share, calendar years. EPS is
distributable earnings after stock pay, with carried interest. BAM's line comes from bam_dec2026.
[filed] = Brookfield's annual reports for 2022 to 2025 and its Q3 2026 report; [est] = assumption.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

import bam_dec2026 as bam
from ordinary_bears_dec2026 import RENEWAL, Case, Company, grow

PRICE, LATEST = 41.35, 41.69
OWNER_2026 = 2.72
PAYOUT = 0.103  # $0.28 a year [filed] over 2.72
SHARES = (2.372, 2.356, 2.339, 2.323, 2.307)  # [est, Dec 13 report]
STOCK_PAY = 0.05  # after tax, a share [est]
BAM_LINE = grow(2.24, (0.125,) * 4)  # BN's share of BAM's cash earnings, Base
DIRECT = grow(0.85, (-0.05,) * 4)
INSURANCE_2027 = 2.18
# Insurance profit rose in every year of the last rate rise (388, 740, 1,350, 1,671 in 2022-25)
# [filed], so 5% in 2029 is a cautious estimate, not a repeat [est]
INSURANCE_GROWTH = {False: (0.12,) * 4, True: (0.12, 0.05, 0.12, 0.12)}
OPERATING = 1.60
OPERATING_FALL = 1462 / 1534  # 2022 to 2023 [filed]; 2024 was back above
CORPORATE = grow(0.85, (0.03,) * 4)
# Notes due 2029, 2030 and 2031, and commercial paper, renewed at 7.6% instead of 4.8% [filed, est]
OLD_RATE, DUE_2029, PAPER, DUE_2030, DUE_2031 = 0.048, 0.999, 1.211, 0.750, 0.500


def insurance(bear):
    return grow(INSURANCE_2027, INSURANCE_GROWTH[bear])


def lines(bear, insured=None):
    share = [a / b for a, b in zip(bam.cash_before_carry(bear), bam.cash_before_carry(False),
                                   strict=True)]
    first = DUE_2029 + PAPER
    due = (0, 0, first, first + DUE_2030, first + DUE_2030 + DUE_2031) if bear else (0,) * 5
    return {
        "BAM": [x * s for x, s in zip(BAM_LINE, share, strict=True)],
        "Direct investments": DIRECT,
        "Insurance": insured or insurance(bear),
        "Operating businesses": [OPERATING * (OPERATING_FALL if bear and i == 2 else 1)
                                 for i in range(5)],
        "Corporate costs": [-x for x in CORPORATE],
        "Dearer debt": [-d * (RENEWAL - OLD_RATE) for d in due],
        "Carried interest": bam.bn_carry(bear),
    }


def path(bear, insured=None):
    totals = [sum(year) for year in zip(*lines(bear, insured).values(), strict=True)]
    return tuple(t / s - STOCK_PAY for t, s in zip(totals, SHARES, strict=True))


BEAR = path(True)
CASES = {
    "Bear": Case(14, BEAR[-1], BEAR),
    "Base": Case(15.3, 4.00, path(False)),
    "Bull": Case(15.3, 4.74),
}


def stress():
    """At Bear's exit. Credit losses halve insurance profit in 2029 and it stays there."""
    before = insurance(True)[:2]
    halved = path(True, [*before, *(before[-1] / 2,) * 3])
    return {
        "Credit losses halve insurance profit from 2029": Case(14, halved[-1]),
        "Credit and rates bite for five years (the old Bear)": Case(14, 3.00),
    }


MODEL = Company(OWNER_2026, PRICE, LATEST, CASES, stress, payout=PAYOUT)
result, stress_rows = MODEL.result, MODEL.stress_rows

if __name__ == "__main__":
    MODEL.show((12, 14, 15.3, 17))
    for bear in (True, False):
        print("\nBear" if bear else "\nBase")
        for name, line in lines(bear).items():
            print(f"  {name}:", " ".join(f"{x:.2f}" for x in line))
