"""Brookfield Asset Management (BAM) Bear, Base and Bull, December 24, 2026 (decision 308).

Run uv run python scripts/bam_dec2026.py. US$ billions and US$ a share, calendar years. Fees are
built from fee-earning capital by strategy. EPS is distributable earnings after stock pay, with
carried interest (BAM's share of its funds' gains). bn_dec2026.py reads this file, so change BAM
first. The stories, reasons and sources are in BAM-Phases-1-4-Dec24-2026-r2.md
(companies/phase_research, Group 3). [filed] = 10-Ks for 2024 and 2025 and the Q3 2026 10-Q; [mgmt]
= said by management; [est] = assumption.
"""

import sys
from dataclasses import dataclass, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

from ordinary_bears_dec2026 import RENEWAL, grow, outcome

YEARS = range(2027, 2032)
PRICE, LATEST, NEWEST = 50.42, 51.29, 52.35  # closes of December 18, 22 and 24, 2026
CLOSES = (PRICE, LATEST, NEWEST)
SHARES = 1.6127  # [filed]; flat, buybacks offset stock pay
REVENUE_2026, FEE_EARNINGS_2026, CASH_2026 = 6.378, 3.324, 2.937  # nine months filed, Q4 [est]
STOCK_PAY = 0.042  # a share: 0.051 added back in nine months [filed, calc]
OWNER_2026 = CASH_2026 / SHARES - STOCK_PAY
DIVIDEND_2026 = 2.01  # a share [filed]

INSURER = 150.0
CAPITAL = dict(infrastructure=112.893, energy=70.676, private_equity=52.615, real_estate=104.202,
               credit=341.414 - INSURER, insurer=INSURER)  # September 30, 2026 [filed]
INSURER_RATE = 0.0025  # [mgmt]
Q3_FEES = dict(infrastructure=0.356, energy=0.213, private_equity=0.143, real_estate=0.265,
               credit=0.647 - INSURER * INSURER_RATE / 4)  # [filed]
RATES = {k: 4 * fee / CAPITAL[k] for k, fee in Q3_FEES.items()} | {"insurer": INSURER_RATE}
MARGIN_2026 = 0.864 / 1.624  # Q3 fee earnings over fee revenue [filed]

OTHER = -0.26  # investment income less interest: Q3 x 4 [filed, calc]
BORROWING = 0.059  # average rate on BN's asset management debt [filed]
TAX = 0.135
ONCE = 0.05  # Oaktree contingent payments a year [filed, est]
# Fee earnings grew 6.3% in 2023 and 9.6% in 2024, after the 2022 rate rise [filed]
BEAR_GROWTH = (0.063, 0.096)
# BN's carried interest: 0.715 in 2021, 0.403 in 2024, 0.560 in 2025 [filed]
CARRY_SHARE = (1, 1, 403 / 715, 560 / 715, 560 / 715)
OLD_RATE, RENEWED = 0.048, (0, 0, 0, 0.600, 1.150)  # notes due 2030 and 2031 [filed]


@dataclass(frozen=True)
class Case:
    growth: dict  # fee-earning capital, a year
    margin: float  # added to the margin each year
    deal_fees: float  # extra by 2031, building evenly
    carry: tuple
    exit: float
    bear: bool = False
    # Stress tests and checks. None is used in a case.
    pace: float | None = None  # fee earnings grow at this rate instead
    rate_cut: float = 0.0  # fee rates, lower by this much in 2031
    stalled: tuple = ()  # strategies with no growth after 2028
    slump: float = 0.0  # fall in fee earnings in 2029; half comes back by 2031
    stock_pay: float = STOCK_PAY
    carry_exit: float | None = None


BASE = Case(
    dict(infrastructure=0.11, energy=0.10, private_equity=0.09, real_estate=0.06, credit=0.11,
         insurer=0.09),
    0.0075, 0.10, (0.08, 0.12, 0.30, 0.50, 0.70), 22,
)
CASES = {
    "Bear": replace(BASE, exit=20, bear=True),
    "Base": BASE,
    "Bull": Case(
        dict(infrastructure=0.12, energy=0.11, private_equity=0.10, real_estate=0.07, credit=0.125,
             insurer=0.14),
        0.012, 0.20, (0.12, 0.20, 0.55, 0.90, 1.30), 25,
    ),
}


def capital(case):
    """Fee-earning capital at year ends, 2026-31; the last quarter of 2026 keeps the pace."""
    lines = {}
    for name, start in CAPITAL.items():
        rate = case.growth[name]
        rates = [0 if name in case.stalled and y > 2028 else rate for y in YEARS]
        lines[name] = grow(start * (1 + rate) ** 0.25, rates)
    return lines


def fees(case):
    held = capital(case)
    line = []
    for i in range(1, 6):
        earned = sum(RATES[k] * (v[i - 1] + v[i]) / 2 for k, v in held.items())
        line.append(earned * (1 - case.rate_cut * i / 5) + case.deal_fees * i / 5)
    return line


def fee_earnings(case):
    if case.pace is not None:
        return grow(FEE_EARNINGS_2026 * (1 + case.pace), (case.pace,) * 4)
    line = [f * (MARGIN_2026 + case.margin * i) for i, f in enumerate(fees(case), 1)]
    if case.bear:
        last = line[4] / line[3]
        line = grow(line[0], (line[1] / line[0] - 1, *BEAR_GROWTH, last - 1))
    if case.slump:
        line[2:] = [line[1] * (1 - case.slump * back) for back in (1, 0.75, 0.5)]
    return line


def carried(case):
    shares = CARRY_SHARE if case.bear else (1,) * 5
    return [c * s for c, s in zip(case.carry, shares, strict=True)]


def forecast(case):
    earnings, carry = fee_earnings(case), carried(case)
    borrowed, dividend, rows = 0.0, DIVIDEND_2026, []
    for i, year in enumerate(YEARS):
        hard = case.bear and year >= 2029
        rate = RENEWAL if hard else BORROWING
        interest = borrowed * rate + (RENEWED[i] * (RENEWAL - OLD_RATE) if case.bear else 0)
        before = (earnings[i] + OTHER - interest) * (1 - TAX)  # cash earnings before carry
        pay = case.stock_pay * earnings[i] / FEE_EARNINGS_2026
        eps = (before + carry[i] * (1 - TAX)) / SHARES - pay
        dividend = max(dividend * (1 if hard else 1.05), 0.95 * eps)
        borrowed = max(0, borrowed + (dividend - eps) * SHARES + ONCE)
        rows.append(dict(year=year, fee_earnings=earnings[i], before_carry=before,
                         carry=carry[i] * (1 - TAX), eps=eps, dividend=dividend,
                         payout=dividend / eps, borrowed=borrowed))
    return rows


def run(case, price, multiple=None):
    rows = forecast(case)
    last = rows[-1]
    worth = (multiple or case.exit) * last["eps"]
    if case.carry_exit is not None:
        share = last["carry"] / SHARES
        worth = case.exit * (last["eps"] - share) + case.carry_exit * share
    return rows, *outcome([r["dividend"] for r in rows], worth, price)


def result(name, price=PRICE):
    """The yearly rows, the return a year and the price for 15% a year."""
    return run(CASES[name], price)


def stress():
    """Changes to Base, except where the label says Bear; none is a case."""
    none = (0,) * 5
    return {
        "No carried interest": replace(BASE, carry=none),
        "Weak fundraising: fee earnings +5% a year, no carry": replace(
            BASE, pace=0.05, carry=none, exit=18),
        "Money for AI and power stops after 2028": replace(
            BASE, stalled=("infrastructure", "energy"), exit=20),
        "Fee rates 10% lower by 2031": replace(BASE, rate_cut=0.10, exit=20),
        "A 2008-size fall: fee earnings down 25% in 2029": replace(
            BASE, slump=0.25, carry=(0.08, 0.12, 0, 0, 0.35), exit=18),
    }


def checks():
    slow = dict.fromkeys(CAPITAL, 0.057) | {"insurer": BASE.growth["insurer"]}
    return {
        "Recent pace goes on: fee earnings +15% a year": replace(BASE, pace=0.15),
        "Record pace of 2022-25: fee earnings +12.4% a year": replace(BASE, pace=0.124),
        "Capital outside the insurer keeps last year's 5.7% a year": replace(BASE, growth=slow),
        "Carry valued at 10x instead of 22x": replace(BASE, carry_exit=10),
        "Stock pay as in the cash flow statement": replace(BASE, stock_pay=0.098),
        "Base at 25x": replace(BASE, exit=25),
    }


if __name__ == "__main__":
    print(f"2026: EPS {OWNER_2026:.2f}, fee earnings {FEE_EARNINGS_2026}")
    print("Fee rates", {k: f"{v:.2%}" for k, v in RATES.items()})
    for name, case in CASES.items():
        rows, *_ = result(name)
        returns = [f"{result(name, p)[1]:.1%}" for p in CLOSES]
        print(f"\n{name} {case.exit}x: returns {returns}, 15% price {result(name)[2]:.1f}")
        for key in rows[0]:
            print(f"  {key}:", " ".join(f"{r[key]:.3f}" for r in rows))
        held = capital(case)
        print("  fee capital", [round(sum(v[i] for v in held.values())) for i in range(6)],
              "fees", [round(f, 2) for f in fees(case)])
        growth = [b["eps"] / a["eps"] - 1 for a, b in zip(rows, rows[1:], strict=False)]
        print("  EPS growth", " ".join(f"{g:.1%}" for g in growth))
        print("  exits", {x: " / ".join(f"{run(case, p, x)[1]:.1%}" for p in CLOSES)
                          for x in (16, 18, 20, 22, 25)})
    for title, group in (("Stress tests", stress()), ("Checks", checks())):
        print(f"\n{title}")
        for label, case in group.items():
            rows, rate, entry = run(case, NEWEST)
            print(f"  {label}, {case.exit}x: EPS {rows[-1]['eps']:.2f}, {rate:.1%}, ${entry:.0f}")
