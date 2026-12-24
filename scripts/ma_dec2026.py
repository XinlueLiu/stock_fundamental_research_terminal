"""Mastercard Bear, Base and Bull with sales and costs rebuilt line by line, December 24, 2026.

Run uv run python scripts/ma_dec2026.py.
US$ billions and US$ per share, calendar years. [filed] = 10-K, 10-Q or results release;
[mgmt] = said by management; [cf] = settled in decision 292; [est] = assumption.
Owner profit is adjusted profit without acquisition amortization, less a normal year of the
legal, layoff and similar costs it leaves out. Bear is one ordinary recession in 2029, shared with
Visa (decision 301). Base and Bull are those of decision 293.
"""

from dataclasses import dataclass, field, replace

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 654.80, 669.88  # Dec 18 and Dec 22, 2026 closes
YEARS = range(2027, 2032)

# Settled in decision 292 [cf]
SALES, SHARES = 37.371, 878.0
OWNER_2026, ADJUSTED_2026 = 19.85, 20.14
AMORTIZATION, DEALS, STOCK_PAY = 0.34, 1.4, 0.019

# Filed sales by line, US$ billions, 2020-25, then nine months of 2025 and of 2026
LINES = ("domestic", "cross_border", "processing", "other")
FILED = {
    "domestic": (6.598, 8.064, 8.794, 9.566, 10.245, 11.029, 8.256, 9.261),
    "cross_border": (3.498, 4.646, 6.597, 8.409, 10.181, 12.021, 8.756, 10.491),
    "processing": (7.137, 9.041, 10.646, 12.067, 13.602, 15.930, 11.689, 13.513),
    "other": (0.659, 0.668, 0.766, 0.963, 0.936, 1.018, 0.746, 0.888),
    "network": (9.897, 11.943, 14.358, 15.824, 17.335, 19.476, 14.556, 16.148),
    "services": (5.404, 6.941, 7.879, 9.274, 10.832, 13.315, 9.429, 11.334),
}
# Q4 2026 growth [est]: guide of low double digits as reported; services pulled into Q3 [mgmt]
Q4 = {"domestic": 11, "cross_border": 12, "processing": 12.5, "other": 10, "services": 16.5}
OLD_GROSS = (13.647, 15.553, 18.345, 21.831, 24.980)  # filed, 2015-19, older categories
OLD_REBATES = (3.980, 4.777, 5.848, 6.881, 8.097)

# Filed adjusted sales and costs, 2015-25; adjusted costs of nine months 2025 and 2026
ADJ_SALES = (9.667, 10.776, 12.497, 14.950, 16.883, 15.301, 18.884, 22.200, 25.098, 28.167, 32.791)
ADJ_COSTS = (4.449, 4.898, 5.693, 6.540, 7.219, 7.147, 8.627, 9.549, 10.551, 11.714, 13.389)
COSTS_9M = (9.668, 10.769)
# Costs by type: 2015, 2019, 2025, nine months 2025 and 2026 [filed]; Q4 2026 growth [est].
# People exclude the 2015 pension charge of 0.079 and the 2026 layoff charge of 0.202;
# professional fees sit with data.
COST_TYPES = {
    "people": ((2.105 - 0.079, 3.537, 7.251, 5.433, 6.012 - 0.202), 8),
    "data and fees": ((0.672, 1.113, 1.809, 1.278, 1.518), 18),
    "marketing": ((0.821, 0.934, 0.929, 0.610, 0.622), 3),
    "depreciation and software": ((0.366, 0.522, 1.143, 0.846, 0.934), 12),
    "other": ((0.564, 1.113, 2.258, 1.501, 1.884), 15),
}

# Card volume by region: nine months of 2026, US$ billions, and growth in local currency
# [filed]; then growth in 2027 and in 2031 [est]
REGIONS = {
    "United States": (2520, 5.3, 6, 5.5),
    "Europe": (3027, 8.6, 8, 7.5),
    "Asia, Middle East, Africa": (1957, 6.3, 6, 5.5),
    "Latin America": (800, 13.6, 11, 9.5),
    "Canada": (219, 7.6, 6, 5),
}
# What drives each network line: growth in 2023-25 and nine months of 2026 [filed], and the
# line's own growth without currency in the same years [filed]
DRIVERS = {
    "domestic": ((11.9, 10.5, 8.6, 7.5), (9, 9, 8, 10)),  # gross dollar volume
    "cross_border": ((24, 18, 15, 12), (28, 22, 17, 18)),  # cross-border volume
    "processing": ((14, 11, 10, 9), (13, 14, 16, 14)),  # switched transactions
}

# Base, constant currency, % a year [est]: the drivers, then the lines
VOLUMES = {
    "domestic": (7, 7, 7, 6.5, 6.5),
    "cross_border": (10.5, 10, 9.5, 9, 9),
    "processing": (9, 8.5, 8.5, 8, 8),
}
PATHS = {
    "domestic": (8, 8, 7.5, 7, 7),
    "cross_border": (14, 13, 12, 11.5, 11),
    "processing": (13, 12, 11.5, 11, 10.5),
    "other": (8, 8, 8, 8, 8),
}
REBATE_GAP = (3, 2.75, 2.5, 2.25, 2)  # points by which rebates outgrow gross sales
LINKED = 0.60  # part of services tied to network activity [mgmt]
# Euro: 2026 average with Q4 at 1.10, and Dec 22; sales move about a third as much as the euro
EURO_2026, EURO_NOW = (1.1701 + 1.1632 + 1.1506 + 1.10) / 4, 1.069
# Quarter: euro change on the year, reported currency effect on sales, points [filed, mgmt]
CURRENCY_RECORD = ((-3.0, -3), (5.3, 1), (6.4, 2), (11.1, 4), (2.6, 2), (-1.5, 0), (-5.5, -1.75))
# In no case, as at Visa. If the dollar holds: points off 2027 sales; costs move about 70% as much
CURRENCY, COST_CURRENCY = -2.0, -1.4
COST_PATHS = {
    "people": (9, 9, 8.5, 8, 7.5),
    "data and fees": (15, 14, 13, 12, 11),
    "marketing": (4, 4, 4, 4, 4),
    "depreciation and software": (11, 11, 10, 10, 9),
    "other": (14, 13, 12, 11, 10),
}
OTHER_EXPENSE = 0.50  # net interest 0.66 at the Q3 rate, less 0.16 of government grants
TAX = (0.20, 0.20, 0.20, 0.205, 0.205)  # the Singapore tax deal ends in December 2029 [filed]
# Notes due 2027-31: principal and average coupon, %; $0.8B floats at about 4.3 [filed, est]
NOTES = ((1.909, 2.73), (4.5, 4.31), (3.002, 2.96), (1.67, 3.26), (2.7, 3.28))
# Baa yield on Dec 22, 2026 (6.60%) plus the point it rose in 2007-08 [FRED], %
BEAR_DEBT_RATE = 7.6
PAYOUT = 0.18  # $4.00 declared for 2027 over 2027 owner EPS; then grows with EPS


@dataclass(frozen=True)
class Case:
    linked: tuple  # services tied to the network, growth %
    alone: tuple  # stand-alone services, growth %
    left_out: float  # legal, layoffs and similar, % of adjusted profit [cf]
    conversion: float  # cash after property and software, % of owner profit [cf]
    exit: float  # [cf]
    routing: tuple = (0,) * 5  # points of total growth [cf]
    rebates: tuple = (0,) * 5  # [cf]
    agents: tuple = (0,) * 5  # [cf]
    cost_share: float = 0.20  # costs that move with each dollar of sales away from Base
    currency: float = 0  # points of 2027 sales
    gap: tuple = REBATE_GAP
    volume: float = 0  # points on every network line
    flat_margin: bool = False
    slump: dict = field(default_factory=dict)  # growth of each network line in 2029, %
    debt_rate: float = 0  # on notes renewed 2027-31, %; 0 keeps the interest in OTHER_EXPENSE


CASES = {
    # Growth is Base's outside the recession. 2029 repeats 2009 [filed]: card volume +1.7%,
    # cross-border +0.3% and transactions +6.9%, plus Base's price rises. Services grow 10%, the
    # middle of 2009 (5.4%) and 2020 (15%). Rebates outgrow gross fees by 5.8 points for two years,
    # the 2009-10 average at both companies. 23 cents of cost go with each lost dollar, as in 2020.
    "Bear": Case(
        (17, 15.5, 10, 14, 13),
        (17, 15.5, 10, 12.5, 12),
        3.0,
        92.5,
        20,
        cost_share=0.23,
        gap=(3, 2.75, 5.8, 5.8, 2),
        slump={"domestic": 2.2, "cross_border": 2.8, "processing": 9.9, "other": 5.4},
        debt_rate=BEAR_DEBT_RATE,
    ),
    "Base": Case((17, 15.5, 15, 14, 13), (17, 15.5, 13.5, 12.5, 12), 3.0, 95, 25),
    "Bull": Case(
        (19, 18.5, 18, 17, 16),
        (19, 18.5, 18, 17, 16),
        2.0,
        95,
        25,
        agents=(0, 0.5, 0.5, 0.5, 0.5),
        cost_share=0.28,
    ),
}


def lines_2026():
    """Each line's 2026 sales; the network takes what is left of the settled total."""
    full = {}
    for name, growth in Q4.items():
        *_, year, before, now = FILED[name]
        full[name] = now + (year - before) * (1 + growth / 100)
    full["network"] = SALES - full["services"]
    full["rebates"] = sum(full[k] for k in LINES) - full["network"]
    return full


def costs_2026():
    return {
        name: now + (year - before) * (1 + growth / 100)
        for name, ((_, _, year, before, now), growth) in COST_TYPES.items()
    }


def sales_path(case):
    """Yearly sales by line. Case points come off the total, as in decision 292."""
    now, total, rows = lines_2026(), SALES, []
    linked, alone = now["services"] * LINKED, now["services"] * (1 - LINKED)
    gross, rebates = {k: now[k] for k in LINES}, now["rebates"]
    for i, year in enumerate(YEARS):
        network, services, before = sum(gross.values()) - rebates, linked + alone, gross
        path = case.slump if year == 2029 and case.slump else {k: PATHS[k][i] for k in LINES}
        gross = {k: v * (1 + (path[k] + case.volume) / 100) for k, v in gross.items()}
        gross_growth = (sum(gross.values()) / sum(before.values()) - 1) * 100
        rebates *= 1 + (gross_growth + case.gap[i]) / 100
        linked *= 1 + case.linked[i] / 100
        alone *= 1 + case.alone[i] / 100
        new_network, new_services = sum(gross.values()) - rebates, linked + alone
        underlying = ((new_network + new_services) / (network + services) - 1) * 100
        points = case.routing[i] + case.rebates[i] + case.agents[i]
        growth = underlying + points + (case.currency if i == 0 else 0)
        total *= 1 + growth / 100
        rows.append(
            dict(
                year=year,
                gross=gross_growth,
                rebates=gross_growth + case.gap[i],
                ratio=rebates / sum(gross.values()) * 100,
                network=(new_network / network - 1) * 100,
                services=(new_services / services - 1) * 100,
                underlying=underlying,
                growth=growth,
                sales=total,
                services_part=new_services / (new_network + new_services) * 100,
            )
        )
    return rows


def base_costs(currency=0):
    costs, rows = costs_2026(), []
    for i in range(5):
        shift = currency * COST_CURRENCY / CURRENCY if i == 0 else 0
        costs = {k: v * (1 + (COST_PATHS[k][i] + shift) / 100) for k, v in costs.items()}
        rows.append(sum(costs.values()))
    return rows


def renewed(i, rate):
    """Extra yearly interest on notes renewed so far, $B; half a year in the year they fall due."""
    parts = (*(1,) * i, 0.5)
    return sum(p * due * (rate - coupon) / 100
               for p, (due, coupon) in zip(parts, NOTES, strict=False)) if rate else 0


def forecast(case, price=PRICE):
    base = sales_path(replace(CASES["Base"], currency=case.currency))
    shares, rows, start = SHARES, [], price / OWNER_2026
    margin_2026 = 1 - sum(costs_2026().values()) / SALES
    for i, (row, cost) in enumerate(zip(sales_path(case), base_costs(case.currency), strict=True)):
        sales = row["sales"]
        profit = sales - cost - case.cost_share * (sales - base[i]["sales"])
        if case.flat_margin:
            profit = sales * margin_2026
        extra = renewed(i, case.debt_rate)
        adjusted = (profit - OTHER_EXPENSE - extra) * (1 - TAX[i])
        net = adjusted * (1 - case.left_out / 100) + AMORTIZATION * (1 - TAX[i])
        # Cash earned, less dividends and deals, buys shares at a multiple moving evenly to the
        # exit; the first part only cancels the shares given to staff.
        spent = net * case.conversion / 100 - PAYOUT * net - DEALS - STOCK_PAY * sales
        multiple = start + (case.exit - start) * (i + 1) / 5
        shares *= 1 - spent / (multiple * net)
        rows.append(
            row | dict(op=profit / sales * 100, net=net, shares=shares, eps=net / shares * 1000)
        )
    return rows


def outcome(end, multiple, price=PRICE):
    """Yearly return and the price for 15%, dividends paid yearly on evenly growing EPS."""
    growth = (end / OWNER_2026) ** 0.2

    def worth(rate):
        paid = sum(OWNER_2026 * growth**y * PAYOUT / (1 + rate) ** y for y in range(1, 6))
        return paid + end * multiple / (1 + rate) ** 5

    low, high = -0.9, 1.0
    for _ in range(80):
        mid = (low + high) / 2
        low, high = (mid, high) if worth(mid) > price else (low, mid)
    return low, worth(0.15)


def result(name, price=PRICE):
    """The case's rows, its yearly return and its price for 15%."""
    rows = forecast(CASES[name], price)
    return rows, *outcome(rows[-1]["eps"], CASES[name].exit, price)


def checks():
    b, bear, bull = CASES["Base"], CASES["Bear"], CASES["Bull"]
    yield "Base", b
    yield "Services slow, as in Bear", replace(b, linked=bear.linked, alone=bear.alone)
    yield (
        "Services stay fast, as in Bull",
        replace(b, linked=bull.linked, alone=bull.alone, cost_share=bull.cost_share),
    )
    yield "Rebates outgrow gross sales by 4 points every year", replace(b, gap=(4,) * 5)
    yield "Network volume and prices 1 point slower", replace(b, volume=-1)
    yield "Strong dollar takes 2 points off 2027 sales", replace(b, currency=CURRENCY)
    yield "Margin stays at the 2026 level", replace(b, flat_margin=True)
    yield "Exit at 20x", replace(b, exit=20)


# The Bear of decision 293, kept for the stress tests
OLD_BEAR = Case(
    (14, 12, 10.5, 9.5, 9),
    (13, 9, 8, 8, 7),
    4.5,
    90,
    20,
    routing=(0, 0, -2, -1, -1),
    rebates=(-1,) * 5,
    agents=(0, -0.5, -1, -1.5, -1.5),
)


def stress():
    bear = CASES["Bear"]
    yield "US routing law", replace(bear, routing=OLD_BEAR.routing)
    yield "Rebates cost 1 more point every year", replace(bear, rebates=OLD_BEAR.rebates)
    yield "AI agents bypass cards", replace(bear, agents=OLD_BEAR.agents)
    yield "Old Bear: all of these at once, and services fade", OLD_BEAR


def stress_rows(price=PRICE):
    """Each test has its own exit, which prices the buybacks too. None is a case."""
    for label, case in stress():
        eps = forecast(case, price)[-1]["eps"]
        yield label, case.exit, eps, outcome(eps, case.exit, price)[0]


def check_rows():
    for label, case in checks():
        eps = forecast(case)[-1]["eps"]
        yield label, eps, outcome(eps, case.exit)[0]


def yearly(first, last, years):
    return ((last / first) ** (1 / years) - 1) * 100


def filed_checks():
    now = lines_2026()
    print("Filed record")
    for name in (*LINES, "network", "services"):
        full = (*FILED[name][:6], now[name])
        print(
            f"  {name}: 2026 {now[name]:.2f}; growth 2021-26",
            [f"{b / a - 1:.1%}" for a, b in zip(full, full[1:], strict=False)],
            f"nine months {FILED[name][7] / FILED[name][6] - 1:.1%}",
        )
    gross = [sum(FILED[k][i] for k in LINES) for i in range(8)]
    rebates = [g - n for g, n in zip(gross, FILED["network"], strict=True)]
    full_gross = (*gross[:6], sum(now[k] for k in LINES))
    full_rebates = (*rebates[:6], now["rebates"])
    print(
        "  rebates, % of gross 2020-26",
        [f"{r / g:.1%}" for r, g in zip(full_rebates, full_gross, strict=True)],
        f"nine months 2025 {rebates[6] / gross[6]:.1%}, 2026 {rebates[7] / gross[7]:.1%}",
    )
    print(
        "  rebate growth less gross growth, points",
        [
            f"{(b / a - d / c) * 100:.1f}"
            for a, b, c, d in zip(
                full_rebates, full_rebates[1:], full_gross, full_gross[1:], strict=False
            )
        ],
        f"2015-19 a year {yearly(OLD_REBATES[0], OLD_REBATES[-1], 4):.1f} v "
        f"{yearly(OLD_GROSS[0], OLD_GROSS[-1], 4):.1f}, 2022-26 "
        f"{yearly(full_rebates[2], full_rebates[6], 4):.1f} v "
        f"{yearly(full_gross[2], full_gross[6], 4):.1f}",
    )
    total = sum(v[0] for v in REGIONS.values())
    print(
        "  card volume growth, regions weighted: nine months 2026, 2027, 2031",
        [f"{sum(v[0] * v[k] for v in REGIONS.values()) / total:.1f}%" for k in (1, 2, 3)],
    )
    for name, (driver, line) in DRIVERS.items():
        print(
            f"  {name}: points above its volume, 2023-26",
            [f"{b - a:.1f}" for a, b in zip(driver, line, strict=True)],
            "Base 2027-31",
            [f"{b - a:.1f}" for a, b in zip(VOLUMES[name], PATHS[name], strict=True)],
        )
    sales = (*ADJ_SALES, SALES)
    costs = (*ADJ_COSTS, sum(costs_2026().values()))
    profit = [s - c for s, c in zip(sales, costs, strict=True)]
    print("  adjusted margin 2015-26", [f"{p / s:.1%}" for p, s in zip(profit, sales, strict=True)])
    print(
        "  profit kept from each added dollar, 2016-26",
        [f"{(profit[i] - profit[i - 1]) / (sales[i] - sales[i - 1]):.0%}" for i in range(1, 12)],
    )
    for a, b in ((0, 4), (4, 11), (7, 11), (0, 11)):
        print(
            f"    {2015 + a}-{2015 + b}: {(profit[b] - profit[a]) / (sales[b] - sales[a]):.1%}; "
            f"sales {yearly(sales[a], sales[b], b - a):.1f}% a year"
        )
    for name, value in costs_2026().items():
        y15, y19, y25, *_ = COST_TYPES[name][0]
        print(
            f"  {name}: 2026 {value:.2f}, {value / SALES:.1%} of sales (2015 {y15 / 9.667:.1%}, "
            f"2019 {y19 / 16.883:.1%}, 2025 {y25 / 32.791:.1%}); 2015-25 "
            f"{yearly(y15, y25, 10):.1f}% a year, 2026 {value / y25 - 1:.1%}"
        )
    print(
        f"  costs by type add to 2015 {sum(v[0][0] for v in COST_TYPES.values()):.3f}, 2025 "
        f"{sum(v[0][2] for v in COST_TYPES.values()):.3f}, nine months 2026 "
        f"{sum(v[0][4] for v in COST_TYPES.values()):.3f}"
    )
    adjusted = (SALES - costs[-1] - 0.243 - 0.115) * 0.8 / SHARES * 1000
    print(f"  2026 adjusted EPS from these lines {adjusted:.2f}, settled {ADJUSTED_2026}")
    slope = sum(x * y for x, y in CURRENCY_RECORD) / sum(x * x for x, _ in CURRENCY_RECORD)
    move = (EURO_NOW / EURO_2026 - 1) * 100
    print(
        f"  euro {move:.1f}% below its 2026 average; sales move {slope:.2f} as much: "
        f"{slope * move:.1f} points in 2027"
    )
    grants = (0.02 * 10.193, 0.135)
    print(
        f"  2025 grants: {grants[0]:.2f} in costs, {grants[1]:.3f} in other income, "
        f"{sum(grants) / (19.402 - 0.232):.1%} of adjusted pre-tax profit, "
        f"${sum(grants) * 0.804 / 0.906:.2f} a share"
    )
    print(f"  Singapore tax deal, net of the minimum tax, 2025: ${(0.330 - 0.233) / 0.906:.2f}")


def main():
    filed_checks()
    for name in NAMES:
        print(f"\n{name}, exit {CASES[name].exit}x")
        for r in result(name)[0]:
            print(
                "  "
                + "  ".join(
                    f"{k} {v:.2f}"
                    if k in ("sales", "net", "eps")
                    else f"{k} {v:.1f}"
                    if k != "year"
                    else f"{v}"
                    for k, v in r.items()
                )
            )
        rows = forecast(CASES[name])
        print(
            f"  sales {yearly(SALES, rows[-1]['sales'], 5):.1f}% a year, EPS "
            f"{yearly(OWNER_2026, rows[-1]['eps'], 5):.1f}%"
        )
        for price in (PRICE, LATEST):
            end = forecast(CASES[name], price)[-1]["eps"]
            print(
                f"  at ${price}: EPS {end:.2f}",
                {
                    m: "{:.1%}, ${:.0f}".format(*outcome(end, m, price))
                    for m in (18, 20, 22, 25)
                },
            )
    print("\nBase costs", [f"{c:.2f}" for c in base_costs()])
    for label, eps, rate in check_rows():
        print(f"{label}: 2031 EPS {eps:.2f}, {rate:.1%}")

    print("\nStress tests, not cases")
    for label, multiple, eps, rate in stress_rows():
        print(f"{label}, at {multiple}x: 2031 EPS {eps:.2f}, {rate:.1%}")


if __name__ == "__main__":
    main()
