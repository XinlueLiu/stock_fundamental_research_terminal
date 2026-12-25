"""Berkshire Hathaway (BRK-B) Bear, Base and Bull, December 24, 2026 (decision 306).

Run uv run python scripts/brkb_dec2026.py. US$ billions and US$ per class B share, calendar years,
after tax unless said. The stories, the evidence for each lever and the sources are in
companies/phase_research/Group-8-Standalones/BRKB-Phases-1-4-Dec24-2026-r2.md.

A share is worth a multiple of the operating businesses' EPS plus the investments. EPS holds the
railroad, the utilities, manufacturing, service and retailing ("shops") and insurance underwriting.
Investments are cash, bonds and shares at market value, less tax on share gains and the parent's own
debt. So interest, dividends and the profit share of Kraft Heinz and Occidental are not in EPS.
[filed] = 2025 10-K and Q3 2026 10-Q; [est] = assumption.
"""

import sys
from dataclasses import dataclass, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

from ordinary_bears_dec2026 import outcome

DEC18, DEC22, DEC24 = CLOSES = (576.17, 584.17, 587.84)
START = DEC22  # the shares it owns and the buyback prices start from this day
YEARS = range(2027, 2032)
TAX = 0.21
SHARES, AVERAGE_2026 = 2.12452, 2.1465  # October 28, 2026 [filed]; the year's average [est]

# 2026 profit: nine months [filed] plus the fourth quarter [est]
RAIL, POWER, SHOPS, INSURING = 4.664 + 1.52, 3.617 + 0.76, 11.711 + 3.77, 4.800 + 1.40
OWNER_2026 = (RAIL + POWER + SHOPS + INSURING) / AVERAGE_2026
PREMIUMS = 83.6  # property and casualty, 2025 [filed]; 2026 about the same [est]
OLD_CLAIMS, LIFE = 1.4, 0.3  # before tax, a year [est from filed]
HOMES = 0.3  # the rest of Taylor Morrison's first full year [est]

DELTA = 0.31  # Delta shares bought December 16-18 [filed]
CASH = 352.3 + 10 - DELTA  # September 30 [filed] plus the fourth quarter's cash [est]
BONDS, DEBT, BOOK = 17.1, 20.4, 761.4  # debt is the parent's own; equity [filed]
STOCKS, COST = 335.5, 108.5 + DELTA  # September 30 [filed]
HELD = 7.40 + 14.66  # Kraft Heinz and Occidental common shares at market [filed]
PARENT_COSTS = 0.133 * 4 / 3  # interest and head office, a year [filed]
DIVIDENDS, BOND_YIELD = 0.015, 0.045  # of value, a year [est]
DIVIDEND_TAX = 0.13  # [est]

# US$ billions at September 30 [filed 13F; Japan 10-K 2025 in five equal parts], then the prices of
# September 30 and December 18, 22 and 24. No currency move is counted for the yen prices.
HOLDINGS = {
    "Apple": (75.9, 333.02, 337.76, 341.54, 345.67),
    "American Express": (46.1, 304.10, 302.22, 300.29, 306.66),
    "Alphabet A": (18.2, 344.08, 282.49, 289.92, 292.91),
    "Alphabet C": (18.2, 340.74, 278.61, 286.02, 289.20),
    "Coca-Cola": (34.4, 86.08, 93.38, 93.28, 94.07),
    "Bank of America": (24.8, 54.43, 46.56, 46.53, 47.45),
    "Chevron": (17.2, 204.21, 200.57, 208.29, 209.73),
    "Moody's": (11.2, 454.13, 471.27, 481.79, 485.50),
    "Chubb": (11.1, 325.25, 354.56, 359.12, 362.98),
    "Delta": (5.4, 83.46, 81.65, 82.29, 84.25),
    "Mitsubishi": (7.08, 4769, 4961, 5135, 5055),
    "Itochu": (7.08, 2207.5, 2259, 2361, 2334),
    "Mitsui": (7.08, 4930, 4572, 4775, 4770),
    "Sumitomo": (7.08, 1770, 1604, 1671.5, 1666.5),
    "Marubeni": (7.08, 4824, 4571, 4660, 4676),
}
APPLE_BASE = 22 * 12.84  # its price in 2031 in our own Base (aapl_dec2026.py)


@dataclass(frozen=True)
class Levers:
    exit: float
    rail: tuple = (0.045,) * 5  # profit growth, a year
    power: tuple = (0.06,) * 5
    shops: tuple = (0.04,) * 5
    premiums: float = 0.03
    combined: tuple = (0.92, 0.925, 0.93, 0.93, 0.93)  # claims and costs over premiums
    slump: tuple = (0, 0, 0)  # part of railroad, shops and underwriting profit lost in 2029
    deals: float = 10  # a year
    deal_yield: float = 0.06  # first full year
    buybacks: tuple = (12,) * 5
    price_growth: float = 0.04  # of its own shares, for the price it buys back at
    discount: tuple = (0,) * 5  # below that price in a slump
    net_stocks: float = 5  # shares bought less sold, a year
    stock_prices: tuple = (0.05,) * 5
    bills: tuple = (0.044, 0.0435, 0.0385, 0.035, 0.034)  # Fed path, December 9
    capex: float = 8.5  # above depreciation, growing 4% a year
    wildfire: float = 1.5  # 2028


BASE = Levers(19)
BEAR = replace(
    BASE, exit=15,
    # Railroad: average of 2016 and 2020; shops: 2020; underwriting: 2008 [filed]
    slump=(((1 - 3569 / 4248) + (1 - 5161 / 5481)) / 2, 1 - 8300 / 9372, 1 - 1805 / 2184),
    buybacks=(12, 12, 20, 20, 12), discount=(0, 0, 0.2, 0.2, 0),
    stock_prices=(0.05, 0.05, -0.25, 0.12, 0.08),
    bills=(0.044, 0.0435, 0.0185, 0.015, 0.024))
BULL = replace(
    BASE, exit=22, rail=(0.08,) * 5, power=(0.09,) * 5, shops=(0.06,) * 5, premiums=0.04,
    combined=(0.91,) * 5, deals=22, deal_yield=0.07, buybacks=(20,) * 5, price_growth=0.07,
    stock_prices=(0.08,) * 5, capex=10.5, wildfire=0)
CASES = {"Bear": BEAR, "Base": BASE, "Bull": BULL}


def stocks_on(price):
    """The shares it owns on the day of a December close; smaller holdings stay at September 30."""
    i = 2 + CLOSES.index(price)
    return STOCKS + DELTA + sum(h[0] * (h[i] / h[1] - 1) for h in HOLDINGS.values())


def investments(cash, stocks, cost, held):
    return cash + BONDS + stocks - TAX * (stocks - cost) + held - DEBT


def today(price=START):
    """Investments a share on the day of a December close."""
    return investments(CASH, stocks_on(price), COST, HELD) / SHARES


def underwriting(premiums, combined):
    return (premiums * (1 - combined) - OLD_CLAIMS + LIFE) * (1 - TAX)


NORMAL = RAIL + POWER + SHOPS + underwriting(PREMIUMS, 0.93)  # profit in a normal insurance year


def price_paid(price):
    """What a close pays for each part, a share, and the multiple left for the businesses."""
    cash = (CASH + BONDS - DEBT) / SHARES
    shares = today(price) - cash
    business = price - cash - shares
    return cash, shares, business, business * SHARES / NORMAL


def businesses(v):
    """Profit of each operating business. A slump lowers the level; growth goes on from there."""
    rail, power, shops, bought, premiums = RAIL, POWER, SHOPS, 0.0, PREMIUMS
    half = v.deals * v.deal_yield / 2  # a deal earns half a year at first
    for t, year in enumerate(YEARS):
        hit = v.slump if year == 2029 else (0, 0, 0)
        rail *= (1 + v.rail[t]) * (1 - hit[0])
        power *= 1 + v.power[t]
        shops = (shops * (1 + v.shops[t]) + (HOMES if t == 0 else 0)) * (1 - hit[1])
        bought = bought * (1 + v.shops[t]) * (1 - hit[1]) + half
        premiums *= 1 + v.premiums
        lost = v.slump[2] * {2029: 1, 2030: 0.5}.get(year, 0)  # half is back after a year
        insuring = underwriting(premiums, v.combined[t]) * (1 - lost)
        yield dict(year=year, rail=rail, power=power, shops=shops, bought=bought,
                   insuring=insuring, profit=rail + power + shops + bought + insuring)
        bought += half


def forecast(v):
    """Yearly rows. What the businesses and the investments earn pays for new plant, deals, shares
    and buybacks; the rest is added to cash."""
    cash, stocks, cost, held, shares = CASH, stocks_on(START), COST, HELD, SHARES
    rows = []
    for t, row in enumerate(businesses(v)):
        spent = v.capex * 1.04**t + PARENT_COSTS + v.deals + v.net_stocks + v.buybacks[t]
        spent += v.wildfire if row["year"] == 2028 else 0
        kept = row["profit"] - spent
        interest = (cash + kept / 2) * v.bills[t] + BONDS * BOND_YIELD
        income = interest * (1 - TAX) + (stocks + held) * DIVIDENDS * (1 - DIVIDEND_TAX)
        cash += kept + income
        stocks = stocks * (1 + v.stock_prices[t]) + v.net_stocks
        cost += v.net_stocks
        held *= 1 + v.stock_prices[t]
        bought_back = v.buybacks[t] / (
            START * (1 + v.price_growth) ** (t + 0.5) * (1 - v.discount[t]))
        eps = row["profit"] / (shares - bought_back / 2)
        shares -= bought_back
        rows.append(dict(row, eps=eps, income=income, spent=spent, cash=cash, stocks=stocks,
                         held=held, cost=cost, shares=shares,
                         investments=investments(cash, stocks, cost, held) / shares))
    return rows


def rate(v, price=START, multiple=None, cash_worth=1.0):
    """Return a year and the price for 15%. `cash_worth`: what buyers give for a dollar of cash."""
    last = forecast(v)[-1]
    worth = (multiple or v.exit) * last["eps"] + last["investments"]
    worth -= (1 - cash_worth) * last["cash"] / last["shares"]
    return outcome([0] * len(YEARS), worth, price)


def result(name, price=START):
    """Yearly rows, return a year and the price for 15% a year."""
    return forecast(CASES[name]), *rate(CASES[name], price)


def stress():
    near_zero = (0.044, 0.0435, 0.004, 0.001, 0.001)
    tech = sum(HOLDINGS[k][0] for k in ("Apple", "Alphabet A", "Alphabet C")) / STOCKS
    return {
        "Buyers pay 13.4×, as in September 2026": replace(BASE, exit=13.4),
        "The shares it owns do not rise for five years": replace(BASE, stock_prices=(0,) * 5),
        "Car insurance price war, claims and costs at 97%": replace(
            BASE, combined=(0.92, 0.95, 0.97, 0.97, 0.97)),
        "Its two big technology holdings halve": replace(
            BASE, stock_prices=(0.05 - 0.5 * tech, *(0.05,) * 4)),
        "Bill rates near zero from 2029": replace(BASE, bills=near_zero),
        # 5 points a year for three years [est]; no filing gives a figure
        "UP-NS approved, railroad earns about 14% less": replace(
            BASE, rail=(0.045, 0.045, *(0.045 - 0.05,) * 3)),
        # 1,889 claimants at the average of the $1.25B awarded to 201 [filed]
        "Another $11.7B wildfire bill, before tax": replace(BASE, wildfire=11.7 * (1 - TAX)),
        # Railroad: CP's worst fall; the rest: Berkshire's own 2007-09 [filed]
        "A full 2008-09 in 2029, at 15×": replace(
            BEAR, slump=(1 - 900 / 1161, 1 - 1113 / 2353, 1 - 1013 / 2184), bills=near_zero,
            stock_prices=(0.05, 0.05, -0.38, 0.23, 0.13)),
    }


def pace():
    """Growth a year of railroad, utilities and shops, deals included, 2019 [filed] to 2026."""
    return ((RAIL + POWER + SHOPS) / (5.481 + 2.840 + 9.372)) ** (1 / 7) - 1


def checks():
    """Returns a year at the December 22 close, shown beside Base."""
    same = (pace(),) * 5
    stocks = stocks_on(START)
    apple_now = HOLDINGS["Apple"][3]
    apple = HOLDINGS["Apple"][0] * apple_now / HOLDINGS["Apple"][1] / stocks
    fall = (APPLE_BASE / apple_now) ** 0.2 - 1
    with_apple = (0.05 * (1 - apple) + fall * apple,) * 5
    return {
        "Pace of 2019-26 goes on": rate(
            replace(BASE, rail=same, power=same, shops=same, deal_yield=0))[0],
        "Nothing spent on deals or shares": rate(
            replace(BASE, deals=0, buybacks=(0,) * 5, net_stocks=0))[0],
        "New deals earn 4%": rate(replace(BASE, deal_yield=0.04))[0],
        "Apple follows our own Base": rate(replace(BASE, stock_prices=with_apple))[0],
        "Old method, 19x interest too": old_method(),
    }


def old_method():
    """Base with 19x on all profit but dividends, plus the shares it owns."""
    last = forecast(BASE)[-1]
    dividends = (last["stocks"] / 1.05 + last["held"] / 1.05) * DIVIDENDS * (1 - DIVIDEND_TAX)
    owned = last["stocks"] - TAX * (last["stocks"] - last["cost"]) + last["held"]
    worth = (BASE.exit * (last["profit"] + last["income"] - dividends) + owned) / last["shares"]
    return (worth / START) ** 0.2 - 1


def price_to_book():
    """Today and Base in 2031."""
    rows, last = forecast(BASE), forecast(BASE)[-1]
    gains = last["stocks"] - last["cost"] - (stocks_on(START) - COST)
    book = BOOK + sum(r["profit"] + r["income"] - PARENT_COSTS for r in rows)
    book += gains * (1 - TAX) - sum(BASE.buybacks) - BASE.wildfire
    worth = BASE.exit * last["eps"] + last["investments"]
    return START * SHARES / BOOK, worth * last["shares"] / book


def main():
    print(f"2026 EPS of the businesses {OWNER_2026:.2f}; closes {CLOSES}")
    for price in CLOSES:
        print("{}: cash ${:.0f}, shares ${:.0f}, businesses ${:.0f} at {:.1f}x".format(
            price, *price_paid(price)))
    for name, case in CASES.items():
        rows, _, entry = result(name)
        print(f"\n{name}, {case.exit}x: 15% price ${entry:.0f};",
              " / ".join(f"{rate(case, p)[0]:.1%}" for p in CLOSES))
        for row in rows:
            print("  ", " ".join(f"{k} {x:.2f}" for k, x in row.items() if k != "year"))
        for x in (13.4, 15, 17, 19, 22):
            print(f"   {x}x:", " / ".join(f"{rate(case, p, x)[0]:.1%}" for p in CLOSES))
    print("\nBase, cash at 70 cents:",
          " / ".join(f"{rate(BASE, p, cash_worth=0.7)[0]:.1%}" for p in CLOSES))
    print("Price to book, now and 2031: {:.2f}, {:.2f}".format(*price_to_book()))
    for label, r in checks().items():
        print(f"{label}: {r:.1%}")
    print("\nStress tests, not cases")
    for label, case in stress().items():
        print(f"{label}: EPS {forecast(case)[-1]['eps']:.2f},",
              " / ".join(f"{rate(case, p)[0]:.1%}" for p in CLOSES))


if __name__ == "__main__":
    main()
