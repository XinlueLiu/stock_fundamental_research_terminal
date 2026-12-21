from __future__ import annotations

from typer.testing import CliRunner

from terminal.cli import app
from tests.conftest import make_home


def test_end_to_end_offline(tmp_path, monkeypatch):
    make_home(tmp_path, scenario_market=True)
    monkeypatch.setenv("TERMINAL_HOME", str(tmp_path))
    monkeypatch.delenv("SEC_USER_AGENT", raising=False)  # proves no network call is made
    r = CliRunner()
    for cmd in (["fetch", "NFLX"], ["build", "NFLX"], ["check", "NFLX"]):
        res = r.invoke(app, cmd)
        assert res.exit_code == 0, res.output
    res = r.invoke(
        app, ["show", "NFLX", "--metric", "fcf_ex_sbc_per_share", "--view", "ttm", "--clean"]
    )
    assert "2026Q3" in res.output and "1.8861" in res.output
    res = r.invoke(app, ["show", "NFLX"])
    assert "2,749.790" in res.output and "HELD" not in res.output.split("*")[0]
    res = r.invoke(app, ["export", "NFLX", "--csv"])
    assert res.exit_code == 0 and (tmp_path / "data" / "exports" / "NFLX.csv").is_file()


def test_phase5_commands_offline(tmp_path, monkeypatch):
    make_home(tmp_path)
    monkeypatch.setenv("TERMINAL_HOME", str(tmp_path))
    monkeypatch.delenv("SEC_USER_AGENT", raising=False)  # cached documents only
    r = CliRunner()
    for cmd in (["fetch", "NFLX"], ["build", "NFLX"], ["filings", "NFLX", "--offline"]):
        res = r.invoke(app, cmd)
        assert res.exit_code == 0, res.output
    assert "3 Form 4s" in res.output and "Network calls: 0" in res.output
    res = r.invoke(app, ["company", "NFLX"])
    assert res.exit_code == 0 and "Co-CEO" in res.output and "16,000" in res.output
    res = r.invoke(app, ["position", "NFLX"])
    assert res.exit_code == 0 and "2027-01-19" in res.output and "No portfolio/" in res.output
    # Sort before NFLX to catch a fallback that mistakes research folders for tickers.
    (tmp_path / "companies" / "AAA-research").mkdir()
    res = r.invoke(app, ["portfolio"])
    assert res.exit_code == 1 and "No portfolio/ files" in res.output
    res = r.invoke(app, ["report", "NFLX"])
    assert res.exit_code == 0 and list((tmp_path / "data" / "reports").glob("NFLX-report-*.md"))


def test_fetch_without_user_agent_or_cache(tmp_path, monkeypatch):
    make_home(tmp_path)
    (tmp_path / "data" / "cache" / "sec" / "companyfacts" / "CIK0001065280.json").unlink()
    monkeypatch.setenv("TERMINAL_HOME", str(tmp_path))
    monkeypatch.delenv("SEC_USER_AGENT", raising=False)
    res = CliRunner().invoke(app, ["fetch", "NFLX"])
    assert res.exit_code == 2 and "SEC_USER_AGENT" in res.output


def test_textscan_full_prints_the_whole_match_with_its_filing(tmp_path, monkeypatch):
    """`textscan --full` (decision 158): the whole match, with accession and report date, so a
    table can be transcribed from every archived filing (Berkshire's after-tax MD&A table)."""
    import sqlite3

    from terminal.sec.archive import path_of

    make_home(tmp_path)
    monkeypatch.setenv("TERMINAL_HOME", str(tmp_path))
    monkeypatch.delenv("SEC_USER_AGENT", raising=False)
    r = CliRunner()
    assert r.invoke(app, ["fetch", "NFLX"]).exit_code == 0
    accn, doc = "0000000000-26-000001", "q3.htm"
    row = "Insurance &#8211; underwriting $ 1,352 $ 2,369 " + "Other (12) 40 " * 20
    p = path_of(tmp_path / "data" / "cache" / "sec", "0001065280", accn, doc)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(f"<p>Amounts are after deducting income taxes.</p><table><tr>{row}</tr></table>")
    conn = sqlite3.connect(tmp_path / "data" / "terminal.db")
    conn.execute(
        "INSERT INTO archive VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        ("NFLX", accn, "10-Q", "2026-11-03", "2026-09-30", doc, "primary", "x", 1, "now", 1),
    )
    conn.commit()
    pat = "after deducting income taxes.{0,400}"
    res = r.invoke(app, ["textscan", "NFLX", pat, "--docs", "primary", "--full"])
    assert res.exit_code == 0, res.output
    line = next(x for x in res.output.splitlines() if accn in x)
    assert "2026-09-30" in line and "underwriting $ 1,352 $ 2,369" in line and len(line) > 200
    short = r.invoke(app, ["textscan", "NFLX", pat, "--docs", "primary"]).output
    assert accn not in short and "1 of 1 documents match." in short
