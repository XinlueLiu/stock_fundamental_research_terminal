"""Could BAM and BN get through another 2008-09? December 24, 2026 (decision 308).

Run uv run python scripts/brook_survival_dec2026.py. US$ billions. Cash sums beside the cases, not
forecasts, with no return. Each starts from September 30, 2026 and assumes no new borrowing, no
share sales and no buybacks for three years. The script also measures each Bear's fall. [filed] =
Q3 2026 reports unless a year is given; [calc] = arithmetic; [est] = assumption.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

import bam_dec2026 as bam
import bn_dec2026 as bn
from mlm_dec2026 import fall
from steady_survival_dec2026 import Sum, slowest

SLUMP = 1.423 / 1.907  # Brookfield's operating cash flow, 2007 to 2008 [filed, 2009 report]

BAM_YEAR = (bam.CASH_2026 - 0.053 * 1.5) * SLUMP  # before carried interest
BAM_DIVIDEND = bam.DIVIDEND_2026 * bam.SHARES
# Repaid in October 0.3215; Oaktree's 2029 note was part of that. Warehouse line due June 2029.
BAM_DUE = 0.3215 + 0.372
BAM_LINES = 1.050 + 0.300  # its own, and one from BN; both undrawn
BAM_PROMISES = 8.8  # bridge loans and fund commitments, no dates given


def bam_sum(cut=False, promises=0.0):
    paid = min(BAM_YEAR, BAM_DIVIDEND) if cut else BAM_DIVIDEND
    return Sum(0.657, BAM_YEAR - paid, 3, BAM_DUE + BAM_PROMISES * promises, BAM_LINES)


# BN: earnings before carried interest, without the insurer's profit, which stays there
BN_YEAR = (5.796 - 1.94) * SLUMP
BN_DIVIDEND = bn.DIVIDEND_2026 * bn.SHARES
BN_NOTES = 0.364 + 1.1 + 0.999  # 2027, 2028 and 2029
BN_PAPER = 1.211


def bn_sum(insurer=0.0, bam_line=False, no_property=False):
    year = BN_YEAR - BN_DIVIDEND
    year -= 0.65 * SLUMP if no_property else 0
    due = BN_NOTES + BN_PAPER + insurer + (0.300 if bam_line else 0)
    return Sum(2.148, year, 3, due, 3.254)


SUMS = {
    "BAM, dividend kept": bam_sum(),
    "BAM, dividend cut to what it earns": bam_sum(cut=True),
    "BAM, dividend cut, and a tenth of the promises must be paid": bam_sum(True, 0.1),
    "BAM, dividend cut, and a quarter of the promises must be paid": bam_sum(True, 0.25),
    "BN": bn_sum(),
    "BN, and the $2.0B promised to the insurer": bn_sum(2.0),
    "BN, and also the insurer's parent debt and BAM's line": bn_sum(2.0 + 2.672, True),
    "BN, and also no cash from property": bn_sum(2.0 + 2.672, True, True),
}


def size(ticker):
    """Bear's fall from its peak, the year of its low, and the slowest yearly growth with its year.
    BAM's record is in fee earnings, BN's in EPS."""
    if ticker == "BAM":
        path = [bam.FEE_EARNINGS_2026, *bam.fee_earnings(bam.CASES["Bear"])]
    else:
        path = [bn.OWNER_2026, *(r["eps"] for r in bn.result("Bear")[0])]
    drop, low, _ = fall(path)
    return drop, low, *slowest(path)


def main():
    print(f"A year: BAM {BAM_YEAR:.2f} against a dividend of {BAM_DIVIDEND:.2f}; cut needed "
          f"{1 - BAM_YEAR / BAM_DIVIDEND:.0%} to ${BAM_YEAR / bam.SHARES:.2f}; "
          f"BN {BN_YEAR:.2f} against {BN_DIVIDEND:.2f}")
    for name, s in SUMS.items():
        print(f"{name}: cash {s.cash:.2f}, over three years {s.yearly * s.years:+.2f}, due "
              f"{s.due:.2f}, left {s.left:.2f}, with the credit lines {s.with_line:.2f}")
    for ticker in ("BAM", "BN"):
        drop, low, pace, when = size(ticker)
        shape = f"falls {-drop:.1%}, low {low}" if drop else "never falls"
        print(f"{ticker}'s Bear {shape}; slowest year {when}, {pace:+.1%}")


if __name__ == "__main__":
    main()
