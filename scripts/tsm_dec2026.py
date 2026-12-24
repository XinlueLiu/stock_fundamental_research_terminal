"""TSMC Bear, Base and Bull on the hyperscalers' spending paths, December 24, 2026.

Run uv run python scripts/tsm_dec2026.py. US$ billions and US$ per ADR.

Sales: the AI part of high performance computing (HPC) follows the four hyperscalers' yearly
spending; everything else grows on its own. Margins: operating margin is the margin before
depreciation less depreciation, and depreciation follows spending. No live price reads.
"""

import sys
from dataclasses import dataclass, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

import hyperscalers_dec2026 as big4

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 355.06, 347.09  # Dec 18 and Dec 22, 2026 closes
ADRS = 5.186
OWNER_2026 = 16.98  # companies/TSM/scenarios.yaml
# The ordinary chip downturn, shared by all seven chip and chip-software Bears (decision 299).
# Orders through 2028 stand; the four then cut 20%, hold for a year and add 10%. The same
# companies' spending fell 7% in 2023, 1% in 2015 and 27% in 2008-09 (without META). Their own
# Bears still use the deeper published cut until they are rebuilt.
SLUMP = (0.80, 1.00, 1.10)
# 2026: three quarters filed plus the Q4 guide's midpoint (sales 53.3, operating margin 57.5%).
SALES, OPERATING, DEPRECIATION = 176.1, 103.1, 25.7
HPC = 0.656 * SALES  # filed platform shares weighted by quarter; Q4 taken at Q3's 67.9%
AI_PART = 0.75  # [est] of HPC; the rest is PC and general server processors
BIG4_2026 = 208.6 + 200 + 220 + 140  # MSFT FY27 (model), then GOOGL, AMZN and META guides
NET_CASH, YIELD, TAX, PAYOUT = 94.0, 0.04, 0.17, 0.321
# Year-end cash spending, 2012-25 filed; 2012-15 rounded. 2026 is the guide's midpoint.
SPENT = {2012: 8.3, 2013: 9.7, 2014: 9.5, 2015: 8.1, 2016: 10.18, 2017: 10.87, 2018: 10.47,
         2019: 14.9, 2020: 17.22, 2021: 30.04, 2022: 36.25, 2023: 30.61, 2024: 29.73,
         2025: 40.79, 2026: 62.0}
# Tools over 7 years and buildings over 15, half a year after the cash: the best fit to
# 2022-26 depreciation (within 8% each year), not a filed policy.
TOOLS, TOOL_LIFE, BUILDING_LIFE, LAG = 0.85, 7, 15, 0.5


@dataclass(frozen=True)
class Case:
    content: float  # yearly growth of TSMC's sales per dollar the four spend
    other: tuple  # growth of everything that is not AI
    before_depreciation: tuple  # operating margin before depreciation, %
    spend: tuple
    exit: float


CASES = {
    # Its margin in the 2023 downturn; no price rises; spending cut once orders fall.
    # Other sales fall as in 2023 (-9%). Its own spending falls 27% from 2027: it fell 30% in 2008
    # and 18% in 2022-24. The margin regains two points, as filed in 2024.
    "Bear": Case(0.0, (2, 0, -9, 3, 6), (71, 69, 67, 67, 69), (75, 65, 55, 55, 60), 18),
    # Overseas fabs cost two points. Reported price rises are 5-10% [news]: Base takes the
    # middle, Bull the high end.
    "Base": Case(0.075, (6, 5, 5, 5, 5), (72, 72, 71, 71, 71), (80, 85, 85, 80, 80), 22),
    # It also keeps 2026's margin before depreciation and builds at about 37% of sales.
    "Bull": Case(0.10, (8, 8, 8, 8, 8), (73, 73, 73, 73, 73), (85, 105, 120, 130, 135), 25),
}


def published_spending(name):
    """The four's spending in their own cases."""
    return [sum(year) for year in zip(*(big4.summary(t, name)["spend"] for t in big4.EXIT),
                                      strict=True)]


def big4_spending(name):
    """The four's spending as the chip companies see it: only Bear differs, from 2029."""
    path = published_spending(name)
    if name == "Bear":
        path = path[:2]
        for change in SLUMP:
            path.append(path[-1] * change)
    return path


def depreciation(spent, year):
    total = 0.0
    for bought, cost in spent.items():
        age = year - bought - LAG  # years in service at the start of the year, half-year basis
        for share, life in ((TOOLS, TOOL_LIFE), (1 - TOOLS, BUILDING_LIFE)):
            in_use = max(0, min(1, age + 0.5)) - max(0, min(1, age + 0.5 - life))
            total += cost * share / life * in_use
    return total


def forecast(name, case=None, paths=None):
    case = case or CASES[name]
    demand = paths or big4_spending(name)
    ai, other, cash = HPC * AI_PART, SALES - HPC * AI_PART, NET_CASH
    spent, before, rows = dict(SPENT), BIG4_2026, []
    for i, year in enumerate(range(2027, 2032)):
        ai *= demand[i] / before * (1 + case.content)
        other *= 1 + case.other[i] / 100
        before, spent[year] = demand[i], case.spend[i]
        sales, da = ai + other, depreciation(spent, year)
        operating = sales * case.before_depreciation[i] / 100 - da
        net = (operating + cash * YIELD) * (1 - TAX)
        cash += net * (1 - PAYOUT) + da - case.spend[i]
        rows.append(dict(year=year, ai=ai, sales=sales, da=da, margin=operating / sales,
                         net=net, eps=net / ADRS, cash=cash, spend=case.spend[i]))
    return rows


def outcome(rows, multiple, price=PRICE):
    """Yearly return and the price for 15%, as the site does it: dividends are paid each year
    on EPS that grows evenly from 2026 to 2031."""
    end = rows[-1]["eps"]
    growth = (end / OWNER_2026) ** 0.2
    paid = [OWNER_2026 * growth**year * PAYOUT for year in range(1, 6)]

    def worth(rate):
        dividends = sum(d / (1 + rate) ** year for year, d in enumerate(paid, 1))
        return dividends + end * multiple / (1 + rate) ** 5
    low, high = -0.9, 1.0
    for _ in range(80):
        mid = (low + high) / 2
        low, high = (mid, high) if worth(mid) > price else (low, mid)
    return low, worth(0.15)


def result(name, price=PRICE):
    """The case's rows, its yearly return and its price for 15%."""
    rows = forecast(name)
    return rows, *outcome(rows, CASES[name].exit, price)


def checks():
    base = CASES["Base"]
    yield "Base", {}
    yield "AI is 60% of HPC", dict(ai_part=0.60)
    yield "AI is 90% of HPC", dict(ai_part=0.90)
    yield "TSMC's part of spending does not grow", dict(case=replace(base, content=0))
    yield "TSMC's part grows 5% a year", dict(case=replace(base, content=0.05))
    yield "The four spend as in Bull", dict(paths=big4_spending("Bull"))
    yield "The four spend as in Bear", dict(paths=big4_spending("Bear"))
    yield "Margin before depreciation 68%", dict(
        case=replace(base, before_depreciation=(72, 71, 69, 68, 68)))
    yield "Margin before depreciation stays 73%", dict(
        case=replace(base, before_depreciation=(73,) * 5))
    yield "Spending falls to $60B a year", dict(case=replace(base, spend=(80, 70, 65, 60, 60)))
    yield "Spending $100B a year", dict(case=replace(base, spend=(85, 100, 100, 100, 100)))


def stress():
    """One change to Bear at a time, each with its own exit; none is a case."""
    yield "Old Bear: the four halve spending by 2031", Case(
        0.0, (2, 0, 0, 3, 3), (71, 69, 67, 67, 67), (75, 65, 50, 45, 45), 18
    ), published_spending("Bear")


def stress_rows():
    for label, case, paths in stress():
        rows = forecast("Bear", case, paths)
        yield label, case.exit, rows[-1]["eps"], outcome(rows, case.exit)[0]


def check_rows():
    """Each check's forecast; the AI part of HPC is a module constant, so it is put back."""
    global AI_PART
    part = AI_PART
    for label, change in checks():
        AI_PART = change.get("ai_part", part)
        try:
            yield label, forecast("Base", change.get("case"), change.get("paths"))
        finally:
            AI_PART = part


def main():
    print("Depreciation, model:", {y: round(depreciation(SPENT, y), 1) for y in range(2020, 2027)})
    for name in NAMES:
        rows = forecast(name)
        print(f"\n{name}: the four spend {[round(x) for x in big4_spending(name)]}")
        for r in rows:
            print("  " + "  ".join(f"{k} {v:.1%}" if k == "margin" else f"{k} {v:.1f}"
                                   for k, v in r.items()))
        print("  returns", {m: f"{outcome(rows, m)[0]:.1%}" for m in (11, 15, 18, 20, 22, 25)},
              "own exit", CASES[name].exit)
    print()
    own = CASES["Base"].exit
    for label, rows in check_rows():
        print(f"{label}: 2031 EPS {rows[-1]['eps']:.2f}, {outcome(rows, own)[0]:.1%}")
    print("\nStress tests, not cases")
    for label, multiple, eps, rate in stress_rows():
        print(f"{label}, at {multiple}x: 2031 EPS {eps:.2f}, {rate:.1%}")


if __name__ == "__main__":
    main()
