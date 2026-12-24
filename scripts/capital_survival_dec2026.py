"""Could BAM, BN, CEG, BRK-B and SAFRY get through their own worst downturn? December 24, 2026.

Run uv run python scripts/capital_survival_dec2026.py. US$ billions, Safran in euros. These are
simple cash sums beside the cases (decision 302), not forecasts, and they carry no return. Each
starts from the balance sheet of September 30, 2026 (Safran: June 30) and assumes no new borrowing,
no share sales and no buybacks. Dividends are kept unless the name says so, and unused credit lines
are shown separately. The script also measures how far each Bear's profit falls.

[filed] = the Q3 2026 report unless a year is given; Safran's is its half-year report, carried from
the Dec 13 report. Nine-month figures scaled to a year are [calc]; the rest is [est].
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

import bam_dec2026 as bam
import bn_dec2026 as bn
import brkb_dec2026 as brkb
import ceg_dec2026 as ceg
import safry_dec2026 as safry
from mlm_dec2026 import fall
from steady_survival_dec2026 import Sum, slowest

TO_YEAR = 4 / 3  # nine months to a year
# Brookfield's operating cash flow, 2007 to 2008 [filed, 2009 report]; BAM was part of it
BROOKFIELD_2008 = 1.423 / 1.907

BAM_CASH_2026 = 2.912  # distributable earnings [est]
BAM_DIVIDEND = 2.01 * bam.SHARES
BAM_COMMITMENTS = 8.8  # bridge loans and fund commitments [filed]; no dates given, not counted


def bam_sum(cut=False):
    year = BAM_CASH_2026 * BROOKFIELD_2008
    paid = year if cut else BAM_DIVIDEND
    # Cash; Oaktree's notes, all counted as due although 0.32 was repaid in October; its own line
    # of 1.05 and one of 0.30 from BN, both unused [filed]. BAM's first own notes fall due in 2030.
    return Sum(0.657, year - paid, 3, due=0.845, line=1.050 + 0.300)


def bam_dividend_cut():
    return 1 - BAM_CASH_2026 * BROOKFIELD_2008 / BAM_DIVIDEND


def bn_sum(promise=False, insurer=False):
    kept_by_insurer = 1.95  # insurance profit in 2026 [est]; counted as staying in the insurer
    dividends = 0.66  # $0.28 on 2.352 billion shares [filed, est]
    year = (5.80 - kept_by_insurer) * BROOKFIELD_2008 - dividends  # before carried interest [est]
    notes = 0.364 + 1.059 + bn.DUE_2029 + bn.PAPER  # to March 2029, and commercial paper [filed]
    due = notes + (2.0 if promise else 0)  # BN's promise of fresh capital to the insurer [filed]
    due += 2.672 if insurer else 0  # debt of the insurer's parent [filed]
    return Sum(2.148, year, 3, due, line=3.254)  # line to June 2031 [filed]


def ceg_sum(junk=False):
    operating = 4.979 * TO_YEAR  # cash from operations [filed]
    dividends = 0.61
    # The 2009-11 fall in Exelon Generation's profit, 20.5% [filed, 2013 10-K]
    year = operating * 2827 / 3555 - dividends
    spending = 5.7 / 4 + 4.7 * 2  # plan for 2026 and 2027 [filed]; 2028 as 2027 [est]
    short_loans = 3.989  # with 2.092 of commercial paper [filed]
    notes = 0.666 + 0.828 + 1.200  # to the end of 2028 [filed]
    collateral = 3.649 if junk else 0  # asked for after a cut to junk [filed]
    # The line stands behind the commercial paper, so repaying the paper frees it.
    return Sum(0.603, year, 2.25, short_loans + notes + spending + collateral, line=4.787 + 2.092)


def brkb_sum():
    operating, spending = 33.9 * TO_YEAR, 16.1 * TO_YEAR  # [filed]
    year = operating * 7.569 / 9.639 - spending  # profit from operations, 2008-09 [filed]
    # All debt outside the railroad and the utilities, as if due at once [filed]
    return Sum(brkb.BILLS, year, 3, due=45.767)


SAFRY_FALL_2020 = 0.56  # operating profit, 55.9% in a copy of its 2020 report


def safry_sum(no_free_cash=False):
    free, dividends = 4.8, 1.53  # guidance and dividends paid in 2027 [Dec 13 report]
    year = (0 if no_free_cash else free * (1 - SAFRY_FALL_2020)) - dividends
    within_a_year, theon = 2.239, 3.65  # debt; agreed purchase [filed, mgmt]
    return Sum(6.507, year, 2, due=within_a_year + theon)  # credit line not found


SUMS = {
    "BAM, 2008 for three years, dividend kept": bam_sum(),
    "BAM, 2008 for three years, dividend cut to what it earns": bam_sum(cut=True),
    "BN, 2008 for three years": bn_sum(),
    "BN, and the $2.0B promised to the insurer": bn_sum(promise=True),
    "BN, and the insurer's own parent debt": bn_sum(promise=True, insurer=True),
    "CEG, 2009-11 to the end of 2028": ceg_sum(),
    "CEG, and a cut to junk": ceg_sum(junk=True),
    "BRK-B, 2008-09 for three years": brkb_sum(),
    "SAFRY, 2020 for two years": safry_sum(),
    "SAFRY, no free cash for two years": safry_sum(no_free_cash=True),
}


def profit(ticker):
    """The measure each filed record uses, 2026-31 or 2027-31, Bear."""
    model = {"BN": bn, "CEG": ceg, "BRK-B": brkb}.get(ticker)
    if ticker == "BAM":
        return bam.fees(True), 2027
    if ticker == "SAFRY":
        return safry.operating(True), 2027
    return [model.OWNER_2026, *model.BEAR], 2026


def size(ticker):
    """Bear's fall from its peak, the year of its low, the recovery after it, and the slowest
    yearly growth with its year."""
    path, first = profit(ticker)
    drop, low, back = fall(path)
    pace, when = slowest(path)
    return drop, low + first - 2026, back, pace, when + first - 2026


def main():
    for name, s in SUMS.items():
        print(f"{name}: cash {s.cash:.2f}, over the slump {s.yearly * s.years:+.2f}, due "
              f"{s.due:.2f}, left {s.left:.2f}, with the credit line {s.with_line:.2f}")
    print(f"BAM: dividend cut needed {bam_dividend_cut():.0%}; not counted: "
          f"{BAM_COMMITMENTS} of commitments")
    print("\nBear's profit (BAM: fee earnings; SAFRY: operating profit; the rest: EPS)")
    for ticker in ("BAM", "BN", "CEG", "BRK-B", "SAFRY"):
        drop, low, back, pace, when = size(ticker)
        shape = f"falls {-drop:.1%}, low {low}, 2031 {back:+.1%}" if drop else "never falls"
        print(f"{ticker}: {shape}; slowest year {when}, {pace:+.1%}")


if __name__ == "__main__":
    main()
