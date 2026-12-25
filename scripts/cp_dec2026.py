"""Canadian Pacific Kansas City (CP) Bear, Base and Bull, December 24, 2026 (decision 305).

Run uv run python scripts/cp_dec2026.py. C$ millions and C$ a share; prices, dividends, returns and
the rows' `eps` are in US$. EPS is CP's core EPS: stock pay is a cost, and the pension credit is in
it; KCS purchase accounting and the cost of fighting the UP-NS merger are not. The stories and
sources are in CPKC-Phases-1-4-Dec24-2026.md (companies/phase_research, Group 4).
[filed] = company filing; [mgmt] = said by management; [est] = assumption.
"""

import sys
from dataclasses import dataclass, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

from cfm_dec2026 import YEARS, Model, Run, average_shares, settle
from ordinary_bears_dec2026 import NAMES, RENEWAL

DEC18, DEC22, DEC24 = 88.42, 91.02, 93.21  # NYSE closes, US$
FX = 1.4339  # C$ per US$, Bank of Canada, December 24
FX_2026 = 1.3940  # average of 2026 to December 24
FX_CENT = (79, 51, 6)  # revenue, costs, interest a year for each cent [filed]

LINES = ("grain", "coal", "potash", "fertilizers", "forest", "energy", "metals", "autos",
         "intermodal")
# Nine months of 2026: revenue ton-miles, millions, and freight revenue [filed]
RTM_9M = (51691, 14928, 14541, 3803, 6548, 28252, 15408, 4228, 30408)
REVENUE_9M = (2700, 689, 515, 327, 590, 2240, 1494, 1072, 2228)
# Q4 2025 [filed]; change in ton-miles [est]; revenue per ton-mile in cents, Q3 2026, 2025 [filed]
RTM_Q4 = (17484, 5851, 4410, 1396, 2070, 9410, 4674, 1330, 9342)
REVENUE_Q4 = (984, 257, 150, 109, 187, 727, 442, 322, 653)
Q4_RTM_UP = (0.10, 0.05, 0, -0.05, 0.03, 0.01, 0.07, 0, 0.12)
Q3_CENTS = (5.29, 4.70, 3.78, 8.85, 9.39, 8.15, 9.93, 25.87, 7.69)
Q3_CENTS_2025 = (5.03, 4.19, 3.24, 8.01, 8.80, 7.46, 9.25, 22.66, 6.90)

OTHER_Q4 = 85  # other revenue [est]
OTHER_REVENUE = 229 + OTHER_Q4  # [filed, est]
SURCHARGE = 1589 + 640
FUEL = 1743 + 670
DEPRECIATION = 1560 - 266 + 436  # without KCS purchase accounting
OPERATING_9M, Q4_RATIO = 4577, 0.590
INTEREST_Q4 = 244  # [est]
INTEREST = 704 - 15 + INTEREST_Q4  # without purchase accounting [filed, est]
PENSION, PENSION_9M, TAX = 441, 331, 0.2475  # [filed]
INCOME_9M, EPS_9M, SHARES_Q4 = 3171, 3.57, 868.0  # [filed]; Q4 shares [est]
PURCHASE_ACCOUNTING = 371  # KCS depreciation left out of core EPS, 12 months [calc]
SHARES = 867.0  # end of 2026 [est]
NET_DEBT = 26422  # adjusted, September 30 [filed]
EXTRA_EBITDA = 130  # leases and other: 8,142 filed less 6,307 and 1,708 [calc]
CASH_ITEMS = 280 - 352 - 200  # deferred tax, pension, other [est]
CAPEX_2026 = 2650  # guide [mgmt]
MERGER_COSTS = (0, 100, 0, 0, 0, 0)
PAYOUT, ISSUED, BUYBACK_TAX, LEVERAGE = 0.21, 0.001, 0.02, 3.1
COUPON = 0.048  # CP's October 2026 notes, 4.20% to 5.40% [filed]
# Debt coming due: year, month, C$ millions, coupon [filed]
DUE = ((2026, 12, 1370, 0.0175), (2028, 2, 1200, 0.0254), (2028, 6, 685, 0.040),
       (2029, 3, 400, 0.0315), (2029, 3, 821, 0.040), (2029, 11, 533, 0.02875),
       (2030, 3, 685, 0.0205), (2030, 3, 821, 0.048), (2030, 4, 500, 0.042),
       (2031, 10, 480, 0.07125), (2031, 12, 1918, 0.0245))

# Ton-miles by line in 2009, against 2008 with DM&E, and in 2010 [filed]. Grain is held flat.
SLUMP = (0, -0.213, -0.531, -0.531, -0.246, -0.174, -0.174, -0.276, -0.162)
REBOUND = (0, 0.12, 0.89, 0.89, 0.14, 0.25, 0.25, 0.29, 0.10)
ORDINARY = 0.60  # CP's ordinary profit fall over its worst, 13.5% / 22.5% [calc]


def flat(rate):
    return (rate,) * 5


@dataclass(frozen=True)
class Case:
    volume: tuple  # growth in ton-miles, one row a line
    price: tuple
    capex: tuple
    exit: float
    inflation: tuple = flat(0.015)  # costs before fuel and depreciation, at flat volume
    slump: float = 0.0  # part of 2009 repeated in 2029
    renewal: float = COUPON  # on debt renewed or added from 2029
    # Stress tests and checks. None is used in a case.
    lost: tuple = flat(0)  # part of all freight lost
    pension: float = PENSION
    leverage: float = LEVERAGE
    amortized: bool = False
    fx: float = FX


BASE = Case(
    volume=((0, .02, .02, .02, .02), (.10, .04, .01, .01, .01), (.02, .06, .06, .05, .02),
            flat(.01), (0, .01, .01, .01, .01), flat(.02), (.04, .03, .02, .02, .02),
            (.04, .04, .03, .03, .03), (.07, .05, .05, .04, .04)),
    price=flat(0.02), capex=(2700, 2750, 2800, 2850, 2900),
    exit=25,  # approved exception; the growth rule gives 22 (decision 305)
)
CASES = {
    "Bear": replace(BASE, price=(.02, .02, 0, .01, .02), inflation=(.015, .015, 0, .015, .015),
                    capex=(2700, 2750, 2600, 2600, 2800), exit=18, slump=ORDINARY,
                    renewal=RENEWAL),
    "Base": BASE,
    "Bull": Case(
        volume=((.01, .03, .03, .03, .03), (.14, .05, .03, .02, .01), (.03, .08, .08, .06, .03),
                flat(.02), (.01, .03, .03, .02, .02), (.03, .04, .04, .04, .04),
                (.05, .06, .05, .05, .04), (.06, .10, .09, .08, .06), (.09, .09, .08, .08, .07)),
        price=flat(0.03), capex=(2800, 2900, 3000, 3050, 3100), exit=25,
        inflation=flat(0.025),  # dearer wages and materials go with higher prices
    ),
}
FULL_2009 = replace(CASES["Bear"], slump=1.0)  # a stress test, not a case


def start():
    """2026 by line, and the year's core operating income and EPS."""
    q4_rtm = [r * (1 + g) for r, g in zip(RTM_Q4, Q4_RTM_UP, strict=True)]
    q4 = [r * (1 + g) * new / old for r, g, new, old in
          zip(REVENUE_Q4, Q4_RTM_UP, Q3_CENTS, Q3_CENTS_2025, strict=True)]
    rtm = [a + b for a, b in zip(RTM_9M, q4_rtm, strict=True)]
    revenue = [a + b for a, b in zip(REVENUE_9M, q4, strict=True)]
    q4_operating = (sum(q4) + OTHER_Q4) * (1 - Q4_RATIO)
    q4_income = (q4_operating - INTEREST_Q4 + PENSION - PENSION_9M) * (1 - TAX)
    return dict(rtm=rtm, revenue=revenue, q4_rtm=q4_rtm, q4=q4,
                operating=OPERATING_9M + q4_operating, eps=EPS_9M + q4_income / SHARES_Q4,
                income=INCOME_9M + q4_income)


def growth(case, line, i):
    """Change in ton-miles of one line; i = 0 is 2027."""
    if not case.slump or i < 2:
        return case.volume[line][i]
    if i == 2:
        return case.slump * SLUMP[line]
    return case.slump / 2 * REBOUND[line]


def freight_revenue(case):
    """Billed ton-miles, and freight revenue by line, 2026-31."""
    first = start()
    share = SURCHARGE / sum(first["revenue"])  # the same for every line [est]
    rtm = [first["rtm"]]
    for i in range(5):
        rtm.append([r * (1 + growth(case, n, i)) for n, r in enumerate(rtm[-1])])
    kept = [1, *(1 - x for x in case.lost)]
    cents = [rev / r for rev, r in zip(first["revenue"], first["rtm"], strict=True)]
    price, by_line = 1.0, []
    for i in range(6):
        price *= 1 + case.price[i - 1] if i else 1
        by_line.append([r * kept[i] * c * ((1 - share) * price + share)
                        for r, c in zip(rtm[i], cents, strict=True)])
    return [sum(r) * k for r, k in zip(rtm, kept, strict=True)], by_line


def currency(case):
    """Cents of change in the C$ against the 2026 average; each moves the lines in FX_CENT."""
    return (case.fx - FX_2026) * 100


def operations(case):
    """Ton-miles, revenue, costs and core operating income, 2026-31."""
    total, by_line = freight_revenue(case)
    freight = [sum(line) for line in by_line]
    other_revenue = [OTHER_REVENUE * 1.02**i for i in range(6)]
    fuel = [FUEL * t / total[0] * 0.99**i for i, t in enumerate(total)]  # 1% less used a year
    depreciation = [DEPRECIATION * 1.045**i for i in range(6)]
    costs = [freight[0] + OTHER_REVENUE - start()["operating"] - FUEL - DEPRECIATION]
    for i in range(1, 6):
        moved = 0.5 * (total[i] / total[i - 1] - 1)
        costs.append(costs[-1] * (1 + moved + case.inflation[i - 1]))
    swing = [0, *(currency(case),) * 5]
    revenue = [f + o + s * FX_CENT[0]
               for f, o, s in zip(freight, other_revenue, swing, strict=True)]
    operating = [f + o - u - d - c + s * (FX_CENT[0] - FX_CENT[1]) for f, o, u, d, c, s in
                 zip(freight, other_revenue, fuel, depreciation, costs, swing, strict=True)]
    return dict(rtm=[t / 1000 for t in total], freight=freight, revenue=revenue, fuel=fuel,
                other_costs=costs, depreciation=depreciation, operating=operating)


def renewed(case, i):
    """Extra interest in year i on debt renewed since late 2026."""
    extra, year = 0.0, 2026 + i
    for due, month, amount, coupon in DUE:
        rate = case.renewal if due >= 2029 else COUPON
        part = min(1, max(0, year - due + (12 - month) / 12))
        extra += amount * (rate - coupon) * part
    return extra


def forecast(case):
    first = start()
    ops = operations(case)
    capex = (CAPEX_2026, *case.capex)
    debt, interest, income, spent = [NET_DEBT], [INTEREST], [first["income"]], [0.0]
    cash = [first["income"] + DEPRECIATION + CASH_ITEMS - capex[0]]
    accounting = PURCHASE_ACCOUNTING if case.amortized else 0
    added = 0.0  # yearly interest on debt added since 2026
    for i in range(1, 6):
        ebitda = ops["operating"][i] + ops["depreciation"][i] + EXTRA_EBITDA
        rate = case.renewal if 2026 + i >= 2029 else COUPON
        base = INTEREST + renewed(case, i) + currency(case) * FX_CENT[2]
        cost = base + added
        for _ in range(60):  # interest depends on debt, which depends on income
            profit = (ops["operating"][i] - cost + case.pension - accounting) * (1 - TAX)
            # The pension credit and purchase accounting move profit, not cash.
            paper = (case.pension - PENSION - accounting) * (1 - TAX)
            free = profit - paper + ops["depreciation"][i] + CASH_ITEMS - capex[i] - MERGER_COSTS[i]
            after = free - PAYOUT * profit
            bought = max(0.0, after + case.leverage * ebitda - debt[-1])
            change = bought - after
            cost = base + added + rate * change / 2
        added += rate * change
        debt.append(debt[-1] + change)
        interest.append(cost)
        income.append(profit)
        cash.append(free)
        spent.append(bought)

    def build(prices):
        shares = [first["income"] / first["eps"],
                  *average_shares(SHARES, [p * case.fx * (1 + BUYBACK_TAX) for p in prices],
                                  spent[1:], ISSUED)]
        eps = [first["eps"], *(p / s for p, s in zip(income[1:], shares[1:], strict=True))]
        rows = [dict(year=y, **{k: v[i] for k, v in ops.items()},
                     ratio=100 * (1 - ops["operating"][i] / ops["revenue"][i]),
                     interest=interest[i], income=income[i], capex=capex[i], free_cash=cash[i],
                     bought=spent[i], debt=debt[i],
                     leverage=debt[i] / (ops["operating"][i] + ops["depreciation"][i]
                                         + EXTRA_EBITDA),
                     shares=shares[i], eps_cad=eps[i], eps=eps[i] / case.fx)
                for i, y in enumerate(YEARS)]
        run = Run(rows, [PAYOUT * e / case.fx for e in eps[1:]], case.exit)
        return run, case.exit * run.eps

    return settle(build, DEC24)


def stress():
    """One change to Base each, except the last, which is Bear at full size; none is a case."""
    return {
        "UP-NS approved, gateways protected: 2% of freight lost": replace(
            BASE, lost=(0, 0, .02, .02, .02), exit=20),
        "UP-NS approved, no real protection: 7% of freight lost": replace(
            BASE, lost=(0, 0, .035, .07, .07), exit=18),
        "Trade pact ends or tariffs last: 10% of freight lost from 2028": replace(
            BASE, lost=(0, .10, .10, .10, .10), exit=18),
        "CN and UP win the Canada-Mexico route: 4% of freight lost": replace(
            BASE, lost=(0, .04, .04, .04, .04), exit=20),
        "Every line falls as in 2009": FULL_2009,
    }


def checks():
    return {
        "Price rises 0.5% a year": replace(BASE, price=flat(0.005)),
        "Price rises 0.5% and other costs 0% a year, as in 2025-26": replace(
            BASE, price=flat(0.005), inflation=flat(0)),
        "Price rises 3% a year": replace(BASE, price=flat(0.03)),
        "Other costs rise 1 point a year faster": replace(BASE, inflation=flat(0.025)),
        "No pension credit": replace(BASE, pension=0),
        "KCS purchase accounting is a cost": replace(BASE, amortized=True),
        "Debt cut to 2.5 times EBITDA": replace(BASE, leverage=2.5),
        "C$ 5% weaker": replace(BASE, fx=FX * 1.05),
        "C$ 5% stronger": replace(BASE, fx=FX / 1.05),
    }


MODEL = Model(DEC18, DEC22, CASES, forecast, stress, checks)
result, stress_rows, check_rows = MODEL.result, MODEL.stress_rows, MODEL.check_rows


def main():
    first = start()
    print(f"2026: ton-miles {sum(first['rtm']):,.0f}M, Q4 ton-miles {sum(first['q4_rtm']):,.0f}M "
          f"({sum(first['q4_rtm']) / sum(RTM_Q4) - 1:+.1%}), Q4 freight {sum(first['q4']):,.0f} "
          f"({sum(first['q4']) / sum(REVENUE_Q4) - 1:+.1%}), EPS {first['eps']:.3f}")
    MODEL.show()
    print("\nDecember 24 close")
    for name in NAMES:
        run = forecast(CASES[name])
        eps = [r["eps_cad"] for r in run.rows]
        print(name, f"C${eps[5]:.2f}, US${run.eps:.2f}, 2031 growth "
              f"{eps[5] / eps[4] - 1:.1%}, a year from 2026 {(eps[5] / eps[0]) ** .2 - 1:.1%};",
              {m: f"{MODEL.rate(run, m, DEC24)[0]:.1%}" for m in (18, 20, 22, 25)},
              f"15% price US${MODEL.rate(run)[1]:.2f}, C${MODEL.rate(run)[1] * FX:.2f}")
    for label, multiple, eps, rate in [*stress_rows(DEC24), *check_rows(DEC24)]:
        print(f"{label}, {multiple}x: US${eps:.2f}, {rate:.1%}")
    base_lines = freight_revenue(BASE)[1]
    print("\nBase freight revenue by line")
    for n, line in enumerate(LINES):
        print(f"{line:12}" + "".join(f"{y[n]:8.0f}" for y in base_lines))


if __name__ == "__main__":
    main()
