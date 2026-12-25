"""The static site export: files, the check gate, and the no-prices mode for publishing."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest
from pydantic import ValidationError

from terminal.checks.rules import CheckResult
from terminal.company import load_company
from terminal.metrics import kpis
from terminal.metrics.growth import range_start
from terminal.site.adjustment_rank import rank_adjustments
from terminal.site.export import (
    _ebitda_gap,
    _financials,
    _research,
    _site_framework,
    _tripwire_unit,
    company_data,
    export_site,
)
from terminal.store import connect
from tests.test_phase2 import market_home  # noqa: F401  (shared fixture)


def _load(path, var):
    text = path.read_text(encoding="utf-8")
    body = text.split(f"{var} = ", 1)[1].rstrip().rstrip(";")
    return json.loads(body)


def test_export_writes_self_contained_site(market_home, tmp_path):
    paths, _ = market_home
    out = tmp_path / "site"
    sizes = export_site(paths, ["NFLX"], out)
    for f in ("index.html", "app.js", "styles.css", "plotly.min.js", "data/manifest.js"):
        assert (out / f).is_file(), f
    assert (out / "favicon.svg").is_file()
    html = (out / "index.html").read_text(encoding="utf-8")
    assert "http" not in html  # no CDN or remote asset: works offline and from disk
    assert '<link rel="icon" type="image/svg+xml" href="favicon.svg">' in html
    assert sizes["NFLX"] < 5_000_000
    d = _load(out / "data" / "NFLX.js", 'window.TERMINAL_DATA["NFLX"]')
    assert "checks" not in d  # the check verdict stays local
    assert "research" not in d
    assert d["sec_filer"] is True  # footer: SEC XBRL (a non-SEC filer says so)
    assert d["financials"] is None  # EBITDA Build switch: GOOGL only (decision 247)
    assert all(
        any(r["v"] is not None for r in d["series"]["sbc"][f"reported.{view}"])
        for view in ("quarterly", "ttm", "annual")
    )
    # the site ships as-reported values plus one effect per adjustments.yaml item; turning
    # the WBD fee off must give the golden clean value
    rep = next(r for r in d["series"]["fcf_ex_sbc_per_share"]["reported.ttm"] if r["p"] == "2026Q3")
    assert not any(k.startswith("clean.") for k in d["series"]["fcf_ex_sbc_per_share"])
    (wbd,) = (a for a in d["adjustments"] if a["id"] == "nflx-2026q1-wbd-fee")
    assert wbd["label"] == "WBD termination fee"
    eff = wbd["effects"]["fcf_ex_sbc_per_share"]["ttm"]["2026Q3"]
    assert abs(rep["v"] - eff - 1.8861) < 5e-5
    assert wbd["effects"]["fcf"]["quarterly"] == {"2026Q1": 2.8e9}  # one quarter only
    assert "owner_eps" not in wbd["effects"]  # owner EPS excludes one-offs by definition
    assert wbd["bases"]["2026Q3"]["ttm_fcf"] == 2.8e9  # feeds the multiples
    assert d["valuation_bases"]["2026Q3"]["ttm_fcf"] > 0
    # per-share series use convention (a) only
    assert not any(k.endswith("ttm_b") for k in d["series"]["fcf_ex_sbc_per_share"])
    # internal: the Qualtrim reconciliation, verification and check rows stay local; the
    # site ships the held-back values only, no verdict
    assert not {"reconciliation", "verification", "checks"} & set(d)
    assert (
        d["prices"] and d["valuation"]["reported"]["date"] and set(d["valuation"]) == {"reported"}
    )
    assert d["framework"]["trend"]["status"] == "met"
    assert [r["id"] for r in d["scenarios"]["today"]["scenarios"]] == [
        r["id"] for r in d["scenarios"]["scenarios"]
    ]
    T = d["technicals"]
    assert set(T["ranges"]) == {"1M", "6M", "1Y", "2Y", "3Y", "5Y"} and T["series"]["date"]
    # report-only parts stay out of the site (decisions 72, 77, 78)
    assert not {"statement", "gaps"} & set(T)
    assert not {"spread", "not_verified", "manual_kpis"} & set(d["framework"])
    m = _load(out / "data" / "manifest.js", "window.TERMINAL_MANIFEST")
    assert m["tickers"] == ["NFLX"] and m["prices"] is True


@pytest.mark.parametrize("held_period", [None, "2025Q4", "2026Q3"])
def test_adjustment_rank_uses_pit_dates_and_export_hold_keys(market_home, held_period, monkeypatch):
    _, ctx = market_home
    rank_inputs = {}

    def capture_rank(items, bases, history, **kwargs):
        rank_inputs.update(kwargs, history=list(history))
        return rank_adjustments(items, bases, rank_inputs["history"], **kwargs)

    monkeypatch.setattr("terminal.site.export.rank_adjustments", capture_rank)
    if held_period:
        failure = CheckResult("eps_rebuild", "eps_diluted", held_period, 1, 2, "fail", "test")
        monkeypatch.setattr("terminal.site.export.report.latest_run", lambda *_: [failure])

    d = company_data(ctx)
    snapshot = d["snapshot"]["reported"]
    close = snapshot["date"]
    cutoff = range_start(date.fromisoformat(close), "5Y").isoformat()
    history = d["valuation"]["reported"]
    assert rank_inputs["history"] == [
        (date.fromisoformat(day), basis)
        for day, basis in zip(history["date"], history["basis"], strict=True)
    ]
    assert rank_inputs["as_of"] == date.fromisoformat(close)
    assert rank_inputs["current_basis"] == snapshot["basis_quarter"]
    periods = {
        period
        for day, period in zip(history["date"], history["basis"], strict=True)
        if cutoff <= day <= close
    } | {snapshot["basis_quarter"]}
    ttm = {r["p"]: r["v"] for r in d["series"]["eps_diluted"]["reported.ttm"]}
    if held_period:
        # The quarterly failure blanks the same period's TTM row but does not cascade.
        assert ttm[held_period] is None
    if held_period == "2025Q4":
        assert ttm["2026Q1"] > 0
    # One switch per label: the entries under it move the P/E together. Equal moves (tax items
    # older than five years: 0) keep the order of the entries.
    ranked = {}
    for label in dict.fromkeys(a["label"] for a in d["adjustments"]):
        items = [a for a in d["adjustments"] if a["label"] == label]
        moves = []
        for period in periods:
            reported = ttm.get(period)
            if reported is None or reported <= 0:
                continue
            out = sum(a["bases"].get(period, {}).get("ttm_eps_diluted", 0) for a in items)
            if reported - out > 0:
                moves.append(abs(reported / (reported - out) - 1))
        ranked[label] = max(moves)
    assert d["adjustment_rank"] == [
        {"label": label, "pe_change": pytest.approx(move), "material": move > 0.05}
        for label, move in sorted(ranked.items(), key=lambda x: -x[1])
    ]


@pytest.fixture
def manual_db(tmp_path):
    conn = connect(tmp_path / "t.db")
    rows = [  # an older row in another unit: the latest period's row decides
        ("net_cash", "2026Q2", 58191.0, "CNY_billions", "2026-08-13"),
        ("net_cash", "2026Q3", -13702.0, "CNY_millions", "2026-11-12"),
        ("marketing_services_yoy", "2026Q3", 19.0, "pct", "2026-11-12"),
        ("cloud_backlog", "2026Q3", 5.0, "USD", "2026-11-12"),
    ]
    conn.executemany(
        """INSERT INTO manual_inputs (ticker, metric, fiscal_period, value, unit, source,
           source_date) VALUES ('TCEHY', ?, ?, ?, ?, 'test', ?)""",
        [(m, p, v, u, d) for m, p, v, u, d in rows],
    )
    yield conn
    conn.close()


def test_tripwire_unit_follows_the_reading(manual_db):
    """The site formats a tripwire by the unit its reading is in (judgment/thesis.py)."""

    def unit(metric):
        return _tripwire_unit(manual_db, "TCEHY", metric, "reported")

    assert unit("manual:net_cash") == "CNY_millions"  # the typed figure, in its own unit
    assert unit("manual:marketing_services_yoy") == "pct"
    assert unit("manual:not_typed") is None
    assert unit("diluted_shares_yoy") == "pct"  # a growth rate in points
    assert unit("net_cash") == "CNY_millions"  # the built series is empty, so the manual row wins
    assert unit("revenue_ttm") == "USD"
    assert unit("eps_diluted") == "USD/shares"
    assert unit("diluted_shares") == "shares"
    assert unit("cloud_backlog") == "USD"  # no built series: a manual KPI, its row's unit
    assert unit("some_manual_kpi") is None
    assert _tripwire_unit(manual_db, "GOOGL", "manual:net_cash", "reported") is None


def test_tripwire_built_view_takes_precedence_over_manual_fallback(manual_db):
    manual_db.execute(
        """INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start,
           "end", value, unit, status) VALUES
           ('TCEHY', 'net_cash', 'reported', 'Q', '2026Q3', '2026-07-01',
            '2026-09-30', -2000000000, 'USD', 'derived')"""
    )
    assert _tripwire_unit(manual_db, "TCEHY", "net_cash", "reported") == "USD"
    assert _tripwire_unit(manual_db, "TCEHY", "net_cash", "clean") == "CNY_millions"
    assert _tripwire_unit(manual_db, "TCEHY", "manual:net_cash", "reported") == "CNY_millions"


def test_site_framework_drops_report_parts_and_adds_tripwire_units(manual_db):
    fw = {"spread": {}, "trend": {}, "tripwires": [{"id": "t4", "metric": "manual:net_cash"}]}
    out = _site_framework(fw, manual_db, "TCEHY", {"t4": "reported"})
    assert "spread" not in out and "trend" in out
    assert out["tripwires"] == [{"id": "t4", "metric": "manual:net_cash", "unit": "CNY_millions"}]


def _rows(*series):
    return {"reported.quarterly": [{"p": p, "v": v} for p, v in series]}


def _gap_series():
    """GOOGL-like quarters: 2025Q4 operating income and depreciation filed, amortization not."""
    return {
        "ebitda": _rows(("2025Q3", 36_968e6), ("2025Q4", None), ("2026Q1", 46_356e6)),
        "operating_income": _rows(("2025Q3", 31_228e6), ("2025Q4", 35_934e6), ("2026Q1", 39_696e6)),
        "depreciation": _rows(("2025Q3", 5_611e6), ("2025Q4", 6_040e6), ("2026Q1", 6_482e6)),
        "intangible_amortization": _rows(("2025Q3", 129e6), ("2025Q4", None), ("2026Q1", 178e6)),
    }


def test_ebitda_build_exports_only_for_a_flagged_company():
    companies = Path(__file__).resolve().parents[1] / "companies"
    googl = load_company(companies / "GOOGL").config
    assert googl.ebitda_build is True
    assert _financials(load_company(companies / "NFLX").config, _gap_series()) is None
    assert _financials(googl, _gap_series()) == {
        "ebitda_build": True,
        "ebitda_gap": {"period": "2025Q4", "missing": "intangible amortization"},
    }


def test_ebitda_gap_names_the_latest_missing_part():
    series = _gap_series()
    # An older gap does not hide the latest one.
    series["ebitda"]["reported.quarterly"].insert(0, {"p": "2024Q4", "v": None})
    series["operating_income"]["reported.quarterly"].insert(0, {"p": "2024Q4", "v": 30e9})
    series["depreciation"]["reported.quarterly"].insert(0, {"p": "2024Q4", "v": 5e9})
    series["intangible_amortization"]["reported.quarterly"].insert(0, {"p": "2024Q4", "v": None})
    assert _ebitda_gap(series) == {"period": "2025Q4", "missing": "intangible amortization"}
    # Both parts missing.
    series["depreciation"]["reported.quarterly"][-2]["v"] = None
    assert _ebitda_gap(series) == {
        "period": "2025Q4",
        "missing": "depreciation and intangible amortization",
    }
    # No gap: nothing is missing, so None.
    for r in series["depreciation"]["reported.quarterly"]:
        r["v"] = r["v"] if r["v"] is not None else 6_030e6
    for r in series["intangible_amortization"]["reported.quarterly"]:
        r["v"] = r["v"] if r["v"] is not None else 120e6
    assert _ebitda_gap(series) is None


def test_ebitda_gap_skips_a_held_value_or_one_blank_for_another_reason():
    series = _gap_series()
    # A held-back EBITDA is a check, not a filing gap: skip it, and report the older gap.
    series["ebitda"]["reported.quarterly"] = [
        {"p": "2024Q4", "v": None},
        {"p": "2025Q4", "v": None, "held": "golden failed on capex"},
    ]
    series["operating_income"]["reported.quarterly"] = _rows(
        ("2024Q4", 30e9), ("2025Q4", 35_934e6)
    )["reported.quarterly"]
    series["depreciation"]["reported.quarterly"] = _rows(("2024Q4", 5e9), ("2025Q4", 6_040e6))[
        "reported.quarterly"
    ]
    series["intangible_amortization"]["reported.quarterly"] = _rows(
        ("2024Q4", None), ("2025Q4", None)
    )["reported.quarterly"]
    assert _ebitda_gap(series) == {"period": "2024Q4", "missing": "intangible amortization"}
    # A held-back part is not a filing gap either.
    series["depreciation"]["reported.quarterly"][0]["held"] = "golden failed on capex"
    assert _ebitda_gap(series) is None
    # Operating income missing, or EBITDA blank with every part filed: another reason, skip.
    series = _gap_series()
    series["operating_income"]["reported.quarterly"][1]["v"] = None
    assert _ebitda_gap(series) is None
    series = _gap_series()
    series["intangible_amortization"]["reported.quarterly"][1]["v"] = 129e6
    assert _ebitda_gap(series) is None


def test_no_prices_mode_strips_licensed_data(market_home, tmp_path):
    paths, ctx = market_home
    out = tmp_path / "public"
    export_site(paths, ["NFLX"], out, prices=False)
    d = _load(out / "data" / "NFLX.js", 'window.TERMINAL_DATA["NFLX"]')
    assert d["prices"] == [] and d["price_source"] is None
    assert d["snapshot"] == {"reported": None}
    assert all(v == {"date": []} for v in d["valuation"].values())
    assert "adjustment_rank" not in d
    priced = company_data(ctx)
    assert d["adjustments"] == priced["adjustments"]
    assert d["valuation_bases"] == priced["valuation_bases"]
    assert d["position"] is None  # lots, weights and the position card stay private
    assert d["technicals"] is None  # built from Tiingo bars
    assert d["company"]["profile"]["name"] == "Netflix, Inc."  # filings-based data stays
    assert (out / "robots.txt").is_file() and (out / "_headers").is_file()


def test_no_private_mode_keeps_prices_drops_position(market_home, tmp_path):
    paths, _ = market_home
    out = tmp_path / "hosted"
    export_site(paths, ["NFLX"], out, private=False)
    d = _load(out / "data" / "NFLX.js", 'window.TERMINAL_DATA["NFLX"]')
    assert d["prices"] and d["technicals"] and d["valuation"]["reported"]["date"]
    assert d["position"] is None
    m = _load(out / "data" / "manifest.js", "window.TERMINAL_MANIFEST")
    assert m["prices"] is True and m["private"] is False
    assert "Disallow: /" in (out / "robots.txt").read_text(encoding="utf-8")
    assert "X-Robots-Tag: noindex" in (out / "_headers").read_text(encoding="utf-8")
    # a private build into the same folder removes the no-index files again
    export_site(paths, ["NFLX"], out)
    assert not (out / "robots.txt").exists() and not (out / "_headers").exists()
    assert _load(out / "data" / "NFLX.js", 'window.TERMINAL_DATA["NFLX"]')["position"]


@pytest.fixture
def evidence():
    return kpis.load_config(Path(__file__).resolve().parents[1] / "companies/MSFT").research


def test_review_rejects_untrusted_sources_and_private_fields(evidence):
    link = next(iter(evidence.sources.values()))
    for url in (
        "javascript:alert(1)",
        link.replace(".gov/", ".gov@evil.org/"),
        link + "?x=1",
        link.replace("https:", "http:"),
        link.replace("/data/", "/data/../"),
    ):
        with pytest.raises(ValidationError):
            kpis.ResearchEvidence.model_validate({**evidence.model_dump(), "sources": {"Q": url}})
    with pytest.raises(ValidationError):
        kpis.ResearchEvidence.model_validate({**evidence.model_dump(), "notes": "private"})


def test_business_review_is_optional_and_strict(evidence):
    data = evidence.model_dump()
    business = data.pop("business")
    legacy = kpis.ResearchEvidence.model_validate(data)
    assert _research(legacy, {})["research"]["business"] is None
    assert _research(evidence, {})["research"]["business"] == business
    for invalid in ({"notes": "private"}, {"questions": []}, {"drivers": 42}):
        with pytest.raises(ValidationError):
            kpis.ResearchEvidence.model_validate({**data, "business": business | invalid})


def test_research_presentation_defaults_to_compact_and_no_company_opts_out(evidence):
    # Decision 240: compact for every company; `cards` stays valid but unused.
    assert evidence.presentation == "compact"
    assert _research(evidence, {})["research"]["presentation"] == "compact"
    cards = {**evidence.model_dump(), "presentation": "cards"}
    assert kpis.ResearchEvidence.model_validate(cards).presentation == "cards"
    with pytest.raises(ValidationError):
        kpis.ResearchEvidence.model_validate({**evidence.model_dump(), "presentation": "tiles"})
    for path in sorted((Path(__file__).resolve().parents[1] / "companies").glob("*/kpis.yaml")):
        cfg = kpis.load_config(path.parent)
        if cfg and cfg.research:
            assert cfg.research.presentation == "compact", path.parent.name


def test_no_research_export_without_evidence():
    cfg = kpis.KpiConfig()
    assert "research" not in _research(cfg.research, {})


def test_review_never_rolls_forward(evidence):
    older = {"p": evidence.quarter, "end": "2026-09-30", "v": 3}
    newer = {"p": "2027Q2", "end": "2026-12-31", "v": 9}
    series = {"owner_eps_full": {"reported.quarterly": [older, newer], "reported.ttm": [newer]}}
    r = _research(evidence, series)["research"]
    assert r["stale"] and r["end"] == older["end"] and r["reviewed"] == "2026-12-15"
    assert r["quarterly"]["owner_eps_full"] == 3 and r["ttm"]["owner_eps_full"] is None
    assert r["quarterly"]["sbc"] is None
    series["owner_eps_full"]["reported.quarterly"] = [newer]
    missing = _research(evidence, series)["research"]
    assert missing["end"] is None and missing["quarterly"]["owner_eps_full"] is None


def test_held_values_export_as_null(market_home, tmp_path, evidence, monkeypatch):
    from terminal.checks import report
    from terminal.checks.rules import CheckResult

    paths, ctx = market_home
    cfg = kpis.load_config(paths.company_dir("NFLX")) or kpis.KpiConfig()
    review = evidence.model_copy(update={"quarter": "2026Q3"})
    monkeypatch.setattr(kpis, "load_config", lambda _: cfg.model_copy(update={"research": review}))
    report.log(
        ctx.conn,
        report.new_run_id(),
        "NFLX",
        [CheckResult("golden", "capex", "2026Q3", 1.0, 2.0, "fail", "synthetic failure")],
    )
    out = tmp_path / "held"
    export_site(paths, ["NFLX"], out)
    d = _load(out / "data" / "NFLX.js", 'window.TERMINAL_DATA["NFLX"]')
    fcf = next(r for r in d["series"]["fcf"]["reported.quarterly"] if r["p"] == "2026Q3")
    assert fcf["v"] is None and "golden failed on capex" in fcf["held"]
    assert "checks" not in d
    assert d["research"]["quarterly"]["fcf"] is None
    assert not d["research"]["stale"]
    # put the passing run back for the other tests sharing this fixture
    from terminal import pipeline

    pipeline.check(ctx)


@pytest.mark.parametrize("prices", [True, False])
def test_review_cannot_restore_stripped_data(market_home, tmp_path, evidence, monkeypatch, prices):
    from terminal import pipeline

    paths, _ = market_home
    cfg = kpis.load_config(paths.company_dir("NFLX")) or kpis.KpiConfig()
    monkeypatch.setattr(
        kpis, "load_config", lambda _: cfg.model_copy(update={"research": evidence})
    )
    monkeypatch.setattr(pipeline, "valuation_view", lambda _: None)
    export_site(paths, ["NFLX"], tmp_path, prices=prices, private=False)
    d = _load(tmp_path / "data/NFLX.js", 'window.TERMINAL_DATA["NFLX"]')
    assert d["position"] is None and d["scenarios"] is None
    assert set(d["research"]) == set(evidence.model_dump()) | {"quarterly", "ttm", "stale", "end"}
    assert all(v is None for v in d["research"]["quarterly"].values())
    assert "eps0" not in json.dumps(d["research"])


def test_run_refreshes_the_site_with_every_built_company(market_home, monkeypatch, capsys):
    """`run` / `update` rebuild data/site with all built companies, not just their own; a
    company with no built data yet is named and skipped, not an error."""
    import shutil
    from pathlib import Path

    from terminal.cli import _refresh_local_site

    paths, _ = market_home
    monkeypatch.setenv("TERMINAL_HOME", str(paths.root))
    unbuilt = paths.companies / "AAPL"  # configured here, never fetched or built
    shutil.copytree(Path(__file__).resolve().parents[1] / "companies" / "AAPL", unbuilt)
    try:
        _refresh_local_site()
    finally:
        shutil.rmtree(unbuilt)
    manifest = _load(paths.data / "site" / "data" / "manifest.js", "window.TERMINAL_MANIFEST")
    assert manifest["tickers"] == ["NFLX"]
    assert "Not on the site yet (run `terminal run <T>` first): AAPL" in capsys.readouterr().out
