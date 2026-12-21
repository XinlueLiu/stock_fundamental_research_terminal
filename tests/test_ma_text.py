"""MA's text patterns (companies/MA/kpis.yaml) against sentences read in its earnings
releases and 10-Q, as html_text gives them (tags become spaces)."""

from pathlib import Path

import yaml

from terminal.metrics.textkpis import TextMetric, extract

ROOT = Path(__file__).resolve().parents[1]


def _metrics() -> dict[str, TextMetric]:
    cfg = yaml.safe_load((ROOT / "companies/MA/kpis.yaml").read_text())
    return {m["id"]: TextMetric(**m) for m in cfg["text_metrics"]}


def _val(metric: str, text: str) -> dict[str, float]:
    got = extract(text, _metrics()[metric])
    assert got, f"{metric}: no match in {text[:60]!r}"
    return got[0]


def test_gdv_growth():
    assert _val(
        "gdv_growth", "Second-quarter gross dollar volume up 11 % and purchase volume up 9 %"
    ) == {"gdv_growth": 11}
    assert _val(
        "gdv_growth", "Second-quarter gross dollar volume down 10 % and purchase volume down 9 %"
    ) == {"gdv_growth": -10}
    assert _val(
        "gdv_growth",
        "Third quarter gross dollar volume up 7% and purchase volume up 9%, on a local",
    ) == {"gdv_growth": 7}
    assert _val(
        "gdv_growth",
        "A 14 % increase in gross dollar volume, on a local currency basis, to $ 1.7 trillion.",
    ) == {"gdv_growth": 14}
    assert _val(
        "gdv_growth",
        "Gross dollar volume growth of 8%, on a local currency basis, to $1.7 trillion.",
    ) == {"gdv_growth": 8}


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


def test_rebates_growth():
    assert _val(
        "rebates_growth",
        "A decrease in rebates and incentives of 10 %, or 7 % on a currency-neutral basis,",
    ) == {"rebates_growth": -10}
    assert _val(
        "rebates_growth", "Rebates and incentives growth of 6%, or 4% on a currency-neutral basis"
    ) == {"rebates_growth": 6}
    assert _val(
        "rebates_growth",
        "Rebates and incentives (contra-revenue) increase of 20%, or 26% on a currency-",
    ) == {"rebates_growth": 20}
    # 2016-2019 releases give no rate
    assert (
        extract(
            "partially offset by an increase in rebates and incentives, primarily due to new",
            _metrics()["rebates_growth"],
        )
        is None
    )
    assert _val(
        "pn_rebates_growth",
        "Payment network rebates and incentives increased 18%, as reported and on a",
    ) == {"pn_rebates_growth": 18}
    assert _val(
        "pn_growth", "Payment network net revenue increased 7%, or 10% on a currency-neutral basis"
    ) == {"pn_growth": 7}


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
    # Q1 2026 release: the drivers table only; 2022 releases: "increased 26%".
    table = (
        "Q1 2026 Key Business Drivers (YoY growth) Gross dollar volume Cross-border volume "
        "Switched transactions (local currency basis) (local currency basis) up 7% up 13% up 9%"
    )
    assert _val("crossborder_growth", table) == {"crossborder_growth": 13}
    assert _val(
        "rebates_growth", "Rebates and incentives (contra-revenue) increased 26%, or 29% on a"
    ) == {"rebates_growth": 26}
