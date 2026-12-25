"""Shared arithmetic for the BAM, BN, CEG and BRK-B cases, December 24, 2026 (decision 302).

Each company's script holds its own inputs. Bear is Base until 2028, has one bad year in 2029 and
then grows at Base's pace again. Base and Bull are the 2031 EPS published in the December 13 and 14
reports; Base's path is rebuilt from the formulas there, and Bull has only its 2031 figure. GE and
Safran use only grow, outcome and RENEWAL from here (decision 304).
"""

from collections.abc import Callable
from dataclasses import dataclass

NAMES = ("Bear", "Base", "Bull")
YEARS = range(2027, 2032)
RENEWAL = 0.076  # Baa bonds at 6.60% on December 22 (FRED), plus a point [est]


def grow(first, rates):
    line = [first]
    for rate in rates:
        line.append(line[-1] * (1 + rate))
    return line


def outcome(cash, worth, price):
    """Yearly return and the price for 15%: the exit value plus dividends at year ends 1 to 5."""

    def value(rate):
        paid = sum(d / (1 + rate) ** t for t, d in enumerate(cash, 1))
        return paid + worth / (1 + rate) ** 5

    low, high = -0.9, 2.0
    for _ in range(100):
        middle = (low + high) / 2
        low, high = (middle, high) if value(middle) > price else (low, middle)
    return low, value(0.15)


@dataclass(frozen=True)
class Case:
    exit: float
    eps: float  # 2031 owner EPS
    path: tuple = ()  # 2027-31; empty when only 2031 is published
    dividends: tuple | None = None  # US$ a share, 2027-31; None: the company's payout of EPS


@dataclass(frozen=True)
class Company:
    owner_2026: float
    price: float  # December 18, 2026 close
    latest: float  # December 22, 2026 close
    cases: dict[str, Case]
    stress: Callable[[], dict[str, Case]]  # changes to Bear, or the old Bear; none is a case
    payout: float = 0.0
    stakes: float = 0.0  # a share, added to the exit value

    def dividends(self, case):
        if case.dividends is not None:
            return case.dividends
        growth = (case.eps / self.owner_2026) ** 0.2
        return [self.payout * self.owner_2026 * growth**t for t in range(1, 6)]

    def rate(self, case, multiple=None, price=None):
        worth = (multiple or case.exit) * case.eps + self.stakes
        return outcome(self.dividends(case), worth, price or self.price)

    def result(self, name, price=None):
        case = self.cases[name]
        rows = [dict(year=y, eps=e) for y, e in zip(YEARS, case.path, strict=False)]
        rows = [*rows[:-1], dict(year=2031, eps=case.eps)]  # as published
        return rows, *self.rate(case, price=price)

    def stress_rows(self, price=None):
        for label, case in self.stress().items():
            yield label, case.exit, case.eps, self.rate(case, price=price)[0]

    def show(self, exits):
        print(f"2026 EPS {self.owner_2026:.2f}; closes {self.price} and {self.latest}")
        for name, case in self.cases.items():
            rows, rate, entry = self.result(name)
            print(f"\n{name}, {case.exit}x: 2031 EPS {case.eps:.4f}, {rate:.1%} at Dec 18, "
                  f"{self.result(name, self.latest)[1]:.1%} at Dec 22, 15% price ${entry:.0f}")
            print("  EPS", " ".join(f"{r['eps']:.2f}" for r in rows))
            print("  dividends", " ".join(f"{d:.2f}" for d in self.dividends(case)))
            print("  Dec 18 / Dec 22 at", {
                x: "{:.1%} / {:.1%}".format(*(self.rate(case, x, p)[0]
                                             for p in (self.price, self.latest)))
                for x in exits})
        print("\nStress tests, not cases")
        later = self.stress_rows(self.latest)
        for (label, multiple, eps, rate), (*_, last) in zip(self.stress_rows(), later, strict=True):
            print(f"{label}, at {multiple}x: 2031 EPS {eps:.2f}, {rate:.1%} / {last:.1%}")
