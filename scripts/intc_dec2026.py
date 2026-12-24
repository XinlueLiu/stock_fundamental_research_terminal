"""Intel Bear, Base and Bull on the hyperscalers' spending paths, December 24, 2026.

Run uv run python scripts/intc_dec2026.py. US$ billions and US$ per share.
Owner profit counts stock pay as a cost; acquisition amortization and one-offs are out.
Operating margin = margin before depreciation less depreciation, which follows spending.
Because stock pay is already a cost (and is taken from cash), it adds no shares here.
"""

import sys
from dataclasses import dataclass, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

import avgo_dec2026

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 58.80, 56.87  # Dec 18 and Dec 22, 2026 closes
OWNER_2026 = 1.06  # companies/INTC/scenarios.yaml
FOUR_2026 = 768.6

# 2026 sales: nine months filed plus the Q4 guide by segment [filed, mgmt, calc]. The split
# of data-center sales into big-cloud and enterprise is [est]; Intel does not disclose it.
CLIENT, CLOUD, ENTERPRISE, NEW, OTHER = 31.1, 17.3, 9.7, 1.1, 2.6
SALES_2026 = CLIENT + CLOUD + ENTERPRISE + NEW + OTHER
OPERATING_2026 = 9.17 - 2.49  # non-GAAP by quarter, less stock pay
DEPRECIATION_2026 = 12.0  # 8.93 filed for nine months plus about 3.07

# Spending on plants less government help recognised, by year [filed; 2026 mgmt, est].
SPENT = {2010: 5.2, 2011: 10.8, 2012: 11.0, 2013: 10.7, 2014: 10.1, 2015: 7.3, 2016: 9.6,
         2017: 11.8, 2018: 15.2, 2019: 16.2, 2020: 14.3, 2021: 18.7, 2022: 24.4, 2023: 23.55,
         2024: 21.0, 2025: 10.95, 2026: 17.4}
HELP = 0.20  # [est] of gross spending; 2026 so far 16%, 2024 16%, 2025 38%
TOOL_LIFE, BUILDING_LIFE, LAG = 8, 25, 2.0  # filed lives; the lag is fitted
OLD_TOOLS, NEW_TOOLS = 0.50, 0.65  # fitted; new spending is mostly equipment [mgmt]

NET_CASH = 54.0 - 50.1 - 2.4  # Sep 26 filed, less an estimated Q4 outflow
TAX_CREDITS_OWED = 7.5  # filed at Dec 27, 2025; collected 2027-28 [est]
OUTLAYS_2027 = 3.3 + 1.9  # substrate supply deals and the Classiq purchase [filed]
EXTRA_INTEREST = 0.02  # [est] borrowing costs more than cash earns
SHARES, ESCROW = 5.44, 0.066  # Q4 diluted [mgmt]; contingent escrow shares not in it [filed]
NOTES_DUE = (3.25, 2.75, 2.85, 2.75, 2.75)  # 2027-31 [filed]
OLD_NOTE_RATE = 0.036  # [est] average on those notes
ESCROW_CASH = 0.65  # a year, 2027-30, as the last escrow shares are paid for


@dataclass(frozen=True)
class Case:
    content: tuple  # yearly % change of Intel's cloud sales per dollar the four spend
    enterprise: tuple
    client: tuple
    new: tuple  # outside factory customers, packaging and the new AI chip, $B
    other: float
    before_depreciation: tuple  # margin after stock pay, before depreciation, %
    spend: tuple  # gross
    partners: tuple  # outside owners' share of profit
    exit: float | None  # None: a loss, valued on book
    price_cut: tuple = (0,) * 5  # server sales lost to lower prices, all of it profit, $B
    new_debt_rate: float = OLD_NOTE_RATE  # paid on notes that fall due and are borrowed again


CASES = {
    # The chip downturn in tsm_dec2026.py, on top of the server share Intel keeps losing (filed).
    # PCs fall 8% and recover slowly; the margin regains two points (it regained 4 to 16 after past
    # slumps). The next process goes on, so spending stays near 2025's $17.7B.
    "Bear": Case((0, -5, -8, -8, -5), (0, -3, -3, -3, -3), (-12, -3, -8, 0, 3),
                 (1.5, 2, 2, 2, 2), 0, (31, 29, 26, 26, 28), (25, 18, 18, 18, 18),
                 (1.1, 1.1, 1.1, 1.1, 1.1), None, new_debt_rate=avgo_dec2026.BEAR_DEBT_RATE),
    "Base": Case((10, 10, 5, 3, 3), (6, 4, 3, 3, 3), (-10, 2, 3, 3, 3), (2, 4, 6, 8, 10), 5,
                 (33, 36, 38, 39, 40), (28, 28, 26, 24, 24), (1.1, 1.1, 1.3, 1.4, 1.5), 13),
    "Bull": Case((12, 12, 10, 8, 8), (8, 6, 5, 5, 5), (-5, 5, 5, 4, 4), (3, 6, 10, 15, 20), 8,
                 (35, 39, 42, 44, 46), (30, 34, 34, 34, 34), (1.1, 1.1, 1.4, 1.6, 1.8), 17),
}


def depreciation(spent, year, tool_life=TOOL_LIFE, lag=LAG):
    total = 0.0
    for bought, cost in spent.items():
        tools = NEW_TOOLS if bought > 2026 else OLD_TOOLS
        for share, life in ((tools, tool_life), (1 - tools, BUILDING_LIFE)):
            age = year - bought - lag
            in_use = max(0, min(1, age + 0.5)) - max(0, min(1, age + 0.5 - life))
            total += cost * share / life * in_use
    return total


SCALE = DEPRECIATION_2026 / depreciation(SPENT, 2026)


def forecast(name, case=None, paths=None, tool_life=TOOL_LIFE):
    case = case or CASES[name]
    four = paths or avgo_dec2026.big4_spending(name)
    client, cloud, enterprise, other = CLIENT, CLOUD, ENTERPRISE, OTHER
    spent, before, cash, shares = dict(SPENT), FOUR_2026, NET_CASH, SHARES
    last, rows = SALES_2026, []
    for i, year in enumerate(range(2027, 2032)):
        client *= 1 + case.client[i] / 100
        cloud *= four[i] / before * (1 + case.content[i] / 100)
        enterprise *= 1 + case.enterprise[i] / 100
        other *= 1 + case.other / 100
        before, spent[year] = four[i], case.spend[i] * (1 - HELP)
        sales = client + cloud + enterprise + case.new[i] + other
        da = depreciation(spent, year, tool_life) * SCALE
        cash_profit = sales * case.before_depreciation[i] / 100 - case.price_cut[i]
        sales -= case.price_cut[i]
        operating = cash_profit - da
        interest = cash * (0.04 + (EXTRA_INTEREST if cash < 0 else 0))
        renewed = sum(NOTES_DUE[:i]) + NOTES_DUE[i] / 2  # half a year in the year they fall due
        interest -= renewed * (case.new_debt_rate - OLD_NOTE_RATE)
        pretax = operating + interest
        tax = max(0, pretax * 0.13)
        net = pretax - tax - case.partners[i]
        shares += ESCROW / 4 if year < 2031 else 0
        free = (cash_profit + interest - tax - case.partners[i] - spent[year]
                - 0.15 * (sales - last))
        cash += free + (ESCROW_CASH if year < 2031 else 0)
        cash += TAX_CREDITS_OWED / 2 if year < 2029 else 0
        cash -= OUTLAYS_2027 if year == 2027 else 0
        rows.append(dict(year=year, client=client, dc=cloud + enterprise, new=case.new[i],
                         sales=sales, da=da, margin=operating / sales, net=net, free=free,
                         cash=cash, shares=shares, eps=net / shares))
        last = sales
    return rows


BOOK_2026 = 21.6  # Sep 26 filed, a share
BOOK_MULTIPLE = 0.9  # median of daily price to filed book, August 2024 to August 2025 [calc]


def bear_worth(rows):
    """Losses have no multiple: book value a share after five years of results, times 0.9, in
    whole dollars."""
    return round(BOOK_MULTIPLE * (BOOK_2026 + sum(r["eps"] for r in rows)))


def outcome(eps, multiple, price=PRICE):
    """Yearly return and the price for 15%. Intel pays no dividend."""
    return (eps * multiple / price) ** 0.2 - 1, eps * multiple / 1.15**5


def result(name, price=PRICE):
    """The case's rows, its yearly return and its price for 15%."""
    rows, multiple = forecast(name), CASES[name].exit
    if multiple is None:
        return rows, *outcome(bear_worth(rows), 1, price)
    return rows, *outcome(rows[-1]["eps"], multiple, price)


def checks():
    base = CASES["Base"]
    four = avgo_dec2026.big4_spending
    yield "Base", {}
    yield "Four spend as in Bull", dict(paths=four("Bull"))
    yield "Four spend as in Bear", dict(paths=four("Bear"))
    yield "Half the server price gain reverses, $5B a year", dict(case=replace(
        base, price_cut=(0, 3, 5, 5, 5)))
    yield "Outside customers stay at $2B", dict(case=replace(base, new=(2,) * 5))
    yield "Flagship win: +$15B sales, +$8B a year spending", dict(case=replace(
        base, new=(2, 4, 11, 18, 25), spend=(28, 36, 34, 32, 32)))
    yield "2031 margin before depreciation 35%", dict(case=replace(
        base, before_depreciation=(33, 34, 35, 35, 35)))
    yield "2031 margin before depreciation 45%", dict(case=replace(
        base, before_depreciation=(33, 37, 40, 43, 45)))
    yield "Spending stays $30B a year", dict(case=replace(base, spend=(30,) * 5))
    yield "PC sales fall 5% a year after 2027", dict(case=replace(base, client=(-10,) + (-5,) * 4))


def stress():
    """One change to Bear at a time, each with its own exit; none is a case."""
    bear = CASES["Bear"]
    yield "The next process stops: spending falls to $10B, margin stays at 25%", replace(
        bear, before_depreciation=(31, 29, 26, 25, 25), spend=(25, 18, 12, 10, 10)), None
    yield "Old Bear: all at once, and the four halve spending", Case(
        (0, -5, -8, -8, -5), (0, -3, -3, -3, -3), (-12, -3, -2, -2, -2), (1.5, 2, 2, 2, 2), 0,
        (31, 29, 26, 25, 25), (25, 18, 12, 10, 10), (1.1,) * 5, None
    ), avgo_dec2026.published_spending("Bear")


def stress_rows():
    for label, case, paths in stress():
        rows = forecast("Bear", case, paths)
        yield label, bear_worth(rows), rows[-1]["eps"], outcome(bear_worth(rows), 1)[0]


def check_rows():
    for label, change in checks():
        eps = forecast("Base", **change)[-1]["eps"]
        yield label, eps, outcome(eps, CASES["Base"].exit)[0]


def main():
    print("depreciation fit", {y: round(depreciation(SPENT, y) * SCALE, 1)
                               for y in range(2023, 2027)}, "scale", round(SCALE, 3))
    print("2026 margin before depreciation "
          f"{(OPERATING_2026 + DEPRECIATION_2026) / SALES_2026:.1%}")
    for name in NAMES:
        rows, *_ = result(name)
        print("\n" + name, [round(x) for x in avgo_dec2026.big4_spending(name)])
        for r in rows:
            print("  " + "  ".join(f"{k} {v:.1%}" if k == "margin" else f"{k} {v:.2f}"
                                   for k, v in r.items()))
        for price in (PRICE, LATEST):
            print("  at ${}: {:.1%}, 15% at ${:.0f}".format(price, *result(name, price)[1:]))
    print(f"\nBear value a share in 2031: {bear_worth(forecast('Bear')):.2f}")
    for label, eps, rate in check_rows():
        print(f"{label}: 2031 EPS {eps:.2f}, {rate:.1%}")
    print("\nStress tests, not cases")
    for label, worth, eps, rate in stress_rows():
        print(f"{label}, at ${worth} a share: 2031 EPS {eps:.2f}, {rate:.1%}")
    waiting = 34.5 * (OLD_TOOLS / TOOL_LIFE + (1 - OLD_TOOLS) / BUILDING_LIFE)
    print(f"depreciation waiting {waiting:.1f}, a share {waiting * 0.87 / SHARES:.2f}")


if __name__ == "__main__":
    main()
