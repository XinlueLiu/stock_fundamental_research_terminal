"""Mastercard Bear, Base and Bull, December 23, 2026.

Run uv run python scripts/ma_dec2026.py.
US$ billions and US$ per share, calendar years. Owner profit is Mastercard's adjusted profit (stock
pay is already a cost in it), without acquisition amortization, less a normal year of the
legal, layoff and similar costs it leaves out.
[filed] = 10-Q of Oct 29, 2026 or the 10-Ks; [cf] = December 13 report; the rest [est].
"""

from dataclasses import dataclass, replace

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 654.80, 669.88  # Dec 18 and Dec 22, 2026 closes
YEARS = range(2027, 2032)
SALES = 37.371  # 2026: nine months 27.482 [filed] and the consensus for Q4
ADJUSTED_2026 = 14.94 + 5.20  # nine months [filed] and Q4 consensus [cf]
SHARES = 878.0  # millions, diluted, 2026 average
AMORTIZATION = 0.34  # acquired only, before tax: filed values over filed lives [calc]
LEFT_OUT_2026 = 3.0  # normal yearly left-out costs, % of adjusted profit; filed 2021-26: 2.9
OWNER_2026 = 19.85  # adjusted 20.14, plus 0.31 of amortization, less 0.60 left out [calc]
TAX = 0.20  # filed, adjusted: 19.8% in nine months, 20.1% in Q3
INTEREST_2026 = (0.653 - 0.257) / 0.75  # filed nine months, net, for a full year
INTEREST = 0.60  # net, a year; the June bond counts for a full year
STOCK_PAY = 0.019  # of sales; filed nine months 0.525 on 27.482
PAYOUT = 0.176  # $4.00 declared for 2027 [cf] over 2027 owner EPS; then grows with EPS

# Filed, US$ billions, 2020-25
OPERATING_CASH = (7.224, 9.463, 11.195, 11.980, 14.780, 17.648)
SOFTWARE = (0.369, 0.407, 0.655, 0.717, 0.720, 0.726)
PROPERTY = (0.339, 0.407, 0.442, 0.371, 0.474, 0.489)
REPORTED_NET = (6.411, 8.687, 9.930, 11.195, 12.874, 14.968)
LEGAL = (0.067, 0.074, 0.263, 0.376, 0.495, 0.357)  # after tax
ADJUSTED_NET = (6.463, 8.333, 10.342, 11.607, 13.541, 15.415)
NINE_MONTHS = (11.859 - 0.474 - 0.667, 13.208)  # the same cash, adjusted profit
PAST_DEALS = (0.989, 4.436, 0.313, 0, 2.511, 0)
DEALS = 1.4  # a year, taken from buybacks; the 2020-26 average


@dataclass(frozen=True)
class Case:
    services: tuple  # points of sales growth, services against Base
    routing: tuple  # points of growth, US card-routing law
    rebates: tuple  # points of growth, bigger rebates to banks
    agents: tuple  # points of growth, AI agents and stablecoins
    margin: tuple  # adjusted operating margin, %
    left_out: float  # legal, layoffs and similar, % of adjusted profit
    conversion: float  # cash after property and software, % of owner profit
    exit: float


FLAT = (0,) * 5
BASE_GROWTH = (12, 11, 10.5, 10, 9.5)  # [cf]
CASES = {
    "Bear": Case((-1.5,) * 5, (0, 0, -2, -1, -1), (-1,) * 5, (0, -0.5, -1, -1.5, -1.5),
                 (60, 59, 58, 57, 56.5), 4.5, 90, 20),
    "Base": Case(FLAT, FLAT, FLAT, FLAT, (61, 61.4, 61.8, 62.2, 62.6), 3.0, 95, 25),
    "Bull": Case((1.5,) * 5, FLAT, FLAT, (0, 0.5, 0.5, 0.5, 0.5),
                 (61.2, 61.9, 62.6, 63.3, 64), 2.0, 95, 25),
}


def margin_2026():
    """Adjusted operating margin implied by the 2026 EPS."""
    return (ADJUSTED_2026 * SHARES / 1000 / (1 - TAX) + INTEREST_2026) / SALES


def growth(case):
    return [sum(parts) for parts in zip(BASE_GROWTH, case.services, case.routing, case.rebates,
                                        case.agents, strict=True)]


def forecast(case, price=PRICE):
    sales, shares, rows, start = SALES, SHARES, [], price / OWNER_2026
    for i, year in enumerate(YEARS):
        sales *= 1 + growth(case)[i] / 100
        adjusted = (sales * case.margin[i] / 100 - INTEREST) * (1 - TAX)
        net = adjusted * (1 - case.left_out / 100) + AMORTIZATION * (1 - TAX)
        # Cash earned, less dividends, buys shares at a multiple moving evenly to the exit; the
        # first part only cancels the shares given to staff.
        spent = net * case.conversion / 100 - PAYOUT * net - DEALS - STOCK_PAY * sales
        multiple = start + (case.exit - start) * (i + 1) / 5
        shares *= 1 - spent / (multiple * net)
        rows.append(dict(year=year, sales=sales, op=case.margin[i] / 100, net=net, shares=shares,
                         eps=net / shares * 1000))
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
    yield "Routing law passes", replace(b, routing=bear.routing)
    yield "Bigger rebates, as in Bear", replace(b, rebates=bear.rebates)
    yield "AI agents and stablecoins take payments", replace(b, agents=bear.agents)
    yield "Services slow, as in Bear", replace(b, services=bear.services)
    yield "Services stay fast, as in Bull", replace(b, services=bull.services)
    yield "Margin stays at the 2026 level", replace(b, margin=(margin_2026() * 100,) * 5)
    yield "Left-out costs not counted", replace(b, left_out=0)
    yield "Cash is 85% of profit", replace(b, conversion=85)
    yield "Exit at 20×", replace(b, exit=20)


def check_rows():
    for label, case in checks():
        eps = forecast(case)[-1]["eps"]
        yield label, eps, outcome(eps, case.exit)[0]


def main():
    print("Filed cross-checks")
    cash = [o - s - p for o, s, p in zip(OPERATING_CASH, SOFTWARE, PROPERTY, strict=True)]
    print("  Cash after property and software, % of reported profit",
          [f"{c / n:.0%}" for c, n in zip(cash, REPORTED_NET, strict=True)],
          f"2020-25 {sum(cash) / sum(REPORTED_NET):.0%}")
    print(f"  Same cash, % of adjusted profit: 2020-25 {sum(cash) / sum(ADJUSTED_NET):.0%}, "
          f"with nine months of 2026 "
          f"{(sum(cash) + NINE_MONTHS[0]) / (sum(ADJUSTED_NET) + NINE_MONTHS[1]):.0%}, "
          f"nine months alone {NINE_MONTHS[0] / NINE_MONTHS[1]:.0%}")
    print("  Legal alone, % of adjusted profit",
          [f"{a / b:.1%}" for a, b in zip(LEGAL, ADJUSTED_NET, strict=True)],
          f"2021-25 {sum(LEGAL[1:]) / sum(ADJUSTED_NET[1:]):.1%}")
    print(f"  Deals 2020 to Sep 2026, a year {(sum(PAST_DEALS) + 1.372) / 6.75:.2f}")
    print(f"  Today's multiple of owner EPS {PRICE / OWNER_2026:.1f}x; margin {margin_2026():.1%}")
    credit = 0.29 * 0.53  # US part of sales, credit part of US volume
    print(f"  US credit {credit:.1%} of sales; routing law, 85% at big banks, 20% of volume lost, "
          f"rest 10% cheaper: {credit * 0.85 * 0.28:.1%}")
    left_out = ADJUSTED_2026 * LEFT_OUT_2026 / 100
    extra = AMORTIZATION * (1 - TAX) / SHARES * 1000
    print(f"  2026 owner EPS {ADJUSTED_2026:.2f} + {extra:.2f} - {left_out:.2f} = "
          f"{ADJUSTED_2026 + extra - left_out:.2f}")
    for name in NAMES:
        print(f"\n{name}, exit {CASES[name].exit}x, growth {growth(CASES[name])}")
        for r in result(name)[0]:
            print("  " + "  ".join(f"{k} {v:.1%}" if k == "op" else f"{k} {v:.2f}"
                                   for k, v in r.items()))
        for price in (PRICE, LATEST):
            end = forecast(CASES[name], price)[-1]["eps"]
            print(f"  at ${price}: EPS {end:.2f}", {m: "{:.1%}, ${:.0f}".format(
                *outcome(end, m, price)) for m in (20, 22, 25, 30)})
    print()
    for label, eps, rate in check_rows():
        print(f"{label}: 2031 EPS {eps:.2f}, {rate:.1%}")


if __name__ == "__main__":
    main()
