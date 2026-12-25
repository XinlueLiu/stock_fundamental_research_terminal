"""The home page's inputs: each company's research group, and data/summary.js read from the
same payload as data/<T>.js."""

from __future__ import annotations

from pathlib import Path

import pytest
from pydantic import ValidationError

from terminal.company import CompanyConfig, load_company
from terminal.site.export import HOME_GROUPS, export_site, summary, summary_row
from tests.test_phase2 import market_home  # noqa: F401  (shared fixture)
from tests.test_site import _load

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "companies" / "phase_research"


def _companies():
    return sorted(p.parent for p in (ROOT / "companies").glob("*/company.yaml"))


@pytest.mark.parametrize("company_dir", _companies(), ids=lambda p: p.name)
def test_research_group_is_a_folder_holding_the_companys_research(company_dir):
    cfg = load_company(company_dir).config
    assert cfg.research_group, f"{cfg.ticker}: set research_group in company.yaml"
    folder = RESEARCH / cfg.research_group
    assert folder.is_dir(), f"{cfg.ticker}: no folder {folder}"
    # CP's research files are named CPKC, BRK-B's BRKB
    stem = {"CP": "CPKC"}.get(cfg.ticker, cfg.ticker.replace("-", ""))
    assert any(f.name.startswith(f"{stem}-") for f in folder.iterdir()), (
        f"{cfg.ticker}: no {stem}-* file in {cfg.research_group}"
    )


def _config(**kw):
    base = {"ticker": "X", "name": "X", "cik": None, "fiscal_year_end": "12-31"}
    return CompanyConfig(**base, coverage_start="2024Q1", **kw)


def test_group_number_and_name_come_from_the_folder():
    cfg = _config(research_group="Group-6-Semis-and-EDA")
    assert (cfg.research_group_number, cfg.research_group_name) == (6, "Semis and EDA")
    assert _config().research_group_number is None and _config().research_group_name is None
    for bad in ("Semis-and-EDA", "Group-6", "Group-x-Semis", "Group-6-Semis & EDA", "Group-6-"):
        with pytest.raises(ValidationError):
            _config(research_group=bad)


def _payload(**kw):
    """A company payload as company_data() writes it: only the keys summary_row reads."""
    scen = {
        "as_of": "2026-12-11",
        "weighted_irr": 0.10,
        "probability_note": None,
        "scenarios": [
            {"id": "bear", "label": "Political bear", "probability": 0.3, "irr": 0.08},
            {"id": "base", "label": "Base", "probability": 0.4, "irr": 0.13},
            {"id": "haircut", "label": "Haircut base", "probability": 0.3, "irr": 0.09},
        ],
        "today": {
            "weighted_irr": 0.06,
            "status": "hold",
            "gate": {"status": "pass"},
            "scenarios": [
                {"id": "bear", "total": 0.04},
                {"id": "base", "total": 0.09},
                {"id": "haircut", "total": 0.05},
            ],
        },
    }
    return {
        "ticker": "CEG",
        "name": "Constellation Energy Corporation",
        "tier": 2,
        "research_group": {"n": 8, "name": "Standalones"},
        "prices": [["2026-12-17", 268.0, 267.0], ["2026-12-18", 273.0, 270.0]],
        "scenarios": scen,
        "technicals": {"close": 273.0, "zone": {"top": 240.0, "expired": None}},
    } | kw


def test_home_groups_cover_every_current_company_once_without_stale_tickers():
    expected = {
        "Hyperscalers & Ads": "AMZN GOOGL META MSFT TCEHY",
        "Semiconductors & EDA": "ASML AVGO CDNS INTC QCOM SNPS TSM",
        "Payments & Benchmarks": "MA SPGI V",
        "Software, Subscriptions & Devices": "CNSWF NFLX AAPL ISRG AXON",
        "Infrastructure & Capital Allocators": "CP GFL MLM VMC ROAD WM BN BAM CEG BRK-B",
        "Aerospace & Aftermarket": "GE SAFRY",
    }
    assigned = [t for _, tickers in HOME_GROUPS for t in tickers]
    assert len(assigned) == len(set(assigned)) == 32
    assert sorted(assigned) == sorted(load_company(p).config.ticker for p in _companies())
    for n, (name, tickers) in enumerate(expected.items(), 1):
        for ticker in tickers.split():
            r = summary_row(_payload(ticker=ticker), None)
            assert r["group"] == {"n": n, "name": name}
    assert summary_row(_payload(ticker="NEW"), None)["group"] is None


def test_summary_row_keeps_bear_base_bull_and_a_missing_case_is_null():
    r = summary_row(_payload(), {"date": "2027-02-23", "status": "est", "basis": "52 weeks"})
    assert r["expected"] == 0.09  # neither weighted (0.06) nor research-date Base (0.13)
    assert set(r["cases"]) == {"bear", "base", "bull"}  # haircut is left out
    assert r["cases"]["bull"] is None
    assert r["cases"]["bear"] == {
        "label": "Political bear",
        "today": 0.04,
    }
    assert r["close"] == {"date": "2026-12-18", "close": 273.0, "prev": 268.0}
    assert r["change_1d"] == pytest.approx(273 / 268 - 1, abs=1e-6)  # rounded like the export
    assert (r["status"], r["gate"]) == ("hold", "pass")
    assert r["zone"] == {
        "top": 240.0,
        "expired": None,
        "in_zone": False,
        "distance": pytest.approx(240 / 273 - 1, abs=1e-6),
    }
    assert r["next_print"] == {"date": "2027-02-23", "status": "est"}


@pytest.mark.parametrize("base,weighted", [(0.2, 0.1), (0.1, 0.2), (0.15, None), (0, None)])
def test_only_today_base_matters_even_without_probabilities(base, weighted):
    p = _payload()
    s = p["scenarios"]
    s["today"]["weighted_irr"] = weighted
    s["today"]["scenarios"][1]["total"] = base
    if weighted is None:
        s["probability_note"] = "No probabilities in research"
        s["scenarios"] = [{"id": "base", "label": "Base"}]
        s["today"]["scenarios"] = [s["today"]["scenarios"][1]]
    r = summary_row(p, None)
    assert r["expected"] == r["cases"]["base"]["today"] == base
    assert "probability_note" not in r


def test_missing_base_never_falls_back():
    p = _payload()
    today = p["scenarios"]["today"]
    today["scenarios"][1].update(total=None, no_exit=True)
    r = summary_row(p, None)
    assert r["expected"] is None and r["cases"]["base"]["no_exit"]
    today["scenarios"].pop(1)
    assert summary_row(p, None)["expected"] is None
    p["scenarios"]["today"] = None
    assert summary_row(p, None)["expected"] is None
    r = summary_row(_payload(scenarios=None), None)
    assert r["expected"] is None
    assert r["cases"] == {"bear": None, "base": None, "bull": None}


def test_zone_inside_expired_and_absent():
    inside = summary_row(
        _payload(technicals={"close": 230.0, "zone": {"top": 240.0, "expired": None}}), None
    )
    assert inside["zone"]["in_zone"] is True
    expired = {"close": 230.0, "zone": {"top": 240.0, "expired": "2027-02-24"}}
    assert summary_row(_payload(technicals=expired), None)["zone"]["in_zone"] is False
    no_top = {"close": 230.0, "zone": {"top": None, "expired": None}}
    assert summary_row(_payload(technicals=no_top), None)["zone"] is None
    assert summary_row(_payload(technicals=None), None)["zone"] is None


def test_no_prices_and_no_scenarios():
    r = summary_row(_payload(prices=[], scenarios=None, technicals=None), None)
    assert r["close"] is None and r["change_1d"] is None
    assert r["cases"] == {"bear": None, "base": None, "bull": None}
    assert r["expected"] is None
    assert r["status"] is None and r["as_of"] is None


def test_research_age_counts_from_the_latest_close_across_companies():
    a, b = summary_row(_payload(), None), summary_row(_payload(prices=[]), None)
    s = summary([a, b])
    assert s["latest_close"] == "2026-12-18"
    assert [r["research_age_days"] for r in s["companies"]] == [7, 7]
    assert summary([summary_row(_payload(prices=[]), None)])["latest_close"] is None


def test_summary_file_matches_the_company_file(market_home, tmp_path):
    paths, _ = market_home
    out = tmp_path / "site"
    export_site(paths, ["NFLX"], out)
    d = _load(out / "data" / "NFLX.js", 'window.TERMINAL_DATA["NFLX"]')
    s = _load(out / "data" / "summary.js", "window.TERMINAL_SUMMARY")
    (r,) = s["companies"]
    S, today = d["scenarios"], d["scenarios"]["today"]
    assert (r["ticker"], r["name"], r["tier"]) == ("NFLX", d["name"], d["tier"])
    assert d["research_group"] == {"n": 7, "name": "China and Attention"}
    assert r["group"] == {"n": 4, "name": "Software, Subscriptions & Devices"}
    assert r["close"] == {
        "date": d["prices"][-1][0],
        "close": d["prices"][-1][1],
        "prev": d["prices"][-2][1],
    }
    assert s["latest_close"] == d["prices"][-1][0]
    assert r["expected"] == r["cases"]["base"]["today"]
    for cid in ("bear", "base", "bull"):
        case = next(c for c in S["scenarios"] if c["id"] == cid)
        assert set(r["cases"][cid]) == {"label", "today"}
        assert r["cases"][cid]["label"] == case["label"]
        assert r["cases"][cid]["today"] == next(
            c["total"] for c in today["scenarios"] if c["id"] == cid
        )
    assert (r["status"], r["gate"], r["as_of"]) == (
        today["status"],
        today["gate"]["status"],
        S["as_of"],
    )
    assert r["zone"]["top"] == d["technicals"]["zone"]["top"]
    np_ = d["position"]["next_print"]
    assert r["next_print"] == (np_ and {"date": np_["date"], "status": np_["status"]})


def test_no_prices_summary_carries_no_close(market_home, tmp_path):
    paths, _ = market_home
    export_site(paths, ["NFLX"], tmp_path, prices=False)
    s = _load(tmp_path / "data/summary.js", "window.TERMINAL_SUMMARY")
    (r,) = s["companies"]
    assert s["latest_close"] is None and r["close"] is None and r["change_1d"] is None
    assert r["zone"] is None  # built from Tiingo bars


def test_hosted_summary_keeps_the_public_next_print(market_home, tmp_path, monkeypatch):
    """--no-private drops the position block from NFLX.js; the earnings date is a filing
    date, not personal data, so the summary keeps it, and nothing else of the block."""
    from terminal.judgment import position

    paths, _ = market_home
    print_ = {"date": "2027-01-19", "basis": "52 weeks after", "source": "8-K", "status": "est"}
    monkeypatch.setattr(position, "next_print", lambda *_: print_)
    export_site(paths, ["NFLX"], tmp_path / "priv")
    export_site(paths, ["NFLX"], tmp_path / "hosted", private=False)
    priv = _load(tmp_path / "priv/data/summary.js", "window.TERMINAL_SUMMARY")["companies"][0]
    hosted = _load(tmp_path / "hosted/data/summary.js", "window.TERMINAL_SUMMARY")["companies"][0]
    assert (
        _load(tmp_path / "hosted/data/NFLX.js", 'window.TERMINAL_DATA["NFLX"]')["position"] is None
    )
    assert hosted == priv
    assert hosted["next_print"] == {"date": "2027-01-19", "status": "est"}
    assert set(hosted) == SUMMARY_KEYS


SUMMARY_KEYS = {
    "ticker",
    "name",
    "tier",
    "group",
    "close",
    "change_1d",
    "expected",
    "cases",
    "status",
    "gate",
    "zone",
    "as_of",
    "next_print",
    "research_age_days",
}
