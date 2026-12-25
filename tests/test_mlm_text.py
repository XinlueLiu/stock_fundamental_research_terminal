"""MLM's text patterns (companies/MLM/kpis.yaml) against sentences read in its earnings
releases (8-K Ex. 99.1). Where only part of a sentence was read, "..." stands for the rest.
The older mix-adjusted wording was read only in summary: its case tests the pattern only
(confirm with `terminal textscan MLM`)."""

from pathlib import Path

import yaml

from terminal.judgment.adjustments import Adjustment
from terminal.metrics.textkpis import TextMetric, extract

ROOT = Path(__file__).resolve().parents[1]


def _metrics() -> dict[str, TextMetric]:
    cfg = yaml.safe_load((ROOT / "companies/MLM/kpis.yaml").read_text())
    return {m["id"]: TextMetric(**m) for m in cfg["text_metrics"]}


def _val(metric: str, text: str) -> dict[str, float]:
    got = extract(text, _metrics()[metric])
    assert got, f"{metric}: no match in {text[:60]!r}"
    return got[0]


def test_shipments_each_wording():
    cases = {
        "First-quarter aggregates shipments increased 12.4 percent to a first-quarter record "
        "43.9 million tons ...": 43.9,
        "Second-quarter aggregates shipments increased 17.0 percent to a record of 61.6 "
        "million tons, ...": 61.6,
        "Third-quarter aggregates shipments increased 15.9 percent to a record of 67.1 "
        "million tons ...": 67.1,
        "Fourth-quarter aggregates shipments increased 2.0 percent to 48.9 million tons, ...": 48.9,
    }
    for text, tons in cases.items():
        assert _val("agg_shipments", text) == {"agg_tons": tons}


def test_asp_reads_the_quarter_not_the_guidance_footnote():
    cases = {
        "Average selling price (ASP) of $23.70 per ton was in line with the prior-year "
        "quarter": 23.70,
        "ASP decreased 2.0 percent to $22.74 per ton, primarily reflecting acquisition-related "
        "mix headwinds.": 22.74,
        "Average selling price (ASP) increased 5.3 percent to $23.11 per ton.": 23.11,
    }
    for text, asp in cases.items():
        assert _val("agg_asp", text) == {"asp": asp}
    footnote = (
        "ASP change is based on aggregates average selling price and is in comparison to "
        "2025 ASP of $23.30 per ton."
    )
    assert extract(footnote, _metrics()["agg_asp"]) is None
    q3_26 = (
        "ASP decreased 3.6 percent to $22.41 per ton, primarily reflecting acquisition-related "
        "mix, ... in comparison to 2025 ASP of $23.30 per ton."
    )
    assert _val("agg_asp", q3_26) == {"asp": 22.41}


def test_mix_adjusted_price():
    q3_26 = (
        "Organic ASP increased 1.0 percent, while organic mix-adjusted ASP6 increased 2.7 percent."
    )
    assert _val("mix_adjusted_price", q3_26) == {"mix_adj_asp": 2.7}
    # Q2 2026 release (8-K 0001193125-26-324863), the footnote mark set apart as html_text gives it
    q2_26 = (
        "Organic ASP increased 2.1 percent and organic mix-adjusted ASP 7 increased 3.7 percent, "
        "reflecting continued strong organic shipment momentum ..."
    )
    assert _val("mix_adjusted_price", q2_26) == {"mix_adj_asp": 3.7}
    down = "... organic mix-adjusted ASP decreased 0.5 percent ..."
    assert _val("mix_adjusted_price", down) == {"mix_adj_asp": -0.5}
    older = "... or 7.6 percent on an organic mix-adjusted basis."
    assert _val("mix_adjusted_price", older) == {"mix_adj_asp": 7.6}


def test_adjustments_load_and_tie_to_the_releases():
    rows = yaml.safe_load((ROOT / "companies/MLM/adjustments.yaml").read_text())
    adj = [Adjustment(**r) for r in rows]
    assert len({a.id for a in adj}) == len(adj)
    by = {a.id: a for a in adj}
    # Q3 2026: the adjusted EPS reconciliation's items, $1.09 + $0.43 + $0.01 per share on
    # 65.1M diluted shares, take $3.94 GAAP EPS to $5.47 adjusted (within rounding).
    q3 = sum(
        by[f"mlm-2026q3-{k}"].amount_after_tax_musd
        for k in ("acq-costs", "step-up", "rationalization")
    )
    assert abs(3.94 - q3 / 65.1 - 5.47) < 0.02
    # Q1 2026: discontinued operations are $23.75 a share of the $25.06 total.
    assert abs(by["mlm-2026q1-discontinued"].amount_after_tax_musd / 60.4 - 23.75) < 0.02
    # every item comes out of owner EPS and diluted EPS and sits in net income
    for a in adj:
        assert a.eps_effect_usd() is not None and a.owner_effect_usd() is not None


def test_mlm_rounding_follows_the_precision_filed_each_year():
    # decision 168: thousands to Q3 2019, $0.1M from the FY2019 10-K, whole millions from 2024
    from terminal.checks import rules
    from terminal.company import load_company

    rnd = load_company(ROOT / "companies" / "MLM").config.rounding_tolerances
    tol = {
        p: rules.rounding_tolerance(rnd, "revenue", p, figures=3)["usd"]
        for p in ["2016Q2", "2019Q3", "2019Q4", "2020Q2", "2023Q4", "2024Q2", "2026Q3"]
    }
    assert tol == {
        "2016Q2": 1500,
        "2019Q3": 1500,
        "2019Q4": 150000,
        "2020Q2": 150000,
        "2023Q4": 150000,
        "2024Q2": 1.5e6,
        "2026Q3": 1.5e6,
    }
    # the run's fails: one unit each, now inside the tolerance; two units would still fail
    assert abs(122052000 - 122053000) < tol["2016Q2"] < 2000
    assert abs(890100000 - 890200000) < tol["2020Q2"] < 200000
    assert abs(1247000000 - 1246000000) < tol["2024Q2"] < 2e6
    # the fiscal year takes the coarsest unit filed that year (FY2019: the 10-K's $0.1M)
    assert rules.rounding_tolerance(rnd, "revenue", "2019FY", figures=5)["usd"] == 250000
    # diluted shares have their own entry: thousands to Q3 2019, then 0.1M (decision 180)
    assert rules.rounding_tolerance(rnd, "diluted_shares", "2019Q3")["usd"] == 500
    assert rules.rounding_tolerance(rnd, "diluted_shares", "2024FY")["usd"] == 50000
    assert rules.rounding_tolerance(rnd, "eps_diluted", "2024FY") is None


def test_mlm_eps_and_owner_eps_rebuild_from_the_filings(tmp_path):
    """Lue's Dec 12 rerun: diluted EPS rebuilt $0.01-0.03 high for 2016-2020 (two-class
    method, decision 169) and owner EPS off $0.010-0.015 in 2024 and 2026Q1 (net income in
    whole millions, shares in 0.1M; decision 180)."""
    from terminal import store
    from terminal.checks import framework_checks, rules
    from terminal.company import load_company

    rnd = load_company(ROOT / "companies" / "MLM").config.rounding_tolerances
    conn = store.connect(tmp_path / "t.db")
    rows = {  # period -> (start, end, type, net income, diluted shares, diluted EPS)
        # 10-K 0001193125-17-056282: $425,386K, 63,861K shares, $6.63; unvested $1,775K
        "2016FY": ("2016-01-01", "2016-12-31", "FY", 425386e3, 63861e3, 6.63),
        # the run: Q1 2024, net income in whole millions, 62.0M shares, owner EPS 1.9297
        "2024Q1": ("2024-01-01", "2024-03-31", "Q", 1035e6, 62.0e6, 16.69),
    }
    for fp, (s, e, pt, ni, sh, eps) in rows.items():
        conn.execute(
            'INSERT INTO periods (ticker, fiscal_period, period_type, start, "end") '
            "VALUES ('MLM', ?, ?, ?, ?)",
            (fp, pt, s, e),
        )
        vals = {"eps_diluted": eps, "net_income": ni, "diluted_shares": sh}
        if fp == "2024Q1":  # a one-off taken out: owner EPS from EPS, owner NI from NI
            vals |= {"owner_net_income": ni - 916e6, "owner_eps": 1.9297}
        for m, v in vals.items():
            derived = m.startswith("owner")
            conn.execute(
                "INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start, "
                '"end", value, unit, status, input_refs) VALUES '
                "('MLM', ?, 'reported', ?, ?, ?, ?, ?, 'USD', ?, ?)",
                (
                    m,
                    pt,
                    fp,
                    s,
                    e,
                    v,
                    "derived" if derived else "filed",
                    '["adj:x"]' if derived else "[]",
                ),
            )
    for concept, v in (
        ("NetIncomeLoss", 425386e3),
        ("ParticipatingSecuritiesDistributedAndUndistributedEarningsLossDiluted", 1775e3),
    ):
        conn.execute(
            'INSERT INTO facts (ticker, taxonomy, concept, unit, start, "end", value, form, '
            "accession, filed, is_original, is_latest) VALUES ('MLM', 'us-gaap', ?, 'USD', "
            "'2016-01-01', '2016-12-31', ?, '10-K', '0001193125-17-056282', '2017-02-24', 1, 1)",
            (concept, v),
        )
    conn.commit()
    eps = {r.period: r for r in rules.eps_rebuild(conn, "MLM", rounding=rnd)}
    assert eps["2016FY"].status == "pass"
    assert round(eps["2016FY"].actual, 4) == 6.6333  # $423,611K / 63,861K
    owner = {r.period: r for r in framework_checks.owner_eps_rebuild(conn, "MLM", rnd)}
    assert owner["2024Q1"].status == "pass" and "share rounding" in owner["2024Q1"].detail
    # without the rounding entries the 2024 quarter fails, as in the run
    assert framework_checks.owner_eps_rebuild(conn, "MLM")[0].status == "fail"
    # without the participating line, 2016 rebuilds from net income and fails ($6.661)
    conn.execute("DELETE FROM facts")
    assert {r.period: r.status for r in rules.eps_rebuild(conn, "MLM")}["2016FY"] == "fail"


def test_mlm_q1_2017_tax_rate_mis_tag_is_left_out():
    from terminal.company import load_company

    ex = load_company(ROOT / "companies" / "MLM").config.fact_exclusions
    assert [(str(e.start), str(e.end), e.value) for e in ex] == [
        ("2017-01-01", "2017-03-31", 0.265)
    ]
    assert round(14528 / 56835, 3) == 0.256  # Q1 2017 10-Q, $ thousands
