"""Canadian Pacific Kansas City (CP): one-offs tie to the core adjusted EPS it reports, the typed
tables add up, and the checks read a C$ filer's figures in C$."""

from datetime import date
from pathlib import Path

import yaml

from terminal.checks import verify
from terminal.checks.rules import split_continuity
from terminal.company import load_company
from terminal.judgment.adjustments import Adjustment
from terminal.judgment.kpis import ManualKpi
from terminal.sec.archive import path_of
from terminal.store import connect

CP = Path(__file__).resolve().parents[1] / "companies" / "CP"

# Quarter: diluted EPS (C$) and diluted shares (M) from the 10-Q and 10-K, on today's shares.
# Fourth quarters are the year less nine months.
FILED = {
    "2017Q1": (0.586, 735.5),
    "2017Q2": (0.654, 734.5),
    "2017Q3": (0.7, 729),
    "2017Q4": (1.354, 727),
    "2018Q1": (0.482, 724),
    "2018Q2": (0.608, 716),
    "2018Q3": (0.87, 715.5),
    "2018Q4": (0.766, 710.5),
    "2019Q1": (0.618, 702.5),
    "2019Q2": (1.034, 701),
    "2019Q3": (0.892, 693.5),
    "2019Q4": (0.964, 688.2),
    "2020Q1": (0.6, 686),
    "2020Q2": (0.93, 680.5),
    "2020Q3": (0.88, 679),
    "2020Q4": (1.19, 674.2),
    "2021Q1": (0.9, 669.6),
    "2021Q2": (1.86, 669.9),
    "2021Q3": (0.7, 669.8),
    "2021Q4": (0.74, 721.8),
    "2022Q1": (0.63, 932.7),
    "2022Q2": (0.82, 932.6),
    "2022Q3": (0.96, 932.9),
    "2022Q4": (1.362, 933.2),
    "2023Q1": (0.86, 933.5),
    "2023Q2": (1.42, 933.8),
    "2023Q3": (0.84, 933.9),
    "2023Q4": (1.0956, 933.7),
    "2024Q1": (0.83, 934.4),
    "2024Q2": (0.97, 934.6),
    "2024Q3": (0.9, 935.3),
    "2024Q4": (1.2859, 934),
    "2025Q1": (0.97, 934.3),
    "2025Q2": (1.33, 924.8),
    "2025Q3": (1.01, 911.4),
    "2025Q4": (1.1991, 898.2),
    "2026Q1": (0.94, 897.3),
    "2026Q2": (1.15, 887.1),
    "2026Q3": (1.04, 877.6),
}
LINES = [
    "grain",
    "coal",
    "potash",
    "fertilizers",
    "forest",
    "energy",
    "metals",
    "automotive",
    "intermodal",
]


def _adjustments() -> list[Adjustment]:
    rows = yaml.safe_load((CP / "adjustments.yaml").read_text(encoding="utf-8"))
    return [Adjustment(**r) for r in rows]


def _manual() -> dict[tuple[str, str], float]:
    rows = yaml.safe_load((CP / "manual_kpis.yaml").read_text(encoding="utf-8"))
    entries = [ManualKpi(**r) for r in rows]
    out = {(k.metric, k.period): k.value for k in entries}
    assert len(out) == len(entries)  # no quarter entered twice
    return out


def test_owner_eps_is_the_core_adjusted_eps_cp_reports_every_quarter():
    adj, m = _adjustments(), _manual()
    assert len({a.id for a in adj}) == len(adj)
    for period, (eps, shares) in FILED.items():
        items = sum(a.eps_effect_usd() / 1e6 for a in adj if a.period == period)
        # Both EPS figures are rounded to a cent.
        assert abs(eps - items / shares - m["core_eps", period]) < 0.0125, period
    assert not any("stock-based" in a.item.lower() for a in adj)  # stock pay stays a cost, once
    year_2025 = sum(m["core_eps", f"2025Q{q}"] for q in (1, 2, 3, 4))
    assert round(year_2025, 2) == 4.61  # as CP prints it


def test_only_the_termination_fee_leaves_free_cash_flow():
    cash = [a for a in _adjustments() if "fcf" in a.exclude_from]
    assert [(a.id, a.amount_pretax_musd) for a in cash] == [("cp-2021q2-fee", 845)]


def test_lines_of_business_add_to_freight_revenue():
    m = _manual()
    assert {p for k, p in m if k == "freight_revenue"} == set(FILED)
    for p in FILED:
        parts = sum(m[f"rev_{k}", p] for k in LINES)
        assert abs(parts - m["freight_revenue", p]) <= 3, p  # nine rounded figures
    assert m["rtm", "2026Q3"] == 57505 and m["carloads", "2026Q3"] == 1191
    assert m["core_operating_ratio", "2026Q3"] == 61.9


def _db(tmp_path, metric, quarters):
    conn = connect(tmp_path / "t.db")
    for fp, s, e, v in quarters:
        conn.execute(
            "INSERT INTO quarters (ticker, metric, view, period_type, fiscal_period, start, "
            "\"end\", value, unit) VALUES ('CP', ?, 'reported', 'Q', ?, ?, ?, ?, 'x')",
            (metric, fp, s, e, v),
        )
        conn.execute(
            'INSERT INTO periods (ticker, fiscal_period, period_type, start, "end", '
            "filing_accn, filed, acquisitions) VALUES ('CP', ?, 'Q', ?, ?, ?, '2026-10-29', '{}')",
            (fp, s, e, "0000016875-26-000033"),
        )
    return conn


def test_shares_issued_late_in_a_quarter_are_flagged_in_the_next(tmp_path):
    conn = _db(
        tmp_path,
        "diluted_shares",
        [
            ("2021Q4", "2021-10-01", "2021-12-31", 721.8e6),
            ("2022Q1", "2022-01-01", "2022-03-31", 932.7e6),
            ("2022Q2", "2022-04-01", "2022-06-30", 1400e6),
        ],
    )
    rows = {r.period: r for r in split_continuity(conn, "CP", load_company(CP).config.bases)}
    assert rows["2022Q1"].status == "flag" and "kcs_shares" in rows["2022Q1"].detail
    assert rows["2022Q2"].status == "fail"  # a step two quarters later is not excused


def test_filing_tieout_compares_in_the_filing_currency(tmp_path):
    conn = _db(tmp_path, "revenue", [("2026Q3", "2026-07-01", "2026-09-30", 3.05e9)])  # US$
    accn = "0000016875-26-000033"
    p = path_of(tmp_path, "0000016875", accn, "i.xml")
    p.parent.mkdir(parents=True)
    p.write_bytes(
        b'<xbrli:xbrl xmlns:xbrli="http://www.xbrl.org/2003/instance" '
        b'xmlns:us-gaap="http://fasb.org/us-gaap/2026"><xbrli:context id="c"><xbrli:entity>'
        b'<xbrli:identifier scheme="x">16875</xbrli:identifier></xbrli:entity><xbrli:period>'
        b"<xbrli:startDate>2026-07-01</xbrli:startDate><xbrli:endDate>2026-09-30</xbrli:endDate>"
        b'</xbrli:period></xbrli:context><us-gaap:Revenues contextRef="c" unitRef="cad" '
        b'decimals="-6">4219000000</us-gaap:Revenues></xbrli:xbrl>'
    )
    conn.execute(
        "INSERT INTO archive VALUES ('CP', ?, '10-Q', '2026-10-29', NULL, 'i.xml', 'xbrl', 'x', 1, "
        "'t', 1)",
        (accn,),
    )
    assert [r.status for r in verify.filing_tieout(conn, tmp_path, "CP", "0000016875")] == [
        "fail",
        "fail",
    ]
    conn.execute(
        "INSERT INTO quarters_reported_currency VALUES ('CP', 'revenue', '2026Q3', ?, ?, 'filed', "
        "'CAD')",
        (date(2026, 9, 30).isoformat(), 4219e6),
    )
    assert [r.status for r in verify.filing_tieout(conn, tmp_path, "CP", "0000016875")] == ["pass"]
