"""v0.4: adding a company (terminal add, the onboarding report) and the per-company
Operations charts (companies/<T>/kpis.yaml resolved by metrics/operations.py)."""

from __future__ import annotations

from datetime import date

from terminal import onboard
from terminal.company import load_company
from terminal.metrics import kpis, operations
from terminal.store import connect


class FakeSec:
    """Serves SEC's ticker list and a submissions index from memory."""

    def __init__(self, fye="0630"):
        self.fye = fye

    def get_json(self, url, cache_key, refresh=False):
        if url == onboard.TICKERS_URL:
            return {"0": {"cik_str": 789019, "ticker": "MSFT", "title": "MICROSOFT CORP"}}
        assert url.endswith("CIK0000789019.json")
        return {
            "fiscalYearEnd": self.fye,
            "exchanges": ["Nasdaq"],
            "sic": "7372",
            "sicDescription": "Services-Prepackaged Software",
        }


def test_add_drafts_from_sec_and_never_overwrites(tmp_path):
    d = onboard.lookup(FakeSec(), "msft", today=date(2026, 12, 6))
    assert (d.ticker, d.cik, d.fiscal_year_end) == ("MSFT", "0000789019", "06-30")
    # Dec 2026 is in fiscal year 2027 (it ends June 2027): eleven years back is FY2016
    assert d.history_start == 2016
    # a December year end: Dec 6 is still in fiscal 2026
    assert onboard.lookup(FakeSec("1231"), "MSFT", today=date(2026, 12, 6)).history_start == 2015
    cdir = tmp_path / "MSFT"
    written = onboard.write_files(cdir, d)
    assert "company.yaml" in written and "thesis.yaml" in written
    c = load_company(cdir)  # the draft and the blank files load as they are
    assert c.config.cik == "0000789019" and c.config.splits == [] and c.adjustments == []
    (cdir / "company.yaml").write_text((cdir / "company.yaml").read_text() + "# edited\n")
    assert onboard.write_files(cdir, d) == []  # nothing is overwritten
    assert (cdir / "company.yaml").read_text().endswith("# edited\n")


def test_onboarding_report_lists_concepts_gaps_and_checks(nflx):
    ctx = nflx["ctx"]
    text, summary = onboard.report_markdown(ctx, nflx["results"])
    assert "| Revenue (`revenue`) |" in text and "`Revenues`" in text
    assert "## Checks" in text and "quarter_sum" in text
    assert "fail" in summary and "metrics with values" in summary


def _ops_db(tmp_path):
    conn = connect(tmp_path / "t.db")
    quarters = [
        ("2025Q1", "2025-03-31"),
        ("2025Q2", "2025-06-30"),
        ("2026Q1", "2026-03-31"),
        ("2026Q2", "2026-06-30"),
    ]
    for fp, end in quarters:
        conn.execute("INSERT INTO periods VALUES ('T', ?, 'Q', ?, ?, NULL, NULL)", (fp, end, end))
    for m, vals in {"a": [100, 110, 120, 143], "b": [50, 55, 60, 65]}.items():
        for (fp, end), v in zip(quarters, vals, strict=True):
            conn.execute(
                "INSERT INTO filing_kpis VALUES ('T', ?, ?, NULL, ?, ?, 'USD', 'x:A', 'quarter', "
                "'acc', '2026-07-01', NULL, 0)",
                (m, fp, end, v),
            )
    conn.execute(
        "INSERT INTO manual_inputs VALUES "
        "('T', 'seats', '2026Q2', 5, 'pct', 'est', 'M', 'call', '2026-07-30')"
    )
    conn.commit()
    return conn


def test_operations_resolves_references_and_transforms(tmp_path):
    conn = _ops_db(tmp_path)
    pool = operations.Pool(conn, "T")
    yoy = pool.trace_points({"series": "kpi:a", "transform": "yoy"})
    assert set(yoy) == {"2026Q1", "2026Q2"}  # growth needs the year-earlier quarter
    assert round(yoy["2026Q2"].value, 6) == 30.0 and yoy["2026Q2"].src == "derived"  # 143 / 110 - 1
    ratio = pool.trace_points({"ratio": ["kpi:a", "kpi:b"]})
    assert ratio["2025Q1"].value == 2.0
    assert pool.trace_points({"diff": ["kpi:a", "kpi:b"], "scale": 2})["2026Q2"].value == 156
    manual = pool.trace_points({"series": "manual:seats"})
    assert manual["2026Q2"].value == 5 and manual["2026Q2"].src == "mgmt"  # a management statement
    cfg = kpis.KpiConfig.model_validate(
        {
            "charts": [
                {
                    "id": "one",
                    "title": "A",
                    "traces": [{"series": "kpi:a", "name": "A", "kind": "bar"}],
                    "explain": {"text": "t", "how": "h"},
                },
                {
                    "id": "none",
                    "title": "Nothing yet",
                    "traces": [{"series": "kpi:missing", "name": "M"}],
                },
            ],
            "glossary": {"margins": {"term": "Margins", "text": "own wording"}},
        }
    )
    out = operations.charts(conn, "T", cfg)
    assert [c["id"] for c in out] == ["one"]  # a chart with no data at all is left out
    assert [p["p"] for p in out[0]["traces"][0]["points"]] == [
        "2025Q1",
        "2025Q2",
        "2026Q1",
        "2026Q2",
    ]
    g = operations.glossary(cfg)
    assert (
        g["op:one"] == {"term": "A", "text": "t", "how": "h"}
        and g["margins"]["text"] == "own wording"
    )
