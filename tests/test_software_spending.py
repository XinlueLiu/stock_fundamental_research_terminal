"""Free cash flow takes off software at every company (decision 324): where it is a line of its
own in the cash flow statement, and never in some periods of a series and not in others."""

from __future__ import annotations

import pytest
import yaml
from pydantic import ValidationError

from terminal.company import SoftwareSpending, load_company
from terminal.normalize.build import V, derive
from terminal.normalize.concepts import FILED_METRICS
from terminal.store import connect_read_only
from tests.conftest import ROOT

COMPANIES = sorted(p.parent.name for p in (ROOT / "companies").glob("*/company.yaml"))
OWN_LINE = {"ASML", "MA", "SNPS"}


def _derived(**figures: float | None) -> dict[str, V]:
    filed = {m: V.null("not filed") for m in FILED_METRICS if m != "software_spending"}
    filed |= {m: V.null("not filed") if v is None else V(v, "filed") for m, v in figures.items()}
    return derive(filed, [], "reported")


def test_free_cash_flow_takes_off_a_software_line():
    """Mastercard 2025: $17,648M - $489M - $726M."""
    out = _derived(operating_cash_flow=17_648, capex=489, software_spending=726, sbc=597)
    assert out["fcf"].value == 16_433 and out["fcf_ex_sbc"].value == 15_836
    assert out["fcf"].formula == "operating_cash_flow - capex - software_spending"


def test_a_missing_software_amount_leaves_free_cash_flow_blank():
    out = _derived(operating_cash_flow=100, capex=10, software_spending=None)
    assert out["fcf"].value is None and "software_spending" in out["fcf"].null_reason


def test_without_a_software_line_nothing_changes():
    assert _derived(operating_cash_flow=100, capex=10)["fcf"].value == 90


@pytest.mark.parametrize("ticker", COMPANIES)
def test_every_company_says_where_its_software_is(ticker):
    cfg = load_company(ROOT / "companies" / ticker).config
    assert cfg.software is not None
    assert (cfg.software.where == "own_line") == (ticker in OWN_LINE)


def test_an_answer_and_its_tag_go_together():
    cfg = load_company(ROOT / "companies" / "MA").config
    with pytest.raises(ValidationError, match="own_line"):
        type(cfg)(**(cfg.model_dump() | {"concept_overrides": {}}))
    with pytest.raises(ValidationError, match="none_since"):
        SoftwareSpending(where="in_capex", reason="10-K", none_since="2025-01-01")


@pytest.mark.parametrize(("year", "total"), [(2023, 40.6), (2024, 15.9), (2025, 57.6)])
def test_asml_typed_quarters_add_up_to_the_20f(year, total):
    doc = yaml.safe_load((ROOT / "companies/ASML/filed_quarters.yaml").read_text())
    quarters = [r["three_months"] for r in doc["reports"] if r["period"].startswith(str(year))]
    assert sum(q["intangible_purchases"] for q in quarters) == pytest.approx(total)


@pytest.mark.parametrize("ticker", sorted(OWN_LINE))
def test_no_series_holds_both_kinds(ticker):
    """Every stored free cash flow of these companies has its software taken off."""
    db = ROOT / "data" / "terminal.db"
    if not db.is_file():
        pytest.skip("needs the built database")
    with connect_read_only(db) as conn:
        rows = conn.execute(
            """SELECT fiscal_period, metric, value FROM quarters WHERE ticker = ?
               AND view = 'reported' AND metric IN
               ('fcf', 'operating_cash_flow', 'capex', 'software_spending')""",
            (ticker,),
        ).fetchall()
    by = {(r["fiscal_period"], r["metric"]): r["value"] for r in rows}
    periods = {p for (p, m), v in by.items() if m == "fcf" and v is not None}
    assert periods
    for p in periods:
        cash, capex, software = (
            by[(p, m)] for m in ("operating_cash_flow", "capex", "software_spending")
        )
        assert by[(p, "fcf")] == pytest.approx(cash - capex - software, abs=1), p
