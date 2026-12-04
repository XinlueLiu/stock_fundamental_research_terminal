from __future__ import annotations

import json
import shutil
from datetime import date
from pathlib import Path

import pytest

from terminal import pipeline
from terminal.config import Paths

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = ROOT / "tests" / "fixtures" / "sec" / "companyfacts_NFLX_subset.json"


def make_home(tmp: Path) -> Paths:
    """A throwaway project root: NFLX company files, golden file, and the fixture placed
    in the SEC cache so nothing touches the network."""
    shutil.copytree(ROOT / "companies" / "NFLX", tmp / "companies" / "NFLX")
    (tmp / "tests" / "golden").mkdir(parents=True)
    shutil.copy(ROOT / "tests" / "golden" / "nflx.yaml", tmp / "tests" / "golden")
    (tmp / "pyproject.toml").write_text("")
    shutil.copytree(ROOT / "config", tmp / "config")
    cache = tmp / "data" / "cache" / "sec" / "companyfacts"
    cache.mkdir(parents=True)
    shutil.copy(FIXTURE, cache / "CIK0001065280.json")
    sec = ROOT / "tests" / "fixtures" / "sec"
    shutil.copytree(sec / "submissions", tmp / "data" / "cache" / "sec" / "submissions")
    shutil.copytree(sec / "archives", tmp / "data" / "cache" / "sec" / "archives")
    return Paths(tmp)


@pytest.fixture(scope="session", autouse=True)
def _pinned_today():
    """Phase 5 views depend on today's date (windows, calendar): pin it."""
    mp = pytest.MonkeyPatch()
    mp.setenv("TERMINAL_TODAY", "2026-12-04")
    yield
    mp.undo()


@pytest.fixture(scope="session")
def nflx(tmp_path_factory):
    """NFLX fetched (from cache), built and checked once for the whole session."""
    paths = make_home(tmp_path_factory.mktemp("nflx"))
    ctx = pipeline.open_context(paths, "NFLX")
    fetched = pipeline.fetch(ctx)
    pipeline.build(ctx)
    filings = pipeline.filings(ctx, refresh_index=False, since=date(2025, 1, 1))
    load_treasury_fixture(ctx)
    run_id, results, report = pipeline.check(ctx)
    return {
        "ctx": ctx,
        "fetched": fetched,
        "filings": filings,
        "results": results,
        "report": report,
    }


def load_treasury_fixture(ctx) -> None:
    """A real FRED DGS10 excerpt (see tests/fixtures/fred/README.md)."""
    from terminal.prices.store import save_treasury
    from terminal.prices.treasury import parse

    text = (ROOT / "tests" / "fixtures" / "fred" / "DGS10_2026Q4_excerpt.csv").read_text()
    save_treasury(ctx.conn, "DGS10", parse(text), "fixture")


def payload(
    facts: dict[str, list[dict]],
    unit_map: dict[str, str] | None = None,
    dei: dict[str, list[dict]] | None = None,
) -> dict:
    """Build a companyfacts-shaped document from {concept: [rows]}."""
    unit_map = unit_map or {}
    out = {"facts": {"us-gaap": {}, "dei": {}}}
    for c, rows in facts.items():
        out["facts"]["us-gaap"][c] = {"units": {unit_map.get(c, "USD"): rows}}
    for c, rows in (dei or {}).items():
        out["facts"]["dei"][c] = {"units": {"shares": rows}}
    return json.loads(json.dumps(out))
