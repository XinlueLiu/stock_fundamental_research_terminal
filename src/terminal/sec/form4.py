"""SEC Form 4 (statement of changes in beneficial ownership): parse the filed XML and keep
every transaction line as filed. Split adjustment and summaries happen on read.

Transaction codes (Form 4 instructions, General Instruction 8): P open-market purchase,
S open-market sale, A grant or award, M option exercise, F shares withheld for tax,
G gift, C conversion, X exercise of in-the-money derivative, D disposition to the issuer.
Only P and S are open-market decisions; the others are compensation mechanics.

A code P line that the issuer's employee stock purchase plan made (its own footnotes say
so) is kept as filed but marked `espp` and left out of the open-market buys: the plan
administrator buys on terms the issuer set, not the insider (TSMC files about 25 such
lines a month).

A foreign issuer's insiders mostly report the home-market ordinary shares (TSMC: Taiwan
common, prices translated to US$ in a footnote), while the chart and the price checks use
the ADR. `trades(adr_ratio=...)` puts those lines on the ADR basis: shares / ratio and
price x ratio, so a line reads as ADR equivalents. The value is unchanged. The ADR still
trades at its own premium to the ordinary shares, so those prices sit below the ADR close
by it (TSM's 271 priced common-share lines in 2026: a median 11% below, -21% to +3%);
they are not moved onto it.

Names are stored as filed (`rptOwnerName`, EDGAR's "LAST FIRST MIDDLE" order, often in
capitals) and shown as "First Middle Last" by `display_name`; grouping keeps the filed name.
"""

from __future__ import annotations

import re
import sqlite3
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import date, timedelta

CODES = {
    "P": "Open-market buy",
    "S": "Open-market sale",
    "A": "Award",
    "M": "Option exercise",
    "F": "Tax withholding",
    "G": "Gift",
    "C": "Conversion",
    "X": "Derivative exercise",
    "D": "Disposed to issuer",
    "J": "Other",
}
OPEN_MARKET = ("P", "S")
# A footnote on the line itself naming the plan (TSMC: "Common Shares purchased by the
# administrator of the issuer's Employee Stock Purchase Plan ("ESPP") on behalf of the filer
# pursuant to terms predetermined by the issuer").
_ESPP = re.compile(r"employee stock purchase plan|\bESPP\b", re.I)
_TX_PARTS = ("transactionDate", "transactionCoding", "transactionAmounts", "ownershipNature")

# Display names. A reporting owner that is an entity (fund, trust, company) is kept as filed.
_ENTITY = re.compile(
    r"\b(?:corp|corporation|inc|llc|lp|l\.p|ltd|limited|ulc|plc|trust|foundation|fund|partners"
    r"|holdings|management|capital|company|group)\b",
    re.I,
)
_SUFFIX = {"JR": "Jr.", "SR": "Sr.", "II": "II", "III": "III", "IV": "IV"}  # not "V": an initial
# Surname particles: "DE GEUS AART", "Van den hove Luc", "Le Pallec Yann", "Di Sibio Carmine".
_PARTICLES = {"de", "van", "von", "der", "den", "du", "da", "di", "del", "della", "le", "la"}
_LOWER_PARTICLES = {"de", "van", "von", "der", "den", "du"}  # "Aart de Geus", "Yves C. de Balmann"


@dataclass
class Trade:
    accession: str
    line: int
    filed: str
    date: str
    insider: str
    insider_cik: str | None
    role: str
    code: str
    acq_disp: str | None
    shares: float | None
    price: float | None
    owned_after: float | None
    direct: str | None
    derivative: bool
    security: str | None
    plan_10b5_1: bool
    espp: bool = False


def in_depositary_shares(security: str | None) -> bool:
    """Whether a line is in the ADR itself ("American Depositary Shares (TSM)") rather than
    the ordinary shares behind it."""
    title = (security or "").lower()
    return "depositary" in title or "ads" in title.split() or "adr" in title


def _cap(word: str) -> str:
    """One word of an all-capitals name in title case: "O'BRIEN" O'Brien, "LAVIZZO-MOUREY"
    Lavizzo-Mourey, "MCBRADY" McBrady ("Mac" is left alone: Mack, Macy)."""
    out = re.sub(r"[a-z]+", lambda m: m.group(0).capitalize(), word.lower())
    return re.sub(r"^Mc([a-z])", lambda m: "Mc" + m.group(1).upper(), out)


def _person(name: str) -> str:
    """'LAST FIRST MIDDLE [SUFFIX]' as 'First Middle Last Suffix'. Only an all-capitals name is
    re-cased; a mixed-case one keeps the filer's spelling (McGrath, DeSantis, Van den hove)."""
    caps = name == name.upper()
    words = [_cap(w) if caps else w for w in name.split()]
    suffix = []
    if len(words) >= 3 and words[-1].rstrip(".").upper() in _SUFFIX:
        suffix = [_SUFFIX[words.pop().rstrip(".").upper()]]
    words = [f"{w}." if len(w) == 1 and w.isalpha() else w for w in words]
    n = 1  # surname length: leading particles join the word after them, a given name must remain
    while n < len(words) - 1 and words[n - 1].lower() in _PARTICLES:
        if caps and words[n - 1].lower() in _LOWER_PARTICLES:
            words[n - 1] = words[n - 1].lower()
        n += 1
    return " ".join(words[n:] + words[:n] + suffix)


def display_name(filed: str, override: str | None = None) -> str:
    """How a filed reporting-owner name is shown. EDGAR files people as "LAST FIRST MIDDLE"
    ("DEVGAN ANIRUDH", "Wei Che-Chia": the family name first for Chinese names too), shown
    as "Anirudh Devgan", "Che-Chia Wei" (TSMC's own 20-F order: "C.C. Wei"). A joint filing
    ("A; B") is shown owner by owner. `override` (company.yaml `insider_names`) is for one
    owner the order rule gets wrong, so it never replaces a joint filing's names."""
    if override and ";" not in filed:
        return override
    owners = (" ".join(o.split()) for o in filed.split(";"))
    return "; ".join(o if _ENTITY.search(o) or " " not in o else _person(o) for o in owners)


def _v(node, path: str) -> str | None:
    el = node.find(path)
    if el is None:
        return None
    val = el.find("value")
    text = (val.text if val is not None else el.text) or ""
    return text.strip() or None


def _f(node, path: str) -> float | None:
    s = _v(node, path)
    try:
        return float(s) if s is not None else None
    except ValueError:
        return None


def _flag(s: str | None) -> bool:
    return (s or "").strip().lower() in ("1", "true")


def _role(owner) -> str:
    rel = owner.find("reportingOwnerRelationship")
    if rel is None:
        return ""
    parts = []
    if _flag(_v(rel, "isOfficer")):
        parts.append(_v(rel, "officerTitle") or "Officer")
    if _flag(_v(rel, "isDirector")):
        parts.append("Director")
    if _flag(_v(rel, "isTenPercentOwner")):
        parts.append("10% owner")
    if _flag(_v(rel, "isOther")):
        parts.append(_v(rel, "otherText") or "Other")
    return ", ".join(parts)


def _espp(tx, notes: dict[str, str]) -> bool:
    """A code P line its own footnotes call an employee stock purchase plan purchase. Only
    footnotes on the transaction count, not on the holdings after it: a US filer's genuine
    buy may footnote that the total held includes plan shares."""
    if (_v(tx, "transactionCoding/transactionCode") or "") != "P":
        return False
    ids = {
        f.get("id") for part in _TX_PARTS for el in tx.findall(part) for f in el.iter("footnoteId")
    }
    return any(_ESPP.search(notes.get(i, "")) for i in ids)


def parse(xml: bytes, accession: str, filed: str, issuer_cik: str | None = None) -> list[Trade]:
    """Every transaction line in one Form 4. With `issuer_cik`, a filing for another issuer
    (the company as a reporting owner of someone else's stock) returns nothing."""
    root = ET.fromstring(xml)
    if issuer_cik is not None:
        got = root.findtext("issuer/issuerCik") or ""
        if got.strip() and int(got) != int(issuer_cik):
            return []
    owners = root.findall("reportingOwner")
    names = "; ".join(_v(o, "reportingOwnerId/rptOwnerName") or "?" for o in owners)
    cik = _v(owners[0], "reportingOwnerId/rptOwnerCik") if owners else None
    role = "; ".join(r for r in (_role(o) for o in owners) if r)
    notes = (
        " ".join((f.text or "") for f in root.iter("footnote"))
        + " "
        + (root.findtext("remarks") or "")
    )
    plan = _flag(root.findtext("aff10b5One")) or "10b5-1" in notes
    by_id = {f.get("id"): f.text or "" for f in root.iter("footnote")}
    out: list[Trade] = []
    for derivative, path in (
        (False, "nonDerivativeTable/nonDerivativeTransaction"),
        (True, "derivativeTable/derivativeTransaction"),
    ):
        for tx in root.findall(path):
            out.append(
                Trade(
                    accession=accession,
                    line=len(out),
                    filed=filed,
                    date=_v(tx, "transactionDate") or filed,
                    insider=names,
                    insider_cik=cik,
                    role=role,
                    code=_v(tx, "transactionCoding/transactionCode") or "?",
                    acq_disp=_v(tx, "transactionAmounts/transactionAcquiredDisposedCode"),
                    shares=_f(tx, "transactionAmounts/transactionShares"),
                    price=_f(tx, "transactionAmounts/transactionPricePerShare"),
                    owned_after=_f(tx, "postTransactionAmounts/sharesOwnedFollowingTransaction"),
                    direct=_v(tx, "ownershipNature/directOrIndirectOwnership"),
                    derivative=derivative,
                    security=_v(tx, "securityTitle"),
                    plan_10b5_1=plan,
                    espp=_espp(tx, by_id),
                )
            )
    return out


def other_issuer(xml: bytes, issuer_cik: str) -> str | None:
    """The issuer's name when a Form 4 is for another issuer than `issuer_cik` (the company
    filing as an owner of someone else's stock), else None."""
    root = ET.fromstring(xml)
    got = (root.findtext("issuer/issuerCik") or "").strip()
    if not got or int(got) == int(issuer_cik):
        return None
    return (root.findtext("issuer/issuerName") or "").strip() or f"CIK {got}"


def empty_reason(conn: sqlite3.Connection, ticker: str, sec_filer: bool, years: int) -> str:
    """Why a company has no insider lines, from what the filings pass found."""
    if not sec_filer:
        return "not an SEC filer, so no Form 4s"
    other = conn.execute(
        "SELECT text FROM filing_text_facts WHERE ticker=? AND key='form4_other_issuer'",
        (ticker,),
    ).fetchall()
    if other:
        names = ", ".join(sorted({r["text"] for r in other}))
        return (
            f"no Form 4 names {ticker} as the issuer; the {len(other)} in its EDGAR index from "
            f"the last {years} years are {ticker} reporting its own holdings in {names}"
        )
    return f"no Form 4 in its EDGAR index from the last {years} years"


def store(conn: sqlite3.Connection, ticker: str, trades: list[Trade]) -> int:
    conn.executemany(
        """INSERT OR REPLACE INTO insider_trades (ticker, accession, line, filed, date, insider,
           insider_cik, role, code, acq_disp, shares, price, owned_after, direct, derivative,
           security, plan_10b5_1, espp) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        [
            (
                ticker,
                t.accession,
                t.line,
                t.filed,
                t.date,
                t.insider,
                t.insider_cik,
                t.role,
                t.code,
                t.acq_disp,
                t.shares,
                t.price,
                t.owned_after,
                t.direct,
                int(t.derivative),
                t.security,
                int(t.plan_10b5_1),
                int(t.espp),
            )
            for t in trades
        ],
    )
    conn.commit()
    return len(trades)


# ---- read side ---------------------------------------------------------------------------
def _split_factor(splits: list[tuple[date, float]], d: date) -> float:
    """Shares traded on or before a split's effective date are on the old basis."""
    k = 1.0
    for eff, ratio in splits:
        if d <= eff:
            k *= ratio
    return k


def open_market(row: dict) -> bool:
    """A P or S line that is the insider's own trade (not a plan administrator's buy)."""
    return row["code"] in OPEN_MARKET and not row["espp"]


def trades(
    conn: sqlite3.Connection,
    ticker: str,
    since: date | None = None,
    adr_ratio: float | None = None,
    names: dict[str, str] | None = None,
) -> list[dict]:
    """Every stored line, newest first, with shares and price on today's basis next to the
    as-filed values: split-adjusted, and for an ADR issuer (`adr_ratio` ordinary shares per
    ADR) an ordinary-share line in ADR equivalents. `share_factor` turns filed shares into
    those (the price is divided by it); `per_adr` is the ordinary shares behind one shown
    share (the ratio on a converted line, else 1). `insider` is the display name
    (`names`: company.yaml `insider_names`), `insider_filed` the name as filed."""
    splits = [
        (date.fromisoformat(r["effective"]), r["ratio"])
        for r in conn.execute("SELECT effective, ratio FROM splits WHERE ticker=?", (ticker,))
    ]
    out = []
    for r in conn.execute(
        "SELECT * FROM insider_trades WHERE ticker=? ORDER BY date DESC, accession, line",
        (ticker,),
    ):
        d = date.fromisoformat(r["date"])
        if since and d < since:
            continue
        k = _split_factor(splits, d)
        per_adr = adr_ratio if adr_ratio and not in_depositary_shares(r["security"]) else 1
        row = dict(r)
        row["insider_filed"] = r["insider"]
        row["insider"] = _shown(r, names)
        row["split_factor"] = k
        row["per_adr"] = per_adr
        row["share_factor"] = f = k / per_adr
        row["shares_adj"] = r["shares"] * f if r["shares"] is not None else None
        row["price_adj"] = r["price"] / f if r["price"] is not None else None
        row["value"] = r["shares"] * r["price"] if r["shares"] is not None and r["price"] else None
        row["kind"] = CODES.get(r["code"], r["code"])
        out.append(row)
    return out


def identity(row: dict) -> str:
    """Who a line is, for counting and grouping: the owner CIK of a single-owner filing (one
    person filed as "HENNESSY JOHN L" and "Hennessy John L."), else the filed names."""
    raw = row.get("insider_filed", row["insider"])
    return row["insider_cik"] if row["insider_cik"] and ";" not in raw else raw


def summary(rows: list[dict], as_of: date, days: int = 365) -> dict:
    """Open-market buys and sells (codes P and S, common stock) over the window. Plan
    purchases (code P marked `espp`) are counted on their own and in `other_lines`."""
    since = as_of - timedelta(days=days)
    win = [r for r in rows if date.fromisoformat(r["date"]) > since and not r["derivative"]]
    out = {"window_days": days, "since": since.isoformat(), "as_of": as_of.isoformat()}
    for code, key in (("P", "buys"), ("S", "sells")):
        xs = [r for r in win if r["code"] == code and open_market(r)]
        out[key] = {
            "transactions": len(xs),
            "insiders": len({identity(r) for r in xs}),
            "shares": sum(r["shares_adj"] or 0 for r in xs),
            "value_usd": sum(r["value"] or 0 for r in xs),
            "plan_10b5_1_share": (
                sum(r["value"] or 0 for r in xs if r["plan_10b5_1"])
                / sum(r["value"] or 0 for r in xs)
                if xs and sum(r["value"] or 0 for r in xs)
                else None
            ),
        }
    by: dict[str, dict] = {}
    for r in win:
        if not open_market(r):
            continue
        b = by.setdefault(
            identity(r),
            {
                "insider": r["insider"],
                "insider_filed": r["insider_filed"],
                "role": r["role"],
                "bought_usd": 0.0,
                "sold_usd": 0.0,
                "last": r["date"],
            },
        )
        b["bought_usd" if r["code"] == "P" else "sold_usd"] += r["value"] or 0
    out["by_insider"] = sorted(by.values(), key=lambda b: -(b["sold_usd"] + b["bought_usd"]))
    plan = [r for r in win if r["espp"]]
    out["plan_purchases"] = {
        "transactions": len(plan),
        "insiders": len({identity(r) for r in plan}),
        "value_usd": sum(r["value"] or 0 for r in plan),
    }
    out["other_lines"] = sum(not open_market(r) for r in win)
    return out


def _shown(row, names: dict[str, str] | None) -> str:
    """The display name of a stored line, from its filed name and owner CIK."""
    by_cik = {int(k): v for k, v in (names or {}).items()}
    cik = row["insider_cik"]
    return display_name(row["insider"], by_cik.get(int(cik)) if cik else None)


def officers(
    conn: sqlite3.Connection, ticker: str, names: dict[str, str] | None = None
) -> list[dict]:
    """Latest role and name per insider (`identity`), from their most recent Form 4
    (filings-based roster). SQLite takes the bare columns from the MAX(filed) row."""
    rows = conn.execute(
        """SELECT insider, insider_cik, role, MAX(filed) filed FROM insider_trades WHERE ticker=?
           GROUP BY CASE WHEN insider_cik IS NOT NULL AND instr(insider, ';') = 0
                    THEN insider_cik ELSE insider END
           ORDER BY filed DESC""",
        (ticker,),
    ).fetchall()
    return [
        {
            "insider": _shown(r, names),
            "insider_filed": r["insider"],
            "role": r["role"],
            "filed": r["filed"],
        }
        for r in rows
    ]
