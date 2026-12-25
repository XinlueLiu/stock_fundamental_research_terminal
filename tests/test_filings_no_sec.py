"""The filings step for companies with nothing on EDGAR: the nightly run of December 25, 2026
stopped on a missing key at CNSWF, SAFRY and TCEHY."""

from pathlib import Path
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from terminal import cli, pipeline
from terminal.company import load_company

COMPANIES = Path(__file__).resolve().parents[1] / "companies"


@pytest.mark.parametrize("ticker", ["CNSWF", "SAFRY", "TCEHY"])
def test_filings_step_runs_without_edgar(ticker, monkeypatch):
    ctx = SimpleNamespace(ticker=ticker, company=load_company(COMPANIES / ticker))
    assert ctx.company.config.sec_filer is False
    monkeypatch.setattr(cli, "_ctx", lambda _: ctx)
    out = CliRunner().invoke(cli.app, ["filings", ticker])
    assert out.exit_code == 0, out.output
    assert f"{ticker}: 0 filings indexed" in out.output
    assert pipeline.filings(ctx)["unread_6k"] == []
