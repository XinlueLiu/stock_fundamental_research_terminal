"""Visa Bear, Base and Bull, December 24, 2026.

Run uv run python scripts/v_dec2026.py.
US$ billions and US$ per share, fiscal years to September 30. Owner profit is Visa's adjusted
profit (stock pay already a cost, acquisition amortization left out) less a normal yearly charge
for costs Visa leaves out but keeps having. [filed] = FY2026 10-K unless stated; the rest [est].
Bear is one ordinary recession in 2029, shared with Mastercard (decision 301). Base and Bull are
those of decision 292.
"""

from dataclasses import dataclass, replace

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 428.21, 438.72  # Dec 18 and Dec 22, 2026 closes
YEARS = range(2027, 2032)
SALES, SERVICES = 45.903, 14.2  # filed; newer (value-added) services are part of sales
GROSS, INCENTIVES = 64.220, 18.317  # filed
ADJUSTED_COSTS, ADJUSTED_OTHER = 14.919, -0.141  # filed, Visa's reconciliation
ADJUSTED_PROFIT, ADJUSTED_EPS, DILUTED = 25.314, 13.27, 1907  # filed; average shares, millions
SHARES = 1867  # filed, September 30, all classes as converted to class A
RELIEF = 0.386 / 1.724  # filed tax relief on the 2026 litigation charge
OTHER = (-0.275, -0.30, -0.30, -0.30, -0.30)  # net interest; 2027 is the guide's midpoint [mgmt]
TAX = (0.19, 0.195, 0.195, 0.195, 0.195)  # 2027 guide; long-term range 19-20% [mgmt]
# Notes due in fiscal 2027-31: principal and average coupon, % [filed]
NOTES = ((2.75, 1.92), (1.416, 2.25), (2.033, 2.80), (1.5, 2.05), (1.75, 2.39))
PAYOUT = 0.21  # $3.12 for 2027 [filed] over 2027 owner EPS; then grows with EPS
OWNER_2026 = 13.09  # adjusted 13.27, less 0.09 of legal and 0.09 of repeat costs [calc]
# Baa yield on Dec 22, 2026 (6.60%) plus the point it rose in 2007-08 [FRED], %
BEAR_DEBT_RATE = 7.6
DEALS = (2.4, 0.9, 0.9, 0.9, 0.9)  # BioCatch [mgmt]; then about the FY2024-26 average of 0.84

# Filed by year, FY2016-26, $ millions, before tax
UNCOVERED = (2, 19, 7, 37, 10, 4, 6, 21, 322, 352, 162)  # legal provisions class A bears
COVERED = (0, 0, 600, 370, 0, 0, 861, 906, 140, 2210, 1602)  # US merchant case, class B bears
SEVERANCE = (110, 0, 0, 0, 0, 0, 0, 0, 0, 213, 563)
DEAL_COSTS = (152, 0, 0, 4, 17, 21, 69, 90, 104, 97, 76)
OTHER_ITEMS = (0, 0, 0, 0, 0, 152, 60, 0, 57 - 118, 39, 0)  # taxes, Russia, leases
GIFTS = (0, 192, 195, 0, 0, 0, 0, 0, 67, 0, 282)  # mostly shares given away, no cash
PAST_SALES = (15.082, 18.358, 20.609, 22.977, 21.846, 24.105, 29.310, 32.653, 35.926, 40.0,
              45.903)
# Client incentives, FY2020-26, $ billions: charged to sales, cash side, assets, liabilities due
CHARGED = (6.664, 8.367, 10.295, 12.297, 13.764, 15.751, 18.317)
PAID = (8.081, 7.510, 9.351, 11.014, 14.067, 15.314, 17.705)
ASSETS = (4.389, 4.604, 4.620, 5.366, 6.546, 7.315, 8.590)
OWED = (4.176, 5.243, 6.099, 8.177, 9.075, 10.369, 12.150)
# Routing law: filed US sales; credit part, big-bank part, volume lost and price cut are [est].
US_SALES, CREDIT_PART, BIG_BANKS, SHARE_LOST, PRICE_CUT = 17.423, 0.55, 0.85, 0.20, 0.10
# Cash, FY2024-26: operating, capex, covered legal payments, settlement timing, stock pay, profit
CASH = ((19.950, 1.257, 0.224, -2.175 + 1.841, 0.850, 20.389),
        (23.059, 1.482, 1.049, 0.374 - 0.847, 0.897, 22.542),
        (23.728, 1.671, 3.677, 2.115 - 1.833, 0.928, 25.314))


@dataclass(frozen=True)
class Case:
    services: tuple  # newer services growth, %
    rest: tuple  # everything else, %, before the three hits below
    margin: tuple  # adjusted operating margin, %; not used when cost_share is set
    exit: float
    law: tuple = (0, 0, 0, 0, 0)  # points of sales growth lost to the card-routing law
    banks: tuple = (0, 0, 0, 0, 0)  # points lost to bigger bank incentives than in Base
    agents: tuple = (0, 0, 0, 0, 0)  # points lost to (or, negative, gained from) agents
    legal: float = 0.5  # uncovered legal costs, % of sales
    repeat: float = 0.5  # severance, deal and similar costs, % of sales
    cash: float = 0.95  # of owner profit, after replacing shares issued to staff
    cost_share: float | None = None  # costs saved per dollar of sales below Base; sets the margin
    debt_rate: float = 0  # on notes renewed 2027-31, %; 0 keeps the interest in OTHER


CASES = {
    # 2029 repeats 2009, as at Mastercard [filed]: the same falls in volume, weighted by Visa's
    # sales lines, take 5.4 points off the rest. Incentives take 1.3 and 1.4 points in 2029-30.
    # 16 cents of cost go with each lost dollar, as in 2020. Cash falls because Visa paid banks
    # $1.42B more than it charged in FY2020 [filed].
    "Bear": Case((22, 19, 10, 15, 14), (7, 7, 1.6, 7, 6.5), (67.5, 67.7, 67.9, 68.1, 68.3), 20,
                 banks=(0, 0, 1.3, 1.4, 0), cash=0.925, cost_share=0.16,
                 debt_rate=BEAR_DEBT_RATE),
    "Base": Case((22, 19, 17, 15, 14), (7, 7, 7, 7, 6.5), (67.5, 67.7, 67.9, 68.1, 68.3), 25),
    "Bull": Case((25, 23, 22, 20, 18), (8, 8, 8, 8, 7.5), (68.0, 68.5, 69.0, 69.5, 70.0), 25,
                 agents=(0, -0.5, -0.5, -0.5, -0.5), legal=0.3),
}


def owner_2026(legal=0.5, repeat=0.5):
    """2026 owner profit and EPS after a normal year of the left-out costs."""
    profit = ADJUSTED_PROFIT - SALES * (legal + repeat) / 100 * (1 - RELIEF)
    return profit, profit / DILUTED * 1000


def renewed(i, rate):
    """Extra yearly interest on notes renewed so far, $B; half a year in the year they fall due."""
    parts = (*(1,) * i, 0.5)
    return sum(p * due * (rate - coupon) / 100
               for p, (due, coupon) in zip(parts, NOTES, strict=False)) if rate else 0


def forecast(case, price=PRICE):
    base = forecast(CASES["Base"], price) if case.cost_share is not None else None
    services, rest, sales = SERVICES, SALES - SERVICES, SALES
    shares, rows = SHARES, []
    for i, year in enumerate(YEARS):
        before = services + rest
        services *= 1 + case.services[i] / 100
        rest *= 1 + case.rest[i] / 100
        growth = (services + rest) / before - 1
        growth -= (case.law[i] + case.banks[i] + case.agents[i]) / 100
        sales *= 1 + growth
        # Tax relief on the left-out costs is at the filed rate, the rest at the case rate.
        margin = case.margin[i] / 100
        if base:
            full = base[i]["sales"]
            costs = full * (1 - base[i]["op"]) - case.cost_share * (full - sales)
            margin = 1 - costs / sales
        adjusted = (sales * margin + OTHER[i] - renewed(i, case.debt_rate)) * (1 - TAX[i])
        net = adjusted - sales * (case.legal + case.repeat) / 100 * (1 - RELIEF)
        if i == 0:
            start_multiple = price * shares / net / 1000
        multiple = start_multiple + (case.exit - start_multiple) * (i + 1) / 5
        # EPS uses average shares, as filed. Buybacks through the year at that year's multiple;
        # escrow deposits for the merchant case cut the count the same way, so they are inside.
        end = shares
        for _ in range(60):
            average = (shares + end) / 2
            now = net / average * 1000
            spare = case.cash * net - DEALS[i] - PAYOUT * net
            end = shares - spare / (multiple * now) * 1000
        rows.append(dict(year=year, growth=growth, sales=sales, op=margin,
                         net=net, eps=now, adjusted_eps=adjusted / average * 1000,
                         average=average, end=end, spare=spare, multiple=multiple,
                         services=services))
        shares = end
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
    yield "Routing law passes", replace(b, law=OLD_BEAR.law)
    yield "Bigger incentives: 1 more point every year", replace(b, banks=OLD_BEAR.banks)
    yield "AI agents and stablecoins take payments", replace(b, agents=OLD_BEAR.agents)
    yield "Services slow, as in Bear", replace(b, services=bear.services)
    yield "Services stay fast, as in Bull", replace(b, services=bull.services)
    yield "Margin stays at 67.5%", replace(b, margin=(67.5,) * 5)
    yield "Left-out costs not counted", replace(b, legal=0, repeat=0)
    yield "Cash is 85% of profit", replace(b, cash=0.85)
    yield "Exit at 20×", replace(b, exit=20)


# The Bear of decision 292, kept for the stress tests
OLD_BEAR = Case((18, 13, 10, 8, 8), (7, 7, 7, 7, 6.5), (67, 66, 65, 64, 63.5), 20,
                law=(0, 0, 2.5, 1.5, 1), banks=(1, 1, 1, 1, 1), agents=(0, 0.5, 1, 1.5, 1.5),
                legal=1.0, cash=0.90)


def stress():
    bear = CASES["Bear"]
    yield "US routing law", replace(bear, law=OLD_BEAR.law)
    yield "Incentives cost 1 more point every year", replace(
        bear, banks=tuple(b + 1 for b in bear.banks))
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


def filed_checks():
    total = sum(PAST_SALES) * 1000  # $ millions
    print("Filed cross-checks")
    print(f"  Adjusted margin FY26 {1 - ADJUSTED_COSTS / SALES:.1%}; adjusted profit rebuilt "
          f"{(SALES - ADJUSTED_COSTS + ADJUSTED_OTHER) - 5.529:.3f}")
    print(f"  Sales without newer services: FY26 {(SALES - 14.2) / (40 - 10.9) - 1:.1%}, "
          f"FY25 {(40 - 10.9) / (35.926 - 8.8) - 1:.1%}")
    print(f"  Incentives / gross sales FY26 {INCENTIVES / GROSS:.1%}; charge FY20-26 "
          f"{sum(CHARGED):.1f}, cash side {sum(PAID):.1f}, assets less owed "
          f"{ASSETS[-1] - OWED[-1]:.2f}; assets {ASSETS[-1] / CHARGED[-1]:.0%} of a year's charge")
    for g, k in ((15, 18.5), (15, 21), (15, 26)):
        net = GROSS * (1 + g / 100) - INCENTIVES * (1 + k / 100)
        print(f"  FY27 gross +{g}%, incentives +{k}%: sales {net / SALES - 1:+.1%}, ratio "
              f"{INCENTIVES * (1 + k / 100) / GROSS / (1 + g / 100):.1%}")
    extra = (PAID[0] - CHARGED[0]) / (21.846 + CHARGED[0])
    print(f"  FY20 cash above charge {extra:.1%} of gross sales; same on FY27 gross "
          f"{extra * GROSS * 1.15:.1f}")
    for label, row in (("uncovered legal", UNCOVERED), ("covered legal", COVERED),
                       ("severance", SEVERANCE), ("deal costs", DEAL_COSTS),
                       ("other items", OTHER_ITEMS), ("gifts", GIFTS)):
        print(f"  {label}: total {sum(row)}, {sum(row) / total:.2%} of sales; last 3 years "
              f"{sum(row[-3:])}, {sum(row[-3:]) / sum(PAST_SALES[-3:]) / 1000:.2%}")
    repeat = sum(SEVERANCE) + sum(DEAL_COSTS) + sum(OTHER_ITEMS)
    print(f"  severance, deal and other costs together {repeat / total:.2%} of sales")
    for legal, rep in ((0, 0), (0.5, 0), (0.5, 0.5), (0, 0.5)):
        profit, eps = owner_2026(legal, rep)
        print(f"  2026 owner EPS, legal {legal}%, repeat {rep}%: {eps:.2f} "
              f"({eps / ADJUSTED_EPS - 1:+.1%}), profit {profit:.2f}")
    exposed = US_SALES * CREDIT_PART * BIG_BANKS
    lost, cheaper = exposed * SHARE_LOST, exposed * (1 - SHARE_LOST) * PRICE_CUT
    print(f"  Routing law: exposed {exposed:.1f}, {exposed / SALES:.0%} of sales; volume lost "
          f"{lost / SALES:.1%}, price cuts {cheaper / SALES:.1%}, together "
          f"{(lost + cheaper) / SALES:.1%}")
    print(f"  US debit June 2013 against its 14% trend {1.046 / (1.037 * 1.14**2) - 1:.0%}, "
          f"against US credit's 11% {1.046 / (1.037 * 1.11**2) - 1:.0%}")
    shares = []
    for year, (ocf, capex, legal, timing, pay, profit) in zip((2024, 2025, 2026), CASH,
                                                             strict=True):
        clean = ocf - capex + legal * (1 - RELIEF) - timing
        shares.append((clean - pay) / profit)
        print(f"  Cash FY{year}: free {ocf - capex:.2f}, without the merchant case and settlement "
              f"timing {clean:.2f} ({clean / profit:.0%} of adjusted profit), after stock pay "
              f"{clean - pay:.2f} ({shares[-1]:.0%})")
    print(f"  average after stock pay {sum(shares) / 3:.1%}")
    print(f"  Class B left: {94 * LATEST / 1000:.1f}; escrow deposits FY18-26 "
          f"{0.6 + 0.3 + 0.85 + 1.0 + 1.5 + 0.875 + 1.28:.3f}; FY26 deposit cut the count "
          f"{1280 / 349.29:.2f}M")
    print(f"  Multiple today on 2026 owner EPS {LATEST / owner_2026()[1]:.1f}x; "
          f"low when the 2011 debit rules came: {64.90 / 3.91:.1f}x and {66.50 / 3.91:.1f}x")


def main():
    filed_checks()
    for name in NAMES:
        print(f"\n{name}, exit {CASES[name].exit}x")
        for r in result(name)[0]:
            print("  " + "  ".join(f"{k} {v:.1%}" if k in ("growth", "op") else f"{k} {v:.2f}"
                                   for k, v in r.items()))
        for price in (PRICE, LATEST):
            end = forecast(CASES[name], price)[-1]["eps"]
            print(f"  at ${price}: EPS {end:.2f}", {m: "{:.1%}, ${:.0f}".format(
                *outcome(end, m, price)) for m in (18, 20, 22, 25)})
    print()
    for label, eps, rate in check_rows():
        print(f"{label}: 2031 EPS {eps:.2f}, {rate:.1%}")

    print("\nStress tests, not cases")
    for label, multiple, eps, rate in stress_rows():
        print(f"{label}, at {multiple}x: 2031 EPS {eps:.2f}, {rate:.1%}")


if __name__ == "__main__":
    main()
