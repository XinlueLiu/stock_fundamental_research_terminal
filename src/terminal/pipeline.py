"""The steps the CLI runs: fetch, build, check."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path

from terminal.checks import report, rules
from terminal.company import Company, load_company
from terminal.config import Paths, sec_user_agent
from terminal.normalize.build import Builder, FactIndex, load_manual_inputs, write
from terminal.sec.client import SecClient
from terminal.sec.facts import fetch_companyfacts, store_facts
from terminal.store import connect


@dataclass
class Context:
    paths: Paths
    company: Company
    conn: sqlite3.Connection

    @property
    def ticker(self) -> str:
        return self.company.config.ticker


def open_context(paths: Paths, ticker: str) -> Context:
    company = load_company(paths.company_dir(ticker))
    return Context(paths, company, connect(paths.db))


def fetch(ctx: Context, refresh: bool = False, client: SecClient | None = None) -> dict:
    client = client or SecClient(ctx.paths.sec_cache, sec_user_agent())
    payload = fetch_companyfacts(client, ctx.company.config.cik, refresh=refresh)
    counts = store_facts(ctx.conn, ctx.ticker, payload)
    return {**counts, "network_calls": client.network_calls, "cache_hits": client.cache_hits}


def build(ctx: Context) -> dict:
    n_manual = load_manual_inputs(ctx.conn, ctx.company)
    result = Builder(FactIndex(ctx.conn, ctx.ticker), ctx.company).build()
    n = write(ctx.conn, ctx.ticker, result)
    return {
        "rows": n,
        "quarters": len(result.quarters),
        "manual_inputs": n_manual,
        "restatements": len(result.restatements),
    }


def golden_path(paths: Paths, ticker: str) -> Path:
    return paths.golden / f"{ticker.lower()}.yaml"


def check(ctx: Context) -> tuple[str, list[rules.CheckResult], Path]:
    gold = rules.load_golden(golden_path(ctx.paths, ctx.ticker))
    results = rules.run_all(ctx.conn, ctx.ticker, gold)
    run_id = report.new_run_id()
    report.log(ctx.conn, run_id, ctx.ticker, results)
    text = report.render(ctx.ticker, run_id, results)
    path = report.write_report(ctx.paths.reports, ctx.ticker, run_id, text)
    return run_id, results, path
