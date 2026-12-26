"""MA's text patterns (companies/MA/kpis.yaml) against sentences read in its earnings
releases and 10-Q, as html_text gives them (tags become spaces)."""

from pathlib import Path

import yaml

from terminal.metrics.textkpis import TextMetric, extract, split_word_reading

ROOT = Path(__file__).resolve().parents[1]


def _metrics() -> dict[str, TextMetric]:
    cfg = yaml.safe_load((ROOT / "companies/MA/kpis.yaml").read_text())
    return {m["id"]: TextMetric(**m) for m in cfg["text_metrics"]}


def _val(metric: str, text: str) -> dict[str, float]:
    got = extract(text, _metrics()[metric])
    assert got, f"{metric}: no match in {text[:60]!r}"
    return got[0]


def test_the_volume_table_and_cards():
    table = (
        "Worldwide less United States $ 919 (17.8) % (12.5) % 623 "
        "United States 464 (4.6) % (4.6) % 414 Worldwide 1,383 (13.7) % (10.0) % 1,036"
    )
    assert _val("gdv", table) == {"gdv_us": 464}
    assert _val("gdv_rest", table) == {"gdv_rest": 919}
    assert _val("gdv_growth_local", table) == {"gdv_growth_local": -10}
    text = "the company's customers had issued 3.8 billion Mastercard and Maestro-branded cards."
    assert _val("cards", text) == {"cards": 3.8}


def test_crossborder_growth_quarter_before_year_to_date():
    q2_2020 = (
        "A decrease in cross-border volume of 45 % on a local currency basis. ... Year to date: "
        "A decrease in cross-border volume of 29 % on a local currency basis."
    )
    assert _val("crossborder_growth", q2_2020) == {"crossborder_growth": -45}
    assert _val(
        "crossborder_growth",
        "An increase in cross-border volumes of 17 % on a local currency basis.",
    ) == {"crossborder_growth": 17}
    assert _val(
        "crossborder_growth", "Cross-border volume decline of 17% on a local currency basis."
    ) == {"crossborder_growth": -17}
    assert _val(
        "crossborder_growth", "Cross-border volume growth of 11% on a local currency basis."
    ) == {"crossborder_growth": 11}


def test_switched_growth():
    assert _val(
        "switched_growth", "An increase in switched transactions of 17 % , adjusted for the impact"
    ) == {"switched_growth": 17}
    assert _val("switched_growth", "A decrease in switched transactions of 10 %.") == {
        "switched_growth": -10
    }
    assert _val("switched_growth", "Switched transactions growth of 9%.") == {"switched_growth": 9}
    # 2016 releases give processed transactions, another measure
    assert (
        extract(
            "An increase in processed transactions of 14 %, to 13.7 billion;",
            _metrics()["switched_growth"],
        )
        is None
    )


def test_growth_without_currency():
    row = "Net revenue $3.3 $4.1 (19)% (17)% Operating expenses"
    assert _val("revenue_growth_neutral", row) == {"revenue_growth_neutral": -17}
    for text, rate in (
        ("Net revenue growth increased 13% as reported and 14% on a currency-neutral basis", 14),
        ("Net revenue growth increased 12% both as reported and on a currency-neutral basis", 12),
    ):
        assert _val("revenue_growth_neutral", text) == {"revenue_growth_neutral": rate}
    for tail, rate in (
        ("increased 7%, or 10% on a currency-neutral basis", 10),
        ("increased 13%, as reported and on a currency-neutral basis", 13),
        ("increased 11%, as reported and 9% on a currency-neutral basis", 9),
    ):
        got = _val("network_growth_neutral", f"Payment network net revenue {tail}")
        assert got == {"network_growth_neutral": rate}
        got = _val("services_growth_neutral", f"services and solutions net rev enue {tail}")
        assert got == {"services_growth_neutral": rate}
    margin = "Adjusted operating margin 1 60.5% 59.8% 0.7 ppt"
    assert _val("adjusted_margin", margin) == {"adjusted_margin": 60.5}


def test_a_split_word_does_not_hide_the_quarter():
    """The 2026Q3 release: 12%, the nine months, was read for the quarter's 11%."""
    text = (
        "Cross-border volume gro wth of 11% on a local currency basis. Year-to-date results: "
        "Cross-border volume growth of 12% on a local currency basis."
    )
    assert _val("crossborder_growth", text) == {"crossborder_growth": 11}
    plain = r"Cross-border volume (?P<dir>growth|decline) of ?(?P<x>\d+) ?%"
    old = TextMetric(id="x", patterns=[plain])
    assert extract(text, old)[0] == {"x": 12}
    assert split_word_reading(text, old)[0] == {"x": 11}
    assert split_word_reading(text.replace("gro wth", "growth"), old) is None


def test_assessments_table():
    row = (
        "key metrics related to the payment network: Three Months Ended September 30, "
        "Increase/(Decrease) Nine Months Ended September 30, Increase/(Decrease) "
        "Domestic assessments $ 3,211 $ 2,809 14% 13% $ 9,261 $ 8,256 12% 10% "
        "Cross-border assessments 3,841 3,313 16% 16% 10,491 8,756 20% 18% "
        "Transaction processing assessments 4,781 4,191 14% 14% 13,513 11,689 16% 14% "
        "Other network assessments 285 255 10% 10% 888 746 19% 17%"
    )
    assert _val("assessments", row) == {
        "domestic_assessments": 3211,
        "crossborder_assessments": 3841,
        "processing_assessments": 4781,
        "other_assessments": 285,
    }


def test_release_wordings_found_after_refill():
    # Q1 2026 release: the drivers table only.
    table = (
        "Q1 2026 Key Business Drivers (YoY growth) Gross dollar volume Cross-border volume "
        "Switched transactions (local currency basis) (local currency basis) up 7% up 13% up 9%"
    )
    assert _val("crossborder_growth", table) == {"crossborder_growth": 13}
