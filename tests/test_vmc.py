"""Vulcan (VMC): one-offs tie to the adjusted EPS it reports, and the Operations figures
that a later recast or a second tagging could mix up."""

from pathlib import Path

import yaml

from terminal.checks import rules
from terminal.company import load_company
from terminal.judgment.adjustments import Adjustment
from terminal.judgment.kpis import ManualKpi
from terminal.metrics.kpis import load_config
from terminal.metrics.textkpis import extract

VMC = Path(__file__).resolve().parents[1] / "companies" / "VMC"

# Quarter: net earnings attributable to Vulcan ($M), diluted shares (M), and adjusted diluted EPS
# from continuing operations as each release prints it. 2016Q1 and 2017Q1 are six months less Q2
# ($1.32 - $0.90, $1.24 - $0.90; 8-K 0001144204-17-040004).
RELEASED = {
    "2016Q1": (40.158, 136.1, 0.42),
    "2016Q2": (124.709, 136.208, 0.90),
    "2016Q3": (142.024, 135.823, 1.02),
    "2016Q4": (112.6, 135.364, 0.69),
    "2017Q1": (44.921, 134.968, 0.34),
    "2017Q2": (120.139, 134.735, 0.90),
    "2017Q3": (108.579, 134.765, 1.04),
    "2017Q4": (327.546, 134.953, 0.74),
    "2018Q1": (52.979, 134.359, 0.44),
    "2018Q2": (159.652, 134.051, 1.23),
    "2018Q3": (179.151, 133.894, 1.40),
    "2018Q4": (124.023, 133.467, 0.99),
    "2019Q1": (63.299, 133.054, 0.46),
    "2019Q2": (197.558, 133.354, 1.48),
    "2019Q3": (215.713, 133.375, 1.68),
    "2019Q4": (141.092, 133.781, 1.08),
    "2020Q1": (60.258, 133.259, 0.47),
    "2020Q2": (209.916, 133.115, 1.60),
    "2020Q3": (199.788, 133.268, 1.56),
    "2020Q4": (114.518, 133.224, 1.07),
    "2021Q1": (160.6, 133.4, 0.69),
    "2021Q2": (195.3, 133.5, 1.57),
    "2021Q3": (176.9, 133.5, 1.54),
    "2021Q4": (137.9, 133.5, 1.25),
    "2022Q1": (91.8, 133.6, 0.73),
    "2022Q2": (187.3, 133.5, 1.53),
    "2022Q3": (177.1, 133.6, 1.78),
    "2022Q4": (119.4, 133.6, 1.08),
    "2023Q1": (120.7, 133.7, 0.95),
    "2023Q2": (308.6, 133.8, 2.29),
    "2023Q3": (276.5, 133.7, 2.29),
    "2023Q4": (227.4, 133.7, 1.46),
    "2024Q1": (102.7, 133.1, 0.80),
    "2024Q2": (308, 133.1, 2.35),
    "2024Q3": (207.6, 133, 2.22),
    "2024Q4": (293.7, 133.1, 2.17),
    "2025Q1": (128.9, 133, 1.00),
    "2025Q2": (320.9, 132.9, 2.45),
    "2025Q3": (374.9, 132.9, 2.84),
    "2025Q4": (252, 132.1, 1.70),
    "2026Q1": (165.5, 131.2, 1.35),
    "2026Q2": (323.4, 130.3, 2.59),
    "2026Q3": (362.3, 129.5, 2.83),
}


def _adjustments() -> list[Adjustment]:
    rows = yaml.safe_load((VMC / "adjustments.yaml").read_text(encoding="utf-8"))
    return [Adjustment(**r) for r in rows]


def _manual() -> dict[tuple[str, str], float]:
    rows = yaml.safe_load((VMC / "manual_kpis.yaml").read_text(encoding="utf-8"))
    entries = [ManualKpi(**r) for r in rows]
    out = {(k.metric, k.period): k.value for k in entries}
    assert len(out) == len(entries)  # no quarter entered twice
    return out


def test_clean_eps_is_the_adjusted_eps_vulcan_reports_every_quarter():
    adj = _adjustments()
    assert len({a.id for a in adj}) == len(adj)
    assert {a.period for a in adj} <= set(RELEASED)
    for period, (net, shares, released) in RELEASED.items():
        items = sum(a.amount_after_tax_musd for a in adj if a.period == period)
        # up to three per-share figures, each rounded to a cent by the release
        assert abs((net - items) / shares - released) < 0.0125, period
    for a in adj:
        assert a.eps_effect_usd() is not None and a.owner_effect_usd() is not None
        assert "stock" not in a.item.lower()  # stock pay stays a cost


def test_a_net_gain_is_taken_out_and_a_charge_put_back():
    by = {a.id: a for a in _adjustments()}
    gain = by["vmc-2021q1-ebitda-items"]  # $114.7M real estate gain, net of small charges
    assert gain.amount_pretax_musd > 0 and gain.amount_after_tax_musd > 0
    charge = by["vmc-2024q3-ebitda-items"]  # $86.6M impairment
    assert charge.amount_pretax_musd < 0 and charge.amount_after_tax_musd < 0


def test_operating_figures_as_filed():
    m = _manual()
    assert [m["agg_shipments", f"2026Q{q}"] for q in (1, 2, 3)] == [50.0, 59.9, 62.7]
    assert m["agg_cash_gp_per_ton", "2026Q3"] == 11.95
    # 2017 on the pension basis of 2018 ($5.14, first printed $5.17)
    assert m["agg_cash_gp_per_ton", "2017Q1"] == 5.14
    # not printed: left out, never worked out
    assert ("agg_price", "2016Q1") not in m and ("agg_mix_adj_price", "2023Q3") not in m


def test_segment_sales_never_match_the_outside_customer_figure():
    """The same segment is tagged with and without the operating-segments member: $1,822.5M of
    sales and $1,711.0M to outside customers (Q3 2026 10-Q 0001628280-26-068102)."""
    cfg = load_config(VMC)
    assert cfg is not None and cfg.ignore_dims == []
    for name, spec in cfg.metrics.items():
        if "_sales" in name:
            assert "us-gaap:OperatingSegmentsMember" in spec.dims.values(), name


def test_fourth_quarter_of_2022_comes_from_its_own_release():
    """The FY2024 10-K recast the year 2022 (Calcium inside Aggregates), not its nine months."""
    m = _manual()
    assert m["aggregates_sales", "2022Q4"] == 1259.3
    assert m["aggregates_gross_profit", "2022Q4"] == 327.1
    cfg = load_config(VMC)
    first = {c["id"]: c["traces"][0]["series"][0] for c in cfg.charts if c["id"][:7] == "segment"}
    assert first == {
        "segment_sales": "manual:aggregates_sales",
        "segment_gross_profit": "manual:aggregates_gross_profit",
    }


def test_mix_adjusted_price_reads_the_current_wording():
    pattern = load_config(VMC).text_metrics[0]
    q3_26 = (
        "Freight-adjusted selling prices increased 5 percent on a mix-adjusted basis (4 percent, "
        "or $0.82 per ton, on a reported basis)."
    )
    assert extract(q3_26, pattern)[0] == {"mix_adj_price": 5.0}


def test_debt_counts_the_part_due_within_a_year_and_amortization_stays_blank():
    c = load_company(VMC).config.concept_overrides
    assert c["long_term_debt"] == ["LongTermDebt"]  # LongTermDebtNoncurrent leaves out $400M
    assert c["intangible_amortization"] == []  # mostly mining rights: none added back (297)


def test_rounding_follows_the_unit_filed():
    rnd = load_company(VMC).config.rounding_tolerances
    quarters = ("2018Q3", "2022Q2")
    tol = {p: rules.rounding_tolerance(rnd, "revenue", p, figures=3)["usd"] for p in quarters}
    assert tol == {"2018Q3": 3000, "2022Q2": 150000}
    # FY2020 was last printed in $0.1M, its first three quarters in $ thousands
    assert rules.rounding_tolerance(rnd, "revenue", "2020FY", figures=5)["usd"] == 250000
    assert rules.rounding_tolerance(rnd, "revenue", "2020Q3", figures=3)["usd"] == 3000
