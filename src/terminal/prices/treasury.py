"""FRED DGS10: 10-year Treasury constant-maturity yield, percent, daily. Public CSV, no
key. Days without a value (holidays) are "." in the file and are skipped, not filled."""

from __future__ import annotations

import csv
import io
import shutil
from datetime import UTC, date, datetime
from pathlib import Path

import httpx

SERIES = "DGS10"
URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"


class TreasuryAccessError(RuntimeError):
    pass


def fetch_csv(
    cache_dir: Path,
    series: str = SERIES,
    refresh: bool = False,
    transport: httpx.BaseTransport | None = None,
) -> tuple[str, bool]:
    """Returns (csv text, came_from_network)."""
    path = cache_dir / f"{series}.csv"
    if path.is_file() and not refresh:
        return path.read_text(), False
    with httpx.Client(transport=transport, timeout=60, follow_redirects=True) as http:
        r = http.get(URL.format(series=series))
    if r.status_code != 200 or not r.text.startswith("observation_date"):
        raise TreasuryAccessError(f"FRED returned {r.status_code}")
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file():
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        (path.parent / "history").mkdir(exist_ok=True)
        shutil.copy2(path, path.parent / "history" / f"{series}.{stamp}.csv")
    path.write_text(r.text)
    return r.text, True


def parse(text: str, series: str = SERIES) -> list[tuple[date, float]]:
    out = []
    for row in csv.DictReader(io.StringIO(text)):
        v = row.get(series)
        if v in (None, "", "."):
            continue
        out.append((date.fromisoformat(row["observation_date"]), float(v)))
    return out
