"""Offline GOOGL December 2026 research model. Run uv run python scripts/googl_dec2026.py.

US$ billions and billion diluted shares, calendar years. Sources, labels and reasoning:
companies/phase_research/Group-1-Hyperscalers/GOOGL-Phases-1-4-Dec22-2026.md.
Same rules as msft_dec2026.py and meta_dec2026_r2.py: Base cash costs keep their share of
sales, depreciation follows spending, shortfalls are borrowed, and the exit is a fixed 22x
with a flat dividend and no stakes. No live company, price or portfolio reads.
"""

from dataclasses import dataclass, replace

YEARS = tuple(range(2027, 2032))
PRICE = 290.16  # Dec 21, 2026 Tiingo close on the hosted terminal
DPS = 0.88
MULTIPLE = 22
TTM_OWNER = 10.823111
STAKES = 218.553  # marketable plus measurement-alternative equity at Sep 30, before tax

# FY26: nine months filed plus Q4'25 filed x the Nov 22 report's Q4 growth.
SERVICES = {
    "search": 187.020 + 63.073 * 1.10,
    "youtube": 32.145 + 11.383 * 1.09,
    "network": 21.729 + 7.828 * 1.01,
    "subs": 39.585 + 13.578 * 1.11,
}
CLOUD, TPU, OTHER_BETS = 111.8, 11.0, 1.54
FY26_OI = 167.5  # the Nov 22 estimate; nine months filed are 121.042
FY26_DA = 21.955 + 9.5 + 0.920 + 0.374  # Q3 depreciation 8.369 rising into Q4
FINES = 3.1  # Q2 PriceRunner and Q3 DMA, kept as a flat yearly cost
OTHER_BETS_LOSS = 5.946 + 2.047 + OTHER_BETS  # cash costs before its revenue

# Sep 30 property note: in service, accumulated depreciation, not yet in service.
IN_SERVICE, ACCUMULATED, PENDING = 341.100, 113.543, 145.270
SERVER_SHARE = 0.60  # "approximately 60%" of technical infrastructure
LEGACY_SERVERS = 282.842 * SERVER_SHARE
LEGACY_RUN = 8.369 * 4
AMORT = dict(zip(YEARS, (1.310, 1.148, 1.100, 1.056, 1.056), strict=True))
Q4_SPEND = 200 - 131.953  # 2026 guide midpoint less nine months
Q4_CASH = 45.0  # operating cash, estimate; Q3 filed 42.290

TAX = 0.17  # nine months excluding equity marks taxed at 21%
LIQUID, DEBT = 174.714, 126.118
FLOOR = 40.0  # the MSFT model's cash floor
CASH_YIELD, OLD_COST, NEW_COST = 0.0405, 0.0435, 0.0555
SHARES, NET_ISSUE, PREFERRED_SHARES, PREFERRED = 12.368, 0.042, 0.05375, 1.203
INVESTMENTS = 21.9  # funding commitments, all assumed paid in 2027

# Old notes repaid by the start of each year, 2027 to 2031 [filed, FY25 10-K, note 6].
MATURED = (0, 1.0, 3.7, 5.5, 11.0)


@dataclass(frozen=True)
class Case:
    search: tuple
    cloud: tuple  # growth excluding TPU systems
    tpu: tuple  # sales
    spend: tuple
    margin: tuple  # points against the FY26 cash margin
    tpu_margin: float = 0.30
    server_share: float = SERVER_SHARE
    life: float = 6
    equity_share: float = 0
    new_margin: float | None = None  # cash margin on core sales above FY26, replacing margin
    new_cost: float = NEW_COST  # above NEW_COST it also applies to old notes as they fall due


CASES = {
    "Bear": Case((6, 5, 4.5, 4, 4), (45, 20, 12, 8, 6), (55, 55, 52, 50, 50),
                 (300, 300, 270, 243, 218.7), (-2,) * 5, 0.26),
    "Base": Case((9, 9, 8, 8, 8), (55, 30, 22, 17, 14), (81, 93.2, 102.5, 112.7, 124),
                 (300,) * 5, (0,) * 5),
    "Bull": Case((11, 11, 10.5, 10, 10), (60, 38, 28, 22, 18), (90, 108, 124, 137, 150),
                 (300, 330, 350, 360, 360), (1.6, 3.2, 4.8, 6.4, 8)),
}


def overlap(year, start, life):
    return max(0, min(year + 1, start + life) - max(year, start)) / life


def depreciation(case, year):
    """Two legacy server cohorts keep Q3's run rate and book value, then roll off."""
    other_gross = IN_SERVICE - LEGACY_SERVERS
    remaining = 1 - ACCUMULATED / IN_SERVICE
    server_run = LEGACY_SERVERS / case.life
    other_run = LEGACY_RUN - server_run if server_run < LEGACY_RUN else 0
    left = 2 * LEGACY_SERVERS * remaining / server_run - case.life
    charge = sum(server_run / 2 * max(0, min(1, 2026.75 + n - year)) for n in (left, case.life))
    charge += other_run * max(0, min(1, 2026.75 + other_gross * remaining / other_run - year))
    # Servers start the January after purchase, buildings a year later (as for META).
    for i, cost in enumerate((PENDING + Q4_SPEND, *case.spend)):
        start = 2027 + i
        charge += cost * case.server_share * overlap(year, start, case.life)
        charge += cost * (1 - case.server_share) * overlap(year, start + 1, 25)
    return charge


def cash_margin():
    """FY26 margin before depreciation, without fines, Other Bets or TPU systems."""
    sales = sum(SERVICES.values()) + CLOUD - TPU
    profit = FY26_OI + FY26_DA + FINES + (OTHER_BETS_LOSS - OTHER_BETS) - TPU * 0.30
    return profit / sales


def simulate(case):
    lines, cloud = dict(SERVICES), CLOUD - TPU
    cash, debt, shares, sbc = LIQUID, DEBT, SHARES, 31.5
    base_sales = sum(SERVICES.values()) + CLOUD + OTHER_BETS
    rows, margin = {}, cash_margin()
    cash += Q4_CASH - Q4_SPEND - 5.5 - 3.0  # less Q3-sized stock-tax and dividend payments
    for i, year in enumerate(YEARS):
        for name, rate in (("search", case.search[i]), ("youtube", case.search[i] + .5),
                           ("network", -1), ("subs", case.search[i] + 1)):
            lines[name] *= 1 + rate / 100
        cloud *= 1 + case.cloud[i] / 100
        core = sum(lines.values()) + cloud
        sales = core + case.tpu[i] + OTHER_BETS
        core_cash = core * (margin + case.margin[i] / 100)
        if case.new_margin is not None:
            core_start = sum(SERVICES.values()) + CLOUD - TPU
            core_cash = core_start * margin + (core - core_start) * case.new_margin
        ebitda = (core_cash + case.tpu[i] * case.tpu_margin
                  + OTHER_BETS - OTHER_BETS_LOSS - FINES)
        da = depreciation(case, year)
        oi = ebitda - da - AMORT[year]
        interest = OLD_COST * DEBT + case.new_cost * (debt - DEBT) - CASH_YIELD * cash
        if case.new_cost != NEW_COST:
            interest += (case.new_cost - OLD_COST) * MATURED[i]
        net = (oi - interest) * (1 - TAX)
        preferred = PREFERRED * (4.5 / 12 if year == 2029 else year < 2029)
        shares += NET_ISSUE
        if year in (2029, 2030):
            shares += PREFERRED_SHARES * (7.5 / 12 if year == 2029 else 4.5 / 12)
        sbc *= 1.12
        fcf = net + da + AMORT[year] + sbc - case.spend[i]
        before = (cash + fcf - 0.75 * sbc - DPS * shares - preferred
                  - (INVESTMENTS if year == 2027 else 0))
        gap = max(0, FLOOR - before)
        shares += gap * case.equity_share / PRICE
        debt += gap * (1 - case.equity_share)
        cash = before + gap
        rows[year] = dict(services=sum(lines.values()), cloud=cloud, tpu=case.tpu[i],
                          sales=sales, ebitda=ebitda, da=da + AMORT[year], oi=oi,
                          interest=interest, net=net, spend=case.spend[i], fcf=fcf,
                          fcf_sbc=fcf - sbc, cash=cash, debt=debt, shares=shares,
                          owner=(net - preferred) / shares,
                          growth=(sales / base_sales - 1) * 100)
        base_sales = sales
    return rows


def pv(eps, multiple=MULTIPLE, rate=0.15, stake=0.0):
    return (sum(DPS / (1 + rate) ** t for t in range(1, 6))
            + (multiple * eps + stake) / (1 + rate) ** 5)


def irr(eps, multiple=MULTIPLE, price=PRICE, stake=0.0):
    lo, hi = -0.9, 2.0
    for _ in range(70):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if pv(eps, multiple, mid, stake) > price else (lo, mid)
    return (lo + hi) / 2


def sensitivities():
    base = CASES["Base"]
    yield "Base", base
    yield "Operating margin held at 32%", None
    yield "Servers 65% of spending", replace(base, server_share=0.65)
    yield "Server life 5.5 years (META)", replace(base, life=5.5)
    yield "45% of shortfalls funded with stock", replace(base, equity_share=0.45)
    yield "Nov 22 spending, $320-360B a year", replace(base, spend=(340, 360, 350, 335, 320))
    yield "Spending at the Q4 run rate, $272B", replace(base, spend=(272,) * 5)
    yield "Cash margin +4 points by 2031", replace(base, margin=(0.8, 1.6, 2.4, 3.2, 4))
    yield "Cash margin -2 points", replace(base, margin=(-2,) * 5)
    yield "Bear search growth", replace(base, search=CASES["Bear"].search)
    yield "Bear cloud and TPU, Base spending", replace(
        base, cloud=CASES["Bear"].cloud, tpu=CASES["Bear"].tpu)


def main():
    print(f"FY26 cash margin before TPU, Other Bets and fines: {cash_margin():.1%}\n")
    for name, case in CASES.items():
        rows = simulate(case)
        print(f"**{name}**\n\n| | " + " | ".join(map(str, YEARS)) + " |\n|---|" + "---:|" * 5)
        for key in rows[2031]:
            print(f"| {key} | " + " | ".join(f"{rows[y][key]:.2f}" for y in YEARS) + " |")
        for label, top in (("cash margin %", "ebitda"), ("operating margin %", "oi"),
                           ("D&A / sales %", "da")):
            print(f"| {label} | " + " | ".join(
                f"{100 * rows[y][top] / rows[y]['sales']:.1f}" for y in YEARS) + " |")
        end = rows[2031]
        eps, stake = end["owner"], STAKES / end["shares"]
        new_sales = end["sales"] - end["tpu"] - (sum(SERVICES.values()) + CLOUD - TPU + OTHER_BETS)
        start = FY26_OI + FY26_DA + FINES
        gain = (end["ebitda"] + FINES - start) / (end["sales"] - sum(SERVICES.values()) - CLOUD
                                                  - OTHER_BETS)
        total = sum(case.spend)
        print(f"\nspend {total:.0f}, per new $ of sales excluding TPU {total / new_sales:.2f}, "
              f"cash margin on new sales {gain:.1%}, after-tax profit gain / spend "
              f"{(end['oi'] - FY26_OI) * (1 - TAX) / total:.1%}")
        print(" / ".join(f"{m}x {irr(eps, m):.2%}" for m in (20, 22, 25)),
              f"| 15% price {pv(eps):.2f} | with stakes {irr(eps, stake=stake):.2%},"
              f" {pv(eps, stake=stake):.2f}\n")
    for label, case in sensitivities():
        if case is None:
            end = simulate(CASES["Base"])[2031]
            eps = ((0.32 * end["sales"] - end["interest"]) * (1 - TAX)) / end["shares"]
        else:
            eps = simulate(case)[2031]["owner"]
        print(f"| {label} | {eps:.2f} | {irr(eps):.1%} | {pv(eps):.0f} |")


if __name__ == "__main__":
    main()
