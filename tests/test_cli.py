from __future__ import annotations

from typer.testing import CliRunner

from terminal.cli import app
from tests.conftest import make_home


def test_end_to_end_offline(tmp_path, monkeypatch):
    make_home(tmp_path)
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
