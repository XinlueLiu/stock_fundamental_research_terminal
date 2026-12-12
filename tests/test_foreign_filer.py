"""A 20-F filer reporting under IFRS in NT$, priced per ADR (decision 109): its facts load,
its calendar has quarters, and every value is translated to US$ per ADR before it is
written."""

from __future__ import annotations

import json
from datetime import date, timedelta

import httpx
import pytest
from pydantic import ValidationError

from terminal import pipeline
from terminal.checks import rules
from terminal.company import Company, CompanyConfig, ThesisFile
from terminal.config import Paths
from terminal.normalize.build import Builder, FactIndex, write
from terminal.normalize.fx import Rates, is_translated, translate
from terminal.sec.facts import store_facts
from terminal.store import connect

# Daily NT$ per US$: 32 in Q1 2025, 31 in Q2, 30 in Q3, 33 in Q4 (each day of the quarter).
LEVELS = {1: 32.0, 2: 31.0, 3: 30.0, 4: 33.0}


def rates(last: date = date(2025, 12, 31)) -> Rates:
    rows, d = [], date(2024, 1, 1)
    while d <= last:
        q = (d.month - 1) // 3 + 1
        rows.append((d, LEVELS[q] if d.year == 2025 else 30.0))
        d += timedelta(days=1)
    return Rates.of("DEXTAUS", rows)


def row(start, end, val, accn, filed, form):
    r = {"end": end, "val": val, "accn": accn, "filed": filed, "form": form}
    if start:
        r["start"] = start
    return r


Q = [("2025-01-01", "2025-03-31"), ("2025-04-01", "2025-06-30"), ("2025-07-01", "2025-09-30")]
FILED = ["2025-04-20", "2025-07-20", "2025-10-20"]


def flows(per_q: float, fy: float, fy24: float, ytd9: float | None = None) -> list[dict]:
    """Three 6-K quarters (3-month and year-to-date), the 2025 20-F and the 2024 20-F."""
    out = []
    for i, (s, e) in enumerate(Q):
        ytd = ytd9 if (i == 2 and ytd9 is not None) else per_q * (i + 1)
        out.append(row(s, e, per_q, f"k{i}", FILED[i], "6-K"))
        out.append(row("2025-01-01", e, ytd, f"k{i}", FILED[i], "6-K"))
    out.append(row("2025-01-01", "2025-12-31", fy, "f25", "2026-04-15", "20-F"))
    out.append(row("2024-01-01", "2024-12-31", fy24, "f24", "2025-04-15", "20-F"))
    return out


B = 1e9  # money and share facts are in billions; checks work to the US$1M


def billions(rows: list[dict]) -> list[dict]:
    return [r | {"val": r["val"] * B} for r in rows]


def payload(revenue_ytd9: float | None = None) -> dict:
    ifrs = {
        "Revenue": {"TWD": billions(flows(100.0, 400.0, 300.0, revenue_ytd9))},
        "ProfitLossAttributableToOwnersOfParent": {"TWD": billions(flows(50.0, 200.0, 150.0))},
        "CashFlowsFromUsedInOperatingActivities": {"TWD": billions(flows(60.0, 240.0, 180.0))},
        "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities": {
            "TWD": billions(flows(30.0, 120.0, 90.0))
        },
        "DilutedEarningsLossPerShare": {"TWD/shares": flows(0.5, 2.0, 1.5)},
        "AdjustedWeightedAverageShares": {"shares": billions(flows(100.0, 100.0, 100.0))},
        "CashAndCashEquivalents": {
            "TWD": billions([row(None, "2025-12-31", 330.0, "f25", "2026-04-15", "20-F")])
        },
    }
    ifrs = {concept: {"units": units} for concept, units in ifrs.items()}
    return json.loads(json.dumps({"facts": {"ifrs-full": ifrs, "dei": {}}}))


def config(**kw) -> CompanyConfig:
    base = dict(
        ticker="TSX",
        name="Test foundry",
        cik="1",
        fiscal_year_end="12-31",
        coverage_start="2024Q1",
        currency="TWD",
        taxonomy="ifrs-full",
        fx_series="DEXTAUS",
        adr_ratio=5,
    )
    return CompanyConfig(**(base | kw))


def built(tmp_path, revenue_ytd9: float | None = None):
    conn = connect(tmp_path / "t.db")
    store_facts(conn, "TSX", payload(revenue_ytd9))
    company = Company(config=config(), adjustments=[], manual_kpis=[], thesis=ThesisFile())
    res = Builder(FactIndex(conn, "TSX"), company).build()
    out = translate(res, rates(), "TWD", 5)
    write(conn, "TSX", out)
    return conn, res, out


def val(res, fp, metric, view="reported"):
    return res.values[(view, fp, metric)]


def test_ifrs_facts_load_and_build_in_the_filing_currency(tmp_path):
    _, res, _ = built(tmp_path)
    assert [q.label for q in res.quarters][:4] == ["2024Q1", "2024Q2", "2024Q3", "2024Q4"]
    assert val(res, "2025Q1", "revenue").value == 100 * B
    assert val(res, "2025Q4", "revenue").value == 100 * B  # FY minus nine months
    assert val(res, "2025FY", "revenue").value == 400 * B
    assert val(res, "2025Q2", "eps_diluted").value == 0.5


def test_quarters_are_translated_at_the_quarter_average_and_per_adr(tmp_path):
    _, _, out = built(tmp_path)
    rev = val(out, "2025Q2", "revenue")
    assert rev.value == pytest.approx(100 * B / 31)
    assert rev.status == "derived" and is_translated(rev.formula)
    assert "DEXTAUS average 2025-04-01..2025-06-30" in rev.formula
    assert "fx:DEXTAUS:2025-04-01..2025-06-30" in rev.refs
    assert val(out, "2025Q3", "eps_diluted").value == pytest.approx(0.5 * 5 / 30)
    assert val(out, "2025Q3", "diluted_shares").value == pytest.approx(20 * B)
    assert val(out, "2025Q3", "fcf").value == pytest.approx(30 * B / 30)


def test_fiscal_year_flows_add_up_and_balances_use_the_year_end_rate(tmp_path):
    _, _, out = built(tmp_path)
    qs = [val(out, f"2025Q{i}", "revenue").value for i in range(1, 5)]
    assert val(out, "2025FY", "revenue").value == pytest.approx(sum(qs))
    assert val(out, "2025FY", "cash").value == pytest.approx(330 * B / 33)
    # owner EPS for the year is the sum of the translated quarters (convention a)
    owner = [val(out, f"2025Q{i}", "owner_eps").value for i in range(1, 5)]
    assert val(out, "2025FY", "owner_eps").value == pytest.approx(sum(owner))
    # the filed annual EPS is translated at net income's effective rate (the quarters'
    # harmonic mean here, 31.46), not the year's simple average (31.5), so net income /
    # shares still rebuilds it
    effective = 200 / sum(50 / LEVELS[q] for q in LEVELS)
    eps = val(out, "2025FY", "eps_diluted")
    assert eps.value == pytest.approx(2.0 * 5 / effective)
    assert "net income's effective rate" in eps.formula and is_translated(eps.formula)


def test_checks_still_see_the_filing_currency_tie_out(tmp_path):
    conn, _, _ = built(tmp_path)
    qs = {r.period: r.status for r in rules.quarter_sum(conn, "TSX") if r.metric == "revenue"}
    assert qs["2025FY"] == "pass"
    eps = {r.period: r.status for r in rules.eps_rebuild(conn, "TSX")}
    assert eps["2025Q2"] == "pass" and eps["2025FY"] == "pass"

    # nine months filed as NT$360B against three NT$100B quarters: the quarters add up to
    # NT$340B against a NT$400B year, about US$1.9B apart after translation, so the check
    # must still flag it
    (tmp_path / "off").mkdir()
    conn2, _, _ = built(tmp_path / "off", revenue_ytd9=360.0)
    bad = {r.period: r.status for r in rules.quarter_sum(conn2, "TSX") if r.metric == "revenue"}
    assert bad["2025FY"] != "pass"


def test_annual_only_year_has_empty_quarters_not_a_twelve_month_q1(tmp_path):
    _, res, out = built(tmp_path)
    q1 = res.periods["2024Q1"]
    assert (q1.start, q1.end) == (date(2024, 1, 1), date(2024, 3, 31))
    assert val(res, "2024Q1", "revenue").value is None
    assert val(out, "2024FY", "revenue").value == pytest.approx(300 * B / 30)
    assert val(out, "2024FY", "owner_eps").value is None  # no quarters to add up


def test_a_period_the_rates_do_not_cover_is_blank(tmp_path):
    conn = connect(tmp_path / "t.db")
    store_facts(conn, "TSX", payload())
    company = Company(config=config(), adjustments=[], manual_kpis=[], thesis=ThesisFile())
    res = Builder(FactIndex(conn, "TSX"), company).build()
    out = translate(res, rates(last=date(2025, 9, 30)), "TWD", 5)
    assert val(out, "2025Q3", "revenue").value == pytest.approx(100 * B / 30)
    q4 = val(out, "2025Q4", "revenue")
    assert q4.value is None and "no DEXTAUS rate" in q4.null_reason


def test_rates_need_both_ends_of_the_window():
    r = Rates.of("X", [(date(2025, 1, 2), 30.0), (date(2025, 3, 28), 32.0)])
    assert r.average(date(2025, 1, 1), date(2025, 3, 31)) == 31.0
    assert r.average(date(2025, 1, 1), date(2025, 6, 30)) is None
    assert r.at(date(2025, 3, 31)) == 32.0
    assert r.at(date(2025, 4, 30)) is None


def test_config_needs_a_rate_series_for_another_currency():
    with pytest.raises(ValidationError, match="fx_series"):
        config(fx_series=None)
    with pytest.raises(ValidationError, match="taxonomy"):
        config(taxonomy="ifrs")
    assert (
        CompanyConfig(
            ticker="A", name="A", cik="1", fiscal_year_end="12-31", coverage_start="2024Q1"
        ).fx_series
        is None
    )


def test_fetch_stores_the_rate_series_and_the_build_needs_it(tmp_path):
    (tmp_path / "pyproject.toml").write_text("")
    conn = connect(tmp_path / "t.db")
    store_facts(conn, "TSX", payload())
    company = Company(config=config(), adjustments=[], manual_kpis=[], thesis=ThesisFile())
    ctx = pipeline.Context(Paths(tmp_path), company, conn)
    res = Builder(FactIndex(conn, "TSX"), company).build()
    with pytest.raises(RuntimeError, match="no DEXTAUS rates"):
        pipeline._translated(ctx, res)

    days = [d for d in rates().days if d.year == 2025]
    text = "observation_date,DEXTAUS\n" + "".join(
        f"{d},{LEVELS[(d.month - 1) // 3 + 1]}\n" for d in days
    )
    seen = []

    def handler(request):
        seen.append(str(request.url))
        return httpx.Response(200, text=text)

    out = pipeline.fx_rates(ctx, transport=httpx.MockTransport(handler))
    assert out["series"] == "DEXTAUS" and out["rows"] == len(days)
    assert "DEXTAUS" in seen[0]
    q2 = pipeline._translated(ctx, res).values[("reported", "2025Q2", "revenue")]
    assert q2.value == pytest.approx(100 * B / 31)


def test_quarters_past_the_last_20f_extend_the_calendar(tmp_path):
    # The 2025 20-F is not loaded yet (or not in companyfacts), but the 6-K quarters run on
    # into 2026: 2025 is a complete year with an empty Q4, and 2026 is the open year.
    doc = payload()
    for units in doc["facts"]["ifrs-full"].values():
        for unit, rows in units["units"].items():
            keep = [r for r in rows if r["accn"] != "f25"]
            first = next((r for r in keep if r.get("start") == "2025-01-01"), None)
            nxt = first and dict(first, start="2026-01-01", end="2026-03-31", accn="k26")
            units["units"][unit] = keep + ([nxt | {"filed": "2026-04-20"}] if nxt else [])
    conn = connect(tmp_path / "t.db")
    store_facts(conn, "TSX", doc)
    company = Company(config=config(), adjustments=[], manual_kpis=[], thesis=ThesisFile())
    res = Builder(FactIndex(conn, "TSX"), company).build()
    labels = [q.label for q in res.quarters]
    assert labels[-3:] == ["2025Q3", "2025Q4", "2026Q1"]
    fy25 = res.periods["2025FY"]
    assert (fy25.start, fy25.end) == (date(2025, 1, 1), date(2025, 12, 31))
    assert val(res, "2025Q4", "revenue").value is None  # no 20-F year to subtract from
    assert val(res, "2026Q1", "revenue").value == 100 * B


def test_40f_half_year_and_eps_from_profit_to_ordinary_holders(tmp_path):
    """A 40-F filer in US$ (BN, decision 118): its half-year 6-K gives Q2 its three-month
    figures, and diluted EPS divides profit attributable to ordinary equity holders, after
    preferred share dividends, not profit attributable to shareholders."""
    m = 1e6

    def three(h1, q2, fy):
        return [
            row("2023-01-01", "2023-06-30", h1, "k2", "2023-08-10", "6-K"),
            row("2023-04-01", "2023-06-30", q2, "k2", "2023-08-10", "6-K"),
            row("2023-01-01", "2023-12-31", fy, "f23", "2024-03-29", "40-F"),
        ]

    ifrs = {
        "Revenue": {"USD": three(46000 * m, 23000 * m, 93000 * m)},
        "CashFlowsFromUsedInOperatingActivities": {"USD": three(3000 * m, 1500 * m, 6000 * m)},
        "ProfitLossAttributableToOwnersOfParent": {"USD": three(189 * m, 77 * m, 1130 * m)},
        "ProfitLossAttributableToOrdinaryEquityHoldersOfParentEntity": {
            "USD": three(119 * m, 40 * m, 964 * m)
        },
        "DilutedEarningsLossPerShare": {"USD/shares": three(0.08, 0.03, 0.61)},
        "AdjustedWeightedAverageShares": {"shares": three(1590 * m, 1590 * m, 1590 * m)},
    }
    doc = {"facts": {"ifrs-full": {c: {"units": u} for c, u in ifrs.items()}, "dei": {}}}
    conn = connect(tmp_path / "t.db")
    store_facts(conn, "BNX", doc)
    cfg = config(
        ticker="BNX", currency="USD", fx_series=None, adr_ratio=None, coverage_start="2023Q1"
    )
    company = Company(config=cfg, adjustments=[], manual_kpis=[], thesis=ThesisFile())
    res = Builder(FactIndex(conn, "BNX"), company).build()
    write(conn, "BNX", res)
    q2 = res.periods["2023Q2"]
    assert (q2.start, q2.end) == (date(2023, 4, 1), date(2023, 6, 30))
    assert val(res, "2023Q2", "net_income").value == 77 * m
    assert val(res, "2023Q1", "eps_diluted").value is None
    eps = {r.period: r for r in rules.eps_rebuild(conn, "BNX")}
    assert set(eps) == {"2023Q2", "2023FY"}
    assert all(r.status == "pass" and "to common" in r.detail for r in eps.values())
    # profit to shareholders still carries preferred dividends: $1,130M / 1,590M = $0.71
    conn.execute("DELETE FROM facts WHERE concept LIKE '%OrdinaryEquityHolders%'")
    assert {r.period: r.status for r in rules.eps_rebuild(conn, "BNX")}["2023FY"] == "fail"
