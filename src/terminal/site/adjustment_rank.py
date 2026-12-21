"""Rank site adjustment labels by their standalone effect on reported P/E."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Collection, Iterable, Mapping
from datetime import date
from math import isclose, isfinite, nan
from typing import TypedDict

from terminal.metrics.growth import range_start

_EPS = "ttm_eps_diluted"
_MATERIAL_CHANGE = 0.05


class AdjustmentRank(TypedDict):
    label: str
    pe_change: float | None
    material: bool


def rank_adjustments(
    items: Iterable[dict],
    valuation_bases: Mapping[str, Mapping[str, float | None]],
    history: Iterable[tuple[date, str]],
    *,
    as_of: date | None,
    current_basis: str | None,
    held: Collection[tuple[str, str]] = (),
) -> list[AdjustmentRank]:
    """Score every label using the latest close and trading dates in the preceding five years.

    Items and bases use the site's export shape. History pairs each trading date with its
    already-filed valuation basis; as_of and current_basis identify the current close and
    its basis. Pass the check gate's held (period, metric) keys. A score of None means that
    no pair of positive EPS values could be compared. Equal scores keep item-label order.
    """
    periods = _eligible_periods(history, as_of, current_basis)
    reported = {
        period: valuation_bases.get(period, {}).get(_EPS)
        for period in periods
        if (period, "eps_diluted") not in held and (period, _EPS) not in held
    }
    groups = defaultdict(list)
    for item in items:
        groups[item["label"]].append(item["bases"])

    ranked: list[AdjustmentRank] = []
    for label, bases in groups.items():
        changes = (
            _pe_change(eps, (base.get(period, {}).get(_EPS, 0.0) for base in bases))
            for period, eps in reported.items()
        )
        peak = max((change for change in changes if change is not None), default=None)
        ranked.append(
            {
                "label": label,
                "pe_change": peak,
                "material": _is_material(peak),
            }
        )
    return sorted(ranked, key=_rank_key, reverse=True)


def _eligible_periods(
    history: Iterable[tuple[date, str]], as_of: date | None, current_basis: str | None
) -> set[str]:
    if as_of is None:
        return set()
    cutoff = range_start(as_of, "5Y")
    periods = {period for day, period in history if cutoff <= day <= as_of}
    if current_basis is not None:
        periods.add(current_basis)
    return periods


def _pe_change(reported: float | None, deltas: Iterable[float | None]) -> float | None:
    if reported is None or not isfinite(reported) or reported <= 0:
        return None
    # An omitted delta is zero; an explicitly invalid delta invalidates the comparison.
    delta = sum(effect if effect is not None else nan for effect in deltas)
    excluded = reported - delta
    if not isfinite(excluded) or excluded <= 0:
        return None
    # The same close cancels in the relative P/E change: |reported / excluded - 1|.
    change = abs(delta) / excluded
    return change if isfinite(change) else None


def _is_material(change: float | None) -> bool:
    # Summing decimal EPS effects as floats can put an exact 5% a few bits above the cutoff.
    return (
        change is not None
        and change > _MATERIAL_CHANGE
        and not isclose(change, _MATERIAL_CHANGE, rel_tol=1e-15)
    )


def _rank_key(rank: AdjustmentRank) -> float:
    change = rank["pe_change"]
    return -1.0 if change is None else change
