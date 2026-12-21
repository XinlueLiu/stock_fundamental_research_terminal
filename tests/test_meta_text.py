"""META's text patterns (companies/META/kpis.yaml) against sentences read in its 10-Qs and
10-Ks, as html_text gives them (tags become spaces)."""

from pathlib import Path

import yaml

from terminal.metrics.textkpis import TextMetric, extract

ROOT = Path(__file__).resolve().parents[1]


def _metrics() -> dict[str, TextMetric]:
    cfg = yaml.safe_load((ROOT / "companies/META/kpis.yaml").read_text())
    return {m["id"]: TextMetric(**m) for m in cfg["text_metrics"]}


def _val(metric: str, text: str) -> dict[str, float]:
    got = extract(text, _metrics()[metric])
    assert got, f"{metric}: no match in {text[:60]!r}"
    return got[0]


def test_dap_and_headcount_from_the_10q():
    q3_2026 = (
        "• Headcount was 66,775 as of September 30, 2026, a decrease of 15% year-over-year. "
        "Family of Apps Metrics • Family daily active people (DAP) was 3.64 billion on average "
        "for September 2026, an increase of 3% year-over-year."
    )
    assert _val("dap", q3_2026) == {"dap": 3.64e9}
    assert _val("headcount", q3_2026) == {"headcount": 66775}


def test_ad_impressions_and_price_quarter_first():
    q3_2026 = (
        "• Ad impressions delivered across our Family of Apps in the third quarter of 2026 "
        "increased by 10% year-over-year. • Average price per ad in the third quarter of 2026 "
        "increased by 14% year-over-year."
    )
    assert _val("ads_delivered_10q", q3_2026) == {"impressions_yoy_10q": 10}
    assert _val("price_per_ad_10q", q3_2026) == {"price_per_ad_yoy_10q": 14}
    q3_2022 = (
        "Ad impressions delivered across our Family of Apps in the third quarter of 2022 "
        "increased by 17% year-over-year, and the average price per ad in the third quarter of "
        "2022 decreased by 18% year-over-year."
    )
    assert _val("ads_delivered_10q", q3_2022) == {"impressions_yoy_10q": 17}
    assert _val("price_per_ad_10q", q3_2022) == {"price_per_ad_yoy_10q": -18}
    assert _val(
        "ads_delivered_10q",
        "number of ads delivered increased by 25% and 18% , respectively, as compared with",
    ) == {"impressions_yoy_10q": 25}
    assert _val(
        "price_per_ad_10q",
        "average price per ad increased by 7% and 19% , respectively, as compared with",
    ) == {"price_per_ad_yoy_10q": 7}
