from __future__ import annotations

from terminal.company import Company, CompanyConfig, ThesisFile
from terminal.normalize.build import Builder, FactIndex
from terminal.sec.facts import store_facts
from terminal.store import connect
from tests.conftest import payload


def doc():
    return payload(
        {
            "NetIncomeLoss": [
                {
                    "start": "2024-01-01",
                    "end": "2024-12-31",
                    "val": 1_234_567,
                    "accn": "k1",
                    "filed": "2025-01-20",
                    "form": "10-K",
                },
                {
                    "start": "2024-01-01",
                    "end": "2024-12-31",
                    "val": 1_300_000,
                    "accn": "k2",
                    "filed": "2026-01-20",
                    "form": "10-K",
                },
                # Proxy statement repeats it rounded: must never become "latest".
                {
                    "start": "2024-01-01",
                    "end": "2024-12-31",
                    "val": 1_000_000,
                    "accn": "p1",
                    "filed": "2026-04-01",
                    "form": "DEF 14A",
                },
            ]
        },
        dei={
            "EntityCommonStockSharesOutstanding": [
                {
                    "end": "2025-01-15",
                    "val": 10,
                    "accn": "k1",
                    "filed": "2025-01-20",
                    "form": "10-K",
                }
            ]
        },
    )


def test_original_latest_and_forms(tmp_path):
    conn = connect(tmp_path / "t.db")
    store_facts(conn, "T", doc())
    rows = {
        r["accession"]: (r["is_original"], r["is_latest"])
        for r in conn.execute(
            "SELECT accession, is_original, is_latest FROM facts WHERE concept='NetIncomeLoss'"
        )
    }
    assert rows == {"k1": (1, 0), "k2": (0, 1), "p1": (0, 0)}


def test_restore_is_idempotent_including_instants(tmp_path):
    conn = connect(tmp_path / "t.db")
    store_facts(conn, "T", doc())
    again = store_facts(conn, "T", doc())
    assert again["new"] == 0


def test_restatement_logged(tmp_path):
    conn = connect(tmp_path / "t.db")
    store_facts(conn, "T", doc())
    cfg = CompanyConfig(
        ticker="T", name="T", cik="1", fiscal_year_end="12-31", coverage_start="2024Q1"
    )
    b = Builder(
        FactIndex(conn, "T"),
        Company(config=cfg, adjustments=[], manual_kpis=[], thesis=ThesisFile()),
    )
    from datetime import date

    from terminal.normalize.periods import FiscalYear

    rs = b.restatements([FiscalYear(2024, date(2024, 1, 1), date(2024, 12, 31))])
    assert [(r["kind"], r["original_value"], r["latest_value"]) for r in rs] == [
        ("restatement", 1_234_567, 1_300_000)
    ]
