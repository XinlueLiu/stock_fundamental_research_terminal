from copy import deepcopy
from datetime import date
from math import inf, nan

import pytest

from terminal.site.adjustment_rank import rank_adjustments

EPS = "ttm_eps_diluted"
AS_OF = date(2028, 2, 29)
CURRENT = "2027Q4"


def _item(label, item_id=None, **deltas):
    return {
        "id": item_id or label,
        "label": label,
        "bases": {period: {EPS: delta} for period, delta in deltas.items()},
    }


def _rank(items, *, history=(), held=(), as_of=AS_OF, current_basis=CURRENT, **eps):
    return rank_adjustments(
        items,
        {period: {EPS: value} for period, value in eps.items()},
        history,
        as_of=as_of,
        current_basis=current_basis,
        held=held,
    )


def test_current_or_used_pit_basis_in_five_year_window():
    items = [
        _item("Outside", **{"2022Q3": 5}),
        _item("Current only", **{CURRENT: 6}),
        _item("History only", **{"2022Q4": 7}),
        _item("After latest close", **{"2028Q1": 9}),
        _item("Never used", **{"2023Q1": 9}),
    ]
    history = [
        (date(2023, 2, 27), "2022Q3"),
        (date(2023, 2, 28), "2022Q4"),  # Inclusive, even when the cutoff clamps a leap day.
        (date(2023, 3, 1), "2022Q4"),
        (date(2028, 3, 1), "2028Q1"),
    ]
    eps = dict.fromkeys(["2022Q3", "2022Q4", "2023Q1", CURRENT, "2028Q1"], 10)

    ranked = _rank(items, history=history, **eps)

    assert [(row["label"], row["material"]) for row in ranked] == [
        ("History only", True),
        ("Current only", True),
        ("Outside", False),
        ("After latest close", False),
        ("Never used", False),
    ]
    assert [row["pe_change"] for row in ranked] == pytest.approx([7 / 3, 6 / 4, 0, 0, 0])


def test_same_label_effects_sum_and_cancel_with_stable_ties_and_unchanged_ids():
    items = [
        _item("Recurring", "a", **{CURRENT: 3}),
        _item("One-off", "b", **{CURRENT: 6}),
        _item("Recurring", "c", **{CURRENT: 3}),
        _item("Offsetting", "d", **{CURRENT: 8}),
        _item("Offsetting", "e", **{CURRENT: -8}),
        _item("recurring", "f", **{CURRENT: 3}),
    ]
    original = deepcopy(items)

    ranked = _rank(items, **{CURRENT: 100})

    assert [row["label"] for row in ranked] == ["Recurring", "One-off", "recurring", "Offsetting"]
    assert [row["material"] for row in ranked] == [True, True, False, False]
    assert [row["pe_change"] for row in ranked] == pytest.approx([6 / 94, 6 / 94, 3 / 97, 0])
    assert items == original


@pytest.mark.parametrize(
    ("reported", "delta", "effect", "material"),
    [
        (105, 5, 0.05, False),
        (104.99, 5, 5 / 99.99, True),
        (95, -5, 0.05, False),
        (94.99, -5, 5 / 99.99, True),
    ],
)
def test_threshold_is_strict_and_relative_to_reported_pe(reported, delta, effect, material):
    (rank,) = _rank([_item("Switch", **{CURRENT: delta})], **{CURRENT: reported})

    assert rank["pe_change"] == pytest.approx(effect)
    assert rank["material"] is material


def test_aggregate_at_exact_threshold_is_not_promoted_by_float_roundoff():
    items = [
        _item("Recurring", "a", **{CURRENT: 0.1}),
        _item("Recurring", "b", **{CURRENT: 0.2}),
    ]

    (rank,) = _rank(items, **{CURRENT: 6.3})

    assert rank["pe_change"] == pytest.approx(0.05)
    assert rank["material"] is False


@pytest.mark.parametrize(
    ("reported", "delta"),
    [
        (None, 1),
        (0, -1),
        (-1, -2),
        (inf, 1),
        (nan, 1),
        (1, None),
        (1, inf),
        (1, nan),
        (1, 1),
        (1, 2),
    ],
)
def test_invalid_reported_or_excluded_eps_does_not_drop_label(reported, delta):
    ranked = _rank([_item("Switch", **{CURRENT: delta})], **{CURRENT: reported})

    assert ranked == [{"label": "Switch", "pe_change": None, "material": False}]


def test_unscorable_is_distinct_from_zero_and_valid_history_survives_held_current():
    items = [
        _item("No comparison", **{CURRENT: 8, "2026Q4": 10}),
        _item("No effect", **{CURRENT: 8}),
        _item("History still counts", **{CURRENT: 8, "2026Q4": 6}),
    ]
    kwargs = {
        "history": [(date(2027, 4, 1), "2026Q4")],
        "held": {(CURRENT, "eps_diluted"): "held by check"},
        CURRENT: 10,
        "2026Q4": 10,
    }

    assert _rank(items, **kwargs) == [
        {"label": "History still counts", "pe_change": 1.5, "material": True},
        {"label": "No effect", "pe_change": 0.0, "material": False},
        {"label": "No comparison", "pe_change": None, "material": False},
    ]


def test_missing_basis_and_missing_close_keep_all_labels_unscorable():
    items = [_item("First"), _item("Second", **{CURRENT: 6})]
    expected = [
        {"label": label, "pe_change": None, "material": False} for label in ("First", "Second")
    ]

    assert _rank(items) == expected
    assert _rank(items, as_of=None, **{CURRENT: 10}) == expected
