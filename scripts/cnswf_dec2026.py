"""Constellation Software (CNSWF) Bear, Base and Bull, December 24, 2026.

Run uv run python scripts/cnswf_dec2026.py.
US$ millions and US$ per share, calendar years. The measure is FCFA2S, free cash flow available
to shareholders after minorities, without the part that follows the share prices of Asseco and
Sygnity. [filed] = annual reports 2016-25 and the Q3 2026 report on csisoftware.com; [est] mine.
Bear is one ordinary recession in 2029 (decision 301). Base and Bull are those of decision 293.
"""

import sqlite3
from bisect import bisect_right
from dataclasses import dataclass, replace
from datetime import date, timedelta
from pathlib import Path
from statistics import median

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 1992.00, 1905.05  # Dec 18 and Dec 22, 2026 closes
SHARES = 21.19153  # millions, filed; unchanged since 2021
YEARS = range(2027, 2032)

# 2026 starting point
OLD_2026 = 100.1  # carried: nine months filed 1,486 + Q4 635 [est]
# 7% on the $500M Optimal Blue note, owed but not paid [calc, filed]; tax relief is in cash tax
NOTE_INTEREST = 39.0
ASSECO_EXTRA = (
    69 - 40
) * 0.6065  # dividends 69 filed, share of profit about 40 a year, Topicus stake 60.65%
SALES_2026 = (
    10027 + 3177 * 1.17
)  # nine months filed; Q4 [est] grows as the nine months did, less currency
EBITA_2026 = 2539 + 990  # sales less costs before amortization: filed nine months; Q4 [est]

# Deals
PARENT = 0.87  # part of deals that is the parent's, from sales by unit [calc]
DEALS_2025 = 1579 * PARENT  # filed total
DEALS_2026 = 2900 * PARENT  # 2,311 filed to September + most of the 673 agreed since [est]
RAMP = (0.30, 0.80, 1.00)  # part of the full return earned in a deal's year 1, 2, 3 [cf, est]
BORROW = 0.04  # after tax, on 2026 spending above cash earned [cf]
PAYOUT = 4.0 / 97.5


OWNER_2026 = OLD_2026 - (NOTE_INTEREST + ASSECO_EXTRA) / SHARES  # after the two corrections


@dataclass(frozen=True)
class Case:
    organic: tuple  # sales growth without deals or currency, %
    pull: float  # cash flow change for each 1% of organic sales change
    recent: float  # full return on 2025 and 2026 deals, % a year after tax
    returns: tuple  # full return on each later year's deals, %
    price_to_sales: float  # paid for later deals
    exit: float
    spend: float | tuple = 1.0  # part of cash left after dividends that buys businesses


CASES = {
    # Base until 2028. Sales without deals shrink 3% and 2% in 2029-30, as in 2009-10 [filed].
    # Only 70% of cash finds deals in 2029: in 2020 it was $628M of $904M [filed, calc].
    "Bear": Case((1.5, 1.5, -3, -2, 1.5), 1.0, 13, (12.5, 12, 12, 11.5, 11), 1.6, 15,
                 spend=(1, 1, 0.7, 1, 1)),
    "Base": Case((1.5,) * 5, 1.0, 13, (12.5, 12, 12, 11.5, 11), 1.6, 20),
    "Bull": Case((3, 3.5, 4, 4, 4), 1.25, 15, (15,) * 5, 1.4, 25),
}


def forecast(case, price=PRICE, first=None):
    cash, sales = (first or OWNER_2026) * SHARES, SALES_2026
    opening, shares = cash, SHARES
    deals = [(2025, DEALS_2025, case.recent), (2026, DEALS_2026, case.recent)]
    forward, rows = None, []
    extra_2026 = max(DEALS_2026 - opening * (1 - PAYOUT), 0) * BORROW / 2
    carried = DEALS_2026 / PARENT / 1.5 / 2  # half a year of 2026's bought sales
    for i, year in enumerate(YEARS):
        old = cash * (1 + case.pull * case.organic[i] / 100)
        for bought, amount, rate in deals:
            age = year - bought
            if age < 3:
                old += amount * rate / 100 * (RAMP[age] - RAMP[age - 1])
        if i == 0:
            old -= extra_2026
        # This year's deals are paid from this year's cash and add to it: solve both together.
        spend = case.spend[i] if isinstance(case.spend, tuple) else case.spend
        share = spend * (1 - PAYOUT)
        cash = old / (1 - share * case.returns[i] / 100 * RAMP[0])
        amount = share * cash
        deals.append((year, amount, case.returns[i]))
        bought_sales = amount / PARENT / case.price_to_sales
        sales = sales * (1 + case.organic[i] / 100) + carried + bought_sales / 2
        carried = bought_sales / 2
        if forward is None:
            forward = price * SHARES / cash
        spare = max(cash * (1 - PAYOUT) - amount, 0)  # overspending is borrowed, not paid in shares
        multiple = forward + (case.exit - forward) * (i + 1) / 5
        shares *= 1 - spare / (multiple * cash)
        rows.append(
            dict(
                year=year,
                sales=sales,
                margin=cash / sales * EBITA_2026 / (OWNER_2026 * SHARES),
                cash=cash,
                deals=amount,
                all_deals=amount / PARENT,
                shares=shares,
                eps=cash / shares,
            )
        )
    return rows


def outcome(eps, multiple, price=PRICE, first=None):
    """Yearly return and the price for 15%: exit value plus dividends at year ends 1 to 5."""
    first = first or OWNER_2026
    growth = (eps / first) ** 0.2

    def value(rate):
        paid = sum(PAYOUT * first * growth**t / (1 + rate) ** t for t in range(1, 6))
        return paid + eps * multiple / (1 + rate) ** 5

    low, high = -0.9, 2.0
    for _ in range(100):
        middle = (low + high) / 2
        low, high = (middle, high) if value(middle) > price else (low, middle)
    return low, value(0.15)


def result(name, price=PRICE):
    rows = forecast(CASES[name], price)
    return rows, *outcome(rows[-1]["eps"], CASES[name].exit, price)


def checks():
    b, bear, bull = CASES["Base"], CASES["Bear"], CASES["Bull"]
    yield "Base", b, None
    yield "Sales without deals shrink, as in Bear", replace(b, organic=bear.organic), None
    yield (
        "Customers leave, as in the AI stress test",
        replace(b, organic=OLD_BEAR.organic, pull=OLD_BEAR.pull),
        None,
    )
    yield "No growth without deals", replace(b, organic=(0,) * 5), None
    yield "Organic growth 3% (the 2021-25 average is 3.6%)", replace(b, organic=(3,) * 5), None
    yield (
        "New deals earn 8% to 10%, as in the AI stress test",
        replace(b, recent=OLD_BEAR.recent, returns=OLD_BEAR.returns),
        None,
    )
    yield "New deals earn 15%, as in Bull", replace(b, recent=15, returns=bull.returns), None
    yield "Only 70% of cash finds deals, rest buys shares", replace(b, spend=0.7), None
    yield "Spends 15% more than it earns, borrowed", replace(b, spend=1.15), None
    yield "2026 cash drain was only timing (+$5.9)", b, OWNER_2026 + 125 / SHARES
    yield "Start from the old $100.1", b, OLD_2026
    yield "Exit at 15x", replace(b, exit=15), None
    yield "Exit at 25x", replace(b, exit=25), None


# The Bear of decision 293: AI breaks the moat, so it keeps its 12x
OLD_BEAR = Case((0, -1, -2, -3, -3), 1.5, 10, (10, 9, 8, 8, 8), 1.6, 12)


def stress():
    yield "AI replaces custom software (the old Bear)", OLD_BEAR


def stress_rows(price=PRICE):
    """Each test has its own exit, which prices the buybacks too. None is a case."""
    for label, case in stress():
        eps = forecast(case, price)[-1]["eps"]
        yield label, case.exit, eps, outcome(eps, case.exit, price)[0]


def check_rows(price=PRICE):
    for label, case, first in checks():
        rows = forecast(case, price, first)
        eps = rows[-1]["eps"]
        if case.spend > 1:  # interest on the borrowed part, average of the five years' build-up
            eps -= sum((r["deals"] - r["cash"] * (1 - PAYOUT)) for r in rows) * BORROW / SHARES
        yield label, eps, outcome(eps, case.exit, price, first)[0]


# ---- Filed history -------------------------------------------------------------------------
# total deal price, cash that came with the businesses, debt and minorities taken on,
# sales the bought businesses had before purchase (the growth tables' pro forma adjustment)
DEAL = {
    2016: (211, 36, 0, 273),
    2017: (330, 44, 0, 271),
    2018: (631, 118, 0, 511),
    2019: (688, 118, 0, 483),
    2020: (628, 97, 0, 587),
    2021: (1517, 153, 95, 787),
    2022: (1875, 216, 64, 1614),
    2023: (2609, 152, 5, 1377),
    2024: (1793, 165, 105, 1443),
    2025: (1579, 172, 8, 1111),
    2026: (2311, 188, 64, 1242),
}  # 2026: nine months
STAKES_2025 = 436 + 86  # Asseco and Sabre at cost
# profit before amortization after lease interest, current tax, interest on debt
PROFIT = {
    2016: (530, 85, 20),
    2021: (1390 - 9, 257, 50),
    2025: (3077 - 16, 606, 240),
    "Sep 26": (3400 - 18, 689, 259),
}
# growth without deals and currency, all sales, % (2016 to 2025, then nine months 2026)
ORGANIC = {
    2016: 2,
    2017: 3,
    2018: 2,
    2019: 1,
    2020: -3,
    2021: 5,
    2022: 3,
    2023: 5,
    2024: 2,
    2025: 3,
    2026: 1,
}
FCFA2S = {
    2016: 427,
    2017: 438,
    2018: 559,
    2019: 590,
    2020: 989,
    2021: 883,
    2022: 853,
    2023: 1160,
    2024: 1472,
    2025: 1683,
}
YEAR_END = {
    2016: 457.41,
    2017: 605.00,
    2018: 638.00,
    2019: 974.08,
    2020: 1303.04,
    2021: 1859.68,
    2022: 1558.07,
    2023: 2484.65,
    2024: 3099.00,
    2025: 2399.74,
}
QUARTERS = [
    ("2017-09-30", 99),
    ("2017-12-31", 143),
    ("2018-03-31", 242),
    ("2018-06-30", 27),
    ("2018-09-30", 112),
    ("2018-12-31", 178),
    ("2019-03-31", 250),
    ("2019-06-30", 12),
    ("2019-09-30", 134),
    ("2019-12-31", 193),
    ("2020-03-31", 311),
    ("2020-06-30", 190),
    ("2020-09-30", 181),
    ("2020-12-31", 307),
    ("2021-03-31", 269),
    ("2021-06-30", 145),
    ("2021-09-30", 226),
    ("2021-12-31", 244),
    ("2022-03-31", 324),
    ("2022-06-30", 12),
    ("2022-09-30", 229),
    ("2022-12-31", 290),
    ("2023-03-31", 453),
    ("2023-06-30", 14),
    ("2023-09-30", 367),
    ("2023-12-31", 325),
    ("2024-03-31", 446),
    ("2024-06-30", 182),
    ("2024-09-30", 362),
    ("2024-12-31", 482),
    ("2025-03-31", 510 + 66),
    ("2025-06-30", 220 + 67),
    ("2025-09-30", 529 - 25),
    ("2025-12-31", 423 + 144),
    ("2026-03-31", 733 - 122),
    ("2026-06-30", 345 + 9),
    ("2026-09-30", 443 + 77),
]  # 2025 on: share-price part removed


def net(year):
    total, cash, taken_on, _ = DEAL[year]
    return total - cash + taken_on


def price_paid(years):
    return sum(net(y) for y in years) / sum(DEAL[y][3] for y in years)


def after_tax(key):
    profit, tax, interest = PROFIT[key]
    return profit - tax - 0.25 * interest


def deal_return(a, b):
    """Gain in after-tax profit, less growth without deals, over money spent in between."""
    spent = net(a) / 2 + net(b) / 2 + sum(net(y) for y in range(a + 1, b))
    grown = 1.0
    for y in range(a + 1, b + 1):
        grown *= 1 + ORGANIC[y] / 100
    return (after_tax(b) - after_tax(a) * grown) / spent, spent


def multiples():
    path = Path(__file__).resolve().parents[1] / "data/terminal.db"
    if not path.exists():
        return []
    with sqlite3.connect(f"file:{path}?mode=ro", uri=True) as conn:
        prices = conn.execute(
            "SELECT date, close FROM prices WHERE ticker='CNSWF' AND date <= "
            "'2026-12-18' ORDER BY date"
        ).fetchall()
    known = [
        str(date.fromisoformat(d) + timedelta(days=65 if d.endswith("12-31") else 38))
        for d, _ in QUARTERS[3:]
    ]
    year = [sum(v for _, v in QUARTERS[i - 3 : i + 1]) / SHARES for i in range(3, len(QUARTERS))]
    return [(d, p / year[bisect_right(known, d) - 1]) for d, p in prices if d >= known[0]]


def main():
    print(
        f"2026: {OLD_2026} - note interest {NOTE_INTEREST / SHARES:.2f} - Asseco extra "
        f"{ASSECO_EXTRA / SHARES:.2f} = {OWNER_2026:.2f}; sales {SALES_2026:.0f}, margin "
        f"{EBITA_2026 / SALES_2026:.1%}"
    )
    print("\nWhat deals earned")
    for years in (range(2016, 2021), range(2021, 2026), (2025, 2026)):
        print(
            f"  {years[0]}-{years[-1]}: paid {price_paid(years):.2f}x sales, "
            f"{sum(DEAL[y][0] for y in years)} in total"
        )
    margin = after_tax("Sep 26") / 13204
    print(
        f"  after-tax margin, year to Sep 26: {margin:.1%}; so a deal at 1.0x / 1.4x / 1.5x / "
        f"1.8x earns {margin:.1%} / {margin / 1.4:.1%} / {margin / 1.5:.1%} / {margin / 1.8:.1%}"
    )
    for a, b in ((2016, 2021), (2021, 2025)):
        rate, spent = deal_return(a, b)
        print(f"  {a} to {b}: spent {spent:.0f}, return {rate:.1%}")
    five = sum(DEAL[y][0] for y in range(2021, 2026)) + STAKES_2025
    print(
        f"  2021-25 deals and stakes {five}, against FCFA2S "
        f"{sum(FCFA2S[y] for y in range(2021, 2026))}"
    )
    print(
        "\nYear-end price / reported FCFA2S",
        {y: round(YEAR_END[y] / (FCFA2S[y] / SHARES), 1) for y in FCFA2S},
        "median",
        round(median(YEAR_END[y] / (FCFA2S[y] / SHARES) for y in FCFA2S), 1),
    )
    daily = multiples()
    if daily:
        low = min(daily, key=lambda r: r[1])
        print(
            f"Daily from {daily[0][0]}: median {median(m for _, m in daily):.1f}, low {low}, "
            f"last {daily[-1][1]:.1f}"
        )
        for a, b in (("2018", "2020"), ("2021", "2024"), ("2025", "2025"), ("2026", "2026")):
            part = [m for d, m in daily if a <= d[:4] <= b]
            print(f"  {a}-{b}: median {median(part):.1f}, low {min(part):.1f}")
    print(f"Today on corrected 2026: {PRICE / OWNER_2026:.1f}x, {LATEST / OWNER_2026:.1f}x")
    for name in NAMES:
        rows, *_ = result(name)
        print(f"\n{name}, exit {CASES[name].exit}x")
        for r in rows:
            print(
                "  "
                + "  ".join(
                    f"{k} {v:.1%}" if k == "margin" else f"{k} {v:.2f}" for k, v in r.items()
                )
            )
        print(
            f"  five-year deals {sum(r['all_deals'] for r in rows):.0f} in total, "
            f"{sum(r['deals'] for r in rows):.0f} parent's part"
        )
        for price in (PRICE, LATEST):
            eps = forecast(CASES[name], price)[-1]["eps"]
            print(
                f"  at ${price}: {eps:.1f}",
                {
                    m: "{:.1%}, ${:.0f}".format(*outcome(eps, m, price))
                    for m in (12, 15, 18, 20, 22, 25)
                },
            )
    print()
    for label, eps, rate in check_rows():
        print(f"{label}: {eps:.1f}, {rate:.1%}")

    print("\nStress tests, not cases")
    for label, multiple, eps, rate in stress_rows():
        print(f"{label}, at {multiple}x: 2031 EPS {eps:.2f}, {rate:.1%}")


if __name__ == "__main__":
    main()
