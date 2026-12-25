"""Brookfield Corporation (BN) Bear, Base and Bull, December 24, 2026 (decision 308).

Run uv run python scripts/bn_dec2026.py. US$ billions and US$ a share, calendar years. BAM's line
comes from bam_dec2026.py, case by case, so both companies share one BAM path. EPS is distributable
earnings after stock pay, with carried interest. The exit is a sum of the parts, and the multiple
of EPS comes out of it. The stories, reasons and sources are in BN-Phases-1-4-Dec24-2026-r2.md
(companies/phase_research, Group 3). [filed] = annual reports for 2021 to 2025 and the Q3 2026
report; [mgmt] = said by management; [est] = assumption.
"""

import sys
from dataclasses import dataclass, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

import bam_dec2026 as bam
from bam_dec2026 import YEARS
from ordinary_bears_dec2026 import RENEWAL, grow, outcome

PRICE, LATEST, NEWEST = 41.35, 41.69, 42.70  # closes of December 18, 22 and 24, 2026
CLOSES = (PRICE, LATEST, NEWEST)
OWNER_2026 = (4.316 + 1.480 + 0.500 + 0.230) / 2.352 - 0.05  # nine months filed, Q4 [est]
SHARES, STOCK_PAY = 2.389, 0.05  # after the merger [calc]; a share [est]
DIVIDEND_2026, DIVIDEND_GROWTH = 0.28, 0.10
BUYBACKS = 1.0  # a year, about the pace since 2024 [mgmt]
OWNED, INSURER_OWNED = 0.739, 0.04  # of BAM, the first with the insurer's part [filed]
LOAN, LOAN_COST = 2.0, 0.124  # borrowed against BAM shares [calc from 0.031 in Q3, filed]
GAINS = 229 / 519  # part of the insurer's Q3 profit that was gains on real assets [filed]
OPERATING_FALL = 1462 / 1534  # 2022 to 2023 [filed]
CORPORATE = grow(0.85, (0.03,) * 4)
OLD_RATE, DUE = 0.048, (0, 0, 2.210, 2.960, 4.060)  # renewed by then [filed]
CASH_RATE = 0.04  # after tax [est]
BBUC_PAID = 0.024  # its dividends, inside other [filed]; its shares are valued on their own
PROMISED, DELIVERED_2026 = 6.0, 0.73  # net carried interest, 2026-28 [filed]; 2026 [est]


@dataclass(frozen=True)
class Parts:
    """Multiples of 2031 profit, except bbuc, which is a value."""
    bam: float
    insurer: float
    direct: float
    listed: float
    property: float
    bbuc: float  # BN's own 27%; the insurer holds 43% inside its profit [filed]
    old_funds: float
    royalty: float


@dataclass(frozen=True)
class Case:
    bam: bam.Case
    insurer: tuple  # 2027, then growth a year
    direct: tuple
    listed: tuple
    property: tuple
    old_funds: tuple
    parts: Parts
    check: float  # multiple of EPS, the cross-check
    bear: bool = False
    # Stress tests and checks. None is used in a case.
    insurer_loss: float = 0.0  # part of the insurer's profit lost from 2029
    call: float = 0.0  # fresh capital for the insurer in 2029
    royalty: bool = True
    cash_value: float = CASH_RATE * 15  # its interest at 15x: 60 cents a dollar, no extra cut
    slump: float = 0.0  # fall in lines outside BAM in 2029; half back by 2031


def old_funds(share, later):
    year = (PROMISED * share - DELIVERED_2026) / 2
    return (year, year, *later)


BASE = Case(
    bam.CASES["Base"], (2.15, 0.10), (0.85, -0.05), (0.89, 0.05), (0.65, 0.0),
    old_funds(0.50, (0.9, 0.8, 0.7)), Parts(22, 10, 10, 18, 15, 1.4, 5, 10), 15,
)
CASES = {
    "Bear": replace(BASE, bam=bam.CASES["Bear"], parts=Parts(20, 8, 8, 15, 12, 1.0, 4, 8),
                    check=14, bear=True),
    "Base": BASE,
    "Bull": Case(
        bam.CASES["Bull"], (2.20, 0.15), (0.88, 0.0), (0.90, 0.07), (0.68, 0.03),
        old_funds(0.92, (1.2, 1.0, 0.8)), Parts(25, 12, 10, 20, 18, 1.9, 6, 12), 17,
    ),
}


def lines(case):
    fund = bam.forecast(case.bam)
    share = bam.CARRY_SHARE if case.bear else (1,) * 5
    owned = [OWNED * r["before_carry"] - LOAN_COST for r in fund]
    kept = [1 - GAINS * (1 - s) for s in share]  # gains fall as carried interest does
    kept = [k * (1 - case.insurer_loss * (y >= 2029)) for k, y in zip(kept, YEARS, strict=True)]
    twice = [INSURER_OWNED * r["dividend"] * bam.SHARES for r in fund]
    fall = [OPERATING_FALL if case.bear and y == 2029 else 1 for y in YEARS]

    def path(pair, scale=(1,) * 5):
        return [x * s for x, s in zip(grow(pair[0], (pair[1],) * 4), scale, strict=True)]

    new = [r["carry"] for r in fund]
    table = {
        "BAM": owned,
        "Direct investments": path(case.direct),
        "Insurer": path(case.insurer, kept),
        "BAM dividends counted twice": [-t for t in twice],
        "BIP and BEP": path(case.listed, fall),
        "Property and other": [x + 0.07 for x in path(case.property, fall)],
        "Corporate costs": [-c - (d * (RENEWAL - OLD_RATE) if case.bear else 0)
                            for c, d in zip(CORPORATE, DUE, strict=True)],
        "Old funds' carry": [c * s for c, s in zip(case.old_funds, share, strict=True)],
        "Royalty": [c if case.royalty else 0.0 for c in new],
        "Share of BAM's carry": [OWNED * c for c in new],
    }
    if case.slump:
        ours = ("Direct investments", "Insurer", "BIP and BEP", "Property and other",
                "Old funds' carry")
        for name, line in table.items():
            if name in ours:
                line[2:] = [line[1] * (1 - case.slump * back) for back in (1, 0.75, 0.5)]
    return table


def forecast(case, growth):
    """Yearly rows. Buyback prices rise at the case's own yearly growth."""
    table = lines(case)
    shares, dividend, cash, rows = SHARES, DIVIDEND_2026, 0.0, []
    for i, year in enumerate(YEARS):
        bought = BUYBACKS / (NEWEST * (1 + growth) ** (i + 0.5))
        average = shares - bought / 2
        shares -= bought
        dividend *= 1 + DIVIDEND_GROWTH
        total = sum(line[i] for line in table.values())
        interest = cash * CASH_RATE
        earned = total + interest
        kept = table["Insurer"][i] + table["BAM dividends counted twice"][i]
        stock_pay = STOCK_PAY * average
        cash += earned - kept - stock_pay - dividend * average - BUYBACKS
        cash -= case.call if year == 2029 else 0
        rows.append(dict(year=year, interest=interest, earned=earned, shares=shares, cash=cash,
                         eps=earned / average - STOCK_PAY, dividend=dividend))
    return table, rows


def parts(case, table, cash):
    m, last = case.parts, {name: line[-1] for name, line in table.items()}
    fund = bam.forecast(case.bam)[-1]
    worth = m.bam * fund["eps"] * bam.SHARES * OWNED
    return {
        "BAM stake": worth - LOAN,
        # BAM shares are counted above, so only the insurer's other profit is valued here
        "Insurer": m.insurer * (last["Insurer"] + last["BAM dividends counted twice"]),
        "Direct investments": m.direct * last["Direct investments"],
        "BIP and BEP": m.listed * last["BIP and BEP"],
        "BBUC": m.bbuc,
        "Property and other": m.property * (last["Property and other"] - BBUC_PAID),
        "Old funds' carry": m.old_funds * last["Old funds' carry"],
        "Royalty": m.royalty * last["Royalty"],
        "Overhead": -0.1 * 15,
        "Debt and preferred": -(16.056 + 4.316),
        "Leftover cash": case.cash_value * cash,
    }


def run(case, price, multiple=None):
    growth = 0.08
    for _ in range(60):
        table, rows = forecast(case, growth)
        value = parts(case, table, rows[-1]["cash"])
        worth = multiple * rows[-1]["eps"] if multiple else sum(value.values()) / rows[-1]["shares"]
        growth = (worth / NEWEST) ** 0.2 - 1
    rate, entry = outcome([r["dividend"] for r in rows], worth, price)
    return dict(table=table, rows=rows, parts=value, worth=worth, rate=rate, entry=entry,
                multiple=worth / rows[-1]["eps"])


def result(name, price=PRICE):
    """The yearly rows, the return a year and the price for 15% a year."""
    out = run(CASES[name], price)
    return out["rows"], out["rate"], out["entry"]


def today():
    """Base's multiples on 2026, with BAM and the listed stakes at market [news, filed]."""
    m = BASE.parts
    return {
        "BAM stake": OWNED * bam.SHARES * bam.NEWEST - LOAN,
        "Insurer": m.insurer * (1.94 - INSURER_OWNED * bam.DIVIDEND_2026 * bam.SHARES),
        "Direct investments": m.direct * 0.88, "BIP, BEP and BBUC": 7.4 + 8.7 + m.bbuc,
        "Property and other": m.property * (0.72 - BBUC_PAID),
        "Old funds' carry": m.old_funds * DELIVERED_2026,
        "Overhead": -1.5, "Debt and preferred": -20.372,
    }


def stress():
    """Changes to Base; none is a case."""
    slump = bam.stress()["A 2008-size fall: fee earnings down 25% in 2029"]
    return {
        "Insurer credit losses: profit halved from 2029, $2.0B call": replace(
            BASE, insurer_loss=0.5, call=2.0, parts=replace(BASE.parts, insurer=8)),
        "Property pays nothing and is worth nothing": replace(BASE, property=(0.0, 0.0)),
        "No carried interest at BN or BAM": replace(
            BASE, bam=replace(BASE.bam, carry=(0,) * 5), old_funds=(0,) * 5),
        "BAM worth 18x": replace(BASE, parts=replace(BASE.parts, bam=18)),
        "A 2008-size fall: BAM's own and every other line down 25% in 2029": replace(
            BASE, bam=slump, slump=0.25, parts=replace(CASES["Bear"].parts, bam=slump.exit)),
    }


def checks():
    return {
        "Leftover cash counted in full": replace(BASE, cash_value=1.0),
        "Leftover cash counted as nothing": replace(BASE, cash_value=0.0),
        "Insurer grows 12% as in December 13": replace(BASE, insurer=(2.18, 0.12)),
        "BAM worth 25x": replace(BASE, parts=replace(BASE.parts, bam=25)),
    }


if __name__ == "__main__":
    print(f"2026 EPS {OWNER_2026:.2f}")
    value = sum(today().values())
    print("Parts today", {k: round(v, 1) for k, v in today().items()},
          f"= {value:.1f}, ${value / SHARES:.1f} a share; market {NEWEST * SHARES:.1f}")
    for name, case in CASES.items():
        out = run(case, NEWEST)
        returns = [f"{run(case, p)['rate']:.1%}" for p in CLOSES]
        print(f"\n{name}: worth ${out['worth']:.1f}, {out['multiple']:.1f}x EPS, "
              f"returns {returns}, 15% price {out['entry']:.1f}")
        for label, line in out["table"].items():
            print(f"  {label}:", " ".join(f"{x:.2f}" for x in line))
        for key in out["rows"][0]:
            print(f"  {key}:", " ".join(f"{r[key]:.3f}" for r in out["rows"]))
        print("  parts", {k: round(v, 1) for k, v in out["parts"].items()})
        print(f"  cross-check at {case.check}x", *(
            f"{run(case, p, case.check)['rate']:.1%}" for p in CLOSES))
        print("  exits", {x: " / ".join(f"{run(case, p, x)['rate']:.1%}" for p in CLOSES)
                          for x in (12, 14, 15, 17, 20)})
    for title, group in (("Stress tests", stress()), ("Checks", checks())):
        print(f"\n{title}")
        for label, case in group.items():
            out = run(case, NEWEST)
            print(f"  {label}: EPS {out['rows'][-1]['eps']:.2f}, worth ${out['worth']:.1f}, "
                  f"{out['rate']:.1%}, ${out['entry']:.0f}")
    pace = OWNER_2026 * 1.14**5
    rate = outcome([0.28 * 1.1**i for i in range(1, 6)], 15 * pace, NEWEST)[0]
    print(f"  Recent pace goes on: EPS +14% a year to {pace:.2f} at 15x: {rate:.1%}")
