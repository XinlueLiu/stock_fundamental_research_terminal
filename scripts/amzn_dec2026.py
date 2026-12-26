"""Offline AMZN December 2026 research model. Run uv run python scripts/amzn_dec2026.py.

US$ billions and billion diluted shares, calendar years. Sources, labels and reasoning:
companies/phase_research/Group-1-Hyperscalers/AMZN-Phases-1-4-Dec23-2026.md.
Same rules as googl_dec2026.py, msft_dec2026.py and meta_dec2026_r2.py: Base cash costs keep
their share of sales, depreciation follows spending, shortfalls are borrowed and stakes are
left out. Amazon files depreciation by segment, so AWS, ads and stores each keep their own
margin. No live company, price or portfolio reads.
"""

from dataclasses import dataclass, replace

YEARS = tuple(range(2027, 2032))
PRICE = 269.62  # Dec 21, 2026 Tiingo close on the hosted terminal
TTM_OWNER = 7.409247605596288  # terminal owner EPS, four quarters to 2026Q3; in no case

# FY26: nine months filed plus the Q4 guide midpoints (sales 243.5, operating income 31.0).
SALES = 584.069 + 243.5
AWS = 125.803 + 35.579 * 1.39  # Q4 at Q3's growth
ADS = 56.689 + 21.317 * 1.18  # "high teens" guide
STORES = SALES - AWS - ADS
FY26_OI = 79.389 - 0.690 - 0.640 + 31.0  # less energy marks and the Q2 tariff refund
Q4_DA = 16.6  # Q3 filed 15.142, up 1.4 in the quarter
FY26_DA = 41.845 + Q4_DA
AWS_CASH = 48.555 - 0.690 + 24.583 + 0.585 * 35.579 * 1.39  # Q4 at Q3's 58.5% margin
AWS_MARGIN = AWS_CASH / AWS
ADS_MARGIN = 0.50  # estimate; Amazon does not disclose it
STORES_MARGIN = (FY26_OI + FY26_DA - AWS_CASH - ADS * ADS_MARGIN) / STORES

# Property: Dec 31, 2025 note rolled forward to Sep 30. The 10-Q does not split it, so
# assets not yet in service are an estimate; net property and the Q3 charge are filed.
NET_PPE, PENDING = 508.862, 150.0
PLACED = 71.745 + 196.910 - PENDING
LEGACY_GROSS = 534.098 - 71.745 + PLACED
LEGACY_RUN = 15.142 * 4
Q4_SPEND = 220 - 172.187
# (share of spending, life): the mix of 2025 gross additions, lives from the FY25 10-K.
MIX = {"servers": (0.55, 5.5), "heavy": (0.12, 12), "other": (0.08, 7), "buildings": (0.25, 35)}
LEGACY_SERVERS = 172.492 + PLACED * MIX["servers"][0]

TAX = 0.23  # Q3, the only 2026 quarter without large investment marks
LIQUID, DEBT = 114.226, 173.125 + 6.827
FLOOR = 40.0
CASH_YIELD, OLD_COST, NEW_COST = 0.0405, 0.042, 0.0555
SHARES, DILUTION, GLOBALSTAR = 10.95, 0.008, 0.003
SBC, SBC_GROWTH = 20.5, 0.06
INVESTMENTS = 15.0 + 4.4  # undrawn Anthropic facility; Globalstar's 40% cash limit

# Old debt repaid by the start of each year, 2027 to 2031: the filed September schedule of
# principal and interest less about $7.5B a year of interest [est].
MATURED = (0, 9.0, 21.0, 53.0, 58.0)


@dataclass(frozen=True)
class Case:
    aws: tuple  # growth, %
    ads: tuple
    stores: tuple
    spend: tuple
    cost: float = 1.0  # every line's cash margin times this
    aws_step: float = 0.0  # points a year
    stores_step: float = 0.0
    server_share: float = MIX["servers"][0]
    life: float = MIX["servers"][1]
    tax: float = TAX
    ads_mix: bool = True
    # Cash margins on sales above FY26. They replace that line's cost and step inputs.
    aws_new: float | None = None
    stores_new: float | None = None
    robots: float = 0.0  # extra stores margin by 2031, points, phased in evenly
    aws_loss: float = 0.0  # yearly AWS sales lost from 2028
    aws_squeeze: tuple = (0,) * 5  # share of the AWS cash margin lost in a slump
    retail_squeeze: tuple = (0,) * 5  # points of store and ad sales lost in a slump
    new_cost: float = NEW_COST  # above NEW_COST it also applies to old debt as it falls due


CASES = {
    "Bear": Case((30, 18, 12, 8, 6), (13, 10, 8, 7, 6), (7, 6, 5.5, 5, 5),
                 (300, 300, 270, 243, 218.7), cost=0.95),
    "Base": Case((36, 30, 23, 18, 15), (17, 15, 13, 12, 11), (9, 8.5, 8, 7.5, 7), (300,) * 5),
    "Bull": Case((42, 38, 28, 22, 18), (19, 17, 15, 14, 13), (10, 9.5, 9, 8.5, 8),
                 (300, 330, 350, 360, 360), aws_step=1.5, stores_step=0.4),
}


def overlap(year, start, life):
    return max(0, min(year + 1, start + life) - max(year, start)) / life


def depreciation(case, year):
    """Two legacy server cohorts keep Q3's run rate and book value, then roll off."""
    remaining = (NET_PPE - PENDING) / LEGACY_GROSS
    server_run = LEGACY_SERVERS / case.life
    other_run = LEGACY_RUN - server_run
    left = 2 * LEGACY_SERVERS * remaining / server_run - case.life
    charge = sum(server_run / 2 * max(0, min(1, 2026.75 + n - year)) for n in (left, case.life))
    other_left = (LEGACY_GROSS - LEGACY_SERVERS) * remaining / other_run
    charge += other_run * max(0, min(1, 2026.75 + other_left - year))
    # Equipment starts the January after purchase, buildings a year later (as for GOOGL).
    rest = (1 - case.server_share) / (1 - MIX["servers"][0])
    for i, cost in enumerate((PENDING + Q4_SPEND, *case.spend)):
        start = 2027 + i
        charge += cost * case.server_share * overlap(year, start, case.life)
        for name in ("heavy", "other", "buildings"):
            share, life = MIX[name]
            charge += cost * share * rest * overlap(year, start + (name == "buildings"), life)
    return charge


def simulate(case):
    aws, ads, stores = AWS, ADS, STORES
    # Q4: operating cash (estimate; Q4 2025 filed 54.5) less spending, plus the Dec 4 notes.
    cash, debt = LIQUID + 57.0 - Q4_SPEND + 13.0 - 1.385, DEBT + 13.0
    shares, sbc, previous, rows = SHARES, SBC, SALES, {}
    for i, year in enumerate(YEARS):
        aws *= 1 + case.aws[i] / 100
        ads *= 1 + case.ads[i] / 100
        stores *= 1 + case.stores[i] / 100
        aws_sales = aws - (case.aws_loss if i else 0)
        sales = aws_sales + ads + stores
        step = i + 1
        aws_cash = aws_sales * (AWS_MARGIN * case.cost + case.aws_step * step / 100)
        if case.aws_new is not None:
            aws_cash = AWS_CASH + (aws_sales - AWS) * case.aws_new
        retail = (ads * ADS_MARGIN + stores * STORES_MARGIN) if case.ads_mix else (
            (ads + stores) * (ADS * ADS_MARGIN + STORES * STORES_MARGIN) / (ADS + STORES))
        ebitda = aws_cash + retail * case.cost + stores * case.stores_step * step / 100
        if case.stores_new is not None:
            ebitda += (stores - STORES) * (case.stores_new - STORES_MARGIN)
        ebitda += stores * case.robots * step / 500
        lost = aws_cash * case.aws_squeeze[i]
        aws_cash -= lost
        ebitda -= lost + (ads + stores) * case.retail_squeeze[i] / 100
        da = depreciation(case, year)
        oi = ebitda - da
        interest = OLD_COST * DEBT + case.new_cost * (debt - DEBT) - CASH_YIELD * cash
        if case.new_cost != NEW_COST:
            interest += (case.new_cost - OLD_COST) * MATURED[i]
        net = (oi - interest) * (1 - case.tax)
        shares *= 1 + DILUTION + (GLOBALSTAR if i == 0 else 0)
        sbc *= 1 + SBC_GROWTH
        fcf = net + da + sbc - case.spend[i]
        before = cash + fcf - (INVESTMENTS if i == 0 else 0)
        gap = max(0, FLOOR - before)
        debt, cash = debt + gap, before + gap
        rows[year] = dict(aws=aws_sales, ads=ads, stores=stores, sales=sales, aws_cash=aws_cash,
                          ebitda=ebitda, da=da, oi=oi, interest=interest, net=net,
                          spend=case.spend[i], fcf=fcf, fcf_sbc=fcf - sbc, cash=cash,
                          debt=debt, shares=shares, owner=net / shares,
                          growth=(sales / previous - 1) * 100)
        previous = sales
    return rows


def pv(eps, multiple=25, rate=0.15):
    return multiple * eps / (1 + rate) ** 5


def irr(eps, multiple=25, price=None):
    return (multiple * eps / (price or PRICE)) ** 0.2 - 1


def sensitivities():
    base = CASES["Base"]
    yield "Base", base
    yield "AWS margin +1 point a year", replace(base, aws_step=1)
    yield "AWS margin -1 point a year", replace(base, aws_step=-1)
    yield "Dec 12 AWS growth, 36/36/25/20/17%", replace(base, aws=(36, 36, 25, 20, 17))
    yield "Stores margin +0.4 points a year (Dec 12)", replace(base, stores_step=0.4)
    yield "Dec 12 spending, $304B falling to $260B", replace(base, spend=(304, 304, 290, 275, 260))
    yield "Ads add no margin mix", replace(base, ads_mix=False)
    yield "Tax 21%", replace(base, tax=0.21)
    yield "Servers 65% of spending", replace(base, server_share=0.65)
    yield "Server life 5 years", replace(base, life=5)
    yield "Bear AWS growth, Base spending", replace(base, aws=CASES["Bear"].aws)


def main():
    print(f"FY26: sales {SALES:.1f}, AWS {AWS:.1f}, ads {ADS:.1f}, stores {STORES:.1f}, "
          f"OI {FY26_OI:.1f}, D&A {FY26_DA:.1f}\ncash margins: AWS {AWS_MARGIN:.1%}, "
          f"stores {STORES_MARGIN:.1%}, group {(FY26_OI + FY26_DA) / SALES:.1%}\n")
    for name, case in CASES.items():
        rows = simulate(case)
        print(f"**{name}**\n\n| | " + " | ".join(map(str, YEARS)) + " |\n|---|" + "---:|" * 5)
        for key in rows[2031]:
            print(f"| {key} | " + " | ".join(f"{rows[y][key]:.2f}" for y in YEARS) + " |")
        for label, top in (("cash margin %", "ebitda"), ("operating margin %", "oi"),
                           ("D&A / sales %", "da")):
            print(f"| {label} | " + " | ".join(
                f"{100 * rows[y][top] / rows[y]['sales']:.1f}" for y in YEARS) + " |")
        end, total = rows[2031], sum(case.spend)
        new_aws = end["aws_cash"] - AWS_CASH
        print(f"\nspend {total:.0f}; per new $ of sales {total / (end['sales'] - SALES):.2f}; "
              f"cash margin on new sales "
              f"{(end['ebitda'] - FY26_OI - FY26_DA) / (end['sales'] - SALES):.1%}, on new AWS "
              f"{new_aws / (end['aws'] - AWS):.1%}; after-tax profit gain / spend "
              f"{(end['oi'] - FY26_OI) * (1 - case.tax) / total:.1%}; 2031 EPS growth "
              f"{end['owner'] / rows[2030]['owner'] - 1:.1%}; FCF after SBC / earnings "
              f"{end['fcf_sbc'] / end['net']:.0%}")
        print(" / ".join(f"{m}x {irr(end['owner'], m):.1%} (15% price {pv(end['owner'], m):.0f})"
                         for m in (20, 22, 25)) + "\n")
    for label, case in sensitivities():
        eps = simulate(case)[2031]["owner"]
        print(f"| {label} | {eps:.2f} | {irr(eps, 22):.1%} | {irr(eps):.1%} | {pv(eps):.0f} |")


if __name__ == "__main__":
    main()
