"""Check runs: write every result to checks_log and a Markdown report per run."""

from __future__ import annotations

import sqlite3
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from terminal.checks.rules import CheckResult, held


def new_run_id() -> str:
    # Microseconds, so two runs in the same second don't share an id (and double-count).
    return datetime.now(UTC).strftime("%Y%m%dT%H%M%S.%fZ")


def log(conn: sqlite3.Connection, run_id: str, ticker: str, results: list[CheckResult]) -> None:
    conn.executemany(
        """INSERT INTO checks_log (run_id, ticker, "check", metric, period, expected, actual,
           status, detail) VALUES (?,?,?,?,?,?,?,?,?)""",
        [
            (
                run_id,
                ticker,
                r.check,
                r.metric,
                r.period,
                r.expected,
                r.actual,
                r.status,
                f"[{r.view}] {r.detail}",
            )
            for r in results
        ],
    )
    conn.commit()


def latest_run(conn: sqlite3.Connection, ticker: str) -> list[CheckResult] | None:
    row = conn.execute("SELECT MAX(run_id) FROM checks_log WHERE ticker=?", (ticker,)).fetchone()
    if not row or not row[0]:
        return None
    return [
        CheckResult(
            r["check"],
            r["metric"],
            r["period"],
            r["expected"],
            r["actual"],
            r["status"],
            r["detail"] or "",
        )
        for r in conn.execute(
            "SELECT * FROM checks_log WHERE ticker=? AND run_id=?", (ticker, row[0])
        )
    ]


def _fmt(x: float | None) -> str:
    if x is None:
        return ""
    if abs(x) >= 1e5:
        return f"{x / 1e6:,.3f}M"
    return f"{x:,.4f}"


def render(ticker: str, run_id: str, results: list[CheckResult]) -> str:
    by_check: dict[str, Counter] = {}
    for r in results:
        by_check.setdefault(r.check, Counter())[r.status] += 1
    fails = [r for r in results if r.status == "fail"]
    flags = [r for r in results if r.status == "flag"]
    verdict = "PASS" if not fails else f"FAIL ({len(fails)} failing)"
    lines = [
        f"# Check report: {ticker}",
        "",
        f"Run {run_id}. Verdict: **{verdict}**.",
        "",
        "| Check | Pass | Fail | Flag |",
        "| --- | ---: | ---: | ---: |",
    ]
    for c, n in by_check.items():
        lines.append(f"| {c} | {n['pass']} | {n['fail']} | {n['flag']} |")
    if fails:
        lines += [
            "",
            "## Failures (held back from output)",
            "",
            "| Check | Metric | Period | Expected | Actual | Detail |",
            "| --- | --- | --- | ---: | ---: | --- |",
        ]
        lines += [
            f"| {r.check} | {r.metric} | {r.period} | {_fmt(r.expected)} | "
            f"{_fmt(r.actual)} | {r.detail} |"
            for r in fails
        ]
        lines += ["", f"{len(held(results))} (period, metric) values are held."]
    if flags:
        lines += [
            "",
            "## Flags (review, not held)",
            "",
            "| Check | Metric | Period | Detail |",
            "| --- | --- | --- | --- |",
        ]
        lines += [f"| {r.check} | {r.metric} | {r.period} | {r.detail} |" for r in flags]
    return "\n".join(lines) + "\n"


def write_report(reports_dir: Path, ticker: str, run_id: str, text: str) -> Path:
    reports_dir.mkdir(parents=True, exist_ok=True)
    path = reports_dir / f"{ticker}-checks-{run_id}.md"
    path.write_text(text, encoding="utf-8")
    (reports_dir / f"{ticker}-checks-latest.md").write_text(text, encoding="utf-8")
    return path
