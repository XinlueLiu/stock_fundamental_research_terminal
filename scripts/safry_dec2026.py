"""Safran (SAFRY) Bear, Base and Bull, December 24, 2026 (decision 304).

Run uv run python scripts/safry_dec2026.py. Euros in billions, then US$ per ADR (a quarter of a
share, at $1.0884 a euro). Engines are built on the fleet Safran shares with GE (cfm_dec2026.py).
EPS is Safran's adjusted EPS without the French surtax; the surtax still uses cash. After 2028, 30%
of free cash flow buys shares, the share it spent in 2015-25; the rest stays as cash and counts
only through its interest. [filed] = company filing or its copy in the French state archive;
[mgmt] = said by management; [est] = assumption; [calc] = arithmetic.
"""

import sys
from dataclasses import dataclass, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

from cfm_dec2026 import (
    EXITS,
    FLEETS,
    YEARS,
    Fleet,
    Model,
    Run,
    average_shares,
    downturn,
    grow,
    services,
    settle,
)
from ordinary_bears_dec2026 import RENEWAL

PRICE, LATEST = 83.63, 87.03
PARIS = 323.60  # euros, December 22 close
DOLLARS = 1.0884  # per euro
FX = DOLLARS / 4
PAYOUT = 0.40  # of the year before's reported profit [mgmt]

# 2026: nine months filed plus the guide's midpoint, EUR 6.45B of operating profit [mgmt, est]
ENGINES, EQUIPMENT, INTERIORS = 18.45, 14.80, 3.05
ENGINE_PROFIT, EQUIPMENT_PROFIT, INTERIORS_PROFIT, HOLDING = 4.35, 1.95, 0.12, 0.03
SPLIT = (0.30, 0.17, 0.07)  # CFM56 parts, LEAP services, big jets [est]; the rest is new engines,
OTHER = 0.46  # military and helicopters [est]
INTERIORS_MARGIN = (0.05, 0.065, 0.075, 0.08, 0.08)  # [est]; high single digit in 2028 [mgmt]

THEON_PRICE = 3.92  # with its debt; owned from 2028 [mgmt]
THEON_SALES = (0.85, 0.98, 1.10, 1.22)  # 2028-31; EUR 1B in 2029 [mgmt]
THEON_SYNERGY = (0, 0, 0.02, 0.04)  # most come after 2030 [mgmt]
THEON_MARGIN = 0.26

# Triumph Geared Solutions: $570M, 11 times 2027 EBITDA, closing mid-2027, paid in cash [filed]
TRIUMPH_PRICE = 0.570 / DOLLARS
TRIUMPH_DEPRECIATION = 0.03 * 0.246 / DOLLARS  # 3% of sales, as for GE's CPP [est]
TRIUMPH_PROFIT = TRIUMPH_PRICE / 11 - TRIUMPH_DEPRECIATION  # the whole of 2027 [calc]
TRIUMPH_GROWTH = 0.05  # a year [est]

NET_CASH = 3.4  # end of 2026 [est]; 1.667 on June 30 [filed]
YIELD = 0.025  # earned on net cash [est]
INTEREST_2026 = 0.11  # 0.057 in the first half [filed]
CHARGES_2026, CHARGES = 0.40, 0.20  # one-off and currency costs; 0.365 in H1 2026 [filed, est]
TAX_2026, TAX = 0.23, 0.245  # without the surtax [est]
SURTAX = (0.55, 0.45, 0, 0, 0, 0)  # [mgmt, est]
MINORITIES = grow(0.105, (0.08,) * 5)
FREE_CASH = 0.95  # of profit, before the surtax: spending stays above 6% of sales [mgmt, est]
SHARES_2026, SHARES = 0.415, 0.4143  # average, and the end of 2026 [filed]
PLANNED = 1.2  # a year in 2027 and 2028: the rest of the EUR 5B programme [mgmt]
# Net cash spent on its own shares over free cash flow, 2015 to 2025, EUR millions [filed]
BOUGHT = {2015: 0, 2016: 38, 2017: 449, 2018: 539, 2019: 1299, 2020: -96, 2021: 73, 2022: 270,
          2023: 1535, 2024: 1320, 2025: 1358}
FREE_CASH_FLOW = {2015: 974, 2016: 1091, 2017: 1438, 2018: 1781, 2019: 1983, 2020: 1073,
                  2021: 1680, 2022: 2666, 2023: 2945, 2024: 3189, 2025: 3921}
RECORD = sum(BOUGHT.values()) / sum(FREE_CASH_FLOW.values())
MINIMUM_CASH = 1.7  # after debt [est]; matters only where spare cash is counted
DUE = (0, 0, 0, 0.867, 1.733, 2.6)  # debt renewed in 2029-31 [filed, est]; only Bear pays more
OLD_RATE = 0.03  # on that debt [est]
HEDGED = 17  # US$ billions a year, at 1.12 [filed]
AMORTIZATION = 0.38 + THEON_PRICE * 0.4 / 15  # deal amortization after tax [filed, est]


@dataclass(frozen=True)
class Case:
    fleet: Fleet
    other: tuple  # growth of new engines, military and helicopters
    engine_margin: tuple
    equipment: tuple  # growth of equipment and defense
    equipment_margin: tuple
    exit: float
    bear: bool = False
    bought: float = RECORD  # share of free cash flow that buys shares after 2028
    # Alternatives and stress tests. None is used in a case.
    yearly: float | None = None  # or a fixed sum a year
    spend_all: bool = False  # or everything after dividends
    counted: bool = False  # cash above the minimum counts at the exit, its interest does not
    interest_stops: bool = False  # cash that builds up after 2028 earns nothing, as on December 13
    triumph: bool = True
    leap_shift: float = 0.0  # part of 2026 engine sales moved from CFM56 parts to LEAP
    price_cut: float = 0.0  # points off yearly service prices from 2028
    cash_call: float = 0.0  # paid over 2028-30
    engine_cut: float = 0.0  # part of 2031 engine profit lost
    hedge: float = 1.12  # dollars per euro at which 2031's dollars are sold
    surtax: float = 0.0  # a year from 2028, counted in EPS
    amortized: bool = False
    free_cash: float = FREE_CASH
    dollars: float = DOLLARS


BASE = Case(
    FLEETS["Base"], (0.09, 0.09, 0.07, 0.06, 0.04), (0.240, 0.243, 0.245, 0.247, 0.248),
    (0.10, 0.10, 0.08, 0.07, 0.06), (0.138, 0.145, 0.148, 0.150, 0.152), EXITS["Base"],
)
CASES = {
    "Bear": replace(BASE, exit=EXITS["Bear"], bear=True),
    "Base": BASE,
    "Bull": Case(
        FLEETS["Bull"], (0.10, 0.10, 0.08, 0.07, 0.05), (0.245, 0.252, 0.258, 0.263, 0.266),
        (0.11, 0.11, 0.10, 0.09, 0.08), (0.140, 0.150, 0.156, 0.160, 0.163), EXITS["Bull"],
    ),
}


def profits(case):
    """Sales and profit by business, 2026-31."""
    split = (SPLIT[0] - case.leap_shift, SPLIT[1] + case.leap_shift, SPLIT[2])
    (cfm56, leap, _), total, lost = services(ENGINES, split, case.fleet, case.price_cut)
    other = grow(ENGINES * OTHER, case.other)
    margin = (ENGINE_PROFIT / ENGINES, *case.engine_margin)
    engines = [(s + o) * m - x for s, o, m, x in zip(total, other, margin, lost, strict=True)]
    equipment = [s * m for s, m in zip(grow(EQUIPMENT, case.equipment),
                                       (EQUIPMENT_PROFIT / EQUIPMENT, *case.equipment_margin),
                                       strict=True)]
    interiors = [s * m for s, m in zip(grow(INTERIORS, (0.05,) * 5),
                                       (INTERIORS_PROFIT / INTERIORS, *INTERIORS_MARGIN),
                                       strict=True)]
    theon = [0, 0, *(s * THEON_MARGIN + x
                     for s, x in zip(THEON_SALES, THEON_SYNERGY, strict=True))]
    triumph = [0, *grow(TRIUMPH_PROFIT, (TRIUMPH_GROWTH,) * 4)]
    triumph[1] /= 2  # owned for half of 2027
    businesses = dict(engines=engines, equipment=equipment, interiors=interiors, theon=theon)
    if case.triumph:
        businesses["triumph"] = triumph
    if case.bear:
        businesses = {name: downturn(line) for name, line in businesses.items()}
    businesses["engines"][5] *= 1 - case.engine_cut
    return cfm56, leap, businesses


def buyback(case, year, free, dividend):
    if year <= 2028:
        return PLANNED
    spent = case.bought * free
    if case.spend_all:
        spent = free - dividend
    elif case.yearly is not None:
        spent = case.yearly
    return spent / 2 if case.bear and year == 2029 else spent


def forecast(case):
    fx = case.dollars / 4
    cfm56, leap, businesses = profits(case)
    segments = [sum(year) for year in zip(*businesses.values(), strict=True)]
    reset = HEDGED / case.hedge - HEDGED / 1.12
    operating = [s + HOLDING + (reset if i == 5 else 0) for i, s in enumerate(segments)]
    deals = (0, TRIUMPH_PRICE if case.triumph else 0, THEON_PRICE, 0, 0, 0)

    def build(prices):
        cash, profit, reported, free, paid, spent = [NET_CASH], [], [], [0.0], [0.0], [0.0]
        for i, year in enumerate(YEARS):
            opening = cash[-1] - deals[i]
            # Triumph is paid for in the middle of 2027, Theon at the start of 2028.
            earning = opening + deals[i] / 2 if year == 2027 else opening
            if case.interest_stops and year > 2029:
                earning = cash[2]
            interest = YIELD * earning if i else INTEREST_2026
            before_tax = operating[i] - (CHARGES if i else CHARGES_2026) + interest
            before_tax -= DUE[i] * (RENEWAL - OLD_RATE) if case.bear else 0
            net = before_tax * (1 - (TAX if i else TAX_2026)) - MINORITIES[i]
            net -= AMORTIZATION if case.amortized else 0
            surtax = SURTAX[i] + (case.surtax if year >= 2028 else 0)
            profit.append(net)
            reported.append(net - surtax)
            if not i:
                continue
            called = case.cash_call / 3 if 2028 <= year <= 2030 else 0
            free.append(case.free_cash * net - surtax - called)
            paid.append(PAYOUT * reported[i - 1])
            spent.append(buyback(case, year, free[i], paid[i]))
            cash.append(opening + free[i] - paid[i] - spent[i])
        shares = [SHARES_2026, *average_shares(SHARES, prices, spent[1:])]
        euros = [(n - (case.surtax if y >= 2028 else 0)) / s
                 for y, n, s in zip(YEARS, profit, shares, strict=True)]
        extra = 0.0
        if case.counted:
            euros[5] -= YIELD * max(0, cash[4] - MINIMUM_CASH) * (1 - TAX) / shares[5]
            extra = max(0, cash[5] - MINIMUM_CASH) / shares[5]
        rows = [dict(year=y, cfm56=cfm56[i], leap=leap[i],
                     **{name: line[i] for name, line in businesses.items()},
                     segments=segments[i], operating=operating[i], profit=profit[i],
                     free=free[i], paid=paid[i], bought=spent[i], cash=cash[i],
                     shares=shares[i], euros=euros[i], eps=euros[i] * fx)
                for i, y in enumerate(YEARS)]
        dividends = [paid[i] / shares[i] * fx for i in range(1, 6)]
        return Run(rows, dividends, case.exit, extra * fx), case.exit * euros[5] + extra

    return settle(build, PARIS)


OWNER_2026 = forecast(BASE).rows[0]["eps"]


def stress():
    """One change to Base each, with its own exit; none is a case."""
    return {
        "Price rules: service prices rise 4 points less a year from 2028": replace(
            BASE, price_cut=0.04, exit=20),
        "Fleet-wide LEAP fault: €4.5B of cash, engine profit 10% lower": replace(
            BASE, cash_call=4.5, engine_cut=0.10, exit=20),
        "The next narrowbody engine is lost": replace(BASE, exit=18),
        "Dollar hedge resets from 1.12 to 1.20": replace(BASE, hedge=1.20),
        "The same, with the euro also at $1.20": replace(BASE, hedge=1.20, dollars=1.20),
        "The surtax never ends (€0.6B a year)": replace(BASE, surtax=0.60),
    }


def checks():
    return {
        "Without the Triumph deal": replace(BASE, triumph=False),
        "10 points more LEAP and less CFM56 in 2026 engine sales": replace(BASE, leap_shift=0.10),
        "10 points less LEAP and more CFM56 in 2026 engine sales": replace(BASE, leap_shift=-0.10),
        "Free cash flow is 90% of profit, not 95%": replace(BASE, free_cash=0.90),
        "Amortization of deals counts as a cost": replace(BASE, amortized=True),
    }


def uses_of_cash(case=BASE):
    """What else could happen to the cash after 2028."""
    return {
        "30% of free cash flow buys shares (used)": case,
        "All that is left after dividends buys shares": replace(case, spend_all=True),
        "The 2025-28 pace, €1.25B a year, goes on": replace(case, yearly=1.25),
        "No buybacks, cash earns interest": replace(case, bought=0),
        "30% buys shares, spare cash also counted in full": replace(case, counted=True),
        "No buybacks, spare cash counted in full": replace(case, bought=0, counted=True),
    }


def walk():
    """Base's 2031 EPS from the December 13 figure, one change at a time."""
    # Its profit kept from each euro, Theon after tax and shares; Theon was outside its 10.48.
    old_kept, old_theon, old_shares = 0.694, 0.23, 0.4073
    before_deal = replace(BASE, triumph=False)
    still = forecast(replace(before_deal, bought=0, interest_stops=True))
    last = still.rows[-1]
    own_businesses = last["operating"] - last["theon"]
    steps = {
        "December 13 Base": 5.00664,
        "Operating profit built line by line": (
            (own_businesses * old_kept + old_theon) / old_shares * FX),
        "Tax, one-off charges, Theon and shares to 2028": still.eps,
        "Cash: interest on what builds up after 2028": forecast(replace(before_deal, bought=0)).eps,
        "Cash: 30% of free cash flow buys shares": forecast(before_deal).eps,
        "Triumph Geared Solutions": forecast(BASE).eps,
    }
    values = list(steps.values())
    return {name: (value - before, value) for name, before, value in zip(
        steps, [0, *values], values, strict=False)}


MODEL = Model(PRICE, LATEST, CASES, forecast, stress, checks)
result, stress_rows, check_rows = MODEL.result, MODEL.stress_rows, MODEL.check_rows


def main():
    print(f"2026 EPS {OWNER_2026:.4f}; buybacks were {RECORD:.1%} of free cash flow in 2015-25")
    MODEL.show()
    print("\nCash after 2028, Base")
    for label, case in uses_of_cash().items():
        run = forecast(case)
        rates = [MODEL.rate(run, price=p)[0] for p in (PRICE, LATEST)]
        print(f"{label}: EPS {run.eps:.2f}, cash ${run.cash:.2f}, {rates[0]:.1%} / {rates[1]:.1%}, "
              f"15% price ${MODEL.rate(run)[1]:.0f}, net cash EUR {run.rows[-1]['cash']:.1f}B")
    print("\nBase's 2031 EPS, step by step")
    for label, (change, value) in walk().items():
        print(f"{label}: {change:+.3f} to {value:.3f}")


if __name__ == "__main__":
    main()
