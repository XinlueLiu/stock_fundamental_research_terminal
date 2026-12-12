"""Fetch the companyfacts document and load every fact into the store."""

from __future__ import annotations

import sqlite3
from typing import Any

from terminal.sec.client import SecClient

COMPANYFACTS_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"

# Only periodic reports feed the series. Other forms that carry XBRL (the proxy's
# pay-versus-performance table, for one) repeat financials rounded to millions and would
# otherwise become the "latest" value. They stay in `facts` but never get a flag.
PERIODIC_FORMS = (
    "10-K",
    "10-K/A",
    "10-Q",
    "10-Q/A",
    "10-KT",
    "10-KT/A",
    # A foreign private issuer (decision 109): the 20-F annual report, and the 6-K that
    # carries its quarterly statements (in companyfacts only if furnished with XBRL). A
    # Canadian issuer under the multijurisdictional system files a 40-F instead (BN, decision
    # 116); it is read the same way.
    "20-F",
    "20-F/A",
    "40-F",
    "40-F/A",
    "6-K",
    "6-K/A",
)


def companyfacts_key(cik: str) -> str:
    return f"companyfacts/CIK{int(cik):010d}.json"


def fetch_companyfacts(client: SecClient, cik: str, refresh: bool = False) -> dict[str, Any]:
    cik10 = f"{int(cik):010d}"
    return client.get_json(COMPANYFACTS_URL.format(cik=cik10), companyfacts_key(cik), refresh)


def iter_facts(
    payload: dict[str, Any], taxonomies: tuple[str, ...] = ("us-gaap", "ifrs-full", "dei")
):
    for taxonomy in taxonomies:
        for concept, body in payload.get("facts", {}).get(taxonomy, {}).items():
            for unit, rows in body.get("units", {}).items():
                for r in rows:
                    yield taxonomy, concept, unit, r


def store_facts(conn: sqlite3.Connection, ticker: str, payload: dict[str, Any]) -> dict[str, int]:
    """Insert new facts (existing rows are never changed) and refresh the
    original/latest flags. Returns counts."""
    before = conn.execute("SELECT COUNT(*) FROM facts WHERE ticker=?", (ticker,)).fetchone()[0]
    rows = [
        (
            ticker,
            tax,
            concept,
            unit,
            r.get("start"),
            r["end"],
            float(r["val"]),
            r.get("form"),
            r["accn"],
            r["filed"],
            r.get("fy"),
            r.get("fp"),
            r.get("frame"),
        )
        for tax, concept, unit, r in iter_facts(payload)
    ]
    conn.executemany(
        """INSERT OR IGNORE INTO facts
           (ticker, taxonomy, concept, unit, start, "end", value, form, accession, filed,
            fy, fp, frame) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        rows,
    )
    _refresh_flags(conn, ticker)
    conn.commit()
    after = conn.execute("SELECT COUNT(*) FROM facts WHERE ticker=?", (ticker,)).fetchone()[0]
    return {"seen": len(rows), "new": after - before, "total": after}


def _refresh_flags(conn: sqlite3.Connection, ticker: str) -> None:
    # Ordering inside one key: filed date, then accession, then id (stable tie-break).
    conn.execute("UPDATE facts SET is_original=0, is_latest=0 WHERE ticker=?", (ticker,))
    conn.execute(
        """
        WITH ranked AS (
          SELECT id,
            ROW_NUMBER() OVER (PARTITION BY concept, unit, IFNULL(start,''), "end"
                               ORDER BY filed ASC, accession ASC, id ASC) AS r_first,
            ROW_NUMBER() OVER (PARTITION BY concept, unit, IFNULL(start,''), "end"
                               ORDER BY filed DESC, accession DESC, id DESC) AS r_last
          FROM facts WHERE ticker=? AND form IN ({forms})
        )
        UPDATE facts SET
          is_original = IFNULL((SELECT r_first = 1 FROM ranked WHERE ranked.id = facts.id), 0),
          is_latest   = IFNULL((SELECT r_last  = 1 FROM ranked WHERE ranked.id = facts.id), 0)
        WHERE ticker=?
        """.format(forms=",".join("?" * len(PERIODIC_FORMS))),
        (ticker, *PERIODIC_FORMS, ticker),
    )


def store_archive_facts(
    conn: sqlite3.Connection, ticker: str, cik: str, cache_dir, concepts
) -> int:
    """Company-specific concepts (e.g. `snps:...`) named in concept_overrides are not in
    companyfacts (it carries us-gaap and dei only). Load their undimensioned facts from the
    archived 10-Q / 10-K XBRL instances into `facts` (taxonomy = the prefix, concept = the
    prefixed name), so the build treats them like any filed fact: original and latest by
    filing date. Returns the number of facts seen."""
    from terminal.sec.archive import docs_of, path_of
    from terminal.sec.xbrl import parse_instance

    wanted = {c for c in concepts if ":" in c}
    if not wanted:
        return 0
    rows = []
    for r in docs_of(conn, ticker, "xbrl"):
        if r["form"] not in PERIODIC_FORMS:
            continue
        p = path_of(cache_dir, cik, r["accession"], r["doc"])
        if not p.is_file():
            continue
        for f in parse_instance(p.read_bytes()):
            if f.concept in wanted and not f.dims:
                rows.append(
                    (
                        ticker,
                        f.concept.split(":")[0],
                        f.concept,
                        f.unit,
                        f.start.isoformat() if f.start else None,
                        f.end.isoformat(),
                        f.value,
                        r["form"],
                        r["accession"],
                        r["filed"],
                        None,
                        None,
                        None,
                    )
                )
    conn.executemany(
        """INSERT OR IGNORE INTO facts
           (ticker, taxonomy, concept, unit, start, "end", value, form, accession, filed,
            fy, fp, frame) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        rows,
    )
    _refresh_flags(conn, ticker)
    conn.commit()
    return len(rows)
