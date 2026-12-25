"""Decision 260: a foreign filer's Operations charts read its quarters as reported (RMB for
Tencent), never the US$ translation the rest of the terminal uses, and never fall back to it."""

from datetime import date, timedelta
from pathlib import Path

import pytest

from terminal.company import load_company
from terminal.metrics import operations
from terminal.normalize.build import Builder, FactIndex, write, write_reported_currency
from terminal.normalize.fx import Rates, translate
from terminal.sec.typed import store_typed_facts
from terminal.store import connect

DIR = Path(__file__).resolve().parents[1] / "companies" / "TCEHY"


def _built(tmp_path):
    conn = connect(tmp_path / "t.db")
    store_typed_facts(conn, "TCEHY", DIR / "filed_quarters.yaml", "CNY", "12-31")
    res = Builder(FactIndex(conn, "TCEHY"), load_company(DIR)).build()
    rows, d = [], date(2022, 12, 1)
    while d <= date(2026, 12, 31):
        rows.append((d, 7.0))
        d += timedelta(days=1)
    write(conn, "TCEHY", translate(res, Rates.of("DEXCHUS", rows), "CNY", 1))
    return conn, res


def test_core_reads_the_reported_currency(tmp_path):
    conn, res = _built(tmp_path)
    n = write_reported_currency(conn, "TCEHY", res, "CNY")
    assert n > 0
    # No fiscal years and no other views: Operations charts quarters (and halves) as reported.
    kinds = conn.execute(
        "SELECT DISTINCT substr(fiscal_period, 5, 1), currency FROM quarters_reported_currency"
    ).fetchall()
    assert {tuple(k) for k in kinds} == {("Q", "CNY")}
    pool = operations.Pool(conn, "TCEHY", "CNY")
    # HKEX: Q3 2026 free cash flow (operating cash less cash paid for capex) RMB -62,448M.
    assert pool.raw("core:fcf")["2026Q3"].value == -62_448 * 1e6
    us = conn.execute(
        "SELECT value FROM quarters WHERE ticker='TCEHY' AND metric='fcf' AND view='reported' "
        "AND fiscal_period='2026Q3'"
    ).fetchone()[0]
    assert us == pytest.approx(-62_448 * 1e6 / 7.0)  # the Financials tab's US$ figure is untouched


def test_a_foreign_filer_without_reported_quarters_is_an_error(tmp_path):
    conn, _ = _built(tmp_path)
    with pytest.raises(RuntimeError, match="terminal build TCEHY"):
        operations.Pool(conn, "TCEHY", "CNY")
    # A US$ filer (or a caller that does not say) reads the built quarters as before.
    assert operations.Pool(conn, "TCEHY").raw("core:fcf")["2026Q3"].value == pytest.approx(
        -62_448 * 1e6 / 7.0
    )


def test_a_us_filer_clears_its_rows(tmp_path):
    conn, res = _built(tmp_path)
    write_reported_currency(conn, "TCEHY", res, "CNY")
    write_reported_currency(conn, "TCEHY", None, "USD")
    assert not conn.execute("SELECT COUNT(*) FROM quarters_reported_currency").fetchone()[0]


def test_operations_currency_matches_each_company():
    """Every money axis in kpis.yaml uses its company's reporting currency (decision 260)."""
    from terminal.metrics.kpis import load_config

    root = DIR.parent
    signs = {"USD": "$", "EUR": "€", "TWD": "NT$", "CNY": "RMB ", "CAD": "C$"}
    for d in sorted(p for p in root.iterdir() if (p / "kpis.yaml").exists()):
        currency = load_company(d).config.currency
        cfg = load_config(d)
        for c in cfg.charts if cfg else []:
            for key in ("y", "y2"):
                prefix = (c.get(key) or {}).get("prefix")
                if prefix:
                    assert prefix == signs[currency], f"{d.name} {c['id']} {key}: {prefix}"
