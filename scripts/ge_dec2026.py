"""GE Aerospace (GE) Bear, Base and Bull, December 24, 2026 (decision 304).

Run uv run python scripts/ge_dec2026.py. US$ billions and US$ a share. Engine services are built on
the fleet GE shares with Safran (cfm_dec2026.py). EPS is GE's own adjusted EPS: stock pay is a cost;
insurance, pension income and separation costs are left out, and so is the amortization of CPP, the
castings maker it is buying. All free cash flow goes to dividends and buybacks. [filed] = company
filing; [mgmt] = said by management; [est] = assumption.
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

PRICE, LATEST = 339.44, 347.91
OWNER_2026 = 8.05  # midpoint of GE's guide [mgmt]; the lines below give 8.07
PAYOUT = 0.25  # of EPS; $1.88 on $8.05 in 2026 [filed, est]

# 2026: nine months filed plus the Q3 pace and the guide's midpoint [filed, mgmt]
SERVICES, NEW_ENGINES, DEFENSE = 29.9, 9.7, 13.9
ENGINE_PROFIT, DEFENSE_PROFIT = 10.55, 1.62
SPLIT = (0.35, 0.17, 0.48)  # CFM56, LEAP, big jets and other: not disclosed [est]
CORPORATE = (-1.22, -1.25, -1.30, -1.35, -1.40, -1.45)  # $1.2-1.3B guide [mgmt], then [est]
INTEREST = 0.90  # on today's debt [mgmt]
LIQUID = 10.30  # cash and time deposits, September 30 [filed]
SHARES_2026, SHARES, ISSUED = 1.046, 1.037, 0.0025  # average; end of 2026; to staff a year [est]

# CPP: $11.75B, of which about $7B from cash [filed]; closing in October 2027 [est]
CPP_PRICE, CPP_CASH = 11.75, 7.0
CPP_PROFIT = (0, 0.10, 0.43, 0.47, 0.52, 0.56)  # before synergies [filed, est]
CPP_OWNED = (0, 0.25, 1, 1, 1, 1)
CPP_COST = CPP_CASH * 0.04 + (CPP_PRICE - CPP_CASH) * 0.055  # lost and paid interest [est]
DUE = (0, 0, 0, 1.639, 3.339, 4.839)  # debt renewed in 2029-31 [filed, est]; only Bear pays more
OLD_RATE = 0.045  # on that debt [est]


@dataclass(frozen=True)
class Case:
    fleet: Fleet
    new_engines: tuple  # growth
    engine_margin: tuple
    defense: tuple  # growth of defense and systems
    defense_margin: tuple
    synergy: tuple  # from CPP, 2028-31; about $0.2B in the end [filed]
    tax: float
    exit: float
    bear: bool = False
    # Stress tests and checks. None is used in a case.
    leap_shift: float = 0.0  # part of 2026 services sales moved from CFM56 to LEAP
    price_cut: float = 0.0  # points off yearly service prices from 2028
    cash_call: float = 0.0  # paid over 2028-30 instead of buybacks
    engine_cut: float = 0.0  # part of 2031 engine profit lost
    extra_loss: float = 0.0  # a year, before tax
    amortized: bool = False


BASE = Case(
    FLEETS["Base"], (0.15, 0.12, 0.08, 0.06, 0.03), (0.266, 0.268, 0.273, 0.278, 0.281),
    (0.08, 0.07, 0.06, 0.06, 0.06), (0.120, 0.123, 0.125, 0.127, 0.129),
    (0.04, 0.08, 0.12, 0.17), 0.17, EXITS["Base"],
)
CASES = {
    "Bear": replace(BASE, exit=EXITS["Bear"], bear=True),
    "Base": BASE,
    "Bull": Case(
        FLEETS["Bull"], (0.16, 0.13, 0.09, 0.07, 0.04), (0.270, 0.276, 0.286, 0.295, 0.300),
        (0.09, 0.09, 0.08, 0.08, 0.07), (0.122, 0.128, 0.133, 0.137, 0.140),
        (0.05, 0.10, 0.20, 0.20), 0.16, EXITS["Bull"],
    ),
}


def profits(case):
    """Sales and profit by business, 2026-31."""
    split = (SPLIT[0] - case.leap_shift, SPLIT[1] + case.leap_shift, SPLIT[2])
    lines, total, lost = services(SERVICES, split, case.fleet, case.price_cut)
    new = grow(NEW_ENGINES, case.new_engines)
    margin = (ENGINE_PROFIT / (SERVICES + NEW_ENGINES), *case.engine_margin)
    engines = [(s + n) * m - x for s, n, m, x in zip(total, new, margin, lost, strict=True)]
    defense = [s * m for s, m in zip(grow(DEFENSE, case.defense),
                                     (DEFENSE_PROFIT / DEFENSE, *case.defense_margin),
                                     strict=True)]
    cpp = [p + s for p, s in zip(CPP_PROFIT, (0, 0, *case.synergy), strict=True)]
    businesses = dict(engines=engines, defense=defense, cpp=cpp)
    if case.bear:
        businesses = {name: downturn(line) for name, line in businesses.items()}
    businesses["engines"][5] *= 1 - case.engine_cut
    return dict(cfm56=lines[0], leap=lines[1], services=total, new_engines=new), businesses


def forecast(case):
    sales, businesses = profits(case)
    segments = [sum(year) for year in zip(*businesses.values(), strict=True)]
    operating = [s + c for s, c in zip(segments, CORPORATE, strict=True)]
    profit, interest = [], []
    for i in range(6):
        cost = INTEREST + CPP_OWNED[i] * CPP_COST
        cost += DUE[i] * (RENEWAL - OLD_RATE) if case.bear else 0
        cost += CPP_OWNED[i] * CPP_PRICE * 0.4 / 15 if case.amortized else 0
        cost += case.extra_loss if i else 0
        interest.append(cost)
        profit.append((operating[i] - cost) * (1 - (case.tax if i else 0.16)))
    # Profit is taken as free cash flow; GE plans "100% plus" for 2027 [mgmt].
    called = [case.cash_call / 3 if 2028 <= y <= 2030 else 0 for y in YEARS]
    spare = [p * (1 - PAYOUT) - c for p, c in zip(profit, called, strict=True)]
    bought = [s / 2 if case.bear and y == 2029 else s for y, s in zip(YEARS, spare, strict=True)]
    bought[0] = 0.0  # already in the share count
    liquid = [LIQUID]
    for i in range(1, 6):
        liquid.append(liquid[-1] + spare[i] - bought[i] - (CPP_CASH if i == 1 else 0))

    def build(prices):
        shares = [SHARES_2026, *average_shares(SHARES, prices, bought[1:], ISSUED)]
        eps = [OWNER_2026, *(p / s for p, s in zip(profit[1:], shares[1:], strict=True))]
        rows = [dict(year=y, **{name: line[i] for name, line in (sales | businesses).items()},
                     segments=segments[i], operating=operating[i], interest=interest[i],
                     profit=profit[i], bought=bought[i], cash=liquid[i], shares=shares[i],
                     eps=eps[i])
                for i, y in enumerate(YEARS)]
        return Run(rows, [PAYOUT * e for e in eps[1:]], case.exit), case.exit * eps[5]

    return settle(build, LATEST)


def stress():
    """One change to Base each, with its own exit; none is a case."""
    return {
        "Price rules: service prices rise 4 points less a year from 2028": replace(
            BASE, price_cut=0.04, exit=20),
        "Fleet-wide LEAP fault: $5B of cash, engine profit 10% lower": replace(
            BASE, cash_call=5.0, engine_cut=0.10, exit=20),
        "The next narrowbody engine is lost": replace(BASE, exit=18),
        "Insurance and Polish bank take $10B": replace(BASE, cash_call=10.0),
        "GE9X loses $0.5B a year more": replace(BASE, extra_loss=0.5),
    }


def checks():
    return {
        "10 points more LEAP and less CFM56 in 2026 services sales": replace(BASE, leap_shift=0.10),
        "10 points less LEAP and more CFM56 in 2026 services sales": replace(
            BASE, leap_shift=-0.10),
        "Amortization of CPP counts as a cost": replace(BASE, amortized=True),
    }


MODEL = Model(PRICE, LATEST, CASES, forecast, stress, checks)
result, stress_rows, check_rows = MODEL.result, MODEL.stress_rows, MODEL.check_rows


if __name__ == "__main__":
    MODEL.show()
