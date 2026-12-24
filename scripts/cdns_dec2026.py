"""Cadence Bear, Base and Bull, December 24, 2026.

Run uv run python scripts/cdns_dec2026.py. US$ billions and US$ per share, calendar years.
Sales outside China split into repeating sales (software, services, maintenance) and up-front
sales (hardware, IP, some long licences). Repeating sales grow with customers' engineering
budgets plus or minus what AI agents do to the share of those budgets spent on tools.
Owner profit counts stock pay as a cost and leaves out acquisition amortization.
"""

from dataclasses import dataclass, replace

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 324.33, 277.71  # Dec 18 and Dec 22, 2026 closes
OWNER_2026 = 5.96  # companies/CDNS/scenarios.yaml, four quarters to Sept 2026
SALES = 6.402  # 2026 guide midpoint [filed]
CHINA = 0.911  # nine months 0.681 [filed] + Q4 near 0.23 [est]
UPFRONT_SHARE = 0.22  # four quarters to Sept 2026 [filed]; same share outside China [est]
OPERATING = 2.293  # 2026 guide, after stock pay, before amortization [filed]
DEPRECIATION = 0.150  # nine months 0.109 [calc from filed] + Q4 [est]
CAPEX_2026, CAPEX_SHARE, LIFE = 0.240, 0.035, 5  # guide [filed]; [est]; [est]
INTEREST = 0.096  # 2026 guide [filed]
TAX = 0.21  # [est] as for Synopsys; Cadence guides 16.5%, its filed rate was 27% in 2025
SHARES = 0.275  # 2026 guide [filed]
CASH_RATE = 0.77  # (free cash flow - stock pay) / owner profit, 2022-26E [calc]
DEALS = 0.62  # average paid a year for acquisitions, 2022-25, cash and shares [filed, calc]


@dataclass(frozen=True)
class Case:
    budgets: tuple  # growth of customers' engineering budgets, %
    agents: tuple  # what agents add to or take from tool spending, % a year
    upfront: tuple  # growth of hardware, IP and other up-front sales, %
    china: tuple  # growth of China sales, %
    exit: float
    new_margin: float = 0.0  # profit before depreciation on each new dollar of sales
    margins: tuple = ()  # or the whole margin before depreciation, %
    tax: float = TAX
    deals: float = DEALS
    cash_rate: float = CASH_RATE


CASES = {
    # The chip downturn in tsm_dec2026.py. Budgets slow to 2% as at Synopsys in FY2009-10; hardware
    # and IP repeat the 19% fall of the year to early 2024; China moves with the rest. The margin
    # loses what Synopsys's lost in 2008-10.
    "Bear": Case((8, 6, 2, 2, 5), (0,) * 5, (12, 5, -20, 0, 8), (5, 5, -3, 2, 5), 18,
                 margins=(38, 37.5, 36, 35.5, 36.5)),
    "Base": Case((9, 9, 8, 8, 8), (4, 4, 4, 3, 2), (18, 12, 5, 8, 8), (5,) * 5, 25,
                 new_margin=0.45),
    "Bull": Case((10, 10, 10, 10, 9), (6, 6, 5, 5, 4), (22, 18, 15, 14, 12), (8,) * 5, 25,
                 new_margin=0.50),
}


def forecast(case, price=PRICE):
    china, outside = CHINA, SALES - CHINA
    repeating, upfront = outside * (1 - UPFRONT_SHARE), outside * UPFRONT_SHARE
    before = OPERATING + DEPRECIATION
    sales, dep, capex, shares, rows = SALES, DEPRECIATION, CAPEX_2026, SHARES, []
    for i, year in enumerate(range(2027, 2032)):
        repeating *= 1 + (case.budgets[i] + case.agents[i]) / 100
        upfront *= 1 + case.upfront[i] / 100
        china *= 1 + case.china[i] / 100
        new_sales = repeating + upfront + china
        if case.margins:
            before = new_sales * case.margins[i] / 100
        else:
            before += case.new_margin * (new_sales - sales)
        new_capex = new_sales * CAPEX_SHARE
        dep += ((capex + new_capex) / 2 - dep) / LIFE
        operating = before - dep
        net = (operating - INTEREST) * (1 - case.tax)
        spare = net * case.cash_rate - case.deals
        # Debt stays put. Spare cash buys shares, beyond those issued as pay, at a multiple that
        # moves evenly from today's forward multiple to the exit.
        if i == 0:
            start = price * shares / net
        multiple = start + (case.exit - start) * (i + 1) / 5
        shares -= spare / (multiple * net / shares)
        rows.append(dict(year=year, sales=new_sales, growth=new_sales / sales - 1,
                         repeating=repeating, upfront=upfront, china=china,
                         before=before / new_sales, dep=dep, op=operating / new_sales, net=net,
                         spare=spare, shares=shares, eps=net / shares))
        sales, capex = new_sales, new_capex
    return rows


def outcome(eps, multiple, price=PRICE):
    """Yearly return and the price for 15%. Cadence pays no dividend."""
    return (eps * multiple / price) ** 0.2 - 1, eps * multiple / 1.15**5


def result(name, price=PRICE):
    """The case's rows, its yearly return and its price for 15%."""
    rows = forecast(CASES[name], price=price)
    return rows, *outcome(rows[-1]["eps"], CASES[name].exit, price)


def checks():
    b = CASES["Base"]
    yield "Base", b
    yield "Agents add nothing", replace(b, agents=(0,) * 5)
    yield "Agents cut tool spending 3% a year from 2028", replace(b, agents=(4, -3, -3, -3, -3))
    yield "Agents add twice as much", replace(b, agents=(8, 8, 8, 6, 4))
    yield "Hardware and IP fall 25% in 2029, then grow 8%", replace(b, upfront=(18, 12, -25, 8, 8))
    yield "China sales go to zero in 2027", replace(b, china=(-100, 0, 0, 0, 0))
    yield "New sales earn 35%, not 45%", replace(b, new_margin=0.35)
    yield "New sales earn 55%", replace(b, new_margin=0.55)
    yield "Tax at management's 16.5%", replace(b, tax=0.165)
    yield "Tax at 27%, as filed in 2025", replace(b, tax=0.27)
    yield "No more deals, same growth", replace(b, deals=0.0)
    yield "All sales grow 15% a year, as in 2020-25", replace(
        b, budgets=(15,) * 5, agents=(0,) * 5, upfront=(15,) * 5, china=(15,) * 5)
    yield "Budgets, hardware and IP as in Bear", replace(
        b, budgets=CASES["Bear"].budgets, upfront=CASES["Bear"].upfront)


def stress():
    """One change to Bear at a time, each with its own exit; none is a case."""
    bear = CASES["Bear"]
    yield "AI agents replace licences", replace(
        bear, agents=(0, -2, -3, -3, -3), margins=(37, 36, 34, 33, 32.7), exit=15)
    yield "China sales fall 10% a year", replace(bear, china=(-10,) * 5)
    yield "Old Bear: all at once", Case(
        (8, 7, 4, 3, 5), (0, -2, -3, -3, -3), (12, 5, -25, -10, 0), (-10,) * 5, 15,
        margins=(37, 36, 34, 33, 32.7))


def stress_rows():
    for label, case in stress():
        eps = forecast(case)[-1]["eps"]
        yield label, case.exit, eps, outcome(eps, case.exit)[0]


def check_rows():
    for label, case in checks():
        eps = forecast(case)[-1]["eps"]
        yield label, eps, outcome(eps, case.exit)[0]


def main():
    for name in NAMES:
        rows, *_ = result(name)
        print(f"\n{name}, exit {CASES[name].exit}x")
        for r in rows:
            print("  " + "  ".join(f"{k} {v:.1%}" if k in ("growth", "before", "op") else
                                   f"{k} {v:.4f}" if k == "shares" else f"{k} {v:.2f}"
                                   for k, v in r.items()))
        for price in (PRICE, LATEST):
            eps = forecast(CASES[name], price)[-1]["eps"]
            print(f"  at ${price}: EPS {eps:.2f}", {m: "{:.1%}, ${:.0f}".format(
                *outcome(eps, m, price)) for m in (15, 20, 25, 40)})
    print()
    for label, eps, rate in check_rows():
        print(f"{label}: 2031 EPS {eps:.2f}, {rate:.1%}")
    print("\nStress tests, not cases")
    for label, multiple, eps, rate in stress_rows():
        print(f"{label}, at {multiple}x: 2031 EPS {eps:.2f}, {rate:.1%}")


if __name__ == "__main__":
    main()
