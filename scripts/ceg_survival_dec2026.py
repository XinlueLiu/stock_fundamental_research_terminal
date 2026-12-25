"""Could Constellation get through 2009-11 again, to the end of 2028? December 24, 2026 (307).

Run uv run python scripts/ceg_survival_dec2026.py. US$ billions. Simple cash sums beside the cases,
not forecasts; they carry no return. They start from the balance sheet of September 30, 2026, add
the plant sales closed since, and assume no new notes, no share sales and no buybacks. Unused bank
lines are shown separately. The script also measures how far Bear's profit falls. [filed] = Q3 2026
10-Q or 2025 10-K; [mgmt] = company slide; [est] = assumption.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

import ceg_dec2026 as ceg
from mlm_dec2026 import fall
from steady_survival_dec2026 import Sum

CASH = 0.603  # [filed]
SALES = 0.860 + 5.0  # Brazos and five PJM plants, closed in October and November 2026 [filed, news]
SALES_TAX = SALES - (4.5 - 0.136)  # the plan is 4.5 after tax with Gregory's 0.136 [mgmt, calc]
OPERATING = 4.979 * 4 / 3  # nine months to a year [filed, calc]
SOLD = 0.45  # yearly cash of the sold plants: about a tenth of their price, after tax [est]
# Pre-tax profit of Exelon Generation, which owned these plants, 2009 to 2011 [filed]
ORDINARY, WORST = 1 - 3150 / 3555, 1 - 2827 / 3555
SLUMP = 1 - WORST
DIVIDEND = 0.63  # a year [filed, calc]
YEARS = 2.25
# The rest of 2026 and 2027 [filed, mgmt], then 2028 [est]
SPENDING = (5.675 - 3.461) + 4.7 + (1.7 + 1.55 + 0.6)
GROWTH = 1.725 + 0.6  # the part of 2027-28 that is new projects [mgmt, est]
RISEC = 0.715  # [filed]
SHORT_LOANS = 3.989  # with 2.092 of commercial paper [filed]
NOTES = 0.666 + 0.828 + 1.200  # due 2027-28: December 2025 table and the notes sold since [filed]
PROJECTS = 0.30  # yearly repayments inside Calpine's project loans [est]
LINES = 4.787 + 2.092 + 1.100  # bank line, freed as paper is repaid; receivables line [filed]
JUNK = 3.649  # extra collateral after a three-step cut [filed]
JUMP = 1.491 + 0.351  # cash collateral paid out in 2022-23, its worst two years [filed]
LETTERS = 3.139  # letters of credit under bank lines that are mostly not committed [filed]
LIMIT = 3.5  # debt to EBITDA in the 2022 credit agreement [filed]; today's is not verified
DEBT = 19.524 + 3.989  # [filed]


def total(junk=False, jump=False, letters=False, spend_less=False, receivables=True):
    year = (OPERATING - SOLD) * SLUMP - DIVIDEND
    due = SHORT_LOANS + NOTES + PROJECTS + SPENDING + RISEC + SALES_TAX
    due += JUNK * junk + JUMP * jump + LETTERS * letters - (GROWTH + RISEC) * spend_less
    # Lenders may stop the receivables line when it ends in December 2027.
    return Sum(CASH + SALES, year, YEARS, due, LINES - (0 if receivables else 1.1))


SUMS = {
    "2009-11 again": total(),
    "and the receivables line ends": total(receivables=False),
    "and power prices jump (collateral as in 2022-23)": total(jump=True),
    "and banks withdraw uncommitted letters of credit": total(letters=True),
    "and a cut to junk": total(junk=True),
    "and a cut to junk, new projects stopped": total(junk=True, spend_less=True),
    "and junk, jump and letters together, projects stopped": total(
        junk=True, jump=True, letters=True, spend_less=True),
}


def leverage():
    """Debt to EBITDA at the end of 2028 in the plain slump, against the limit of the old line."""
    s = total()
    base = ceg.forecast(ceg.CASES["Base"]).rows[1]
    ebitda = base["ebitda"] - base["pretax"] * (1 - SLUMP)
    debt = DEBT - SHORT_LOANS - NOTES - PROJECTS + max(0, -s.left)
    return debt, ebitda, debt / ebitda


def size():
    """Bear's fall in profit before tax, the year of its low, and 2031 against the low."""
    return fall([r["pretax"] for r in ceg.forecast(ceg.CASES["Bear"]).rows])


def main():
    for name, s in SUMS.items():
        print(f"{name}: cash {s.cash:.2f}, slump {s.yearly * s.years:+.2f}, due {s.due:.2f}, "
              f"left {s.left:.2f}, with bank lines {s.with_line:.2f}")
    debt, ebitda, ratio = leverage()
    print(f"Debt {debt:.1f}, EBITDA {ebitda:.1f}, {ratio:.2f}x against {LIMIT}x in 2022")
    print("Bear: {:.1%}, low {}, 2031 against it {:+.1%}".format(*size()))


if __name__ == "__main__":
    main()
