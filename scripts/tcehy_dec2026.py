"""Offline TCEHY December 2026 research model. Run uv run python scripts/tcehy_dec2026.py.

RMB billions, RMB per share and billion diluted shares, calendar years. Sources, labels and
reasoning: companies/phase_research/Group-7-China-and-Attention/TCEHY-Phases-1-4-Dec24-2026.md.
Same rules as hyperscalers_dec2026.py. Tencent reports operating profit with and without its
new AI products, so their loss is a separate line, as Reality Labs is for Meta.
No live company, price or portfolio reads.
"""

from dataclasses import dataclass, replace

YEARS = tuple(range(2027, 2032))
PRICE, LATEST = 44.58, 44.30  # Dec 21 and Dec 22, 2026 closes, US$
FX = 6.7088  # CNY per US$, Dec 11 midpoint
STAKES = (505.4 * 0.75 + 397.2 * 0.50) / 9.011  # per share, decision 125
DPS = 5.30 * FX / 7.84  # FY25 dividend, HK$5.30
TODAY = 10.5  # today's core multiple, rounded; Bear exits here
STRONG_MOAT = 15  # Base and Bull exit, decision 286; median since May 2023 is 20.4
BEAR_CUT = 0.95

# Filed, four quarters to September. AI losses are management's, after their depreciation.
AI_BEFORE_DA = 0.85  # estimate: share of the AI loss that is not depreciation


def core(non_ifrs, stock_pay, depreciation, ai_loss):
    """Operating profit before property depreciation and AI losses, after stock pay."""
    return non_ifrs - stock_pay + depreciation + ai_loss * AI_BEFORE_DA


SALES_24, SALES_26 = 643.007, 802.950
CORE_24 = core(49.135 + 178.336, 5.732 + 17.284, 5.117 + 15.330, 2.0)  # AI loss estimated
CORE_26 = core(69.518 + 219.336, 7.210 + 20.228, 7.912 + 29.882, 7.0 + 8.8 + 10.5 + 15.2)
AVERAGE = CORE_26 / SALES_26
RECENT = (CORE_26 - CORE_24) / (SALES_26 - SALES_24)

# FY26: nine months filed plus Q4 at Q3's growth, by line. Cloud is an estimate.
LINES = {
    "games": 45.4 + 47.3 + 47.6 + 38.2 * 1.11,
    "overseas": 18.8 + 18.6 + 18.9 + 21.1 * 0.91,
    "social": 31.9 + 32.5 + 31.8 + 30.6 * 0.99,
    "ads": 38.171 + 43.565 + 43.049 + 41.116 * 1.19,
    "cloud": 64.0,
    "fintech": 59.885 + 60.286 + 63.655 + 60.818 * 1.09 - 64.0,
    "other": 7.118 + 2.3,
}
SALES = sum(LINES.values())
Q4_AI = 18.0
FY26_DA = 29.882 + 14.0  # Q4 estimate; Q3 filed 11.995, up 2.4 in the quarter
FY26_OI = 219.336 + (69.518 + 7.0) * 1.08 - Q4_AI - 20.228 - 7.4
FY26_AI = (8.8 + 10.5 + 15.2 + Q4_AI) * AI_BEFORE_DA
FY26_CORE = FY26_OI + FY26_DA + FY26_AI

TAX = 0.18  # nine months, on operating profit after stock pay
MINORITY, MINORITY_GROWTH = 7.3, 0.03
SHARES, BASIC = 9.15, 9.011  # diluted: 9.125 for Q3 2026, 9.156 for nine months, filed
SBC, SBC_GROWTH = 27.6, 0.05
NET_DEBT = 40.0  # Dec 31 estimate; 13.7 filed at Sep 30
NET_INTEREST, RATE = 1.3, 0.03  # Q3 income less expense, annualized; recent loans 2.4-3.1%
FY26_EPS = ((FY26_OI + NET_INTEREST) * (1 - TAX) - MINORITY) / SHARES

# Property: Sep 30 book value and Q3 charge, filed; the equipment split is an estimate.
EQUIPMENT_BOOK, EQUIPMENT_RUN = 242.5 * 0.88, 11.995 * 4 * 0.95
OTHER_RUN = 11.995 * 4 * 0.05
PENDING = 23.0 + 65.0  # construction in progress and Q4 spending
EQUIPMENT_SHARE, LIFE, BUILDING_LIFE = 0.90, 6, 30


@dataclass(frozen=True)
class Case:
    games: tuple  # growth, %
    overseas: tuple
    social: tuple
    ads: tuple
    cloud: tuple
    fintech: tuple
    spend: tuple
    new_margin: float | None  # on core sales above FY26; None keeps the average, cut 5%
    ai: tuple = (60,) * 5  # AI loss before depreciation; Q4 2026 runs at about 61 a year
    life: float = LIFE
    exit: float = STRONG_MOAT
    cut: float = BEAR_CUT  # used only when new_margin is None
    squeeze: tuple = (0,) * 5  # share of the core margin lost in a slump
    rate: float = RATE
    refinanced: tuple = (0,) * 5  # loans and notes refinanced before each year, running total


# The Bear of December 23: AI agents take ads from WeChat for good. Now a stress test.
OLD_BEAR = Case((6, 4, 3, 3, 3), (0, 2, 2, 2, 2), (-1,) * 5, (14, 9, 6, 4, 3),
                 (28, 18, 12, 8, 6), (2, 3, 3, 3, 3), (260, 230, 184, 147.2, 117.8), None,
                 exit=TODAY)

CASES = {
    # Tencent's own 2022 in 2029, then its own rebound (decision 300). Ads fall 6.7% and domestic
    # games 3.8% [filed]; the core margin loses 7.8% (27.1% to 25.0% [calc]) and is whole a year
    # later. Later growth is the filed share of growth before the slump, times 2028 growth.
    # Cloud is not disclosed and follows AWS [est]. Spending: guidance for 2027 [mgmt], the last
    # four filed quarters for 2028 [est], then the filed 2022 cut (46.1%) and 2023 rise (32.6%).
    # 2031 returns to 2028's level [est].
    "Bear": Case((6, 4, -3.8, 4 * 0.38, 4 * 1.71), (0, 2, 2 * 0.09, 2 * 0.44, 2 * 0.29),
                 (-1, -1, -0.3, 0, 0), (16, 14, -6.7, 14 * 1.50, 14 * 1.29),
                 (28, 18, 8.3, 11.5, 12.2), (2, 3, 3 * 0.08, 3 * 0.44, 3 * 0.12),
                 (260, 185.8, 100.2, 132.9, 185.8),
                 None, exit=TODAY, cut=1.0, squeeze=(0, 0, 0.078, 0, 0), rate=RATE + 0.01,
                 # September short-term loans, June notes due 2026-27, and June's two-to-five-year
                 # loans and notes spread evenly [filed, timing est].
                 refinanced=(0, 88.7, 124.9, 200.7, 276.4)),
    "Base": Case((9, 7, 6, 6, 5), (3, 5, 5, 5, 5), (0,) * 5, (16, 14, 12, 11, 10),
                 (35, 28, 22, 18, 15), (3, 4, 5, 5, 5), (260, 230, 230, 230, 230),
                 (AVERAGE + RECENT) / 2),
    "Bull": Case((11, 9, 8, 7, 7), (6, 8, 8, 7, 7), (2,) * 5, (20, 18, 16, 14, 13),
                 (45, 38, 30, 24, 20), (5, 6, 7, 7, 7), (260, 270, 285, 300, 315),
                 RECENT, ai=(55, 45, 30, 15, 0)),
}


def overlap(year, start, life):
    return max(0, min(year + 1, start + life) - max(year, start)) / life


def depreciation(case, year):
    """Two legacy equipment cohorts keep Q3's run rate and book value, then roll off."""
    left = 2 * EQUIPMENT_BOOK / EQUIPMENT_RUN - case.life
    charge = OTHER_RUN + sum(EQUIPMENT_RUN / 2 * max(0, min(1, 2026.75 + n - year))
                             for n in (left, case.life))
    for i, cost in enumerate((PENDING, *case.spend)):
        start = 2027 if i == 0 else 2026.5 + i  # bought through the year
        charge += cost * EQUIPMENT_SHARE * overlap(year, start, case.life)
        charge += cost * (1 - EQUIPMENT_SHARE) * overlap(year, start + 1, BUILDING_LIFE)
    return charge


def simulate(case):
    lines, debt, sbc, minority, rows = dict(LINES), NET_DEBT, SBC, MINORITY, {}
    shares, owner = SHARES, FY26_EPS
    for i, year in enumerate(YEARS):
        for name in lines:
            lines[name] *= 1 + (0 if name == "other" else getattr(case, name)[i]) / 100
        sales = sum(lines.values())
        earned = (sales * FY26_CORE / SALES * case.cut if case.new_margin is None
                  else FY26_CORE + (sales - SALES) * case.new_margin)
        earned *= 1 - case.squeeze[i]
        da = depreciation(case, year)
        oi = earned - case.ai[i] - da
        interest = NET_INTEREST - case.rate * (debt - 13.7)
        interest -= (case.rate - RATE) * case.refinanced[i]
        minority *= 1 + MINORITY_GROWTH
        net = (oi + interest) * (1 - TAX) - minority
        sbc *= 1 + SBC_GROWTH
        fcf = net + da + sbc - case.spend[i]
        # Buybacks first offset stock pay. Cash left once debt is back at its end-2026 level
        # buys shares at last year's earnings plus the stakes. The multiple paid moves evenly
        # from today's to the exit, so a higher exit also makes buybacks dearer.
        debt -= fcf - sbc - DPS * (BASIC - SHARES + shares)
        bought = max(0, NET_DEBT - debt)
        debt += bought
        paid = TODAY + (case.exit - TODAY) * i / 5
        shares -= bought / (paid * owner + STAKES)
        owner = net / shares
        rows[year] = dict(lines, sales=sales, core=earned, ai=case.ai[i], da=da, oi=oi,
                          interest=interest, net=net, spend=case.spend[i], fcf=fcf,
                          fcf_sbc=fcf - sbc, bought=bought, debt=debt,
                          shares=shares, owner=owner)
    return rows


def pv(eps, multiple, rate=0.15, stakes=STAKES):
    """US$ per ADR."""
    dividends = sum(DPS / (1 + rate) ** t for t in range(1, 6))
    return (dividends + (multiple * eps + stakes) / (1 + rate) ** 5) / FX


def irr(eps, multiple, price=PRICE, stakes=STAKES):
    low, high = -0.9, 1.0
    for _ in range(80):
        middle = (low + high) / 2
        low, high = (middle, high) if pv(eps, multiple, middle, stakes) > price else (low, middle)
    return low


def outcome(case, multiple=None):
    """2031 owner EPS, return a year and the price for 15%, at the case's exit or another."""
    case = case if multiple is None else replace(case, exit=multiple)
    eps = simulate(case)[2031]["owner"]
    return eps, irr(eps, case.exit), pv(eps, case.exit)


def sensitivities():
    base, bull = CASES["Base"], CASES["Bull"]
    yield "Base", base
    yield "New sales earn today's average", replace(base, new_margin=AVERAGE)
    yield "New sales earn the recent margin", replace(base, new_margin=RECENT)
    yield "AI losses 20 higher from 2027", replace(base, ai=(80,) * 5)
    yield "AI losses fall to zero by 2031", replace(base, ai=bull.ai)
    yield "Spending stays at 260", replace(base, spend=(260,) * 5)
    yield "Spending cut 20% a year from 2029", replace(base, spend=OLD_BEAR.spend)
    yield "Equipment life 5 years", replace(base, life=5)
    yield "Bull with AI losses flat at 60", replace(bull, ai=base.ai)
    yield "Bull with halfway margins", replace(bull, new_margin=base.new_margin)


def stresses():
    """One more problem on top of Bear, at Bear's exit; none of these is a case."""
    bear = CASES["Bear"]
    yield "Old Bear (December 23)", OLD_BEAR
    yield "AI agents take ads on top of the downturn", replace(
        bear, ads=(14, 9, -6.7, 9 * 1.50, 9 * 1.29))
    yield "Spending cut 20%, as at the US four", replace(bear, spend=(260, 230, 184, 184, 202.4))
    yield "Margins stay 5% lower for good", replace(bear, cut=BEAR_CUT)


def main():
    multiple = (PRICE * FX - STAKES) / FY26_EPS
    print(f"FY26: sales {SALES:.1f}, core {FY26_CORE:.1f} ({FY26_CORE / SALES:.1%}), AI "
          f"{FY26_AI:.1f}, D&A {FY26_DA:.1f}, OI {FY26_OI:.1f}, EPS {FY26_EPS:.2f}; stakes "
          f"{STAKES:.1f}; core multiple {multiple:.1f}x\nmargin: average {AVERAGE:.1%}, recent "
          f"{RECENT:.1%}, halfway {(AVERAGE + RECENT) / 2:.1%}\n")
    for name, case in CASES.items():
        rows = simulate(case)
        print(f"**{name}**\n\n| | " + " | ".join(map(str, YEARS)) + " |\n|---|" + "---:|" * 5)
        for key in rows[2031]:
            print(f"| {key} | " + " | ".join(f"{rows[y][key]:.2f}" for y in YEARS) + " |")
        end = rows[2031]
        invested = sum(case.spend) - sum(rows[y]["da"] for y in YEARS)
        print(f"\nsales CAGR {(end['sales'] / SALES) ** 0.2 - 1:.1%}; margin "
              f"{end['oi'] / end['sales']:.1%} from {FY26_OI / SALES:.1%}; return on new "
              f"investment {(end['oi'] - FY26_OI) * (1 - TAX) / invested:.1%}; 2031 EPS growth "
              f"{end['owner'] / rows[2030]['owner'] - 1:.1%}; EPS US${end['owner'] / FX:.2f}; "
              f"FCF after SBC / earnings {end['fcf_sbc'] / end['net']:.0%}")
        for m in (10.5, 12, 15, 20):
            eps, rate, price = outcome(case, m)
            note = " (used)" if m == case.exit else ""
            print(f"{m}x{note}: EPS US${eps / FX:.2f}, {rate:.1%}, 15% price {price:.0f}")
        print()
    for label, case in sensitivities():
        print(f"| {label} | " + " | ".join(
            f"{outcome(case, m)[1]:.1%}" for m in (TODAY, STRONG_MOAT)) + " |")
    print("\nAt the December 21 and 22 closes, own exits; stress tests on top of Bear\n")
    for label, case in (*CASES.items(), *stresses()):
        eps = outcome(case)[0]
        rates = " / ".join(f"{irr(eps, case.exit, p):.1%}" for p in (PRICE, LATEST))
        print(f"| {label} | {case.exit}x | {eps / FX:.2f} | {rates} |")


if __name__ == "__main__":
    main()
