"""A company that files EPS and diluted shares only by share class (Visa, decision 117):
concept_overrides can name a standard concept with its dimension, the archive loader reads
exactly that class from the XBRL instances, and market cap can use the diluted shares when
the cover page counts each class apart."""

from __future__ import annotations

from pathlib import Path

import pytest

from terminal.company import (
    Company,
    CompanyConfig,
    ConceptSum,
    MarketCapShares,
    ThesisFile,
    load_company,
)
from terminal.normalize.build import Builder, FactIndex
from terminal.sec.archive import path_of
from terminal.sec.facts import archive_concept, archive_unit, store_archive_facts, store_facts
from terminal.store import connect
from tests.conftest import payload

AXIS = "us-gaap:StatementClassOfStockAxis"
CLASS_A = f"[{AXIS}=us-gaap:CommonClassAMember]"
EPS_A = "us-gaap:EarningsPerShareDiluted" + CLASS_A
SHARES_A = "us-gaap:WeightedAverageNumberOfDilutedSharesOutstanding" + CLASS_A
ACCN = "0000000001-26-000001"
DOC = "t-20260331_htm.xml"
PERIOD = (
    "<xbrli:period><xbrli:startDate>2026-01-01</xbrli:startDate>"
    "<xbrli:endDate>2026-03-31</xbrli:endDate></xbrli:period>"
)


def context(cid: str, member: str) -> str:
    seg = (
        f'<xbrli:segment><xbrldi:explicitMember dimension="{AXIS}">{member}'
        "</xbrldi:explicitMember></xbrli:segment>"
    )
    return (
        f'<xbrli:context id="{cid}"><xbrli:entity>'
        f'<xbrli:identifier scheme="x">1</xbrli:identifier>{seg}</xbrli:entity>'
        f"{PERIOD}</xbrli:context>"
    )


def fact(name: str, ctx: str, unit: str, value: str) -> str:
    return f'<us-gaap:{name} contextRef="{ctx}" unitRef="{unit}">{value}</us-gaap:{name}>'


# A 10-Q instance as Visa files it: EPS and diluted shares by class only (A, and B on its
# own basis), no undimensioned figure. The EPS unit is a divide unit.
INSTANCE = "\n".join(
    [
        '<?xml version="1.0" encoding="utf-8"?>',
        '<xbrli:xbrl xmlns:xbrli="http://www.xbrl.org/2003/instance"'
        ' xmlns:xbrldi="http://xbrl.org/2006/xbrldi"'
        ' xmlns:us-gaap="http://fasb.org/us-gaap/2025"'
        ' xmlns:iso4217="http://www.xbrl.org/2003/iso4217">',
        context("q1a", "us-gaap:CommonClassAMember"),
        context("q1b", "us-gaap:CommonClassBMember"),
        '<xbrli:unit id="ps"><xbrli:divide>'
        "<xbrli:unitNumerator><xbrli:measure>iso4217:USD</xbrli:measure></xbrli:unitNumerator>"
        "<xbrli:unitDenominator><xbrli:measure>xbrli:shares</xbrli:measure>"
        "</xbrli:unitDenominator></xbrli:divide></xbrli:unit>",
        '<xbrli:unit id="sh"><xbrli:measure>xbrli:shares</xbrli:measure></xbrli:unit>',
        fact("EarningsPerShareDiluted", "q1a", "ps", "3.00"),
        fact("EarningsPerShareDiluted", "q1b", "ps", "4.50"),
        fact("WeightedAverageNumberOfDilutedSharesOutstanding", "q1a", "sh", "2000000000"),
        fact("WeightedAverageNumberOfDilutedSharesOutstanding", "q1b", "sh", "40000000"),
        "</xbrli:xbrl>",
    ]
)


def test_archive_concept_reads_the_dimension_and_the_unit():
    assert archive_concept("snps:Foo") == ("snps:Foo", ())
    assert archive_concept(EPS_A) == (
        "us-gaap:EarningsPerShareDiluted",
        ((AXIS, "us-gaap:CommonClassAMember"),),
    )
    with pytest.raises(ValueError, match="axis=member"):
        archive_concept("us-gaap:X[us-gaap:SomeAxis]")
    assert archive_unit("USD shares") == "USD/shares"
    assert archive_unit("shares") == "shares"


def config(**kw) -> CompanyConfig:
    return CompanyConfig(
        ticker="TCL",
        name="Test classes",
        cik="1",
        fiscal_year_end="12-31",
        coverage_start="2026Q1",
        history_start=2025,
        concept_overrides={"eps_diluted": [EPS_A], "diluted_shares": [SHARES_A]},
        **kw,
    )


def built(tmp_path, cfg: CompanyConfig, instance: str = INSTANCE, concepts=(EPS_A, SHARES_A)):
    conn = connect(tmp_path / "t.db")
    revenue = [
        {
            "start": "2026-01-01",
            "end": "2026-03-31",
            "val": 6_000_000_000,
            "accn": ACCN,
            "filed": "2026-04-28",
            "form": "10-Q",
        },
        # The prior year's 10-K opens the fiscal calendar.
        {
            "start": "2025-01-01",
            "end": "2025-12-31",
            "val": 20_000_000_000,
            "accn": "0000000001-26-000000",
            "filed": "2026-01-29",
            "form": "10-K",
        },
    ]
    store_facts(conn, "TCL", payload({"Revenues": revenue}))
    cache = tmp_path / "cache"
    p = path_of(cache, "1", ACCN, DOC)
    p.parent.mkdir(parents=True)
    p.write_text(instance)
    conn.execute(
        "INSERT INTO archive VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        ("TCL", ACCN, "10-Q", "2026-04-28", "2026-03-31", DOC, "xbrl", "x", 1, "now", 1),
    )
    n = store_archive_facts(conn, "TCL", "1", cache, list(concepts))
    company = Company(config=cfg, adjustments=[], manual_kpis=[], thesis=ThesisFile())
    return n, Builder(FactIndex(conn, "TCL"), company).build()


def test_class_a_eps_and_shares_load_and_build(tmp_path):
    n, res = built(tmp_path, config())
    assert n == 2  # class B left out: the dimension must match exactly
    eps = res.values[("reported", "2026Q1", "eps_diluted")]
    sh = res.values[("reported", "2026Q1", "diluted_shares")]
    assert (eps.value, eps.status, eps.concept) == (3.0, "filed", EPS_A)
    assert sh.value == 2_000_000_000
    # No undimensioned cover-page count: market cap has no shares without the option.
    assert res.values[("reported", "2026Q1", "shares_outstanding")].value is None


def test_market_cap_shares_take_the_diluted_count(tmp_path):
    mcs = MarketCapShares(basis="diluted", reason="test: diluted shares as converted")
    _, res = built(tmp_path, config(market_cap_shares=mcs))
    so = res.values[("reported", "2026Q1", "shares_outstanding")]
    assert (so.value, so.status) == (2_000_000_000, "derived")
    assert "market_cap_shares" in so.formula


COVER_ALL = "dei:EntityCommonStockSharesOutstanding[" + AXIS + "=*]"


def cover_instance(values: dict[str, str]) -> str:
    """A 10-Q instance whose cover page counts each class apart (BAM, GOOGL, META, MA):
    dei shares as of the cover date by class, and one fact on another axis too."""
    cover = "<xbrli:period><xbrli:instant>2026-04-25</xbrli:instant></xbrli:period>"
    ctxs, facts = [], []
    for i, (member, v) in enumerate(values.items()):
        seg = (
            f'<xbrli:segment><xbrldi:explicitMember dimension="{AXIS}">{member}'
            "</xbrldi:explicitMember></xbrli:segment>"
        )
        ctxs.append(
            f'<xbrli:context id="c{i}"><xbrli:entity><xbrli:identifier scheme="x">1'
            f"</xbrli:identifier>{seg}</xbrli:entity>{cover}</xbrli:context>"
        )
        facts.append(
            f'<dei:EntityCommonStockSharesOutstanding contextRef="c{i}" unitRef="sh">{v}'
            "</dei:EntityCommonStockSharesOutstanding>"
        )
    # the same class repeated (counted once) and a listing-axis fact (left out)
    facts.append(facts[0])
    ctxs.append(
        '<xbrli:context id="x"><xbrli:entity><xbrli:identifier scheme="x">1'
        '</xbrli:identifier><xbrli:segment><xbrldi:explicitMember dimension="dei:'
        'EntityListingsExchangeAxis">exch:XNYS</xbrldi:explicitMember></xbrli:segment>'
        f"</xbrli:entity>{cover}</xbrli:context>"
    )
    facts.append(
        '<dei:EntityCommonStockSharesOutstanding contextRef="x" unitRef="sh">999'
        "</dei:EntityCommonStockSharesOutstanding>"
    )
    body = INSTANCE.replace(
        ' xmlns:iso4217="http://www.xbrl.org/2003/iso4217">',
        ' xmlns:iso4217="http://www.xbrl.org/2003/iso4217"'
        ' xmlns:dei="http://xbrl.sec.gov/dei/2025">',
    )
    return body.replace("</xbrli:xbrl>", "\n".join(ctxs + facts) + "\n</xbrli:xbrl>")


def test_cover_classes_add_up_for_market_cap(tmp_path):
    """`[axis=*]` adds every class on the cover page (decision 201): class A plus class B,
    each counted once, other axes left out, and exact-member entries still load."""
    classes = {"us-gaap:CommonClassAMember": "1597856916", "us-gaap:CommonClassBMember": "21280"}
    cfg = config()
    cfg.concept_overrides["shares_outstanding"] = [COVER_ALL, "EntityCommonStockSharesOutstanding"]
    n, res = built(tmp_path, cfg, cover_instance(classes), (EPS_A, SHARES_A, COVER_ALL))
    assert n == 3  # EPS A, shares A, one summed cover row
    so = res.values[("reported", "2026Q1", "shares_outstanding")]
    assert (so.value, so.concept) == (1_597_878_196, COVER_ALL)
    assert archive_concept(COVER_ALL) == ("dei:EntityCommonStockSharesOutstanding", ((AXIS, "*"),))


SHARES_B = "us-gaap:WeightedAverageNumberOfDilutedSharesOutstanding" + CLASS_A.replace(
    "ClassA", "ClassB"
)


def test_class_parts_in_concept_sums_load_and_add(tmp_path):
    """Diluted shares filed only by class (GOOGL before 2023: class A, which counts B as
    converted, plus class C) add up through concept_sums, and the build archive-loads those
    parts like overrides (decision 204). The undimensioned total wins where it is filed."""
    cfg = config(
        concept_sums={
            "diluted_shares": ConceptSum(
                concepts=["WeightedAverageNumberOfDilutedSharesOutstanding"],
                or_concepts=[SHARES_A, SHARES_B],
                reason="test: the classes' diluted counts",
            )
        }
    )
    cfg.concept_overrides.pop("diluted_shares")
    assert cfg.archive_concepts() == [
        EPS_A,
        "WeightedAverageNumberOfDilutedSharesOutstanding",
        SHARES_A,
        SHARES_B,
    ]
    n, res = built(tmp_path, cfg, concepts=cfg.archive_concepts())
    assert n == 3  # EPS A and both share classes; the bare name is companyfacts' own
    sh = res.values[("reported", "2026Q1", "diluted_shares")]
    assert (sh.value, sh.concept) == (2_040_000_000, f"{SHARES_A} + {SHARES_B}")


def test_tsm_market_cap_takes_the_diluted_count():
    """Decision 218: TSMC's quarterly reports carry no cover-page share count."""
    cfg = load_company(Path(__file__).resolve().parent.parent / "companies" / "TSM").config
    assert cfg.market_cap_shares is not None and cfg.market_cap_shares.basis == "diluted"


def test_asml_market_cap_takes_the_diluted_count():
    """Decision 216: ASML's quarterly 6-Ks carry no cover-page share count."""
    cfg = load_company(Path(__file__).resolve().parent.parent / "companies" / "ASML").config
    assert cfg.market_cap_shares is not None and cfg.market_cap_shares.basis == "diluted"
