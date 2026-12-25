from __future__ import annotations

from pathlib import Path

from terminal.company import load_company
from terminal.judgment.adjustments import Adjustment

ROOT = Path(__file__).resolve().parent.parent


def wbd():
    return load_company(ROOT / "companies" / "NFLX").adjustments[0]


def test_nflx_files_load():
    c = load_company(ROOT / "companies" / "NFLX")
    assert c.config.cik == "0001065280"
    assert [s.ratio for s in c.config.splits] == [7, 10]
    assert sum(k.metric == "company_reported_fcf" for k in c.manual_kpis) == 7


def test_effect_lands_once():
    a = wbd()
    assert a.effect_usd("fcf") == 2800e6
    # carried from fcf, never applied twice
    for m in ("fcf_ex_sbc", "fcf_ex_sbc_per_share", "fcf_per_share"):
        assert a.effect_usd(m) is None
    # not excluded
    assert a.effect_usd("operating_cash_flow") is None
    # net income and EPS excluded since 2026-12-04 (Lue): after tax; EPS per share later
    assert a.effect_usd("net_income") == 2800e6 * (1 - 0.23)
    assert a.eps_effect_usd() == 2800e6 * (1 - 0.23)
    assert a.effect_usd("eps_diluted") is None  # EPS is per share: handled by _apply_eps


def test_after_tax_for_net_income():
    a = Adjustment(
        id="x",
        period="2026Q1",
        item="x",
        amount_pretax_musd=100,
        tax_rate=0.2,
        in_line_items=["net_income"],
        exclude_from=["net_income"],
        provenance="t",
    )
    assert a.effect_usd("net_income") == 80e6
