"""Safran (SAFRY) Bear, Base and Bull, December 24, 2026 (decision 302).

Run uv run python scripts/safry_dec2026.py. Euros in billions, then US$ per ADR (a quarter of a
share, at $1.0884 a euro). EPS leaves out the French surtax. Safran's site could not be read, so
Bear is sized on General Electric's engine business, its equal partner in the CFM56 engine.
[filed] = GE's annual reports for 2003 and 2010; [est] = assumption.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

from ordinary_bears_dec2026 import Case, Company, grow

PRICE, LATEST = 83.63, 87.03
FX = 1.0884 / 4
OWNER_2026 = 2.93868  # 10.80 euros
PAYOUT = 0.40
OPERATING = (7.42, 8.24)  # 2027 and 2028, analysts' average [Dec 13 report]
BASE_GROWTH = (0.09, 0.08, 0.08)
# GE's engine profit fell from 2,147 to 2,060 in 2002 and from 3,923 to 3,304 in 2010, and was
# 2,148 in 2003 [filed]. Bear takes the average fall, then the 2003 recovery.
FALL = ((1 - 2060 / 2147) + (1 - 3304 / 3923)) / 2
BEAR_GROWTH = (-FALL, 2148 / 2060 - 1, BASE_GROWTH[-1])
AFTER_TAX = 0.694  # profit for shareholders from each euro of operating profit [filed, H1 2026]
THEON = (0, 0.10, 0.14, 0.18, 0.23)  # after tax and lost interest [est, Dec 13 report]
SHARES = (0.4107, *(0.4073,) * 4)


def operating(bear):
    return [OPERATING[0], *grow(OPERATING[1], BEAR_GROWTH if bear else BASE_GROWTH)]


def path(bear):
    return tuple((o * AFTER_TAX + t) / s * FX
                 for o, t, s in zip(operating(bear), THEON, SHARES, strict=True))


BEAR = path(True)
CASES = {
    "Bear": Case(20, BEAR[-1], BEAR),
    "Base": Case(25, 5.00664, path(False)),
    "Bull": Case(25, 5.455605),
}


def stress():
    """At Bear's exit; the 2031 EPS of both are those of the Dec 13 report."""
    return {
        "Parts growth slows for good (the old Bear)": Case(20, 4.497813),
        "Management's 2028 target is met, not beaten": Case(20, 4.078779),
    }


MODEL = Company(OWNER_2026, PRICE, LATEST, CASES, stress, payout=PAYOUT)
result, stress_rows = MODEL.result, MODEL.stress_rows

if __name__ == "__main__":
    MODEL.show((17, 20, 23, 25))
    print("\nOperating profit, Bear", [round(o, 2) for o in operating(True)], "Base",
          [round(o, 2) for o in operating(False)])
