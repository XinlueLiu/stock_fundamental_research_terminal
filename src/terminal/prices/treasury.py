"""FRED DGS10: 10-year Treasury constant-maturity yield, percent, daily. Public CSV, no
key. Days without a value (holidays) are "." in the file and are skipped, not filled."""

from __future__ import annotations

import csv
import io
import os
import shutil
from datetime import UTC, date, datetime
from pathlib import Path

import httpx

SERIES = "DGS10"
URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"
# FRED's API, used when FRED_API_KEY is set: the graph CSV answers GitHub's runners with 403
# (since 2026-12-19); the API with a free key is FRED's documented access for programs
API_URL = "https://api.stlouisfed.org/fred/series/observations"


class TreasuryAccessError(RuntimeError):
    pass


def fetch_csv(
    cache_dir: Path,
    series: str = SERIES,
    refresh: bool = False,
    transport: httpx.BaseTransport | None = None,
    key: str | None = None,
) -> tuple[str, bool]:
    """Returns (csv text, came_from_network). The text is the graph CSV's layout whichever
    endpoint served it, so the cache and `parse` are the same."""
    path = cache_dir / f"{series}.csv"
    if path.is_file() and not refresh:
        return path.read_text(), False
    key = (os.environ.get("FRED_API_KEY", "") if key is None else key).strip()
    text = _from_api(series, key, transport) if key else _from_graph(series, transport)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file():
        stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        (path.parent / "history").mkdir(exist_ok=True)
        shutil.copy2(path, path.parent / "history" / f"{series}.{stamp}.csv")
    path.write_text(text)
    return text, True


def _from_graph(series: str, transport) -> str:
    with httpx.Client(transport=transport, timeout=60, follow_redirects=True) as http:
        r = http.get(URL.format(series=series))
    if r.status_code != 200 or not r.text.startswith("observation_date"):
        raise TreasuryAccessError(f"FRED returned {r.status_code}")
    return r.text


def _from_api(series: str, key: str, transport) -> str:
    params = {"series_id": series, "api_key": key, "file_type": "json"}
    try:
        with httpx.Client(transport=transport, timeout=60, follow_redirects=True) as http:
            r = http.get(API_URL, params=params)
    except httpx.HTTPError as e:  # its message could carry the URL, and so the key
        raise TreasuryAccessError(f"FRED API unreachable ({type(e).__name__})") from None
    obs = r.json().get("observations") if r.status_code == 200 else None
    if not obs:
        raise TreasuryAccessError(f"FRED API returned {r.status_code}")
    rows = "".join(f"{o['date']},{o['value']}\n" for o in obs)  # "." where no value, as in the CSV
    return f"observation_date,{series}\n{rows}"


def parse(text: str, series: str = SERIES) -> list[tuple[date, float]]:
    out = []
    for row in csv.DictReader(io.StringIO(text)):
        v = row.get(series)
        if v in (None, "", "."):
            continue
        out.append((date.fromisoformat(row["observation_date"]), float(v)))
    return out
