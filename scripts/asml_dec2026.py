"""ASML Bear, Base and Bull on chipmakers' spending, December 24, 2026.

Run uv run python scripts/asml_dec2026.py. EUR billions; per share in US$ at a
flat EUR1 = $1.08. Logic tools follow TSMC's own spending, averaged over this year and last,
because tools go in after the building. Memory tools have their own cycle. The installed base
(service and upgrades) is separate. Margins are set before depreciation, which follows ASML's
own spending. No live price reads.
"""

from dataclasses import dataclass, replace

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 1434.43, 1350.00  # Dec 18 and Dec 22, 2026 closes
FX = 1.08  # companies/ASML/scenarios.yaml; the ECB fixing on Dec 18 was 1.0704 [news]
OWNER_2026 = 41.36  # EUR. The old 40.88 took stock pay off twice: GAAP EPS already has it
# 2026: nine months filed plus the Q4 guide's midpoint. Sales 29.755 + 14.7; installed base
# 8.538 + 3.7. The guide's +10% logic and +75% memory on 2025's 16.05 and 8.42 give 17.7 and 14.7.
SALES_2026, INSTALLED = 44.455, 12.238
LOGIC = (SALES_2026 - INSTALLED) * 17.66 / (17.66 + 14.74)
MEMORY = SALES_2026 - INSTALLED - LOGIC
OPERATING_2026 = 11.787 + 14.7 * 0.57 - 1.6
TSMC = {2025: 40.79, 2026: 62.0}  # US$B, filed and guide midpoint, from tsm_dec2026.py
SPENT = {2015: 0.37, 2016: 0.32, 2017: 0.34, 2018: 0.57, 2019: 0.77, 2020: 0.96, 2021: 0.90,
         2022: 1.28, 2023: 2.16, 2024: 2.07, 2025: 1.63, 2026: 1.70}  # filed; 2026 Q4 [est]
LIFE = 10  # years, straight line from mid-year: fitted to 2025-26, not a filed policy
SHARES = 381.5  # million at year-end 2026 [est]; 383.5 diluted in Q3 [filed]
CASH, YIELD, TAX = 10.0, 0.03, 0.17
PAYOUT = 0.22  # [est]; 2026 is about 0.18
ZEISS = 0.0094  # equity-method profit, share of sales, nine months of 2026 [filed]
AMORTIZATION = 0.07  # acquired intangibles after tax, added back [cf]
BUILD_LIMIT = 1.30  # ASML plans about 30% more EUV and immersion tools in 2027 [mgmt]


@dataclass(frozen=True)
class Case:
    tsmc: tuple  # TSMC's own spending, US$B, 2027-31 (shared cases)
    memory: tuple  # memory tool volume, 2026 = 1
    price: tuple  # price level, 2026 = 1
    installed: tuple  # growth of service and upgrades, %
    before_depreciation: tuple  # operating margin before depreciation, %
    spend: tuple  # ASML's own capital spending
    exit: float
    refund: float = 0.0  # customer prepayments that run down, spread over 2029 and 2030
    lost: float = 0.0  # yearly sales lost in China from 2028, for the stress check
    limit: float = BUILD_LIMIT
    buyback: float = 1.0  # part of spare cash that buys shares


CASES = {
    # The chip downturn in tsm_dec2026.py. Memory repeats 2018-20: down 47%, then up 20%. Margin
    # before depreciation falls to the 2022-24 average and regains a point.
    "Bear": Case((75, 65, 55, 55, 60), (1.25, 1.15, 0.61, 0.61, 0.73), (1, 1, 1, 1, 1),
                 (5, 0, -10, 0, 3), (44, 42, 36, 35, 36), (2.0, 1.8, 1.4, 1.2, 1.2), 20, 5.7),
    # Memory's share of tool sales goes halfway back to its ten-year average.
    "Base": Case((80, 85, 85, 80, 80), (1.30, 1.40, 1.30, 1.25, 1.25),
                 (1.03, 1.08, 1.08, 1.08, 1.08), (14, 5, 3, 5, 5), (48, 49, 48, 47, 47),
                 (2.2, 2.6, 2.6, 2.4, 2.4), 25),
    "Bull": Case((85, 105, 120, 130, 135), (1.30, 1.55, 1.65, 1.70, 1.75),
                 (1.05, 1.10, 1.12, 1.14, 1.16), (18, 12, 10, 10, 10), (49, 51, 52, 52, 52),
                 (2.4, 3.0, 3.2, 3.2, 3.2), 25),
}


def depreciation(spent, year):
    """Half a year's charge in the first and last year, a full one between."""
    return sum(cost / LIFE * (0.5 if year - y in (0, LIFE) else 1)
               for y, cost in spent.items() if 0 <= year - y <= LIFE)


def forecast(name, case=None, price=PRICE):
    case = case or CASES[name]
    tsmc = TSMC | {2027 + i: v for i, v in enumerate(case.tsmc)}
    start, last = (tsmc[2025] + tsmc[2026]) / 2, 1.0
    spent, installed, shares, cash, rows = dict(SPENT), INSTALLED, SHARES, CASH, []
    for i, year in enumerate(range(2027, 2032)):
        # ASML cannot grow logic volume faster than it can build; the rest waits a year.
        last = min(last * case.limit, (tsmc[year] + tsmc[year - 1]) / 2 / start)
        logic, memory = LOGIC * last * case.price[i], MEMORY * case.memory[i] * case.price[i]
        installed *= 1 + case.installed[i] / 100
        lost = case.lost if year >= 2028 else 0
        sales = logic + memory + installed - lost
        spent[year] = case.spend[i]
        da = depreciation(spent, year)
        # Lost China sales take 55% of their value with them, about the gross margin.
        operating = (sales + lost) * case.before_depreciation[i] / 100 - lost * 0.55 - da
        net = (operating + cash * YIELD) * (1 - TAX) + ZEISS * sales + AMORTIZATION
        spare = net * (1 - PAYOUT) + da - case.spend[i]
        if year in (2029, 2030):
            spare -= case.refund / 2
        # Spare cash buys shares at a multiple moving evenly from today's to the exit.
        if i == 0:
            first = price / FX * shares / 1000 / net
        multiple = first + (case.exit - first) * (i + 1) / 5
        shares -= case.buyback * spare / (multiple * net / shares)
        cash += (1 - case.buyback) * spare
        rows.append(dict(year=year, logic=logic, memory=memory, installed=installed, sales=sales,
                         da=da, op=operating / sales, net=net, spare=spare, shares=shares,
                         eur=net / shares * 1000, eps=net / shares * 1000 * FX,
                         yard=sales * FX / ((tsmc[year] + tsmc[year - 1]) / 2)))
    return rows


def outcome(end, multiple, price=PRICE, payout=PAYOUT, fx=FX):
    """Yearly return and the price for 15%, dividends paid yearly on evenly growing EPS."""
    base = OWNER_2026 * fx
    growth = (end / base) ** 0.2

    def worth(rate):
        paid = sum(base * growth**y * payout / (1 + rate) ** y for y in range(1, 6))
        return paid + end * multiple / (1 + rate) ** 5
    low, high = -0.9, 1.0
    for _ in range(80):
        mid = (low + high) / 2
        low, high = (mid, high) if worth(mid) > price else (low, mid)
    return low, worth(0.15)


def result(name, price=PRICE):
    """The case's rows, its yearly return and its price for 15%."""
    rows = forecast(name, price=price)
    return rows, *outcome(rows[-1]["eps"], CASES[name].exit, price)


def checks():
    base = CASES["Base"]
    yield "Base", base
    yield "China bill in full: EUR7B of sales a year lost from 2028", replace(base, lost=7.0)
    yield "Memory falls to its 2024-25 level by 2030", replace(
        base, memory=(1.30, 1.25, 0.90, 0.60, 0.60))
    yield "TSMC spends as in Bear", replace(base, tsmc=CASES["Bear"].tsmc)
    yield "TSMC spends as in Bull", replace(base, tsmc=CASES["Bull"].tsmc)
    yield "Logic follows TSMC with no lag", replace(base, tsmc=lagged(0))
    yield "Logic follows TSMC a full year later", replace(base, tsmc=lagged(1))
    yield "No price rise", replace(base, price=(1, 1, 1, 1, 1))
    yield "Upgrades fade: installed base flat from 2026", replace(base, installed=(0,) * 5)
    yield "Margin before depreciation back to 44% (2026)", replace(
        base, before_depreciation=(46, 45, 44, 44, 44))
    yield "Half the spare cash is kept", replace(base, buyback=0.5)


def stress():
    """One change to Bear at a time, each with its own exit; none is a case."""
    yield "Old Bear: TSMC cuts 40% and nothing recovers", replace(
        CASES["Bear"], tsmc=(75, 65, 50, 45, 45), memory=(1.25, 1.15, 0.75, 0.60, 0.60),
        before_depreciation=(44, 42, 36, 35, 35))


def stress_rows():
    for label, case in stress():
        eps = forecast("Bear", case)[-1]["eps"]
        yield label, case.exit, eps, outcome(eps, case.exit)[0]


def check_rows():
    for label, case in checks():
        eps = forecast("Base", case)[-1]["eps"]
        yield label, eps, outcome(eps, case.exit)[0]


def lagged(years):
    """A spending path whose two-year average moves like Base spending that many years earlier."""
    spend = TSMC | {2027 + i: v for i, v in enumerate(CASES["Base"].tsmc)}
    path, before, start = [], TSMC[2026], (TSMC[2025] + TSMC[2026]) / 2
    for year in range(2027, 2032):
        before = 2 * spend[year - years] / spend[2026 - years] * start - before
        path.append(before)
    return tuple(path)


def main():
    print(f"2026: logic {LOGIC:.1f} memory {MEMORY:.1f} installed {INSTALLED:.1f}; margin before "
          f"depreciation {(OPERATING_2026 + 1.034) / SALES_2026:.1%}; depreciation model 2025 "
          f"{depreciation(SPENT, 2025):.2f} (filed 1.03)")
    for name in NAMES:
        rows, *_ = result(name)
        print(f"\n{name}, exit {CASES[name].exit}x")
        for r in rows:
            print("  " + "  ".join(f"{k} {v:.1%}" if k == "op" else f"{k} {v:.2f}"
                                   for k, v in r.items()))
        for price in (PRICE, LATEST):
            end = forecast(name, price=price)[-1]["eps"]
            print(f"  at ${price}: EPS {end:.2f}", {m: "{:.1%}, ${:.0f}".format(
                *outcome(end, m, price)) for m in (15, 20, 22, 25)})
    print()
    for label, eps, rate in check_rows():
        print(f"{label}: 2031 EPS {eps:.2f}, {rate:.1%}")
    print("\nStress tests, not cases")
    for label, multiple, eps, rate in stress_rows():
        print(f"{label}, at {multiple}x: 2031 EPS {eps:.2f}, {rate:.1%}")
    for row, equipment in zip(forecast("Base"), (206.9, 239.6), strict=False):  # SEMI
        print(f"{row['year']}: tool sales over world wafer equipment "
              f"{(row['logic'] + row['memory']) * FX / equipment:.1%}")


if __name__ == "__main__":
    main()
