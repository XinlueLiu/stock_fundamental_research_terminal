"""VMC Bear, Base and Bull, rebuilt line by line, December 24, 2026.

Run uv run python scripts/vmc_dec2026.py. Sources and reasoning:
companies/phase_research/Group-4-Physical-Infrastructure/VMC-Phases-1-4-Dec24-2026.md.
US$ millions and US$ per share, calendar years. [filed] = 10-K, 10-Q or results release;
[mgmt] = said by management; [est] = assumption. Owner profit is adjusted profit (stock pay is
already a cost in it), plus the amortization of bought customer lists, less a normal year of the
charges adjusted profit leaves out. Bought mining rights stay a cost, like depletion.

Bear (decision 298): one recession from 2028, about half of 2008-11, shared by MLM, VMC, ROAD, WM
and GFL. Tons -6, -11.5, +2.5, +2.5%; price +3, +2.5, +1, +3%. Filed like for like:
- 2008-11, MLM: tons -11.6, -23.0, +5.3, -3.5%; price +6.9, +2.1, -3.4, +2.7%.
- 2002-04, MLM: tons -2.6, +4.5, +1.2%; price +2.4, +1.3, +3.2%. Vulcan's tons -8% in 2002, +7% in
  2003. 2022-24: MLM's tons -8% and Vulcan's -7% over two years, with prices still rising.
- Recovery: MLM's tons averaged +2.3% a year in 2010-13, +2.8% in 2003-04 and +4% in 2021.
"""

from dataclasses import dataclass, replace

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 276.44, 278.44  # Dec 18 and Dec 22, 2026 closes, stockanalysis.com
YEARS = range(2027, 2032)

# 2026: nine months filed, then Q4 [est]
TONS_9M, UNIT_9M, PRICE_9M = 172.6, 11.68, 22.87
TONS_Q4, UNIT_Q4, PRICE_Q4 = 56.0, 11.40, 22.80  # Q4 2025: 55.1M tons, $10.71 [filed, calc]
STONE_9M = 2015.8  # cash gross profit
ASPHALT, CONCRETE = (160.2, 52.0), (38.3, 11.0)  # concrete was 11.8 in Q3, after the sale
OVERHEAD = (414.1, 139.0)
OTHER = (7.6, 2.0)  # depreciation inside overhead and small items: what makes 1,807.8 [filed]
DEPRECIATION = (529.0, 181.0)  # $710M guide [mgmt]
INTEREST_Q4, TAX_Q4 = 55.0, 0.222  # $215M and 22% guides [mgmt]
ADJUSTED_9M, SHARES_9M, SHARES_Q4 = 6.76, 130.3, 128.9
LISTS = 10.0  # customer lists, noncompetes and names in the $58M of amortization [est]
AMORTIZATION = 58.0  # 2026, before this year's deals [filed]
SHARES, START_SHARES = 129.9, 128.5  # 2026 average; end of 2026 with dilution [est]
DEBT, NOTE = 4700.0, 150.0  # 4,681 at Sep 30; concrete buyer's note due December 2027 [filed]
ASPHALT_SALES, CONCRETE_SALES = 1230.0, 370.0  # 9M asphalt $927M; Q3 concrete $92.4M
OTHER_SALES = -350.0  # mainly intersegment elimination, net of other revenues [est]
FREIGHT_PER_TON = 4.45  # $1,008.3M external freight / 226.8M 2025 tons [calc]

RATE = 0.049  # net interest on opening debt; notes average 4.97% [filed]
TAX = 0.225
PAYOUT = 0.25  # $2.08 in 2026
DEALS, DEAL_MULTIPLE = 300.0, 12.0  # 2026: $291M [filed]; acquired EBITDA not filed
DEAL_WEAR = 0.04  # yearly depreciation on the price paid [est]
# Debt due [filed], and extra points when it is replaced: in 2027 at today's 5.5% (MLM's August
# 2026 notes cost 5.0-5.8%), from 2028 at 6.5%, 1.0 point more: the rise in average Baa yields
# from 2007 to 2008 (6.5 to 7.5%, Moody's through FRED). Costs now 4.00, 5.17 and 3.94% [filed].
DUE = {2027: (400, 1.5), 2029: (500, 1.33), 2030: (750, 2.56)}
COVENANT = 3.50  # total debt / EBITDA; 4.00x for four quarters after a $75M deal [filed]
FIXED = 0.25  # share of cash cost that does not move with tons: MLM 2009 [calc]

# Filed record: tons, price, aggregates gross profit and depreciation, adjusted EBITDA (None = not
# found), depreciation, operating cash, capital spending, net profit, adjusted EPS
RECORD = {
    2008: (204.3, 9.98, 658, 311, 887, 389.1, 435.2, 353.2, 0.9, None),
    2009: (150.9, 10.30, 393, 312, 548, 394.6, 453.0, 109.7, 30.3, None),
    2010: (147.6, 10.13, 320, 293, 371, 382.1, 202.7, 86.3, -96.5, None),
    2011: (143.0, 10.25, 306, 267, 352, 361.7, 169.0, 98.9, -70.8, None),
    2012: (141.0, 10.44, 352, 241, 411, 332.0, 238.5, 93.4, -52.6, None),
    2013: (145.9, 10.80, 413.3, 224.8, 468.3, 307.1, 356.5, 275.4, 24.4, None),
    2014: (162.4, 11.05, 544.1, 227.0, 599.7, 279.5, 261.0, 224.9, 204.9, None),
    2015: (178.3, 11.85, 755.7, 228.5, 834.9, 274.8, 519.5, 289.3, 221.2, 2.16),
    2016: (181.4, 12.65, 873.1, 236.5, 966.0, 284.9, 644.6, 350.1, 419.5, 2.86),
    2017: (183.2, 13.06, 854.5, 245.2, 981.9, 306.0, 644.7, 459.6, 601.2, 3.04),
    2018: (201.4, 13.25, 991.9, 281.6, 1131.7, 346.2, 832.8, 469.1, 515.8, 4.05),
    2019: (215.5, 13.99, 1146.6, 305.0, 1270.0, 374.6, 984.1, 384.1, 617.7, 4.70),
    2020: (208.3, 14.44, 1159.2, 321.1, 1323.5, 396.8, 1070.4, 362.2, 584.5, 4.68),
    2021: (222.9, 14.87, 1295.7, 360.4, 1451.3, 463.0, 1011.9, 451.3, 670.8, 5.04),
    2022: (236.3, 16.40, 1408.5, 441.1, 1625.6, 587.5, 1148.2, 612.6, 575.6, 5.11),
    2023: (234.6, 19.02, 1736.8, 482.3, 2011.3, 617.0, 1536.8, 872.6, 933.2, 7.00),
    2024: (219.9, 21.08, 1816.7, 515.7, 2057.2, 632.2, 1409.6, 603.5, 911.9, 7.53),
    2025: (226.8, 21.98, 1964.8, 603.5, 2323.6, 748.5, 1813.0, 677.7, 1076.7, 8.00),
}
# Left out of adjusted profit, before tax [filed]: (costs, gains). Old chemicals business included,
# grossed up from after-tax at 25% before 2023. 2026 is nine months.
LEFT_OUT = {
    2016: (17.0 + 10.5 + 0.3 + 3.9, 16.2 + 11.0),
    2017: (4.3 + 18.1 + 3.1 + 6.7 + 1.9, 10.5 + 10.4),
    2018: (18.5 + 5.2 + 6.2 + 2.7, 2.9 + 2.3),
    2019: (10.8 + 3.0 + 1.7 + 6.5 + 6.4, 13.4),
    2020: (6.9 + 7.3 + 10.2 + 22.7 + 1.3 + 4.7, 0),
    2021: (1.5 + 34.4 + 13.4 + 12.1 + 4.6 + 15.0 + 4.4, 114.7),
    2022: (3.1 + 10.6 + 67.8 + 7.2 + 24.8, 6.1),
    2023: (14.7 + 28.3 + 7.9 + 2.1, 67.1),
    2024: (10.2 + 86.6 + 17.7 + 16.3, 36.7),
    2025: (6.1 + 0.6 + 2.0, 42.4),
    2026: (1.3 + 13.7 + 8.8 + 1.2 + 8.6, 0),
}
# Median weekly close by year (Yahoo Finance), for the multiple history
CLOSES = {
    2015: 90.4, 2016: 114.4, 2017: 122.6, 2018: 114.5, 2019: 136.8, 2020: 126.0, 2021: 177.6,
    2022: 172.2, 2023: 207.3, 2024: 256.1, 2025: 274.9, 2026: 283.6,
}  # fmt: skip
EV_CLOSES = {2008: 67.5, 2009: 48.0, 2010: 45.1, 2011: 37.9, 2012: 43.1, 2013: 52.8, 2014: 63.8}
NET_DEBT = {2008: 3538, 2009: 2716, 2010: 2671, 2011: 2660, 2012: 2402, 2013: 2329, 2014: 1844}
DILUTED = {
    2008: 111.0, 2009: 119.4, 2010: 128.1, 2011: 129.4, 2012: 129.7, 2013: 131.5, 2014: 133.0,
}  # fmt: skip


@dataclass(frozen=True)
class Case:
    volume: tuple  # aggregates tons without deals, %
    price: tuple  # %
    cost: tuple  # cash cost inflation at steady volume, %
    asphalt: tuple  # asphalt cash gross profit
    concrete: tuple  # remaining concrete cash gross profit
    overhead: tuple  # %
    depreciation: tuple  # without deals
    left_out: float  # net charges left out of adjusted profit, % of it
    conversion: float  # cash after capital spending, % of owner profit
    exit: float
    deals: float = DEALS
    note: float = NOTE
    leverage: float = 2.0  # debt / EBITDA; target 2.0-2.5 [mgmt]; 1.9-2.9 at each year end 2016-25
    new_debt: bool = True
    dearer: bool = False  # loans falling due cost more


CASES = {
    "Bear": Case(
        volume=(-2, -6, -11.5, 2.5, 2.5),
        price=(3.5, 3, 2.5, 1, 3),
        cost=(4, 3, 1.5, 2, 3),
        # asphalt and concrete lose half of what they lose in a full repeat
        asphalt=(212.5, 204.5, 181.5, 171, 181),
        concrete=(43, 41.5, 37.5, 36, 39.5),
        overhead=(4.5, 2, 2, 2, 2),
        depreciation=(735, 745, 755, 765, 770),  # up 1% a year as at MLM; it rose in 2020 and 2024
        left_out=5,
        conversion=100,  # spending fell below depreciation in 2008-13, 2020 and 2024
        exit=18,
        leverage=2.5,
        dearer=True,
    ),
    "Base": Case(
        volume=(0, 1, 1, 1, 1),
        price=(5.5, 5, 5, 5, 5),
        cost=(4, 4, 4, 4, 4),
        asphalt=(220, 229, 238, 247, 257),
        concrete=(46, 48, 50, 52, 54),
        overhead=(4.5,) * 5,
        depreciation=(740, 772, 805, 840, 876),
        left_out=3,
        conversion=87,
        exit=22,
    ),
    "Bull": Case(
        volume=(1.5, 2.5, 2.5, 2.5, 2.5),
        price=(6.5, 6.5, 6.5, 6, 6),
        cost=(4, 4, 4, 4, 4),
        asphalt=(224, 238, 253, 269, 285),
        concrete=(48, 51, 54, 57, 61),
        overhead=(4.5,) * 5,
        depreciation=(740, 772, 805, 840, 876),
        left_out=2,
        conversion=92,
        exit=25,
    ),
}
# Stress case, no return: MLM's own 2008-11 volumes in full and, from 2029, its prices
FULL_REPEAT = Case(
    volume=(-2, -12, -23, 5, -3),
    price=(3.5, 3, 2, -3, 3),
    cost=(4, 3, 0, 2, 3),
    asphalt=(205, 180, 125, 95, 105),  # Vulcan's own fell further by 2010
    concrete=(40, 35, 25, 20, 25),
    overhead=(4.5, 0, 0, 0, 0),  # Vulcan cut overhead 24% in 2008-12; none of that taken
    depreciation=(735, 735, 735, 735, 735),  # flat in 2008-10
    left_out=5,
    conversion=100,  # spending fell below depreciation every year 2008-13
    exit=18,
    leverage=2.5,
)
OWN_REPEAT = replace(FULL_REPEAT, volume=(-2, -21, -26, -2, -3))  # Vulcan's own, deeper volumes


def year_2026():
    """Aggregates, EBITDA, adjusted profit and the bridge to owner EPS."""
    tons, stone = TONS_9M + TONS_Q4, STONE_9M + TONS_Q4 * UNIT_Q4
    price = (TONS_9M * PRICE_9M + TONS_Q4 * PRICE_Q4) / tons
    lines = zip(ASPHALT, CONCRETE, OVERHEAD, OTHER, strict=True)
    nine, last = (a + c - o + x for a, c, o, x in lines)
    q4 = TONS_Q4 * UNIT_Q4 + last
    q4_eps = (q4 - DEPRECIATION[1] - INTEREST_Q4) * (1 - TAX_Q4) / SHARES_Q4
    adjusted = ADJUSTED_9M + q4_eps
    lists = LISTS * (1 - TAX_Q4) / SHARES
    left_out = adjusted * CASES["Base"].left_out / 100
    return dict(
        tons=tons, price=price, unit=stone / tons, cost=price - stone / tons, stone=stone,
        ebitda=STONE_9M + nine + q4, q4_ebitda=q4, q4_eps=q4_eps, adjusted=adjusted, lists=lists,
        left_out=left_out, owner=adjusted + lists - left_out,
    )  # fmt: skip


OWNER_2026 = round(year_2026()["owner"], 2)


def dearer(year, debt):
    """Extra interest, as a share of debt, on loans that fell due and were not repaid from cash."""
    due = cost = 0
    for when, (amount, points) in DUE.items():
        part = 1 if when < year else 0.5 if when == year else 0
        due += amount * part
        cost += amount * part * points / 100
    unpaid = max(0, 1 - max(0, DEBT - debt) / due) if due else 0
    return cost * unpaid / debt


def forecast(case, price=PRICE):
    now = year_2026()
    tons, value = now["tons"], now["price"]
    variable, fixed = now["cost"] * (1 - FIXED), tons * now["cost"] * FIXED
    overhead, debt, shares = sum(OVERHEAD), DEBT, START_SHARES
    paid, bought, rows, start = 0.0, 0.0, [], price / OWNER_2026
    for i, year in enumerate(YEARS):
        tons *= 1 + case.volume[i] / 100
        value *= 1 + case.price[i] / 100
        variable, fixed = (v * (1 + case.cost[i] / 100) for v in (variable, fixed))
        unit = value - variable - fixed / tons
        overhead *= 1 + case.overhead[i] / 100
        # Existing bolt-ons face the same market as the core. New deals close midyear.
        bought *= (1 + case.volume[i] / 100) * (1 + case.price[i] / 100)
        ebitda = tons * unit + case.asphalt[i] + case.concrete[i] - overhead + sum(OTHER) + bought
        profit = ebitda - case.depreciation[i] - paid * DEAL_WEAR
        interest = (RATE + (dearer(year, debt) if case.dearer else 0)) * debt
        adjusted = (profit - interest) * (1 - TAX)
        net = adjusted * (1 - case.left_out / 100) + LISTS * (1 - TAX)
        earned = net * case.conversion / 100
        dividend = max(net, 0) * PAYOUT
        cash = earned - dividend + (case.note if year == 2027 else 0)
        # Shrink the deal budget if cash is tight or debt needs to come down.
        debt_due = max(0, debt - case.leverage * ebitda)
        deals = min(case.deals, max(cash - debt_due, 0))
        paid += deals
        deal_profit = deals / DEAL_MULTIPLE / 2
        deal_wear = deals * DEAL_WEAR / 2
        ebitda += deal_profit
        profit += deal_profit - deal_wear
        net += (deal_profit - deal_wear) * (1 - TAX) * (1 - case.left_out / 100)
        cash += (deal_profit - deal_wear) * (1 - TAX) * (case.conversion / 100 - PAYOUT)
        retained = cash - deals
        # Report sales including freight, with freight billed at cost.
        asphalt_sales = ASPHALT_SALES * (case.asphalt[i] / sum(ASPHALT)) ** 0.5
        concrete_sales = CONCRETE_SALES * (case.concrete[i] / (38.3 + 11)) ** 0.5
        sales = tons * (value + FREIGHT_PER_TON + OTHER_SALES / now["tons"])
        sales += asphalt_sales + concrete_sales
        sales += (bought + deal_profit) / 0.35
        bought += 2 * deal_profit
        prior_ebitda = rows[-1]["ebitda"] if rows else now["ebitda"]
        target_debt = min(DEBT / now["ebitda"] * ebitda, case.leverage * ebitda)
        target_debt = min(debt * ebitda / prior_ebitda, target_debt)
        target_debt = min(debt, target_debt) if not case.new_debt else target_debt
        # Cash left after dividends and deals, and debt up to the target, buys shares; when
        # debt must fall by more than the cash left, there are no buybacks.
        spent = max(0, retained + target_debt - debt) if net > 0 else 0.0
        debt += spent - retained
        multiple = start + (case.exit - start) * (i + 1) / 5
        end = shares * (1 - spent / (multiple * net)) if spent else shares
        average, shares = (shares + end) / 2, end
        rows.append(
            dict(
                year=year, sales=sales, tons=tons, price=value, unit=unit, ebitda=ebitda,
                ebitda_margin=ebitda / sales * 100, op=profit, op_margin=profit / sales * 100,
                interest=interest, net=net, spent=spent, debt=debt, leverage=debt / ebitda,
                earned=earned, dividend=dividend, deals=deals, asphalt=case.asphalt[i],
                concrete=case.concrete[i], overhead=overhead, cost=value - unit,
                shares=average, eps=net / average,
            )
        )  # fmt: skip
    return rows


def outcome(end, multiple, price=PRICE, base=None):
    """Yearly return and the price for 15%, dividends paid yearly on evenly growing EPS."""
    if end <= 0:
        return None, None  # A loss has no meaningful P/E exit.
    base = base or OWNER_2026
    growth = (end / base) ** 0.2

    def worth(rate):
        paid = sum(base * growth**y * PAYOUT / (1 + rate) ** y for y in range(1, 6))
        return paid + end * multiple / (1 + rate) ** 5

    low, high = -0.9, 1.0
    for _ in range(80):
        mid = (low + high) / 2
        low, high = (mid, high) if worth(mid) > price else (low, mid)
    return low, worth(0.15)


def result(name, price=PRICE):
    rows = forecast(CASES[name], price)
    return rows, *outcome(rows[-1]["eps"], CASES[name].exit, price)


def fall(profits):
    """Largest fall from an earlier peak, the year of the low, and the last year against it."""
    peaks = [max(profits[: i + 1]) for i in range(len(profits))]
    drops = [p / q - 1 for p, q in zip(profits, peaks, strict=True)]
    low = drops.index(min(drops))
    return drops[low], 2026 + low, profits[-1] / profits[low] - 1


def operating(rows):
    """Operating profit, starting with 2026."""
    return [year_2026()["ebitda"] - sum(DEPRECIATION), *(r["op"] for r in rows)]


def survival():
    """The full 2008-11 repeat against the loan limit. No return."""
    for name, case in (("MLM's volumes", FULL_REPEAT), ("Vulcan's own volumes", OWN_REPEAT)):
        rows = forecast(case)
        print(f"\nStress case, no return: full 2008-11 repeat, {name}")
        for r in rows:
            gap = max(0, r["debt"] - COVENANT * r["ebitda"])
            print(f"  {r['year']} debt / EBITDA {r['leverage']:.2f}x against {COVENANT:.2f}x, "
                  f"short by ${gap:,.0f}M; EBITDA / interest {r['ebitda'] / r['interest']:.1f}x; "
                  f"due {DUE.get(r['year'], (0,))[0]}; cash after dividends "
                  f"{r['earned'] - r['dividend']:,.0f}; EPS {r['eps']:.2f}")
        print("  operating profit fall {:.1%}, low {}, 2031 against it {:+.1%}".format(
            *fall(operating(rows))))


def checks():
    b, bear, bull = CASES["Base"], CASES["Bear"], CASES["Bull"]
    yield "Base", b
    yield "Tons flat", replace(b, volume=(0,) * 5)
    yield "Price 1 point lower every year", replace(b, price=tuple(p - 1 for p in b.price))
    yield "Price and cost both rise 4%", replace(b, price=(4,) * 5)
    yield "Cost 1 point higher every year", replace(b, cost=(5,) * 5)
    yield "Volume falls as in the slump, prices as Base", replace(b, volume=(0, *bear.volume[1:]))
    yield "Cash 75% of owner profit", replace(b, conversion=75)
    yield "No new debt", replace(b, new_debt=False)
    yield "No new deals", replace(b, deals=0)
    yield "Seller note not collected", replace(b, note=0)
    yield "Volume and price as in Bull", replace(b, volume=bull.volume, price=bull.price)
    yield "Exit at 25x", replace(b, exit=25)
    yield "Exit at 20x", replace(b, exit=20)
    yield "Bear", bear
    yield "Bear, tons fall again in 2031 (-1.5%)", replace(bear, volume=(*bear.volume[:4], -1.5))
    yield "Bear, no dearer refinancing", replace(bear, dearer=False)
    yield "Bear, price 1 point lower in 2028-31", replace(
        bear, price=(3.5, *(p - 1 for p in bear.price[1:])))


def check_rows():
    for label, case in checks():
        eps = forecast(case)[-1]["eps"]
        yield label, eps, outcome(eps, case.exit)[0]


def yearly(first, last, years):
    return ((last / first) ** (1 / years) - 1) * 100


def filed_checks():
    y = year_2026()
    print("2026", {k: round(v, 2) for k, v in y.items()}, "owner EPS", OWNER_2026)
    all_lists = AMORTIZATION * (1 - TAX_Q4) / SHARES
    print(
        f"  all $58M of amortization added back: +{all_lists:.2f}, "
        f"{OWNER_2026 - y['lists'] + all_lists:.2f}; none: {OWNER_2026 - y['lists']:.2f}"
    )
    unit = {}
    for year, (tons, price, gross, wear, ebitda, dep, cash, capex, net, _) in RECORD.items():
        unit[year] = (price, (gross + wear) / tons, tons)
        print(
            f"  {year}: {tons}M tons, ${price}, cash cost ${price - unit[year][1]:.2f}, "
            f"unit profit ${unit[year][1]:.2f}, EBITDA {ebitda}, adjusted EBIT {ebitda - dep:.0f}, "
            f"after capital spending {cash - capex:.0f}, net {net}"
        )
    unit[2026] = (y["price"], y["unit"], y["tons"])
    periods = ((2008, 2011), (2010, 2013), (2008, 2026), (2016, 2026), (2016, 2021), (2021, 2026))
    for a, b in periods:
        (p, u, t), (q, v, s) = unit[a], unit[b]
        print(f"  {a}-{b}: price {yearly(p, q, b - a):.1f}, cash cost "
              f"{yearly(p - u, q - v, b - a):.1f}, unit profit {yearly(u, v, b - a):.1f}, tons "
              f"{yearly(t, s, b - a):.1f}% a year")  # fmt: skip
    for a in (2008, 2016, 2023):
        years = [v for k, v in RECORD.items() if a <= k <= (2013 if a == 2008 else 2025)]
        free, net = sum(v[6] - v[7] for v in years), sum(v[8] for v in years)
        print(f"  from {a}: cash after capital spending {free:,.0f}, net profit {net:,.0f}")
    adjusted = {k: v[4] - v[5] for k, v in RECORD.items() if k >= 2016} | {2026: 1278.8}
    costs, gains = (sum(v[i] for v in LEFT_OUT.values()) for i in (0, 1))
    total = sum(adjusted.values())
    print(f"  left out 2016-26: costs {costs:.0f}, gains {gains:.0f}; {costs / total:.1%} and "
          f"{(costs - gains) / total:.1%} net of operating profit")  # fmt: skip
    interest = (134.1, 131, 138.0, 130.2, 136.0, 149.3, 169.2, 179.6, 170.3, 226.3, 160.0)
    pretax = total - sum(interest)
    print(f"  of pre-tax profit: {costs / pretax:.1%}, net {(costs - gains) / pretax:.1%}")
    ratios = {k: CLOSES[k] / (v[9] if v else y["adjusted"]) for k, v in
              ((k, RECORD.get(k)) for k in CLOSES)}  # fmt: skip
    print("  price / same-year adjusted EPS", {k: round(v, 1) for k, v in ratios.items()})
    for year, close in EV_CLOSES.items():
        value = close * DILUTED[year] + NET_DEBT[year]
        print(f"  {year}: whole company / EBITDA {value / RECORD[year][4]:.1f}")


def main():
    filed_checks()
    ebitda = year_2026()["ebitda"]
    print(f"  whole company / 2026 EBITDA {(PRICE * START_SHARES + DEBT - 172) / ebitda:.1f}")
    for name in NAMES:
        case, rows = CASES[name], forecast(CASES[name])
        print(f"\n{name}, exit {case.exit}x")
        for r in rows:
            print(f"  {r['year']} ", "  ".join(f"{k} {v:.2f}" if v < 100 else f"{k} {v:,.0f}"
                  for k, v in r.items() if k != "year"))  # fmt: skip
        last = rows[-1]
        print(f"  EPS {yearly(OWNER_2026, last['eps'], 5):.1f}% a year, in 2031 "
              f"{(last['eps'] / rows[-2]['eps'] - 1) * 100:.1f}%; unit profit "
              f"{yearly(year_2026()['unit'], last['unit'], 5):.1f}%, sales 2027-31 "
              f"{yearly(rows[0]['sales'], last['sales'], 4):.1f}%")  # fmt: skip
        print("  operating profit, 2026 first", [round(p) for p in operating(rows)],
              "fall {:.1%}, low {}, 2031 against it {:+.1%}".format(*fall(operating(rows))))
        for price in (PRICE, LATEST):
            end = forecast(case, price)[-1]["eps"]
            print(f"  at ${price}: EPS {end:.2f}", {m: "{:.1%}, ${:.0f}".format(
                  *outcome(end, m, price)) for m in (15, 16, 18, 20, 22, 25)})  # fmt: skip
        print("  whole company / EBITDA at exit", {m: round((m * last["net"] + last["debt"]) /
              last["ebitda"], 1) for m in (15, 18, 20, 22, 25)})  # fmt: skip
        flat = forecast(replace(case, new_debt=False))[-1]["eps"]
        print(f"  no new debt: EPS {flat:.2f}, {outcome(flat, case.exit)[0]:.1%}")
    survival()
    print()
    for label, eps, rate in check_rows():
        print(f"{label}: 2031 EPS {eps:.2f}, {rate:.1%}" if rate is not None else
              f"{label}: 2031 EPS {eps:.2f}, no meaningful EPS exit")


if __name__ == "__main__":
    main()
