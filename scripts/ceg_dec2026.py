"""Constellation Energy (CEG) Bear and Base, December 24, 2026 (decision 302). It has no Bull.

Run uv run python scripts/ceg_dec2026.py. US$ per share, calendar years. EPS is adjusted operating
EPS after stock pay. [filed] = Constellation's 2025 10-K and Q3 2026 10-Q, and Exelon Generation's
2013 10-K, exhibit 12.2; [est] = assumption.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

from ordinary_bears_dec2026 import RENEWAL, Case, Company, grow

PRICE, LATEST = 273.67, 279.81
OWNER_2026 = 11.77
PAYOUT = 0.145  # $1.71 a year over 11.77
TO_2028 = (12.75, 16.36)  # analysts' average less stock pay [Dec 14 report]
BASE_GROWTH = 0.09
# Exelon Generation, which owned these plants, had pre-tax profit of 3,555, 3,150 and 2,827 in
# 2009-11 [filed]. Bear takes the first fall. The second is replaced by a flat year: the nuclear tax
# credit now makes up most of a fall in power prices, and no new contract adds growth [est].
FALL = 3150 / 3555 - 1
OLD_RATE, TAX, SHARES = 0.046, 0.254, 0.354  # [filed, calc]
RENEWED = (0, 0, 0.804, 0.903, 3.296)  # notes due 2029, 2030 and 2031, added up [filed]


def path(bear):
    after = grow(TO_2028[-1], (FALL, 0, BASE_GROWTH) if bear else (BASE_GROWTH,) * 3)[1:]
    extra = [d * (RENEWAL - OLD_RATE) * (1 - TAX) / SHARES if bear else 0 for d in RENEWED]
    return tuple(e - x for e, x in zip((*TO_2028, *after), extra, strict=True))


BEAR = path(True)
CASES = {"Bear": Case(18, BEAR[-1], BEAR), "Base": Case(19.2, 21.19, path(False))}


def stress():
    """At Bear's exit; the 2031 EPS of both are those of the Dec 14 report."""
    return {
        "Political price caps (the old Bear)": Case(18, 16.71),
        "Market-priced earnings cut by a third": Case(18, 15.55),
    }


MODEL = Company(OWNER_2026, PRICE, LATEST, CASES, stress, payout=PAYOUT)
result, stress_rows = MODEL.result, MODEL.stress_rows

if __name__ == "__main__":
    MODEL.show((15, 18, 19.2, 22))
