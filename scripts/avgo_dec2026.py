"""Broadcom Bear, Base and Bull on the hyperscalers' spending paths, December 24, 2026.

Run uv run python scripts/avgo_dec2026.py. US$ billions and US$ per share, fiscal years to
about November 1. AI sales are a share of the four hyperscalers' yearly spending. Some buyers
are AI labs outside the four, so the share is a yardstick, not a claim about who pays.
Owner profit counts stock pay as a cost and leaves out acquisition amortization.
"""

import sys
from dataclasses import dataclass, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

from hyperscalers_dec2026 import OLD_BEAR_SPENDING
from tsm_dec2026 import big4_spending

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 391.05, 388.94  # Dec 18 and Dec 22, 2026 closes
OWNER_2026 = 10.75  # companies/AVGO/scenarios.yaml
# FY2026 filed: sales 106.5 = AI 58.2, other chips 16.7 and software 31.6.
AI, CHIPS, SOFTWARE, STOCK_PAY, SHARES = 58.2, 16.7, 31.634, 8.328, 4.883
NET_DEBT, RATE, TAX, DIVIDEND = 57.22 - 28.62, 0.04, 0.16, 2.88
WORKING_CAPITAL = 0.20  # [est] of each extra dollar of sales; receivables and stock rose in FY26
NOTES_DUE = (0, 5.127, 2.405, 6.406, 6.856)  # principal by fiscal year, 2027-31 [filed]
# Baa yield on Dec 22, 2026 (6.60%) plus the point it rose in 2007-08 [FRED].
BEAR_DEBT_RATE = 0.076
GUARANTEES = 72.0  # filed caps, $43B and $29B


@dataclass(frozen=True)
class Case:
    share: tuple  # AI sales, % of the four's spending
    chip_margin: tuple  # chip segment operating margin, %
    chips: float  # yearly growth of chips that are not AI
    software: tuple  # growth, %
    exit: float
    loss: float = 0.0  # part of the guarantee caps paid out, spread over 2029 and 2030
    buyback: float = 1.0  # part of spare cash that buys shares; the rest is kept
    new_debt_rate: float = RATE  # paid on notes that fall due and are borrowed again


CASES = {
    # The chip downturn in tsm_dec2026.py. AI labs run short of money, so half the guarantees are
    # paid. The chip margin falls about as far as rivals' did in 2023; software keeps to its
    # slowest filed growth (3.4%); notes that fall due cost more. 15x prices the 2031 shares and
    # the buybacks on the way there.
    "Bear": Case((11.5, 17, 16, 16, 16), (60, 58, 54, 54, 55), -2, (6, 0, 3, 3, 3), 15, 0.5,
                 new_debt_rate=BEAR_DEBT_RATE),
    "Base": Case((11.7, 21, 21, 21, 21), (61, 60, 59, 58, 57), 0, (9, 4, 4, 4, 4), 18),
    "Bull": Case((12, 21, 22.5, 24, 25), (61, 61, 61, 61, 61), 4, (10, 8, 8, 8, 8), 22),
}


def forecast(name, case=None, paths=None, price=PRICE):
    case = case or CASES[name]
    paid_by_four = paths or big4_spending(name)
    chips, software, stock_pay = CHIPS, SOFTWARE, STOCK_PAY
    shares, debt, owner, last_sales, rows = SHARES, NET_DEBT, OWNER_2026, AI + CHIPS + SOFTWARE, []
    for i, year in enumerate(range(2027, 2032)):
        ai = paid_by_four[i] * case.share[i] / 100
        chips *= 1 + case.chips / 100
        software *= 1 + case.software[i] / 100
        stock_pay *= 1.08
        sales = ai + chips + software
        operating = (ai + chips) * case.chip_margin[i] / 100 + software * 0.81 - stock_pay
        renewed = sum(NOTES_DUE[:i]) + NOTES_DUE[i] / 2  # half a year in the year they fall due
        interest = debt * RATE + renewed * (case.new_debt_rate - RATE)
        net = (operating - interest) * (1 - TAX)
        cash = net - WORKING_CAPITAL * (sales - last_sales) - DIVIDEND * shares
        if year in (2029, 2030):
            cash -= GUARANTEES * case.loss / 2 * (1 - TAX)
        # Debt stays put; spare cash buys shares, net of stock pay, at a multiple of this
        # year's earnings that moves evenly from the forward multiple today to the exit.
        if i == 0:
            start = price * shares / net
        multiple = start + (case.exit - start) * (i + 1) / 5
        if cash > 0:
            shares -= case.buyback * cash / (multiple * net / shares)
            debt -= (1 - case.buyback) * cash
        else:
            debt -= cash
        owner, last_sales = net / shares, sales
        rows.append(dict(year=year, ai=ai, sales=sales, op=operating / sales, net=net,
                         free=cash, shares=shares, eps=owner))
    return rows


def outcome(rows, multiple, price=PRICE):
    """Yearly return and the price for 15%, with the dividend held flat."""
    end = rows[-1]["eps"] * multiple

    def worth(rate):
        return sum(DIVIDEND / (1 + rate) ** y for y in range(1, 6)) + end / (1 + rate) ** 5
    low, high = -0.9, 1.0
    for _ in range(80):
        mid = (low + high) / 2
        low, high = (mid, high) if worth(mid) > price else (low, mid)
    return low, worth(0.15)


def result(name, price=PRICE):
    """The case's rows, its yearly return and its price for 15%."""
    rows = forecast(name, price=price)
    return rows, *outcome(rows, CASES[name].exit, price)


def checks():
    base = CASES["Base"]
    yield "Base", {}
    yield "AI share of 15% from 2028", dict(case=replace(base, share=(11.7, 15, 15, 15, 15)))
    yield "Peak in 2028, share back to 15% by 2031", dict(
        case=replace(base, share=(11.7, 21, 19, 17, 15)))
    yield "AI share of 25% by 2031", dict(case=replace(base, share=(11.7, 21, 22.5, 24, 25)))
    yield "Chip margin falls to 50%", dict(case=replace(base, chip_margin=(61, 58, 55, 52, 50)))
    yield "Half the guarantees are paid", dict(case=replace(base, loss=0.5))
    yield "Half the spare cash is kept, not used for buybacks", dict(
        case=replace(base, buyback=0.5))
    yield "2028 sales a quarter below plan, then flat", dict(
        case=replace(base, share=(11.7, 16, 16, 16, 16)))
    yield "Software flat after 2027", dict(case=replace(base, software=(9, 0, 0, 0, 0)))
    yield "The four spend as in Bull", dict(paths=big4_spending("Bull"))
    yield "The four spend as in Bear", dict(paths=big4_spending("Bear"))


def stress():
    """One change to Bear at a time, each with its own exit; none is a case."""
    bear = CASES["Bear"]
    yield "Big customers design their own chips", replace(
        bear, share=(11.5, 17, 16, 15, 14), chip_margin=(60, 58, 54, 50, 50), exit=12), None
    yield "Software shrinks 2% a year from 2029", replace(bear, software=(6, 0, -2, -2, -2)), None
    yield "All the guarantees are paid", replace(bear, loss=1.0), None
    yield "Old Bear: all at once, and the four halve spending", Case(
        (11.5, 17, 16, 15, 14), (60, 58, 54, 50, 50), -2, (6, 0, -2, -2, -2), 12, 0.5
    ), OLD_BEAR_SPENDING


def stress_rows():
    for label, case, paths in stress():
        rows = forecast("Bear", case, paths)
        yield label, case.exit, rows[-1]["eps"], outcome(rows, case.exit)[0]


def main():
    for name in NAMES:
        rows = forecast(name)
        print(f"\n{name}: the four spend {[round(x) for x in big4_spending(name)]}")
        for r in rows:
            print("  " + "  ".join(f"{k} {v:.1%}" if k == "op" else f"{k} {v:.2f}"
                                   for k, v in r.items()))
        print("  returns", {m: "{:.1%}, ${:.0f}".format(*outcome(rows, m))
                            for m in (12, 15, 18, 20, 22, 25)}, "own exit", CASES[name].exit)
    print()
    own = CASES["Base"].exit
    for label, change in checks():
        rows = forecast("Base", **change)
        print(f"{label}: 2031 EPS {rows[-1]['eps']:.2f}, {outcome(rows, own)[0]:.1%}")
    print("\nStress tests, not cases")
    for label, multiple, eps, rate in stress_rows():
        print(f"{label}, at {multiple}x: 2031 EPS {eps:.2f}, {rate:.1%}")


if __name__ == "__main__":
    main()
