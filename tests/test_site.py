"""The static site export: files, the check gate, and the no-prices mode for publishing."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from terminal.company import load_company
from terminal.metrics import kpis
from terminal.site.export import _ebitda_gap, _financials, _research, export_site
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
    # the site ships as-reported values plus one effect per adjustments.yaml item; turning
    # the WBD fee off must give the golden clean value
    rep = next(r for r in d["series"]["fcf_ex_sbc_per_share"]["reported.ttm"] if r["p"] == "2026Q3")
    assert not any(k.startswith("clean.") for k in d["series"]["fcf_ex_sbc_per_share"])
    (wbd,) = d["adjustments"]
    assert wbd["id"] == "nflx-2026q1-wbd-fee" and wbd["label"] == "WBD termination fee"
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
    T = d["technicals"]
    assert set(T["ranges"]) == {"1M", "6M", "1Y", "2Y", "3Y", "5Y"} and T["series"]["date"]
    # report-only parts stay out of the site (decisions 72, 77, 78)
    assert not {"statement", "gaps"} & set(T)
    assert not {"spread", "not_verified", "manual_kpis"} & set(d["framework"])
    m = _load(out / "data" / "manifest.js", "window.TERMINAL_MANIFEST")
    assert m["tickers"] == ["NFLX"] and m["prices"] is True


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
    paths, _ = market_home
    out = tmp_path / "public"
    export_site(paths, ["NFLX"], out, prices=False)
    d = _load(out / "data" / "NFLX.js", 'window.TERMINAL_DATA["NFLX"]')
    assert d["prices"] == [] and d["price_source"] is None
    assert d["snapshot"] == {"reported": None}
    assert all(v == {"date": []} for v in d["valuation"].values())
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
