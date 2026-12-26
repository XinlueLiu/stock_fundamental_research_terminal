"""GE Aerospace (GE): one-offs tie to the adjusted EPS it reports, the recast segments never mix
with the old ones, and no multiple sets a price that held GE Vernova against figures without it."""

from datetime import date
from pathlib import Path

import pytest
import yaml

from terminal.checks import framework_checks
from terminal.company import load_company
from terminal.judgment.adjustments import Adjustment
from terminal.judgment.kpis import ManualKpi
from terminal.metrics import valuation
from terminal.metrics.kpis import load_config
from terminal.sec.typed import rows_of
from terminal.store import connect

GE = Path(__file__).resolve().parents[1] / "companies" / "GE"

# Quarter: diluted EPS, diluted shares (M) and adjusted EPS as GE printed them, all on the
# continuing-operations basis. 2023Q1: shares are twice the six months' 1,097M less Q2's 1,098M,
# adjusted EPS is $1.37 less $0.74.
RELEASED = {
    "2023Q1": (6.71, 1096, 0.63),
    "2023Q2": (-0.02, 1098, 0.74),
    "2023Q3": (0.24, 1099, 0.92),
    "2023Q4": (1.44, 1102, 0.65),
    "2024Q1": (1.40, 1103, 0.93),
    "2024Q2": (1.15, 1100, 1.20),
    "2024Q3": (1.70, 1093, 1.15),
    "2024Q4": (1.75, 1082, 1.32),
    "2025Q1": (1.83, 1078, 1.49),
    "2025Q2": (1.89, 1071, 1.66),
    "2025Q3": (2.02, 1065, 1.66),
    "2025Q4": (2.31 + 0.08, 1059, 1.57),  # year $8.14 less nine months $5.75
    "2026Q1": (1.81, 1054, 1.86),
    "2026Q2": (2.26, 1047, 2.02),
    "2026Q3": (2.20, 1041, 2.25),
}


def _adjustments() -> list[Adjustment]:
    rows = yaml.safe_load((GE / "adjustments.yaml").read_text(encoding="utf-8"))
    return [Adjustment(**r) for r in rows]


def _manual() -> dict[tuple[str, str], float]:
    rows = yaml.safe_load((GE / "manual_kpis.yaml").read_text(encoding="utf-8"))
    entries = [ManualKpi(**r) for r in rows]
    out = {(k.metric, k.period): k.value for k in entries}
    assert len(out) == len(entries)  # no quarter entered twice
    return out


def test_owner_eps_is_the_adjusted_eps_ge_reports_every_quarter():
    adj, m = _adjustments(), _manual()
    assert len({a.id for a in adj}) == len(adj)
    assert {a.period for a in adj} == set(RELEASED)
    for period, (eps, shares, released) in RELEASED.items():
        items = sum(a.eps_effect_usd() / 1e6 for a in adj if a.period == period)
        assert abs(eps - items / shares - released) < 0.0125, period  # EPS is rounded to a cent
        assert m["adj_eps", period] == released
    nine_months = sum(m["adj_eps", f"2026Q{q}"] for q in (1, 2, 3))
    assert round(nine_months, 2) == 6.13  # as GE prints it
    assert not any("stock-based" in a.item.lower() for a in adj)  # stock pay stays a cost, once


def test_preferred_redemption_is_taken_from_net_income_to_common():
    pref = {a.period: a for a in _adjustments() if a.id.endswith("-preferred")}
    assert {p: a.owner_effect_usd() / 1e6 for p, a in pref.items()} == {
        "2023Q1": -30,
        "2023Q3": -28,
    }


def test_segments_cover_only_figures_on_one_basis():
    m = _manual()
    # Q4 2025 was printed on the old segments only
    for k in ("ces_sales", "ces_profit", "ces_orders", "dpt_sales", "commercial_deliveries"):
        assert (k, "2025Q4") not in m, k
    assert m["leap_deliveries", "2025Q4"] == 562  # LEAP was not recast
    assert m["ces_sales", "2025Q3"] == 8521  # recast; $8,880M before
    for (k, p), v in m.items():
        if k == "ces_services":
            assert abs(v + m["ces_equipment", p] - m["ces_sales", p]) <= 1, p
    cfg = load_config(GE)
    assert cfg is not None and cfg.metrics == {}  # segment XBRL would mix the two
    assert m["leap_deliveries", "2026Q3"] == 535 and m["commercial_deliveries", "2026Q3"] == 690
    assert m["rpo_services", "2026Q3"] + m["rpo_equipment", "2026Q3"] == 212084


def _db(tmp_path, periods, quarters, facts=()):
    conn = connect(tmp_path / "t.db")
    for fp, s, e, filed in periods:
        conn.execute(
            'INSERT INTO periods (ticker, fiscal_period, period_type, start, "end", filed) '
            "VALUES ('GE', ?, 'Q', ?, ?, ?)",
            (fp, s, e, filed),
        )
    for fp, s, e, metric, v, refs in quarters:
        conn.execute(
            "INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start, "
            '"end", value, unit, status, input_refs) VALUES '
            "('GE', ?, 'reported', 'Q', ?, ?, ?, ?, 'USD', 'filed', ?)",
            (metric, fp, s, e, v, refs),
        )
    for concept, s, e, v in facts:
        conn.execute(
            'INSERT INTO facts (ticker, taxonomy, concept, unit, start, "end", value, form, '
            "accession, filed, is_original, is_latest) VALUES ('GE', 'us-gaap', ?, 'USD', ?, ?, "
            "?, '10-Q', 'a', '2024-10-22', 1, 1)",
            (concept, s, e, v),
        )
    conn.commit()
    return conn


def test_owner_eps_rebuilds_from_net_income_to_common(tmp_path):
    """2023Q3: $261M to common, not net income of $352M before $91M of preferred claims. With the
    one-offs out, $1,016M / 1,099M shares = $0.924."""
    q = ("2023Q3", "2023-07-01", "2023-09-30")
    rows = [
        (*q, "net_income", 261e6, "[]"),
        (*q, "diluted_shares", 1099e6, "[]"),
        (*q, "owner_net_income", 1016e6, "[]"),
        (*q, "owner_eps", 0.24 + 755 / 1099, '["adj:ge-2023q3-stakes"]'),
    ]
    num = ("NetIncomeLossAvailableToCommonStockholdersDiluted", *q[1:], 261e6)
    conn = _db(tmp_path, [(*q, "2024-10-22")], rows, [num])
    (r,) = framework_checks.owner_eps_rebuild(conn, "GE")
    assert r.status == "pass" and round(r.actual, 3) == 0.924


def test_no_multiple_before_the_first_filing_without_ge_vernova(tmp_path):
    cfg = load_company(GE).config
    assert cfg.multiples_start == date(2024, 7, 23)
    assert cfg.multiples_start > max(d.ex_date for d in cfg.price_distributions)
    q = ("2023Q4", "2023-10-01", "2023-12-31")
    conn = _db(tmp_path, [(*q, "2024-02-02")], [(*q, "stockholders_equity", 1e9, "[]")])
    for d in ("2024-03-28", "2024-07-22", "2024-07-23"):
        conn.execute(
            "INSERT INTO prices (ticker, date, close, source) VALUES ('GE', ?, 160, 't')", (d,)
        )
    conn.commit()
    assert len(valuation.history(conn, "GE")) == 3
    (only,) = valuation.history(conn, "GE", start=cfg.multiples_start)
    assert only["date"] == date(2024, 7, 23)


@pytest.mark.parametrize("ticker", ["SNPS", "SPGI", "MLM"])
def test_other_restated_companies_keep_their_multiples(ticker):
    assert load_company(GE.parent / ticker).config.multiples_start is None


def test_march_2024_balance_sheet_comes_from_the_8k_without_ge_vernova():
    """Typed under the tags the other quarters use, from a filing listed as on today's basis."""
    doc = yaml.safe_load((GE / "filed_quarters.yaml").read_text(encoding="utf-8"))
    cfg = load_company(GE).config
    rows = rows_of(doc, "GE", cfg.currency, cfg.fiscal_year_end, cfg.taxonomy)
    values = {concept: value for _, _, concept, _, _, _, value, *_ in rows}
    tags = [cfg.concept_overrides[m][0] for m in ("cash", "short_term_debt", "long_term_debt")]
    assert [values.pop(tag) for tag in tags] == [15.0e9, 1.0e9, 19.2e9]
    assert values == {}  # nothing else is typed
    assert {(r[5], r[8]) for r in rows} == {("2024-03-31", "0000040545-24-000166")}
    (basis,) = cfg.bases.restatements
    assert basis.recast_filings == ["0000040545-24-000166"]
