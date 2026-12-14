"""Constellation's company files (companies/CEG): they load, the one-offs rebuild every
earnings release's reconciliation of GAAP net income to adjusted operating earnings
(decision 146), the manual series match it per share, and the Operations charts name only
series that exist."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import pytest
import yaml

from terminal.company import load_company
from terminal.metrics.kpis import load_config
from terminal.normalize.concepts import DERIVED_LABELS, FILED_METRICS
from terminal.valuation.scenarios import load_scenarios

DIR = Path(__file__).resolve().parent.parent / "companies" / "CEG"

# Each release's three-month reconciliation (8-K Ex. 99.1, $M as printed): GAAP net income
# attributable to common shareholders, adjusted operating earnings, diluted shares (M), GAAP
# diluted EPS, adjusted operating EPS. 2023 from the prior-year columns of the 2024 releases.
RELEASES = {
    "2023Q1": (96, 256, 328, 0.29, 0.78),
    "2023Q2": (833, 535, 325, 2.56, 1.64),
    "2023Q3": (731, 688, 323, 2.26, 2.13),
    "2023Q4": (-36, 555, 321, -0.11, 1.74),
    "2024Q1": (883, 579, 318, 2.78, 1.82),
    "2024Q2": (814, 531, 316, 2.58, 1.68),
    "2024Q3": (1200, 860, 314, 3.82, 2.74),
    "2024Q4": (852, 765, 314, 2.71, 2.44),
    "2025Q1": (118, 673, 314, 0.38, 2.14),
    "2025Q2": (839, 599, 314, 2.67, 1.91),
    "2025Q3": (930, 952, 313, 2.97, 3.04),
    "2025Q4": (432, 719, 313, 1.38, 2.30),
    "2026Q1": (1590, 972, 354, 4.49, 2.74),
    "2026Q2": (513, 920, 360, 1.42, 2.55),
    "2026Q3": (1835, 1792, 354, 5.19, 5.06),
}
# The twelve-month columns of the Q4 releases: (GAAP, adjusted). FY2023 GAAP is printed as
# $1,623M against $1,624M for its quarters (rounding).
YEARS = {"2023": (1623, 2034), "2024": (3749, 2735)}


def _by_quarter():
    by_q = defaultdict(list)
    for a in load_company(DIR).adjustments:
        by_q[a.period].append(a)
    return by_q


def test_company_files_load():
    co = load_company(DIR)
    cfg = co.config
    assert (cfg.ticker, cfg.cik, cfg.fiscal_year_end) == ("CEG", "0001868275", "12-31")
    assert cfg.splits == []
    assert len({a.id for a in co.adjustments}) == len(co.adjustments) == 118
    sf = load_scenarios(DIR)
    assert sf is not None and sf.base.owner_eps == pytest.approx(11.77)
    assert [s.id for s in sf.scenarios][0] == "base"
    assert sorted(s.fy_end_owner_eps for s in sf.scenarios) == [15.55, 16.25, 17.32, 18.58, 21.11]
    assert all(s.probability is None for s in sf.scenarios)


def test_every_release_ties():
    """GAAP net income less the items' effects (after tax) = adjusted operating earnings,
    to the dollar, in every quarter."""
    by_q = _by_quarter()
    assert set(by_q) == set(RELEASES)
    for q, (gaap, adjusted, *_rest) in RELEASES.items():
        clean = gaap - sum(a.amount_after_tax_musd for a in by_q[q])
        assert clean == pytest.approx(adjusted, abs=1e-9), q


def test_years_match_the_twelve_month_columns():
    for y, (gaap, adjusted) in YEARS.items():
        rows = [v for q, v in RELEASES.items() if q.startswith(y)]
        assert sum(r[0] for r in rows) == pytest.approx(gaap, abs=1.0), y
        assert sum(r[1] for r in rows) == adjusted, y


def test_every_item_reads_as_net_income_only():
    for a in load_company(DIR).adjustments:
        assert a.in_line_items == ["net_income"], a.id
        assert set(a.exclude_from) == {"owner_eps", "net_income", "eps_diluted", "ttm"}, a.id
        if a.id.endswith(("-taxonly", "-nci")):
            assert a.amount_pretax_musd == 0, a.id


def test_manual_eps_matches_the_releases():
    rows = yaml.safe_load((DIR / "manual_kpis.yaml").read_text())
    eps = {r["period"]: r["value"] for r in rows if r["metric"] == "adj_op_eps"}
    assert eps == {q: v[4] for q, v in RELEASES.items()}
    for metric in ("nuclear_gwh", "nuclear_cf"):
        assert {r["period"] for r in rows if r["metric"] == metric} == set(RELEASES)
    # adjusted earnings / diluted shares is within two cents of the printed EPS (the share
    # counts are printed rounded to the million)
    for q, (_g, adjusted, shares, _ge, adj_eps) in RELEASES.items():
        assert adjusted / shares == pytest.approx(adj_eps, abs=0.02), q


def test_every_chart_series_is_defined():
    cfg = load_config(DIR)
    assert cfg is not None and len(cfg.charts) == 7
    kpis = set(cfg.metrics) | set(cfg.derived)
    core = set(FILED_METRICS) | set(DERIVED_LABELS)
    rows = yaml.safe_load((DIR / "manual_kpis.yaml").read_text())
    manual = {r["metric"] for r in rows}
    for c in cfg.charts:
        for t in c["traces"]:
            refs = t.get("series")
            refs = refs if isinstance(refs, list) else [refs]
            for ref in refs + list(t.get("ratio") or []):
                if not ref:
                    continue
                kind, name = ref.split(":", 1)
                pool = {"kpi": kpis, "core": core, "manual": manual}[kind]
                assert name in pool, f"{c['id']}: {ref}"


def test_no_position_or_sizing_in_the_public_files():
    """Lue's position and sizing stay out of this public repository."""
    for p in DIR.glob("*.yaml"):
        text = p.read_text().lower()
        for word in ("position size", "half of tier", "3-4%", "~3–4%"):
            assert word not in text, f"{p.name}: {word}"


def test_eps_rebuilds_within_net_income_and_share_rounding(monkeypatch):
    """Lue's Mac run, Dec 12: FY2024 and FY2025 missed $0.01 (by $0.012 and $0.015) because
    net income and diluted shares are filed in whole millions (decisions 172-173)."""
    from terminal.checks import rules

    def row(value, status="filed"):
        return {"value": value, "status": status, "formula": None, "start": "s", "end": "e"}

    rows = {
        ("2024FY", "eps_diluted"): row(11.89),
        ("2024FY", "net_income"): row(3749e6),
        ("2024FY", "diluted_shares"): row(315e6),
        ("2025FY", "eps_diluted"): row(7.40),
        ("2025FY", "net_income"): row(2319e6),
        ("2025FY", "diluted_shares"): row(314e6),
    }
    monkeypatch.setattr(rules, "_q", lambda conn, ticker, *a, **k: rows)
    monkeypatch.setattr(rules, "eps_numerators", lambda conn, ticker: {})
    monkeypatch.setattr(rules, "ifrs_common_shares", lambda conn, ticker: {})  # decision 170
    monkeypatch.setattr(rules, "leading_numerators", lambda conn, ticker: {})  # decision 213
    tight = {r.period: r.status for r in rules.eps_rebuild(None, "CEG")}
    assert tight == {"2024FY": "fail", "2025FY": "fail"}
    rounding = load_company(DIR).config.rounding_tolerances
    # net income rounding alone ($0.5M over 314M shares, $0.0016) does not cover FY2025
    ni_only = {"net_income": rounding["default"]}
    alone = {r.period: r.status for r in rules.eps_rebuild(None, "CEG", rounding=ni_only)}
    assert alone["2025FY"] == "fail"
    checked = rules.eps_rebuild(None, "CEG", rounding=rounding)
    assert {r.status for r in checked} == {"pass"}
    assert all("share rounding" in r.detail for r in checked)
    # a reported EPS off by more than the rounding still fails: 315.3M shares at most moves
    # $11.90 by $0.019, so $11.85 is out
    rows[("2024FY", "eps_diluted")] = row(11.85)
    status = {r.period: r.status for r in rules.eps_rebuild(None, "CEG", rounding=rounding)}
    assert status["2024FY"] == "fail"
