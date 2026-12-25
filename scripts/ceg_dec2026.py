"""Constellation Energy (CEG) Bear, Base and Bull, December 24, 2026 (decision 307).

Run uv run python scripts/ceg_dec2026.py. US$ billions, TWh (million megawatt-hours, MWh) and US$ a
share. Profit is built on the company's own modelling slides: nuclear output sold under contract, at
the tax credit's price floor or at market prices, then gas plants, capacity and retail margins, less
costs. A megawatt-hour leaves the open row when a contract takes it, so nothing counts twice. EPS is
adjusted operating EPS after stock pay. Sources and reasons are in the report,
companies/phase_research/Group-8-Standalones/CEG-Phases-1-4-Dec24-2026-r2.md. [filed] = company
filing; [mgmt] = company slide or call; [est] = assumption.
"""

import sys
from dataclasses import dataclass, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

from cfm_dec2026 import Model, Run, average_shares, settle
from ordinary_bears_dec2026 import RENEWAL, outcome

PRICE, LATEST, NEWEST = 273.67, 279.81, 280.66  # closes of December 18, 22 and 24, 2026
GUIDE_2026, SHARES_2026, SHARES = 12.65, 0.356, 0.352  # [mgmt]; 0.3516 outstanding [filed]
STOCK_PAY = [0.88 * SHARES_2026 * 1.05**i for i in range(6)]  # after tax [est]
OWNER_2026 = GUIDE_2026 - 0.88
YEARS = range(2026, 2032)

CMC, CMC_PRICE = (53, 23, 0, 0, 0, 0), (34.09, 34.50, 0, 0, 0, 0)  # Illinois contracts [mgmt]
OPEN = (101, 127, 148, 146, 147, 147)  # before the contracts signed in 2026 [mgmt]
CLEAN = (36, 45, 53, 54, 53, 53)
CLEAN_PRICE = (70, 70, 77, 85, 88, 90)
SIGNED = (0, 0, 0, 12, 23, 35)  # contracts signed in 2026 [mgmt]
UPRATES = (0, 0, 0, 2, 4.5, 7)  # new output inside SIGNED [calc]
FLOOR = (44.75, 45.75, 48.88, 49.88, 49.88, 50.88)  # tax credit floor at 2% inflation [mgmt]
FLOOR_BULL = (44.75, 45.75, 49.88, 49.88, 50.88, 51.88)  # at 2.5%
WEST, ERCOT = 52, 9  # open output there; the rest is NI Hub [mgmt]
WEST_TAKEN = 13 / 34  # part of the contracted existing output that came from PJM West [mgmt]
PER_MWH = 0.042  # US$/MW-day of capacity to US$/MWh of nuclear output [est]
FUEL = (5.775, 6.475, 7.0, 7.4, 7.7, 8.0)
OM = (6.900, 7.025, 7.386, 7.607, 7.836, 8.071)  # 3% a year, and Crane from 2028
OTHER_TAX = (0.675, 0.675, 0.689, 0.702, 0.716, 0.731)
DEPRECIATION = (1.825, 2.0, 2.1, 2.2, 2.3, 2.4)
BASE_INTEREST = 0.70  # without the debt taken on for Calpine [mgmt]
INTEREST = (0.95, 0.80, 0.84, 0.84, 0.84, 0.84)  # RISEC's price is borrowed from 2028
NOTES_DUE = (0, 0, 1.534, 3.010, 3.115, 5.508)  # added up [filed]
LOANS_DUE = (0, 0, 0, 1.242, 3.653, 4.213)  # Calpine project loans, added up [filed]
NOTE_RATE, LOAN_RATE, RENEW_BASE = 0.045, 0.056, 0.059
TAX = 0.26
BASELINE = (2.4, 1.5, 1.7, 1.751, 1.804, 1.858)
FUEL_BOUGHT = (1.325, 1.475, 1.55, 1.597, 1.644, 1.694)
UPRATE_COST = 0.6  # a year from 2028 [mgmt, calc]
RISEC = 0.715
PROJECT_YIELD = 0.08  # before tax, the year after spending [est]
TO_BUYBACKS = 0.6
DIVIDEND = 1.71  # a share in 2026 [filed]; the target is 10% more a year [mgmt]
DIVIDENDS = [DIVIDEND * 1.1**i for i in range(1, 6)]
FALL = 3150 / 3555 - 1  # pre-tax profit of Exelon Generation, the former owner, 2009-10 [filed]
# The growth rule (293) gives 22x and 25x. Both are a step lower: the company does not set its
# prices, and the tax credit ends in 2032, a year after the forecast (decision 307).
EXITS = {"Bear": 18, "Base": 20, "Bull": 22}
RULE_EXITS = {"Base": 22, "Bull": 25}
# Year-end price and the next year's adjusted EPS, before stock pay: filed, then the 2026 guide's
# midpoint and, for December 18, 2026, analysts' average for 2027 [news]
OWN_MULTIPLES = {
    2022: (86.21, 6.27), 2023: (116.89, 8.67), 2024: (223.71, 9.39), 2025: (353.27, GUIDE_2026),
    2026: (PRICE, 13.38),
}


@dataclass(frozen=True)
class Case:
    exit: float
    west: tuple = (67.6, 0.02)  # PJM West price in 2028 and its yearly growth
    hub: tuple = (43.2, 0.02)  # NI Hub, in Illinois
    capacity: tuple = (329, 332, 338, 338)  # US$/MW-day, 2028-31
    premium: float = 35.0  # of contracts signed in 2026 and later, over the floor
    more: tuple = (0, 0, 0, 0, 5, 10)  # contracts not yet signed
    trading: float = 0.2  # trading and retail profit above average, a year
    gas: float = 0.03  # growth of the gas plants' margin
    retail: float = 0.02
    bonus: float = 0.05  # performance pay
    floor: tuple = FLOOR
    bear: bool = False
    # Stress tests and checks; none is used in a case.
    price_cut: float = 0.0  # part of open power and capacity prices lost from 2029
    west_shift: float = 0.0  # US$/MWh on PJM West and NI Hub from 2028
    om_extra: float = 0.0
    lost_twh: float = 0.0  # a plant outage in 2029-31
    signed_kept: float = 1.0
    flat_shares: bool = False
    borrow: float = 0.0  # more debt a year for buybacks, 2029-31
    company_2029: float = 0.0  # profit before tax added a year from 2029
    credit_ends: bool = False  # 2031 as if the tax credit had ended


CASES = {
    "Bear": Case(EXITS["Bear"], bear=True),
    "Base": Case(EXITS["Base"]),
    "Bull": Case(EXITS["Bull"], west=(76.0, 0.03), hub=(43.6, 0.05), premium=45,
                 capacity=(329, 332, 410, 465), more=(0, 0, 0, 5, 20, 35), trading=0.4,
                 gas=0.05, retail=0.04, bonus=0.10, floor=FLOOR_BULL),
}


def margins(c, i):
    """Gross margin by line in year i."""
    signed, uprates = SIGNED[i] * c.signed_kept, UPRATES[i] * c.signed_kept
    moved = signed - uprates + c.more[i]  # from existing plants
    west_moved = (signed - uprates) * WEST_TAKEN  # new contracts are taken from NI Hub
    open_ = OPEN[i] - moved - (c.lost_twh if i >= 3 else 0)
    lines = dict(
        illinois=CMC[i] * CMC_PRICE[i],
        contracted=CLEAN[i] * CLEAN_PRICE[i],
        new_contracts=(signed + c.more[i]) * (c.floor[i] + c.premium),
        floor=open_ * c.floor[i],
    )
    if i == 0:
        above = 3.25e3
    elif i == 1:
        above = 2.35e3 + c.trading * 1e3
    else:
        cut = 1 - (c.price_cut if i >= 3 else 0)
        capacity = c.capacity[i - 2] * cut
        west = (c.west[0] * (1 + c.west[1]) ** (i - 2) + c.west_shift) * cut + capacity * PER_MWH
        hub = (c.hub[0] * (1 + c.hub[1]) ** (i - 2) + c.west_shift) * cut + capacity * PER_MWH
        west_twh = WEST - west_moved
        hub_twh = open_ - west_twh - ERCOT
        ended = c.credit_ends and i == 5
        gain = [p - c.floor[i] if ended else max(0, p - c.floor[i]) for p in (west, hub)]
        above = west_twh * gain[0] + hub_twh * gain[1] + c.trading * 1e3
        above += 3.0 * max(0, capacity - 200) * 0.365
        lines["west_price"], lines["hub_price"] = west, hub
    lines["above_floor"] = above
    lines["gas"] = 2581 if i == 0 else 2537 * (1 + c.gas) ** (i - 1)
    lines["capacity_wind"] = 739 + 200 if i == 0 else 622 + 200
    lines["retail"] = 2033 if i == 0 else 2065 * (1 + c.retail) ** (i - 1)
    # Uprates need little or no more fuel [mgmt]
    volume = (179, 184, 190, 188, 189, 189)[i] - (c.lost_twh if i >= 3 else 0)
    lines["fuel"] = volume * FUEL[i]
    return lines


def forecast(c):
    rows, projects, before = [], 0.0, []
    for i, year in enumerate(YEARS):
        lines = margins(c, i)
        fuel = lines.pop("fuel")
        prices = {k: lines.pop(k) for k in ("west_price", "hub_price") if k in lines}
        gross = (sum(lines.values()) - fuel) / 1e3
        bonus = 0.175 if i == 0 else c.bonus
        costs = OM[i] + c.om_extra * (i >= 2) + OTHER_TAX[i] + DEPRECIATION[i] + bonus
        interest = INTEREST[i] + NOTES_DUE[i] * (RENEW_BASE - NOTE_RATE)
        interest += c.borrow * max(0, i - 2.5) * RENEW_BASE
        profit = gross - costs + projects * PROJECT_YIELD + c.company_2029 * (i >= 3)
        profit += RISEC * PROJECT_YIELD if i >= 2 else 0
        pretax = profit - interest
        before.append(pretax)
        if c.bear and i >= 3:
            pretax = before[2] * (1 + FALL)  # the bad year, then a flat one
            pretax *= before[5] / before[4] if i == 5 else 1  # Base's pace
            dearer = NOTES_DUE[i] - NOTES_DUE[2]
            pretax -= dearer * (RENEWAL - RENEW_BASE) + LOANS_DUE[i] * (RENEWAL - LOAN_RATE)
            profit = pretax + interest
        net = pretax * (1 - TAX)
        flow = net + DEPRECIATION[i] + fuel / 1e3 - BASELINE[i] - FUEL_BOUGHT[i]
        dividend = DIVIDEND * 1.1**i * SHARES
        spare = flow - dividend - (UPRATE_COST if i >= 2 else 0)
        if i == 0:
            bought = 0.0  # already in the share count
        elif i == 1:
            bought = 2.0  # left in the program [mgmt]
        else:
            bought = max(0, spare) * TO_BUYBACKS
            projects += max(0, spare) - bought
            bought += c.borrow if i >= 3 else 0
        if c.bear and year == 2029:
            bought /= 2
        rows.append(dict(year=year, **{k: v / 1e3 for k, v in lines.items()}, fuel=fuel / 1e3,
                         gross=gross, ebitda=profit + DEPRECIATION[i], pretax=pretax, net=net,
                         free_cash=flow, bought=0 if c.flat_shares else bought, **prices))

    def build(prices):
        shares = [SHARES_2026, *average_shares(SHARES, prices, [r["bought"] for r in rows[1:]])]
        out = []
        for i, row in enumerate(rows):
            eps = OWNER_2026 if i == 0 else (row["net"] - STOCK_PAY[i]) / shares[i]
            out.append(dict(row, shares=shares[i], eps=eps))
        return Run(out, DIVIDENDS, c.exit), c.exit * out[5]["eps"]

    return settle(build, LATEST)


def stress():
    """One change to Base each, with its own exit; none is a case."""
    b = CASES["Base"]
    return {
        "Political price caps: open power and capacity 25% lower from 2029": replace(
            b, price_cut=0.25, exit=18),
        "Contracts signed in 2026 deliver half, no new ones": replace(
            b, signed_kept=0.5, more=(0,) * 6, exit=18),
        "A large plant shut in 2029-31": replace(b, lost_twh=16, exit=18),
        "Power $15 lower from 2028": replace(
            b, west_shift=-15, exit=18),
        "The same, and the tax credit has ended by 2031": replace(
            b, west_shift=-15, credit_ends=True, exit=18),
        "$0.3B more cost a year from 2028": replace(b, om_extra=0.3),
    }


def checks():
    b = CASES["Base"]
    return {
        "Power $10 higher from 2028": replace(b, west_shift=10),
        "Power $10 lower from 2028": replace(b, west_shift=-10),
        "Contract prices $20 above the floor": replace(b, premium=20),
        "Contract prices $50 above the floor": replace(b, premium=50),
        "No more contracts": replace(b, more=(0,) * 6),
        "No trading profit above average": replace(b, trading=0.0),
        "No buybacks, cash left out": replace(b, flat_shares=True),
        "Borrow $1.7B more a year from 2029 for buybacks": replace(
            b, borrow=1.7),
        "The company's 2029 figure is met": replace(
            b, company_2029=(11.65 - company_match()[2029][0]) * SHARES_2026 / (1 - TAX)),
        "Capacity rises to $594 after the cap ends": replace(b, capacity=(329, 332, 488, 594)),
    }


MODEL = Model(PRICE, LATEST, CASES, forecast, stress, checks)
result, stress_rows, check_rows = MODEL.result, MODEL.stress_rows, MODEL.check_rows


def company_match():
    """EPS on the company's "base" measure: before stock pay, this year's contracts and any
    profit above the floor. Year: (model, low and high end of the company's range [mgmt])."""
    out = {}
    for i, low, high in ((0, 6.65, 6.75), (1, 7.60, 7.70), (3, 11.40, 11.90)):
        lines = margins(replace(CASES["Base"], signed_kept=0, more=(0,) * 6), i)
        left_out = ("above_floor", "fuel", "west_price", "hub_price")
        gross = (sum(v for k, v in lines.items() if k not in left_out) - lines["fuel"]) / 1e3
        pretax = gross - OM[i] - OTHER_TAX[i] - DEPRECIATION[i] - BASE_INTEREST
        out[2026 + i] = (pretax * (1 - TAX) / SHARES_2026, low, high)
    return out


def above_floor_2027(west=59.27, hub=42.87):
    """Profit above the floor in 2027 at December 2025 prices; the company says 2.15 to 2.55."""
    capacity = (329 * 5 + 333.44 * 7) / 12
    west_gain, hub_gain = (p + capacity * PER_MWH - FLOOR[1] for p in (west, hub))
    nuclear = WEST * west_gain + (OPEN[1] - WEST - ERCOT) * hub_gain
    return (nuclear + 3 * (capacity - 200) * 0.365) / 1e3


def bear_price():
    """How far open power prices must fall in 2029, US$/MWh, to cut profit as much as Bear does."""
    target = forecast(CASES["Bear"]).rows[3]["pretax"]
    low, high = -60.0, 0.0
    for _ in range(50):
        middle = (low + high) / 2
        there = forecast(replace(CASES["Base"], west_shift=middle)).rows[3]["pretax"]
        low, high = (low, middle) if there > target else (middle, high)
    return middle


def floor_fall():
    """The fall in profit from 2028 to 2029 if every open MWh sold at the floor."""
    at_floor = forecast(replace(CASES["Base"], west_shift=-60, trading=0)).rows[3]["pretax"]
    return at_floor / forecast(CASES["Base"]).rows[2]["pretax"] - 1


def by_the_growth_rule():
    """Base and Bull at the growth rule's exits; dearer shares mean fewer are bought back."""
    return {n: forecast(replace(CASES[n], exit=x)) for n, x in RULE_EXITS.items()}


def needed(price=LATEST, goal=0.15):
    """The 2031 EPS that returns `goal` a year at Base's exit, and its yearly growth."""
    paid = sum(d / (1 + goal) ** t for t, d in enumerate(DIVIDENDS, 1))
    eps = (price - paid) * (1 + goal) ** 5 / EXITS["Base"]
    return eps, (eps / OWNER_2026) ** 0.2 - 1


def recent_pace(growth=9.39 / 8.67 - 1):
    """2031 EPS and the return at the December 22 close if 2025's EPS growth simply continues."""
    eps = OWNER_2026 * (1 + growth) ** 5
    return eps, outcome(DIVIDENDS, EXITS["Base"] * eps, LATEST)[0]


def main():
    MODEL.show()
    print("\nDecember 24 close")
    for name in CASES:
        run = forecast(CASES[name])
        print(f"{name}: {result(name, NEWEST)[1]:.1%};", {
            x: "{:.1%}, 15% price ${:.0f}".format(*MODEL.rate(run, x, NEWEST))
            for x in (18, 20, 22, 25)})
    for label, *_, rate in (*stress_rows(NEWEST), *check_rows(NEWEST)):
        print(f"  {label}: {rate:.1%}")
    print("\nChecks")
    for name, run in by_the_growth_rule().items():
        rates = [f"{MODEL.rate(run, price=p)[0]:.1%}" for p in (PRICE, LATEST, NEWEST)]
        print(f"{name} at the rule's {run.exit}x: 2031 EPS {run.eps:.2f}, {rates}, "
              f"15% price ${MODEL.rate(run)[1]:.0f}")
    print("Company's base EPS: model, low, high", company_match())
    print(f"Above the floor in 2027: {above_floor_2027():.2f}")
    print(f"Bear's fall needs power ${-bear_price():.1f} lower")
    print(f"Every open MWh at the floor: profit {floor_fall():.1%}")
    print("15% at the December 22 close needs EPS of {:.2f}, {:.1%} a year".format(*needed()))
    print("Recent pace continues: EPS {:.2f}, {:.1%}".format(*recent_pace()))
    print("Own multiples", {y: round(p / e, 1) for y, (p, e) in OWN_MULTIPLES.items()})


if __name__ == "__main__":
    main()
