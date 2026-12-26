"""BAM's figures against its own statements (data check of Dec 25, 2026): net income is the common
stockholders' share, debt the borrowing lines without the
consolidated funds' (decision 311), operating income worked out from the printed
costs, and nothing from BAM Ltd's 2024 filings as the 25% holder."""

from datetime import date
from pathlib import Path

import pytest

from terminal.checks import verify
from terminal.company import load_company
from terminal.normalize.build import Builder, FactIndex, V
from terminal.normalize.concepts import FILED_METRICS, OPT_IN
from terminal.store import connect

ROOT = Path(__file__).resolve().parents[1]
CO = load_company(ROOT / "companies" / "BAM")

# As printed, $M: revenue, pay, other operating, G&A, carried interest pay (cost +), interest,
# funds' interest, other income, associates, funds' other income, pre-tax income -> result.
# 10-Qs 0001628280-26-071827 (2026Q3), -26-054933 (2026Q2) and -25-050749 (2025Q3).
PRINTED = {
    "2026Q3": (2149, 513, 157, 75, 87, 58, 25, 1741, 261, 94, 3330, 1317),
    "2026Q2": (1753, 405, 118, 25, 51, 53, 7, -29, 199, 70, 1334, 1154),
    "2025Q3": (1252, 379, 87, 23, -20, 20, 6, -107, 110, 10, 770, 783),
}


@pytest.mark.parametrize("period", PRINTED)
def test_operating_income_from_the_printed_costs(period):
    rule = CO.config.operating_income_from_costs
    names = ["revenue", *rule.costs, *rule.nonoperating_costs, *rule.nonoperating_income]
    val = {
        k: V(v, "filed", k, None, [k])
        for k, v in zip([*names, "pretax_income"], PRINTED[period], strict=False)
    }
    b = Builder.__new__(Builder)
    b.cfg = CO.config
    none = V.null("not on the statement")
    filed = {m: val.get(m, none) for m in ("revenue", "cost_of_revenue", "pretax_income")}
    filed["operating_income"] = none
    b._operating_income_from_costs(filed, val.__getitem__)
    got = filed["operating_income"]
    assert got.value == got.alt == PRINTED[period][-1]
    assert "cost_of_revenue" not in got.formula


def _conn():
    """The machine's own database: the filings' facts are not in git."""
    if not (ROOT / "data" / "terminal.db").is_file():
        pytest.skip("no database on this machine")
    conn = connect(ROOT / "data" / "terminal.db")
    if not conn.execute("SELECT 1 FROM facts WHERE ticker='BAM' LIMIT 1").fetchone():
        pytest.skip("no BAM filings on this machine")
    return conn


def _built():
    idx = FactIndex(_conn(), "BAM", CO.config.fact_exclusions)
    values = Builder(idx, CO).build().values
    return lambda m: {
        fp: v.value and round(v.value / 1e6, 3)
        for (view, fp, metric), v in values.items()
        if view == "reported" and metric == m
    }


def test_the_build_matches_the_statements():
    get = _built()
    assert get("net_income") == {
        "2024Q1": 441, "2024Q2": 495, "2024Q3": 544, "2024Q4": 688, "2024FY": 2168,
        "2025Q1": 581, "2025Q2": 620, "2025Q3": 724, "2025Q4": 560, "2025FY": 2485,
        "2026Q1": 617, "2026Q2": 904, "2026Q3": 2645,
    }  # fmt: skip
    debt = {k: v for k, v in get("total_debt").items() if k.endswith(("Q1", "Q2", "Q3", "Q4"))}
    assert debt == {
        "2024Q1": None, "2024Q2": None, "2024Q3": None, "2024Q4": 0, "2025Q1": 235,
        "2025Q2": 743, "2025Q3": 1486, "2025Q4": 2478, "2026Q1": 2478, "2026Q2": 3466,
        "2026Q3": 4311,
    }  # fmt: skip
    cash = get("cash")  # the business's, not the 25% holder's $10M; without the funds' $51M
    assert (cash["2024Q2"], cash["2026Q1"]) == (1931, 1045)
    # 9M 2024 $5M less Q1 $3M less Q3 $2M: the half-year filed ($127M) is excluded
    assert get("capex")["2024Q2"] == 0 and get("fcf")["2024Q2"] == 393


def test_quarterly_eps_ties_to_net_income():
    get = _built()
    ni, sh = get("net_income"), get("diluted_shares")
    rows = _conn().execute(
        "SELECT fiscal_period, value FROM quarters WHERE ticker='BAM' AND metric='eps_diluted' "
        "AND view='reported' AND period_type='Q' AND value IS NOT NULL"
    )
    eps = dict(rows.fetchall())
    assert len(eps) == 11
    for fp, v in eps.items():
        assert ni[fp] / sh[fp] == pytest.approx(v, abs=0.0051), fp


def test_tie_out_reads_the_companys_own_line_first(monkeypatch, tmp_path):
    """A metric with its own concepts is tied to those, not to the default tag's other figure."""
    from terminal.sec import archive, xbrl
    from terminal.sec.xbrl import Fact

    conn = connect(tmp_path / "t.db")
    s, e = date(2026, 7, 1), date(2026, 9, 30)
    conn.execute(
        'INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start, "end", '
        "value, unit, status, concept) VALUES ('BAM', 'net_income', 'reported', 'Q', '2026Q3', "
        "?, ?, 2645e6, 'USD', 'filed', 'NetIncomeLossAvailableToCommonStockholdersBasic')",
        (s.isoformat(), e.isoformat()),
    )
    conn.execute(
        'INSERT INTO periods (ticker, fiscal_period, period_type, start, "end", filing_accn, '
        "filed, basis) VALUES ('BAM', '2026Q3', 'Q', ?, ?, 'a', '2026-11-09', 'as_first_filed')",
        (s.isoformat(), e.isoformat()),
    )
    conn.execute(
        "INSERT INTO archive (ticker, accession, form, filed, report_date, doc, kind, sha256, "
        "bytes, archived_at, complete) VALUES ('BAM', 'a', '10-Q', '2026-11-09', '2026-09-30', "
        "'x.xml', 'xbrl', '', 0, '', 1)"
    )
    (tmp_path / "x.xml").write_text("")
    common = "us-gaap:NetIncomeLossAvailableToCommonStockholdersBasic"
    facts = [
        Fact(concept, value, "USD", s, e)
        for concept, value in (("us-gaap:NetIncomeLoss", 2999e6), (common, 2645e6))
    ]
    monkeypatch.setattr(archive, "path_of", lambda *a: tmp_path / "x.xml")
    monkeypatch.setattr(xbrl, "parse_instance", lambda _b: facts)
    tie = lambda **kw: [r.status for r in verify.filing_tieout(conn, tmp_path, "BAM", "1", **kw)]  # noqa: E731
    assert tie(overrides=CO.config.concept_overrides) == ["pass"]
    assert "fail" in tie()


def test_compensation_has_no_default_concept():
    """Elsewhere pay sits inside other cost lines, so a default tag would count it twice."""
    assert "personnel" in OPT_IN and FILED_METRICS["personnel"].candidates == ()
    assert "personnel" in CO.config.concept_overrides


def test_fulfillment_has_no_default_concept():
    """Amazon prints it as a line of its own; elsewhere it is inside cost of revenue."""
    assert "fulfillment" in OPT_IN and FILED_METRICS["fulfillment"].candidates == ()
    config = load_company(ROOT / "companies" / "AMZN").config
    assert config.concept_overrides["fulfillment"] == ["amzn:FulfillmentExpense"]
