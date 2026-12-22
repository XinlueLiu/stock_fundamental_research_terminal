"""MSFT short-lived equipment fleet proxy, FY27-FY32 (fiscal years end June 30).

Pure quarterly rollforward of short-lived purchases supplied for FY21 Q1-FY32 Q4.
Purchases are already multiplied by the short-lived share, commission one quarter
later, and stay active for a uniform economic service life (default 22 quarters).
There is no legacy stock before FY21. Research only: standard library, no database,
company, price or old-model imports. Inputs and outputs share the supplied units.

The annual stock rollforward is kept separate from demand: capacity revenue is
anchored to FY27 Azure demand per dollar of average active stock, scaled by average
stock and annual net yield change. There are no automatic top-ups when demand exceeds
capacity; realized revenue is capped at the ceiling and utilization is reported.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

START_FY = 21
END_FY = 32
YEARS = tuple(range(27, END_FY + 1))
LAG = 1
N_QUARTERS = 4 * (END_FY - START_FY + 1)


def _amount(value: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite non-negative number")
    amount = float(value)
    if not math.isfinite(amount) or amount < 0:
        raise ValueError(f"{name} must be a finite non-negative number")
    return amount


def _life(life: int) -> int:
    if isinstance(life, bool) or not isinstance(life, int) or life < 1:
        raise ValueError("life must be a positive integer number of quarters")
    return life


def _purchase_values(purchases: Sequence[float]) -> list[float]:
    try:
        values = list(purchases)
    except TypeError as exc:
        raise ValueError("purchases must be a sequence of dollar amounts") from exc
    return [_amount(value, f"purchases[{i}]") for i, value in enumerate(values)]


def _active_at(values: list[float], quarter: int, life: int) -> float:
    """Active commissioned dollars in a quarter, after that quarter's flows."""
    # A purchase at i commissions at i+1 and is no longer active at i+1+life.
    lo, hi = max(0, quarter - life), min(len(values), quarter)
    return sum(values[lo:hi])


def _retiring(values: list[float], year: int, life: int) -> float:
    """Retiring dollars for an already-validated sequence, year and life."""
    start = 4 * (year - START_FY)
    total = 0.0
    for quarter in range(start, start + 4):
        origin = quarter - LAG - life
        if origin < 0:
            continue  # No stock from before FY21.
        if origin >= len(values):
            raise ValueError(
                f"FY{year} retirement needs purchase index {origin}, "
                f"but only {len(values)} quarters are supplied"
            )
        total += values[origin]
    return total


def retiring(purchases: Sequence[float], year: int, life: int = 22) -> float:
    """Annual purchase dollars retiring (no longer active) in a fiscal year.

    Quarter q retires the vintage bought at q-1-life: one quarter to commission,
    then `life` active quarters, with retirement booked in the quarter it is no
    longer active. The sequence starts at FY21 Q1; an origin before FY21 contributes
    zero (no legacy). An origin past the supplied sequence raises ValueError instead
    of being counted as zero.
    """
    values = _purchase_values(purchases)
    life = _life(life)
    if isinstance(year, bool) or not isinstance(year, int) or year < START_FY:
        raise ValueError("year must be a fiscal-year integer from FY21 onward")
    return _retiring(values, year, life)


@dataclass(frozen=True)
class FleetYear:
    """One fiscal year of short-lived equipment stock and capacity revenue."""

    opening: float
    commissioned: float
    retiring: float
    renewal: float
    closing: float
    average: float
    ceiling: float
    realized: float
    required_yield: float
    utilization: float

    @property
    def expansion_net(self) -> float:
        """Net stock change: commissioned minus retiring dollars."""
        return self.commissioned - self.retiring

    @property
    def renewal_excess(self) -> float:
        """Commissioned dollars above retiring dollars."""
        return max(self.expansion_net, 0.0)

    @property
    def renewal_deficit(self) -> float:
        """Retiring dollars not covered by commissioning."""
        return max(-self.expansion_net, 0.0)

    @property
    def idle_capacity(self) -> float:
        """Revenue ceiling left unused; zero when ceiling binds."""
        return self.ceiling - self.realized

    @property
    def realized_per_stock(self) -> float:
        """Realized revenue per dollar of average active stock."""
        return self.realized / self.average if self.average else 0.0


def fleet(
    purchases: Sequence[float],
    demand: Mapping[int, float],
    life: int = 22,
    yield_change: float = 0.0,
) -> dict[int, FleetYear]:
    """Quarterly short-lived fleet rollforward and capacity-revenue proxy, FY27-FY32.

    purchases: 48 dollar amounts from FY21 Q1 through FY32 Q4, already scaled by the
    short-lived share. demand: unconstrained Azure demand for FY27..FY32 keyed 27..32;
    demand[27] is the FY27 Azure revenue anchor. life: economic service life in
    quarters, applied to every vintage. yield_change: annual net revenue-per-capacity
    yield change (e.g. 0.02 for +2% a year).
    """
    values = _purchase_values(purchases)
    if len(values) != N_QUARTERS:
        raise ValueError(
            f"purchases must have {N_QUARTERS} quarters (FY21 Q1-FY32 Q4), got {len(values)}"
        )
    life = _life(life)
    if isinstance(yield_change, bool) or not isinstance(yield_change, (int, float)):
        raise ValueError("yield_change must be a finite number greater than -1")
    change = float(yield_change)
    if not math.isfinite(change) or change <= -1.0:
        raise ValueError("yield_change must be a finite number greater than -1")
    if not isinstance(demand, Mapping):
        raise ValueError("demand must be a mapping keyed by FY27-FY32 (27..32)")
    if set(demand) != set(YEARS):
        raise ValueError("demand must have exactly the FY27-FY32 year keys 27..32")
    demands = {year: _amount(demand[year], f"demand[{year}]") for year in YEARS}
    if demands[27] <= 0:
        raise ValueError("demand[27] must be positive to set the FY27 Azure anchor")

    stock: dict[int, tuple[float, float, float, float, float, float]] = {}
    for year in YEARS:
        start = 4 * (year - START_FY)
        opening = _active_at(values, start - 1, life)
        commissioned = sum(values[q - LAG] for q in range(start, start + 4))
        retired = _retiring(values, year, life)
        renewal = min(commissioned, retired)
        closing = _active_at(values, start + 3, life)
        average = sum(_active_at(values, q, life) for q in range(start, start + 4)) / 4
        stock[year] = (opening, commissioned, retired, renewal, closing, average)

    anchor_average = stock[27][5]
    if anchor_average <= 0:
        raise ValueError("FY27 average active stock must be positive for the Azure anchor")
    anchor_revenue = demands[27]
    growth = 1.0 + change
    rows: dict[int, FleetYear] = {}
    for year in YEARS:
        opening, commissioned, retired, renewal, closing, average = stock[year]
        base_capacity = anchor_revenue * average / anchor_average
        ceiling = base_capacity * growth ** (year - 27)
        realized = min(demands[year], ceiling)
        utilization = realized / ceiling if ceiling > 0 else 0.0
        if year == 27:
            required_yield = 0.0
        elif base_capacity > 0:
            required_yield = (demands[year] / base_capacity) ** (1 / (year - 27)) - 1
        else:
            required_yield = 0.0 if demands[year] == 0 else math.inf
        rows[year] = FleetYear(
            opening=opening,
            commissioned=commissioned,
            retiring=retired,
            renewal=renewal,
            closing=closing,
            average=average,
            ceiling=ceiling,
            realized=realized,
            required_yield=required_yield,
            utilization=utilization,
        )
    return rows
