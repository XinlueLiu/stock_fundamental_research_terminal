"""Netflix Bear, Base and Bull, December 23, 2026.

Run uv run python scripts/nflx_dec2026.py.
US$ billions and US$ per share after the 10-for-1 split, calendar years. Stock pay is already an
expense in reported profit, so it is counted once. [filed] = Q3 2026 10-Q or 2025 10-K; [mgmt] =
shareholder letters; [news] press; the rest [est].
"""

from dataclasses import dataclass, replace

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 61.53, 63.20  # Dec 18 and Dec 22, 2026 closes
YEARS = range(2027, 2032)

# 2026: nine months filed, fourth quarter from the October 20 guide
NET_9M, NET_Q4 = 12.348, 2.787  # filed; mgmt
FEE, FEE_TAX = 2.800, 0.23  # filed; [est] 21% federal plus state
DEAL_LOANS, DEAL_COSTS = 0.085, 0.088  # filed; Q1 rise in outside costs, "driven by" the deal
LAYOFFS = 0.012 * 13.442  # mgmt, about 1.2 points of Q4 margin
SHARES_2026 = (4.2984 + 4.2613 + 4.1951 + 4.160) / 4  # filed; Q4 implied by guide
SALES, ADS = 51.126, 2.7  # nine months filed plus Q4 guide; mgmt
CONTENT = 18.06  # 2025's 16.422 filed, up 10% [mgmt]
OTHER_COSTS = SALES * (1 - 0.315) - CONTENT - LAYOFFS - DEAL_COSTS  # 31.5% margin [mgmt]

TAX = 0.17  # Q4 guide implies 17%; 2026 without the fee is about 16%
INTEREST = 0.55  # net, near the Q3 2026 pace of 0.142 a quarter
WORLD_CUP = 1.9  # US rights per tournament, half of about $3.8B [news]
OTHER_CASH = 0.013  # of sales: capex above depreciation about 1%, working capital 0.3%
BASIC = 4.106 - (2.5 - 0.14) / 63.5  # filed Sep 30 count, less Q4 free cash spent on buybacks
OPTIONS, STRIKE, UNITS = 0.1202, 41.24, 0.0019  # filed, all vested


@dataclass(frozen=True)
class Case:
    members: tuple  # growth, %
    price: tuple  # sales per member without ads, after plan and country mix, growth, %
    ads: tuple  # $B
    content: tuple  # growth in content cost, before the World Cup, %
    other: tuple  # growth in all other costs, %
    cup: float  # part of the World Cup that is new money
    exit: float
    cash_ratio: float = 1.10  # cash paid for content over content cost, the guide


CASES = {
    "Bear": Case(
        (2, -1, -3, -2, 0),
        (4.5, 4, 2, 1.5, 2),
        (3.5, 4.0, 4.2, 4.4, 4.6),
        (8.5, 7, 4, 2, 2),
        (8, 6, 3, 1, 1),
        1.0,
        15,
    ),
    "Base": Case(
        (4, 3.5, 3, 3, 2.5),
        (4.5, 4, 4, 3.5, 3.5),
        (4.0, 5.3, 6.7, 8.1, 9.5),
        (8.5, 8, 7.5, 7, 6.5),
        (8, 8, 8, 7.5, 7),
        0.5,
        20,
    ),
    "Bull": Case(
        (5, 4.5, 4, 4, 3.5),
        (5, 5, 4.5, 4.5, 4.5),
        (4.5, 6.8, 9.3, 12, 15),
        (9, 9, 8.5, 8, 8),
        (9, 9.5, 9, 8.5, 8),
        0.5,
        25,
    ),
}


def bridge():
    """2026 owner profit, $B, step by step."""
    return (
        ("Reported, nine months filed plus Q4 guide", NET_9M + NET_Q4),
        ("Warner Bros. fee, after tax", -FEE * (1 - FEE_TAX)),
        (
            "Warner Bros. loan fees and deal costs, after tax",
            (DEAL_LOANS + DEAL_COSTS) * (1 - FEE_TAX),
        ),
        ("October layoffs, after tax", LAYOFFS * (1 - TAX)),
    )


OWNER_2026 = sum(v for _, v in bridge()) / SHARES_2026


def forecast(case, price=PRICE, tax=TAX):
    subs, content, other, basic, rows = SALES - ADS, CONTENT, OTHER_COSTS, BASIC, []
    for i, year in enumerate(YEARS):
        subs *= (1 + case.members[i] / 100) * (1 + case.price[i] / 100)
        content *= 1 + case.content[i] / 100
        other *= 1 + case.other[i] / 100
        # The tournament is in 2030; 2031 carries one year's share of a four-year event.
        cup = WORLD_CUP * case.cup * {2030: 1, 2031: 0.25}.get(year, 0)
        sales = subs + case.ads[i]
        op = sales - content - other - cup
        net = (op - INTEREST) * (1 - tax)
        # Free cash after stock pay: stock pay is not cash, but it is taken off again here.
        cash = net - (case.cash_ratio - 1) * content - OTHER_CASH * sales
        if i == 0:
            start = price * diluted(basic, price) / net
            before = diluted(basic, price)
        multiple = start + (case.exit - start) * (i + 1) / 5
        basic *= 1 - cash / (multiple * net)
        # EPS uses average shares, as filed.
        end = diluted(basic, multiple * net / basic)
        shares, before = (before + end) / 2, end
        rows.append(
            dict(
                year=year,
                sales=sales,
                content=content + cup,
                op=op / sales,
                net=net,
                cash=cash,
                turn=cash / net,
                shares=shares * 1000,
                eps=net / shares,
            )
        )
    return rows


def diluted(basic, price):
    """Basic shares plus old options and units, as if option cash bought back shares."""
    return basic + UNITS + OPTIONS * max(1 - STRIKE / price, 0)


def outcome(eps, multiple, price=PRICE):
    """Yearly return and the price for 15%. Netflix pays no dividend."""
    return (eps * multiple / price) ** 0.2 - 1, eps * multiple / 1.15**5


def result(name, price=PRICE):
    rows = forecast(CASES[name], price)
    return rows, *outcome(rows[-1]["eps"], CASES[name].exit, price)


def checks():
    b, bear, bull = CASES["Base"], CASES["Bear"], CASES["Bull"]
    yield "Base", b, {}
    yield "Members and price as in Bear", replace(b, members=bear.members, price=bear.price), {}
    yield "Price rises 1 point a year less", replace(b, price=tuple(p - 1 for p in b.price)), {}
    yield "Price only matches 2% inflation", replace(b, price=(2,) * 5), {}
    yield "Ads as in Bear ($4.6B in 2031)", replace(b, ads=bear.ads), {}
    yield "Ads as in Bull ($15B in 2031)", replace(b, ads=bull.ads), {}
    yield (
        "Content cost grows 2 points a year faster",
        replace(b, content=tuple(c + 2 for c in b.content)),
        {},
    )
    yield (
        "Other costs grow 2 points a year slower",
        replace(b, other=tuple(c - 2 for c in b.other)),
        {},
    )
    yield "Content cash 1.17x cost, as in 2026 so far", replace(b, cash_ratio=1.17), {}
    yield "Tax 21%", b, {"tax": 0.21}


def check_rows():
    for label, case, extra in checks():
        eps = forecast(case, **extra)[-1]["eps"]
        yield label, eps, outcome(eps, case.exit)[0]


# Filed content figures, $B: cash paid, cost, licensed, released, in production and development,
# content liabilities, total obligations, due within a year, sales
CONTENT_HISTORY = {
    "2018": (12.044, 7.532, 14.081, 2.404, 3.617, 8.441, 19.286, None, 15.794),
    "2019": (14.611, 9.216, 14.703, 4.383, 5.419, 7.748, 19.490, 8.477, 20.156),
    "2020": (12.537, 10.807, 13.748, 5.810, 5.827, 7.048, 19.219, 8.981, 24.996),
    "2021": (17.469, 12.230, 13.799, 6.878, 10.243, 7.387, 23.161, 10.019, 29.698),
    "2022": (16.660, 14.026, 12.733, 9.111, 10.894, 7.561, 21.832, 10.038, 31.616),
    "2023": (13.140, 14.197, 12.723, 9.843, 9.092, 7.044, 21.713, 10.329, 33.723),
    "2024": (17.003, 15.302, 12.422, 10.152, 9.879, 6.175, 23.249, 11.425, 39.001),
    "2025": (17.708, 16.422, 12.139, 10.687, 9.952, 5.664, 24.039, 11.528, 45.183),
    "9M 2026": (14.977, 12.765, 12.508, 10.370, 11.727, 5.608, 25.223, 11.777, 37.684),
}


def cash_check():
    """Last twelve months to September 2026, $B, all filed except the fee's tax."""
    net = 2.419 + 12.348 - FEE * (1 - FEE_TAX) + (0.060 + DEAL_LOANS + DEAL_COSTS) * (1 - FEE_TAX)
    free = (2.112 + 10.196) - (0.239 + 0.694) - (0.135 + 0.405)
    yield "Owner profit", net
    yield "Free cash after stock pay, as reported", free
    yield "Without the fee after tax", free - FEE * (1 - FEE_TAX)
    yield (
        "Also without Brazil back taxes and deal costs",
        (free - FEE * (1 - FEE_TAX) + 0.729 + (0.060 + DEAL_LOANS + DEAL_COSTS) * (1 - FEE_TAX)),
    )
    yield "Content cash above content cost", (5.067 + 14.977) - (4.764 + 12.765)
    yield "Capex above depreciation", (0.239 + 0.694) - (0.086 + 0.306)


def main():
    print("2026 owner EPS")
    for label, v in bridge():
        print(f"  {label}: {v:.3f}, ${v / SHARES_2026:.2f}")
    print(
        f"  Owner profit {sum(v for _, v in bridge()):.2f}, shares {SHARES_2026 * 1000:.0f}M, "
        f"EPS ${OWNER_2026:.3f}"
    )
    clean = 1 - (CONTENT + OTHER_COSTS) / SALES
    print(f"  Clean margin 2026 {clean:.1%}, 2025 {(13.327 + 0.619) / 45.183:.1%} without Brazil")
    print(f"  Multiple {PRICE / OWNER_2026:.1f}x 2026")
    print("\nContent: cash, cost, ratio, cost/sales, assets/cost, assets, obligations")
    for y, (paid, cost, lic, rel, prod, owed, total, due, sales) in CONTENT_HISTORY.items():
        assets = lic + rel + prod
        print(
            f"  {y}: {paid:.1f} {cost:.1f} {paid / cost:.2f}x {cost / sales:.1%} "
            f"{assets / cost:.2f} {assets:.1f} (licensed {lic:.1f}, released {rel:.1f}, "
            f"unreleased {prod:.1f}) owed {owed:.1f} total {total:.1f} due 1y {due}"
        )
    print("\nCash, last twelve months")
    items = dict(cash_check())
    for label, v in items.items():
        print(
            f"  {label}: {v:.2f}, {v / items['Owner profit']:.0%} of owner profit, "
            f"${v / 4.2:.2f} a share"
        )
    for name in NAMES:
        rows, *_ = result(name)
        print(f"\n{name}, exit {CASES[name].exit}x")
        for r in rows:
            print(
                "  "
                + "  ".join(
                    f"{k} {v:.1%}" if k in ("op", "turn") else f"{k} {v:.2f}" for k, v in r.items()
                )
            )
        for price in (PRICE, LATEST):
            eps = forecast(CASES[name], price)[-1]["eps"]
            print(
                f"  at ${price}: EPS {eps:.2f}",
                {
                    m: "{:.1%}, ${:.0f}".format(*outcome(eps, m, price))
                    for m in (15, 18, 20, 22, 25)
                },
            )
    print()
    for label, eps, rate in check_rows():
        print(f"{label}: 2031 EPS {eps:.2f}, {rate:.1%}")


if __name__ == "__main__":
    main()
