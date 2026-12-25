"""What GE Aerospace and Safran share, December 24, 2026 (decision 304).

Each owns half of CFM, which makes the CFM56 and LEAP engines, so the fleet inputs, the ordinary
airline downturn in Bear and the exits are the same in both. ge_dec2026.py and safry_dec2026.py hold
the rest. [filed] = company filing; [mgmt] = said by management; [est] = assumption.
"""

import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

from ordinary_bears_dec2026 import NAMES, grow, outcome

YEARS = range(2026, 2032)
EXITS = {"Bear": 20, "Base": 25, "Bull": 25}
# GE's engine profit fell from 2,147 to 2,060 in 2002 and from 3,923 to 3,304 in 2010, and was
# 2,148 in 2003 [filed]. Bear takes the average fall, then the 2003 recovery.
FALL = ((1 - 2060 / 2147) + (1 - 3304 / 3923)) / 2
BACK = 2148 / 2060 - 1


@dataclass(frozen=True)
class Fleet:
    """Yearly growth, 2027-31. CFM56 visits: about 2,400 a year to 2028 [mgmt], then [est]."""

    visits: tuple
    price: tuple  # CFM56 price and work per visit [est]
    leap: tuple  # LEAP services; visits grow about 25% a year to 2030 [mgmt], price [est]
    big: tuple  # big jets and other services [est]

    @property
    def cfm56(self):
        return [(1 + v) * (1 + p) - 1 for v, p in zip(self.visits, self.price, strict=True)]


HANDOVER = Fleet((0, 0, -0.04, -0.05, -0.06), (0.07, 0.07, 0.06, 0.06, 0.05),
                 (0.27, 0.27, 0.25, 0.22, 0.16), (0.10, 0.09, 0.08, 0.07, 0.07))
JETS_STAY_SCARCE = Fleet((0, 0, 0, 0, -0.02), (0.08, 0.08, 0.07, 0.07, 0.06),
                         (0.30, 0.30, 0.27, 0.24, 0.18), (0.12, 0.11, 0.10, 0.09, 0.08))
FLEETS = {"Bear": HANDOVER, "Base": HANDOVER, "Bull": JETS_STAY_SCARCE}


def services(sales_2026, split, fleet, price_cut=0.0):
    """CFM56, LEAP and other services sales for 2026-31, and what a price rule from 2028 costs."""
    rates = (fleet.cfm56, fleet.leap, fleet.big)
    lines = [grow(sales_2026 * part, r) for part, r in zip(split, rates, strict=True)]
    total = [sum(year) for year in zip(*lines, strict=True)]
    lost = [t * (1 - (1 - price_cut) ** max(0, i - 1)) for i, t in enumerate(total)]
    return lines, total, lost


def downturn(line):
    """Base until 2028, the ordinary fall in 2029, the recovery in 2030, then Base's growth."""
    low = line[2] * (1 - FALL)
    back = low * (1 + BACK)
    return [*line[:3], low, back, back * line[5] / line[4]]


def average_shares(start, prices, spent, issued=0.0):
    """Average shares in 2027-31 when `spent` buys at `prices`; `issued` a year goes to staff."""
    out, now = [], start
    for cash, price in zip(spent, prices, strict=True):
        end = now * (1 + issued) - cash / price
        out.append((now + end) / 2)
        now = end
    return out


@dataclass
class Run:
    rows: list  # one dict a year, 2026-31
    dividends: list  # US$ a listed share, paid in 2027-31
    exit: float
    cash: float = 0.0  # cash counted at the exit, US$ a listed share; none in the cases

    @property
    def eps(self):
        return self.rows[-1]["eps"]


def settle(build, price):
    """Shares are bought at prices that move evenly, in percent, from today's to the exit's.

    `build` returns a Run and its exit value in the currency of `price`.
    """
    target = price
    for _ in range(300):
        path = [price * (target / price) ** ((year + 0.5) / 5) for year in range(5)]
        run, worth = build(path)
        if abs(worth - target) < 1e-10:
            break
        target = worth
    return run


@dataclass(frozen=True)
class Model:
    price: float  # December 18, 2026 close
    latest: float  # December 22, 2026 close
    cases: dict
    forecast: Callable  # a case -> Run
    stress: Callable  # -> {label: case}; one change to Base each, none is a case
    checks: Callable = field(default=dict)  # -> {label: case}; how much an input matters

    def rate(self, run, multiple=None, price=None):
        worth = (multiple or run.exit) * run.eps + run.cash
        return outcome(run.dividends, worth, price or self.price)

    def result(self, name, price=None):
        """The rows for 2027-31, the yearly return and the price for 15%."""
        run = self.forecast(self.cases[name])
        return run.rows[1:], *self.rate(run, price=price)

    def _rows(self, cases, price):
        for label, case in cases.items():
            run = self.forecast(case)
            yield label, run.exit, run.eps, self.rate(run, price=price)[0]

    def stress_rows(self, price=None):
        yield from self._rows(self.stress(), price)

    def check_rows(self, price=None):
        yield from self._rows(self.checks(), price)

    def show(self, multiples=(18, 20, 22, 25)):
        for name in NAMES:
            run = self.forecast(self.cases[name])
            print(f"\n{name}, {run.exit}x: 2031 EPS {run.eps:.4f}, {self.rate(run)[0]:.1%} at "
                  f"Dec 18, {self.rate(run, price=self.latest)[0]:.1%} at Dec 22, 15% price "
                  f"${self.rate(run)[1]:.0f}")
            for key in run.rows[0]:
                print(f"  {key:22}" + "".join(f"{row[key]:9.2f}" for row in run.rows))
            print("  dividends", " ".join(f"{d:.2f}" for d in run.dividends))
            print("  Dec 18 / Dec 22 at", {
                m: "{:.1%} / {:.1%}".format(*(self.rate(run, m, p)[0]
                                             for p in (self.price, self.latest)))
                for m in multiples})
        for title, rows in (("Stress tests, not cases", self.stress_rows),
                            ("What moves Base", self.check_rows)):
            print("\n" + title)
            for (label, exit_, eps, first), (*_, last) in zip(
                    rows(), rows(self.latest), strict=True):
                print(f"{label}, at {exit_}x: 2031 EPS {eps:.2f}, {first:.1%} / {last:.1%}")
