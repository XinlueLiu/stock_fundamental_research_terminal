"""Berkshire Hathaway class B (companies/BRK-B): the files load, the one-offs and the
business-line series are exactly Berkshire's MD&A after-tax tables as filed (re-read here
from sources/mdna-after-tax.txt, Lue's `terminal textscan --full` dump), and the Operations
charts name only series that exist."""

from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

import pytest
import yaml

from terminal.company import load_company
from terminal.metrics.kpis import load_config
from terminal.normalize.concepts import DERIVED_LABELS, FILED_METRICS
from terminal.valuation.scenarios import load_scenarios

DIR = Path(__file__).resolve().parent.parent / "companies" / "BRK-B"

# The table's rows -> the series in manual_kpis.yaml. Finance (2017-2018) and Pilot (2023-2024)
# are folded into manufacturing, service and retailing, Non-controlled businesses into Other,
# as Berkshire itself later presented them.
LINES = [
    ("uw_after_tax", r"Insurance – underwriting"),
    ("inv_income_after_tax", r"Insurance – investment income"),
    ("bnsf_after_tax", r"Railroad|BNSF"),
    ("bhe_after_tax", r"Utilities and energy|Berkshire Hathaway Energy"),
    ("msr_after_tax", r"Manufacturing|Finance|Pilot"),
    ("other_ops_after_tax", r"Other$|Non-controlled"),
    ("investment_gains_after_tax", r"Investment (and derivative (contract )?)?gains"),
    ("otti", r"Other-than-temporary"),
    ("tax_act", r"Tax Cuts"),
    ("net_earnings", r"Net earnings"),
]
OPERATING = [k for k, _ in LINES[:6]]


def _line(label: str) -> str:
    return next(k for k, p in LINES if re.match(p, label))


def _table(line: str) -> tuple[dict, list[defaultdict[str, int]]]:
    """One `textscan --full` match: the filing and each column of the table, by series."""
    filed, form, accn, end, rest = line.split(None, 4)
    body = rest.split("(in millions).", 1)[1]
    body = re.split(r"Through our subsidiaries|——————", body)[0]
    body = body.replace("$", " ").replace("*", " ").replace("Act of 2017", "Act of the year")
    toks = re.sub(r"\((\d[\d,]*)\s*\)", r"-\1", body).split()
    i = next(n for n, t in enumerate(toks) if re.fullmatch(r"20\d\d", t))
    years = 0
    while re.fullmatch(r"20\d\d", toks[i + years]):
        years += 1
    i += years
    cols: list[defaultdict[str, int]] = [defaultdict(int) for _ in range(years)]
    label: list[str] = []
    while i < len(toks):
        if label and re.fullmatch(r"-?[\d,]+|—", toks[i]):
            key = _line(" ".join(label))
            for c in range(years):
                v = toks[i + c]
                cols[c][key] += 0 if v == "—" else int(v.replace(",", ""))
            i += years
            if key == "net_earnings":
                break
            label = []
        else:
            label.append(toks[i])
            i += 1
    return {"filed": filed, "form": form, "accn": accn, "end": end}, cols


def _quarters() -> dict[str, tuple[str, defaultdict[str, int]]]:
    """Each quarter as first filed: a 10-Q's quarter column; Q4 = the 10-K's year less the
    Q3 10-Q's nine months. Returns period -> (accession, values)."""
    text = (DIR / "sources" / "mdna-after-tax.txt").read_text()
    tables = [_table(ln) for ln in text.splitlines() if "(in millions)." in ln]
    for meta, cols in tables:  # every column adds to its net earnings
        for col in cols:
            assert sum(v for k, v in col.items() if k != "net_earnings") == col["net_earnings"], (
                meta
            )
    nine = {m["end"][:4]: (m, cols[2]) for m, cols in tables if m["end"][5:7] == "09"}
    out = {}
    for meta, cols in tables:
        y, m = meta["end"][:4], int(meta["end"][5:7])
        if meta["form"] == "10-K":
            if y < "2017":
                continue
            nm_meta, nm = nine[y]
            vals = defaultdict(int, {k: cols[0][k] - nm[k] for k in set(cols[0]) | set(nm)})
            out[f"{y}Q4"] = (f"{meta['accn']} FY less {nm_meta['accn']}", vals)
        else:
            out[f"{y}Q{m // 3}"] = (meta["accn"], cols[0])
    return out


QUARTERS = _quarters()


def test_company_files_load():
    co = load_company(DIR)
    cfg = co.config
    assert (cfg.ticker, cfg.cik, cfg.history_start) == ("BRK-B", "0001067983", 2017)
    assert all("EquivalentClassBMember" in c for c in cfg.concept_overrides["eps_diluted"])
    assert len({a.id for a in co.adjustments}) == len(co.adjustments)
    sf = load_scenarios(DIR)
    assert sf is not None and sf.base.owner_eps == pytest.approx(22.57)
    assert cfg.correlation_group == load_company(DIR.parent / "BN").config.correlation_group


def test_every_quarter_from_2017_is_in_the_tables():
    assert sorted(QUARTERS) == [f"{y}Q{q}" for y in range(2017, 2027) for q in (1, 2, 3, 4)][:-1]


def test_manual_kpis_are_the_filed_tables():
    manual = {(k.metric, k.period): k for k in load_company(DIR).manual_kpis}
    for p, (accn, v) in QUARTERS.items():
        for key in OPERATING + ["investment_gains_after_tax", "net_earnings"]:
            k = manual[(key, p)]
            assert k.value == v.get(key, 0), (p, key)
            assert accn.split()[0] in k.source and k.status == (
                "derived" if p.endswith("Q4") else "filed"
            )
        ops = v["net_earnings"] - v["investment_gains_after_tax"] - v["otti"] - v["tax_act"]
        assert manual[("operating_earnings", p)].value == ops == sum(v[k] for k in OPERATING), p


def test_one_offs_are_the_filed_lines():
    by_q = defaultdict(dict)
    for a in load_company(DIR).adjustments:
        assert a.in_line_items == ["net_income"] and a.amount_pretax_musd == 0, a.id
        by_q[a.period][a.id.rsplit("-", 1)[1]] = a.amount_after_tax_musd
    assert set(by_q) == set(QUARTERS)
    for p, (_accn, v) in QUARTERS.items():
        assert by_q[p].pop("gains") == v["investment_gains_after_tax"], p
        assert by_q[p].pop("act", 0) == v["tax_act"], p
        assert by_q[p].pop("otti", 0) == v["otti"], p
        assert by_q[p] == ({"impairment": -10900} if p == "2020Q2" else {}), p
    # the TTM owner-EPS base (decision 186): each quarter's operating earnings over its own
    # average equivalent class B shares as the build reads them (Lue's Mac run, Dec 12 2026)
    shares = {"2025Q4": 2157.335, "2026Q1": 2157.186, "2026Q2": 2154.664, "2026Q3": 2139.557}
    ops = {p: sum(QUARTERS[p][1][k] for k in OPERATING) for p in shares}
    assert sum(ops.values()) == 47234
    eps = sum(ops[p] / shares[p] for p in shares)
    assert eps + 0.62 == pytest.approx(22.57, abs=0.005)


def test_every_chart_series_is_defined():
    cfg = load_config(DIR)
    assert cfg is not None and len(cfg.charts) == 8
    core = set(FILED_METRICS) | set(DERIVED_LABELS)
    kpi = set(cfg.metrics) | set(cfg.derived)
    manual = {k["metric"] for k in yaml.safe_load((DIR / "manual_kpis.yaml").read_text())}
    for c in cfg.charts:
        for t in c["traces"]:
            series = t.get("series")
            refs = series if isinstance(series, list) else [series]
            for ref in refs + list(t.get("ratio") or []):
                if not ref:
                    continue
                kind, name = ref.split(":", 1)
                assert name in {"core": core, "manual": manual, "kpi": kpi}[kind], (
                    f"{c['id']}: {ref}"
                )
