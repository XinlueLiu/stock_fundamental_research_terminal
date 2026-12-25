"""Phase 5 (breadth): Form 4 insiders, profile, news and print calendar from frozen SEC
fixtures; estimate revisions, the tax layer, the position card and the portfolio view from
synthetic inputs (the arithmetic), and the Phase 5 golden rows."""

from __future__ import annotations

from datetime import date

import pytest

from terminal import pipeline, reportgen
from terminal.company import Company, CompanyConfig, Debate, Decision, Position, ThesisFile, Tranche
from terminal.judgment import estimates as est
from terminal.judgment import position as pos
from terminal.portfolio import tax
from terminal.portfolio.models import Account, Lookthrough, LotsFile, OtherHolding, PortfolioFile
from terminal.portfolio.view import portfolio
from terminal.sec import form4

TODAY = date(2026, 12, 4)


# ---- filings, Form 4, profile, news -----------------------------------------------------
def test_filings_pass_is_offline_and_complete(nflx):
    f = nflx["filings"]
    assert f["filings"] == 9 and f["form4_docs"] == 3 and f["network_calls"] == 0
    assert f["headcount"] == 16_000


def test_form4_lines_and_split_adjustment(nflx):
    rows = {}
    for r in form4.trades(nflx["ctx"].conn, "NFLX"):  # the sale line of each filing
        if r["code"] in ("S", "A"):
            rows.setdefault(r["accession"], r)
    sale = rows["0001583109-26-000006"]
    assert sale["code"] == "S" and "Co-CEO" in sale["role"] and sale["split_factor"] == 1
    pre = rows["0001065280-25-000440"]  # 2025-11-04, before the 10-for-1 split (2025-11-14)
    assert pre["price"] == pytest.approx(1088.215) and pre["price_adj"] == pytest.approx(108.8215)
    assert pre["shares_adj"] == pytest.approx(pre["shares"] * 10) and pre["plan_10b5_1"]
    award = rows["0001065280-26-000340"]
    assert award["code"] == "A" and award["derivative"] == 1 and award["role"] == "Director"


def test_insider_summary_counts_open_market_only(nflx):
    rows = form4.trades(nflx["ctx"].conn, "NFLX")
    s = form4.summary(rows, TODAY, 365)  # the 2025-11-04 sale is outside the 365 days
    assert s["sells"]["transactions"] == 1 and s["buys"]["transactions"] == 0
    assert s["other_lines"] == 0  # the award is a derivative line: not in the stock summary
    assert s["sells"]["value_usd"] == pytest.approx(
        sum(r["shares"] * r["price"] for r in rows if r["code"] == "S" and r["date"] > "2025-12")
    )
    s2 = form4.summary(rows, TODAY, 3 * 365)
    assert s2["sells"]["transactions"] == 3 and s2["other_lines"] > 0  # exercise and tax lines


def test_form4_for_another_issuer_is_ignored():
    xml = (
        b"<ownershipDocument><issuer><issuerCik>0000000001</issuerCik></issuer></ownershipDocument>"
    )
    assert form4.parse(xml, "x", "2026-01-01", issuer_cik="0001065280") == []


def test_profile_from_filings(nflx):
    c = pipeline.company_view(nflx["ctx"], TODAY)
    p = c["profile"]
    assert [(o["insider"], o["insider_filed"]) for o in p["ceo"]] == [
        ("Gregory K. Peters", "Peters Gregory K")  # shown first-last, kept as filed
    ]
    assert p["headcount"]["value"] == 16_000 and "16,000 full-time" in p["headcount"]["text"]
    assert p["industry"] == "Services-Video Tape Rental" and p["exchanges"] == ["Nasdaq"]
    assert p["beta"]["value"] is None  # no benchmark prices in the fixture
    pio = p["piotroski"]
    assert pio["year"] == 2025 and pio["tested"] == 9 and pio["score"] == 7
    assert c["news"][0]["title"] == "Results of operations (earnings release)"
    assert c["news"][0]["date"] == "2026-10-20"


def test_next_print_is_52_weeks_after_the_same_quarter(nflx):
    conn = nflx["ctx"].conn
    assert pos.next_print(conn, "NFLX", date(2026, 11, 22))["date"] == "2027-01-19"
    assert pos.next_print(conn, "NFLX", date(2027, 1, 20))["date"] == "2027-04-15"


def test_headcount_sentence_parser():
    body = b"<p>As of December&#160;31, 2025, we had approximately 16,000 full-time employees.</p>"
    from terminal.sec.filings import headcount

    assert headcount(body)[0] == 16_000
    assert headcount(b"<p>We have many employees.</p>") is None
    # Microsoft's wording (FY2026 10-K, Item 1, Human Capital Resources)
    ms = (
        b"<p>As of June 30, 2026, we employed approximately 223,000 people on a full-time"
        b" basis, 121,000 in the U.S.</p>"
    )
    n, text, *_ = headcount(ms)
    assert n == 223_000 and text.endswith("on a full-time basis.")
    # Synopsys's wording (FY2025 10-K): a fiscal year-end, not a date, and its own name
    sn = (
        b"<p>As of fiscal 2025 year-end, Synopsys had approximately 28,000 employees, with"
        b" about 23% in the United States</p>"
    )
    n, text, *_ = headcount(sn)
    assert n == 28_000
    assert text == "As of fiscal 2025 year-end, Synopsys had approximately 28,000 employees."
    # Amazon's wording (FY2025 10-K): part-time staff counted in the same figure
    am = (
        b"<p>As of December 31, 2025, we employed approximately 1,576,000 full-time and"
        b" part-time employees.</p>"
    )
    assert headcount(am)[0] == 1_576_000


# ---- estimates ------------------------------------------------------------------------------
def _snaps():
    mk = est.EstimateSnapshot.model_validate
    return [
        mk(
            {
                "date": "2026-10-25",
                "source": "s",
                "values": [
                    {
                        "metric": "revenue",
                        "period": "2027FY",
                        "mean": 57000,
                        "unit": "USD_millions",
                    },
                    {"metric": "eps_diluted", "period": "2026Q4", "mean": 0.62},
                ],
            }
        ),
        mk(
            {
                "date": "2026-11-10",
                "source": "s",
                "values": [
                    {"metric": "revenue", "period": "2027FY", "mean": 56800, "unit": "USD_millions"}
                ],
            }
        ),
        mk(
            {
                "date": "2026-11-28",
                "source": "s",
                "values": [
                    {
                        "metric": "revenue",
                        "period": "2027FY",
                        "mean": 56600,
                        "low": 55000,
                        "high": 58000,
                        "analysts": 41,
                        "unit": "USD_millions",
                    },
                    {"metric": "eps_diluted", "period": "2027FY", "mean": 3.55},
                ],
            }
        ),
    ]


def test_estimate_revisions_and_cut_chain(nflx):
    rules = {"estimates": {"cut_chain_min": 2, "max_age_days": 45}}
    v = est.view(nflx["ctx"].conn, "NFLX", _snaps(), rules, 63.95, TODAY)
    rev = next(r for r in v["rows"] if r["metric"] == "revenue")
    assert rev["mean"] == 56.6e9 and rev["first_mean"] == 57e9 and rev["cuts_in_a_row"] == 2
    assert rev["cut_chain"] and v["cut_chains"] == ["revenue 2027FY"]
    assert rev["revision"] == pytest.approx(56.6 / 57 - 1)
    assert v["forward_pe"][0]["period"] == "2027FY"
    assert v["forward_pe"][0]["pe"] == pytest.approx(63.95 / 3.55)
    assert not v["stale"] and v["age_days"] == 6
    v2 = est.view(nflx["ctx"].conn, "NFLX", _snaps(), rules, 63.95, date(2027, 2, 1))
    assert v2["stale"]


def test_estimate_validation():
    with pytest.raises(ValueError, match="period"):
        est.EstimateValue(metric="revenue", period="FY27", mean=1)
    with pytest.raises(ValueError, match="metric"):
        est.EstimateValue(metric="ebitda_margin", period="2027FY", mean=1)


# ---- tax layer --------------------------------------------------------------------------------
SPLITS = [(date(2025, 11, 14), 10.0)]
ACCTS = [Account(id="b", type="taxable"), Account(id="r", type="roth")]


def _lots(**kw):
    base = {
        "lots": [
            {
                "id": "l1",
                "ticker": "NFLX",
                "account": "b",
                "date": "2025-06-02",
                "shares": 10,
                "cost_per_share": 1200,
            },
            {
                "id": "l2",
                "ticker": "NFLX",
                "account": "b",
                "date": "2026-03-02",
                "shares": 50,
                "cost_per_share": 95,
            },
            {
                "id": "l3",
                "ticker": "NFLX",
                "account": "r",
                "date": "2026-11-12",
                "shares": 20,
                "cost_per_share": 66,
            },
        ],
        "sales": [],
    }
    base.update(kw)
    return LotsFile.model_validate(base)


def test_lots_split_adjust_and_fifo():
    lf = _lots(
        sales=[
            {
                "id": "s1",
                "ticker": "NFLX",
                "account": "b",
                "date": "2026-04-01",
                "shares": 120,
                "price": 90,
            }
        ]
    )
    rows, realized = tax.open_lots(lf, "NFLX", SPLITS)
    by = {r["id"]: r for r in rows}
    assert "l1" not in by  # 10 pre-split shares = 100 post-split, sold first (FIFO)
    assert by["l2"]["shares"] == pytest.approx(30) and by["l3"]["shares"] == 20
    assert realized[0]["basis"] == pytest.approx(100 * 120 + 20 * 95)
    assert realized[0]["gain"] == pytest.approx(120 * 90 - (100 * 120 + 20 * 95))


def test_overselling_is_an_error():
    lf = _lots(
        sales=[
            {
                "id": "s1",
                "ticker": "NFLX",
                "account": "r",
                "date": "2026-12-01",
                "shares": 25,
                "price": 60,
            }
        ]
    )
    with pytest.raises(ValueError, match="more shares"):
        tax.open_lots(lf, "NFLX", SPLITS)


def test_position_pl():
    p = tax.position(_lots(), ACCTS, "NFLX", SPLITS, 60.0, TODAY)
    cost = 100 * 120 + 50 * 95 + 20 * 66
    assert p["shares"] == 170 and p["cost"] == pytest.approx(cost)
    assert p["pl_pct"] == pytest.approx(170 * 60 / cost - 1)
    l1 = next(r for r in p["lots"] if r["id"] == "l1")
    assert l1["term"] == "long" and l1["cost_per_share"] == pytest.approx(120)
    assert p["harvestable_loss"] == pytest.approx((60 - 120) * 100 + (60 - 95) * 50)


def test_wash_sale_window_counts_roth_buys_and_planned_buys():
    w = tax.wash_sale(_lots(), ACCTS, "NFLX", SPLITS, [date(2027, 1, 19)], TODAY)
    assert w["last_buy"] == "2026-11-12"  # the Roth buy counts
    assert w["earliest_clean_sale"] == "2026-12-13"
    assert w["last_clean_sale"] == "2026-12-19"  # 31 days before the Jan 19 buy
    assert w["window"] == ["2026-12-13", "2026-12-19"] and not w["clean_today"]


def test_past_wash_sale_is_flagged_and_roth_is_permanent():
    lf = _lots(
        sales=[
            {
                "id": "s1",
                "ticker": "NFLX",
                "account": "b",
                "date": "2026-11-20",
                "shares": 100,
                "price": 60,
                "lots": [{"lot": "l1", "shares": 100}],
            }
        ]
    )
    w = tax.wash_sale(lf, ACCTS, "NFLX", SPLITS, [], TODAY)
    (x,) = w["wash_sales"]
    assert x["sale"] == "s1" and x["replacements"] == [
        {"lot": "l3", "date": "2026-11-12", "account": "r", "permanent": True}
    ]


# ---- position card and portfolio ------------------------------------------------------------
def _company(**thesis):
    cfg = CompanyConfig(
        ticker="NFLX",
        name="Netflix",
        cik="1065280",
        fiscal_year_end="12-31",
        coverage_start="2021Q4",
        tier=2,
        correlation_group="standalone",
    )
    return Company(
        config=cfg,
        adjustments=[],
        manual_kpis=[],
        thesis=ThesisFile(**thesis),
        decisions=[Decision(date=date(2026, 12, 3), decision="trim", reason="r")],
    )


def test_position_card_caps_tranches_and_48h():
    c = _company(
        position=Position(
            mode="doubt", max_weight=0.04, deadline="Q1 2027 print", deadline_date=date(2027, 4, 15)
        ),
        tranches=[
            Tranche(id="t1", action="buy", size=0.01, price_gate=60, evidence_met=True),
            Tranche(
                id="t2",
                action="buy",
                size=0.01,
                price_gate=55,
                evidence_met=True,
                not_before=date(2027, 1, 20),
            ),
        ],
    )
    rules = {"position": {"tier_caps": {2: 0.06}, "wait_hours": 48}}
    card = pos.card(c, rules, 58.0, 0.035, TODAY)
    assert card["cap"] == 0.04 and card["headroom"] == pytest.approx(0.005)
    t1, t2 = card["tranches"]
    assert t1["ready"] and t1["over_cap"]  # 3.5% + 1% would break the 4% doubt-mode cap
    assert not t2["ready"] and t2["price_ok"] is False and not t2["date_ok"]
    assert card["rule_48h"][0]["earliest_execution"] == "2026-12-05"
    assert card["rule_48h"][0]["waiting"] and card["days_left"] == 132


def test_debates_past_due():
    c = _company(debates=[Debate(id="d", question="q", by_date=date(2026, 12, 1))])
    assert pos.debates(c, TODAY)[0]["past_due"]


def test_portfolio_weights_and_lookthrough(nflx):
    from terminal.prices.provider import Bar
    from terminal.prices.store import save_prices

    conn = nflx["ctx"].conn
    save_prices(conn, "ZZTEST", [Bar(date(2026, 12, 3), 10.0, 10.0, 1.0, 0.0)], "test")
    lf = LotsFile.model_validate(
        {
            "lots": [
                {
                    "id": "z",
                    "ticker": "ZZTEST",
                    "account": "b",
                    "date": "2026-01-02",
                    "shares": 50,
                    "cost_per_share": 12,
                }
            ]
        }
    )
    pf = PortfolioFile(
        accounts=ACCTS,
        other_holdings=[
            OtherHolding(ticker="VOO", value_usd=500, as_of=TODAY, correlation_group="index")
        ],
        lookthrough=[
            Lookthrough(fund="VOO", as_of=TODAY, source="t", weights={"ZZTEST": 0.1, "META": 0.02})
        ],
    )
    v = portfolio(conn, {}, pf, lf, TODAY)
    assert v["total"] == pytest.approx(1000)
    w = {h["ticker"]: h["weight"] for h in v["holdings"]}
    assert w == {"VOO": pytest.approx(0.5), "ZZTEST": pytest.approx(0.5)}
    look = {x["ticker"]: x for x in v["lookthrough"]}
    assert look["ZZTEST"]["total"] == pytest.approx(0.55)
    assert look["META"]["via"]["VOO"] == pytest.approx(0.01)
    conn.execute("DELETE FROM prices WHERE ticker='ZZTEST'")
    conn.commit()


# ---- golden, report ----------------------------------------------------------------------
def test_phase5_golden(nflx):
    rows = [r for r in nflx["results"] if r.check == "golden" and r.period == "phase5"]
    assert not [r for r in rows if r.status == "fail"]
    passed = {r.metric for r in rows if r.status == "pass"}
    assert passed == {"next_print", "correlation_group"}
    assert {r.metric for r in rows if r.status == "flag"} == {
        "doubt_mode_cap",
        "position_pl_pct",
        "last_clean_trim",
        "fy27_revenue_first",
        "fy27_revenue_latest",
        "resolvable_debates",
    }


def test_report_fills_numbers_and_leaves_judgment(nflx):
    from terminal.site.export import plain_data

    ctx = nflx["ctx"]
    comp = pipeline.company_view(ctx, TODAY)
    text = reportgen.render(
        "NFLX",
        "Netflix, Inc.",
        plain_data(pipeline.framework_view(ctx)),
        plain_data(pipeline.valuation_view(ctx)),
        plain_data(comp),
        plain_data(pipeline.position_view(ctx, TODAY, comp)),
        {"status": "PASS", "run_id": "r", "fails": 0, "flags": 0},
        TODAY,
    )
    for phase in range(1, 6):
        assert f"## Phase {phase}." in text
    assert "Headcount: 16,000" in text and "steady price rises: FY2031 owner EPS $6.66" in text
    assert "2027-01-19: Earnings release" in text and text.count("_to write_") == 5
