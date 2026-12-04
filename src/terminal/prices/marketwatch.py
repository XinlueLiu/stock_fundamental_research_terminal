"""MarketWatch "Download Data" CSVs that Lue downloads by hand into data/technical/<ticker>/.

Used only as a second price source to cross-check Tiingo (and as a backfill should one be
needed). Never fetched automatically: MarketWatch's terms do not allow automated
downloads (brief rule 5), so the terminal only reads files already on disk.

Format: `Date,Open,High,Low,Close,Volume`, dates m/d/Y, numbers quoted with thousands
separators. Prices and volume are already split-adjusted to today's share basis.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path


@dataclass(frozen=True)
class MwRow:
    date: date
    open: float
    high: float
    low: float
    close: float
    volume: float | None
    file: str


def _num(s: str) -> float | None:
    s = (s or "").replace(",", "").replace('"', "").strip()
    return float(s) if s else None


def folder(data_dir: Path, ticker: str) -> Path:
    return data_dir / "technical" / ticker.lower()


def load(path: Path) -> tuple[dict[date, MwRow], list[str]]:
    """Every CSV in the folder. Returns rows by date and problems found (a date that two
    files report differently)."""
    rows: dict[date, MwRow] = {}
    problems: list[str] = []
    if not path.is_dir():
        return rows, problems
    for f in sorted(path.glob("*.csv")):
        with f.open(newline="", encoding="utf-8-sig") as fh:
            for r in csv.DictReader(fh):
                d = datetime.strptime(r["Date"].strip(), "%m/%d/%Y").date()
                row = MwRow(
                    d,
                    _num(r["Open"]),
                    _num(r["High"]),
                    _num(r["Low"]),
                    _num(r["Close"]),
                    _num(r.get("Volume", "")),
                    f.name,
                )
                old = rows.get(d)
                if old and (old.open, old.high, old.low, old.close, old.volume) != (
                    row.open,
                    row.high,
                    row.low,
                    row.close,
                    row.volume,
                ):
                    problems.append(f"{d}: {old.file} and {f.name} differ")
                rows[d] = row
    return rows, problems
