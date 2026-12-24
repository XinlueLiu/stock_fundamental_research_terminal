"""Apple Bear, Base and Bull, December 23, 2026.

Run uv run python scripts/aapl_dec2026.py.
US$ billions and US$ per share, fiscal years to late September. Stock pay is a cost.
[filed] = FY2026 10-K unless stated; [news] = press or analyst; the rest [est].
"""

from dataclasses import dataclass, replace

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 337.76, 341.54  # Dec 18 and Dec 22, 2026 closes
OWNER_2026 = 8.82  # filed 8.98 less 0.11 and 0.05 of tariff refunds
SALES = dict(iphone=254.098, mac=37.929, ipad=27.929, wearables=35.577)  # filed
SERVICES, SERVICES_PROFIT = 123.301, 93.943  # filed
PRODUCT_MARGIN = 38.5  # %, filed 39.3 less about 2.83 of refunds (companies/AAPL/adjustments.yaml)
GOOGLE = 28.0  # [est] 20 in 2022 [news]; MoffettNathanson: up to 25% of operating profit, 39.5
APP_STORE, APP_STORE_MARGIN = 22.0, 0.90  # [news] "more than $20B a year"; margin [est]
OTHER = SERVICES - GOOGLE - APP_STORE
RESEARCH, SELLING = 45.765, 29.774  # filed
OTHER_INCOME = (1.2, 1.0, 0.8, 0.6, 0.5)  # 1.2 guided pace [mgmt]; old notes refinance near 5%
TAX = 0.17  # guide [mgmt] and filed 2026 rate
SHARES = 14.532 + 0.060  # billions, filed year-end count plus dilution
CASH_RATE = 0.93  # free cash after stock pay / owner profit; FY2021-26 averaged 94%
STOCK_PAY, VESTED = 13.789, 19.3  # filed expense and value of shares that vested
DIVIDEND = 1.06  # filed, FY2026


@dataclass(frozen=True)
class Case:
    iphone: tuple  # growth, %, FY2027-31
    mac: tuple
    ipad: tuple
    wearables: tuple
    google: tuple  # search payments, growth, %
    app_store: tuple  # commissions, growth, %
    other: tuple  # iCloud, subscriptions, ads, AppleCare, payments; growth, %
    product_margin: tuple  # %
    other_margin: tuple  # gross margin of other services, %
    research: tuple  # growth, %
    selling: tuple  # growth, %
    exit: float
    buyback: float = 1.0  # part of cash left after dividends


CASES = {
    "Bear": Case(
        (6, -12, 0, 2, 2),
        (4, -10, 0, 2, 2),
        (0, -5, 0, 0, 0),
        (0, -5, 0, 0, 0),
        (5, 5, 5, 5, 5),
        (3, 4, 4, 4, 4),
        (10, 8, 7, 7, 7),
        (35, 33, 33, 34, 34.5),
        (61, 60, 60, 60, 60),
        (14, 10, 6, 4, 4),
        (6, 2, 2, 2, 2),
        18,
    ),
    "Base": Case(
        (10, 5, 3, 4, 4),
        (8, 4, 4, 4, 4),
        (3, 2, 2, 2, 2),
        (2, 2, 2, 2, 2),
        (5, 5, 5, 5, 5),
        (3, 4, 4, 4, 4),
        (12, 12, 11, 11, 10),
        (35.5, 35.5, 36.5, 37.5, 38),
        (62, 62.5, 63.5, 64.5, 65),
        (14, 10, 9, 8, 8),
        (6, 5, 4, 4, 4),
        22,
    ),
    "Bull": Case(
        (13, 8, 6, 6, 6),
        (10, 7, 6, 6, 6),
        (4, 4, 4, 4, 4),
        (5, 5, 5, 5, 5),
        (8, 8, 8, 8, 8),
        (6, 7, 7, 7, 7),
        (15, 16, 15, 14, 14),
        (36.5, 37.5, 39.5, 41, 42),
        (63, 64, 66, 68, 70),
        (14, 10, 9, 8, 8),
        (6, 5, 4, 4, 4),
        25,
    ),
}


def forecast(case, price=PRICE):
    products = dict(SALES)
    google, app, other = GOOGLE, APP_STORE, OTHER
    research, selling, shares, rows = RESEARCH, SELLING, SHARES, []
    for i in range(5):
        for name in products:
            products[name] *= 1 + getattr(case, name)[i] / 100
        google *= 1 + case.google[i] / 100
        app *= 1 + case.app_store[i] / 100
        other *= 1 + case.other[i] / 100
        research *= 1 + case.research[i] / 100
        selling *= 1 + case.selling[i] / 100
        hardware, services = sum(products.values()), google + app + other
        sales = hardware + services
        service_profit = google + app * APP_STORE_MARGIN + other * case.other_margin[i] / 100
        gross = hardware * case.product_margin[i] / 100 + service_profit
        operating = gross - research - selling
        net = (operating + OTHER_INCOME[i]) * (1 - TAX)
        # Cash after stock pay and dividends buys shares. Shares cost more to replace when they
        # vest than the expense shows, and that gap comes out first. The multiple moves evenly
        # from today's forward figure to the exit.
        gap = (VESTED - STOCK_PAY) * research / RESEARCH
        spare = net * CASH_RATE - net * DIVIDEND / OWNER_2026 - gap
        if i == 0:
            start = price * shares / net
        multiple = start + (case.exit - start) * (i + 1) / 5
        opening = shares
        shares *= 1 - case.buyback * spare / (multiple * net)
        rows.append(
            dict(
                year=2027 + i,
                sales=sales,
                iphone=products["iphone"],
                services=services,
                gross=gross / sales,
                product=case.product_margin[i] / 100,
                service=service_profit / services,
                op=operating / sales,
                net=net,
                spare=spare,
                shares=(opening + shares) / 2,
                eps=net / ((opening + shares) / 2),
            )
        )
    return rows


def value(eps, multiple, rate):
    """Dividends at year ends 1 to 5 on evenly growing EPS, plus the exit, at a yearly rate."""
    growth, payout = (eps / OWNER_2026) ** 0.2, DIVIDEND / OWNER_2026
    paid = sum(OWNER_2026 * growth**n * payout / (1 + rate) ** n for n in range(1, 6))
    return paid + eps * multiple / (1 + rate) ** 5


def outcome(eps, multiple, price=PRICE):
    """Yearly return and the price for 15%."""
    low, high = -0.9, 2.0
    for _ in range(80):
        middle = (low + high) / 2
        low, high = (middle, high) if value(eps, multiple, middle) > price else (low, middle)
    return low, value(eps, multiple, 0.15)


def result(name, price=PRICE):
    """The case's rows, its yearly return and its price for 15%."""
    rows = forecast(CASES[name], price)
    return rows, *outcome(rows[-1]["eps"], CASES[name].exit, price)


def checks():
    b, bear, bull = CASES["Base"], CASES["Bear"], CASES["Bull"]
    yield "Base", b
    yield "Phone sales fall in 2028 as in 2019 (Bear path)", replace(b, iphone=bear.iphone)
    yield (
        "Memory stays high: product margin 35.5% throughout",
        replace(b, product_margin=(35.5,) * 5),
    )
    yield "Product margin back to 40% by 2031", replace(b, product_margin=(35.5, 36, 38, 39, 40))
    yield "Google payments halved in 2028", replace(b, google=(5, -50, 5, 5, 5))
    yield "Google payments end in 2028", replace(b, google=(5, -100, 0, 0, 0))
    yield "Courts cut App Store fees by a third", replace(b, app_store=(-5, -20, -10, 0, 0))
    yield "Other services as in Bull", replace(b, other=bull.other, other_margin=bull.other_margin)
    yield "R&D grows 12% a year after 2027", replace(b, research=(14, 12, 12, 12, 12))
    yield "Three quarters of spare cash buys shares", replace(b, buyback=0.75)
    yield "Exit at 25x", replace(b, exit=25)


def check_rows():
    for label, case in checks():
        eps = forecast(case)[-1]["eps"]
        yield label, eps, outcome(eps, case.exit)[0]


def history_checks():
    """Ten filed years against Base, percent a year."""

    def pace(first, last, years):
        return (last / first) ** (1 / years) - 1

    base = forecast(CASES["Base"])
    print("Ten filed years against Base")
    print(
        f"  Sales: FY16-26 {pace(215.639, 478.834, 10):.1%}, FY21-26 "
        f"{pace(365.817, 478.834, 5):.1%}, FY21-25 {pace(365.817, 416.161, 4):.1%}, "
        f"Base {pace(478.834, base[-1]['sales'], 5):.1%}"
    )
    print(
        f"  iPhone: FY18-26 {pace(164.888, 254.098, 8):.1%}, FY21-25 "
        f"{pace(191.973, 209.586, 4):.1%}, Base {pace(254.098, base[-1]['iphone'], 5):.1%}"
    )
    print(
        f"  Services: FY21-26 {pace(68.425, SERVICES, 5):.1%}, "
        f"Base {pace(SERVICES, base[-1]['services'], 5):.1%}"
    )
    print(
        f"  Owner EPS: FY16-26 {pace(2.0675, OWNER_2026, 10):.1%}, FY21-25 "
        f"{pace(5.615, 7.468, 4):.1%}, Base {pace(OWNER_2026, base[-1]['eps'], 5):.1%}"
    )
    print(
        f"  Shares: FY16-26 {pace(22.001, 14.720, 10):.1%}, "
        f"Base {pace(14.720, base[-1]['shares'], 5):.1%}"
    )
    print(
        f"  Operating margin: FY16 {60.024 / 215.639:.1%}, FY21 {108.949 / 365.817:.1%}, "
        f"FY26 {155.231 / 478.834:.1%}, Base 2031 {base[-1]['op']:.1%}"
    )
    cash = (
        85.0 / 94.7,
        102.4 / 99.8,
        88.8 / 97.0,
        97.1 / 104.0,
        (85.9 + 15.8) / 112.0,
        122.3 / 129.8,
    )
    print(
        "  Free cash after stock pay / owner profit, FY21-26 (Irish tax payment out of FY25): "
        + ", ".join(f"{c:.0%}" for c in cash)
        + f"; average {sum(cash) / 6:.0%}"
    )
    phone_9m, phone_9m_before = 56.994 + 54.3 + 57.583, 46.841 + 44.582 + 49.025
    print(
        f"  iPhone Jan-Sep 2026: sales {phone_9m / phone_9m_before - 1:.1%}, units (IDC) "
        f"{174.2 / (247.8 - 81.3) - 1:.1%}"
    )
    print(
        f"  Memory: 38.5% to 35.5% on 2027 products costs "
        f"${(base[0]['sales'] - base[0]['services']) * 0.03:.1f}B before tax, "
        f"${(base[0]['sales'] - base[0]['services']) * 0.03 * 0.83 / 14.72:.2f} a share"
    )
    print(
        f"  Google: {GOOGLE / 155.231:.0%} of operating profit, "
        f"${GOOGLE * 0.83 / 14.72:.2f} a share, "
        f"{GOOGLE * 0.83 / 14.72 / OWNER_2026:.0%} of EPS"
    )


def main():
    history_checks()
    for name in NAMES:
        rows, *_ = result(name)
        print(f"\n{name}, exit {CASES[name].exit}x")
        shown = ("gross", "product", "service", "op")
        for r in rows:
            print(
                "  "
                + "  ".join(f"{k} {v:.1%}" if k in shown else f"{k} {v:.2f}" for k, v in r.items())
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
    need = next(e / 100 for e in range(800, 6000) if outcome(e / 100, 25)[0] >= 0.15)
    print(f"EPS needed for 15% at 25x: {need:.2f}, {(need / OWNER_2026) ** 0.2 - 1:.1%} a year")


if __name__ == "__main__":
    main()
