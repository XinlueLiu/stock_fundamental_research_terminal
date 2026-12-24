"""Synopsys Bear, Base and Bull, December 24, 2026.

Run uv run python scripts/snps_dec2026.py.
US$ billions and US$ per share, fiscal years to October 31. Owner profit counts stock pay as a
cost and leaves out acquisition amortization. [filed] = FY2026 10-K unless stated; the rest [est].
"""

from dataclasses import dataclass, replace

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 480.88, 422.10  # Dec 18 and Dec 22, 2026 closes
OWNER_2026 = 10.464  # companies/SNPS/scenarios.yaml
YEARS = range(2027, 2032)
SALES = 9.774  # filed
IP, ANSYS = 1.858, 3.032  # filed segment; filed 31.0% of sales, quarterly tags add to 3.032
EDA = SALES - IP - ANSYS  # includes about 0.05 of other sales
UNDERLYING = 9.0  # EDA growth, %, average of FY2025 (7.6) and FY2026 (10.5) [calc, filed]
CHINA = 0.100  # filed share of sales
TAX = 0.21  # [est] as for Cadence; Synopsys guides 18%, its 2026 filed rate was 22.6%
STOCK_PAY_2027, INTEREST_2027 = 0.97, 0.46  # guide [mgmt]
SHARES, CASH = 191.0, 3.60  # guide midpoint, millions [mgmt]; filed
NOTES_DUE = (1.0, 1.0, 0.0, 2.0, 0.0)  # filed; 6.0 more in 2031 and later
NOTE_RATE, CASH_RATE = 0.052, 0.0276  # filed averages
PAST_CAPEX = (0.137, 0.190, 0.140, 0.170, 0.258)  # filed, FY2022-26
OTHER_CASH_2027 = 0.48  # 0.40 of early customer payments [mgmt] and restructuring still to pay
WORKING_CAPITAL = 0.10  # of each extra dollar of sales
SMALL_DEALS = 0.30  # a year; filed average FY2020-24 was 0.27


@dataclass(frozen=True)
class Case:
    ai: tuple  # points added to EDA's underlying growth: AI, or the downturn in Bear
    ansys: tuple  # growth, %
    ip: tuple  # growth, %
    margin: tuple  # before stock pay and depreciation, %
    stock_pay: float  # % of sales from 2028
    capex: float  # % of sales from 2028; 2027 is the $0.5B guide
    exit: float
    china_lost: tuple = (0, 0, 0, 0, 0)  # part of China sales lost, %
    buyback: float = 0.5  # part of free cash flow, the company's stated ceiling
    new_debt_rate: float | None = None  # notes due from 2028 are borrowed again at this rate


CASES = {
    # The chip downturn in tsm_dec2026.py. Chip-design software and Ansys slow to 2%, near
    # Synopsys's slowest filed years (1.7% and 1.5% in FY2009-10). Chip IP falls 8% as in FY2025.
    # The margin loses about what it lost in 2008-10. Refinancing: 6.60% Baa yield plus a point.
    "Bear": Case((-1, -3, -7, -7, -4), (6, 4, 2, 2, 5), (8, 3, -8, 0, 5),
                 (45, 44.5, 43, 42.5, 43.5), 9.5, 3.5, 18, new_debt_rate=0.076),
    "Base": Case((5, 2, 2, 1, 1), (12, 10, 10, 9, 9), (18, 13, 10, 8, 8),
                 (46.3, 47.5, 48.5, 49.5, 50), 8.5, 3.5, 25),
    "Bull": Case((6, 6, 6, 5, 5), (13, 12, 12, 11, 11), (20, 22, 20, 18, 16),
                 (46.8, 49, 51, 53, 54), 8.0, 3.5, 25),
}


def depreciation(capex):
    """Four years, starting half a year after the cash, plus assets that came with Ansys."""
    spend, rows = list(PAST_CAPEX) + list(capex), []
    for i in range(5):
        n = i + 5
        rows.append(sum(spend[n - 3:n]) / 4 + (spend[n] + spend[n - 4]) / 8
                    + max(0.03 - 0.01 * i, 0))
    return rows


def forecast(case, price=PRICE):
    eda, ansys, ip = EDA, ANSYS, IP
    sales, capex = [], []
    for i in range(5):
        eda *= 1 + (UNDERLYING + case.ai[i]) / 100
        ansys *= 1 + case.ansys[i] / 100
        ip *= 1 + case.ip[i] / 100
        sales.append((eda + ansys + ip) * (1 - CHINA * case.china_lost[i] / 100))
        capex.append(0.5 if i == 0 else sales[-1] * case.capex / 100)
    dep, shares, cash, notes, rows = depreciation(capex), SHARES, CASH, 10.0, []
    renewed = 0.0
    for i, year in enumerate(YEARS):
        stock_pay = STOCK_PAY_2027 if i == 0 else sales[i] * case.stock_pay / 100
        adjusted = sales[i] * case.margin[i] / 100 - dep[i]
        interest = INTEREST_2027 if i == 0 else (
            (notes - renewed) * NOTE_RATE + renewed * (case.new_debt_rate or 0) - cash * CASH_RATE)
        net = (adjusted - stock_pay - interest) * (1 - TAX)
        extra = OTHER_CASH_2027 if i == 0 else WORKING_CAPITAL * (sales[i] - sales[i - 1])
        free = net + stock_pay + dep[i] - capex[i] - extra  # as the company reports it
        # Buybacks first cancel the year's stock pay; the rest shrinks the count, at a multiple
        # moving evenly from today's forward figure to the exit.
        if i == 0:
            start = price * shares / net / 1000
        multiple = start + (case.exit - start) * (i + 1) / 5
        spent = case.buyback * free
        shares *= 1 - (spent - stock_pay) / (multiple * net)
        if case.new_debt_rate and i:
            renewed += NOTES_DUE[i]
            repaid = 0
        else:
            repaid = NOTES_DUE[i]
        notes -= repaid
        cash += free - spent - SMALL_DEALS - repaid
        rows.append(dict(year=year, sales=sales[i], op=adjusted / sales[i],
                         after_pay=(adjusted - stock_pay) / sales[i], dep=dep[i], free=free,
                         net=net, shares=shares, eps=net / shares * 1000, net_cash=cash - notes))
    return rows


def outcome(eps, multiple, price=PRICE):
    """Yearly return and the price for 15%. Synopsys pays no dividend."""
    return (eps * multiple / price) ** 0.2 - 1, eps * multiple / 1.15**5


def result(name, price=PRICE):
    """The case's rows, its yearly return and its price for 15%."""
    rows = forecast(CASES[name], price=price)
    return rows, *outcome(rows[-1]["eps"], CASES[name].exit, price)


AI_LOSS = (1, -5, -9, -9, -7)  # AI agents do engineers' work: seats and prices fall [est]


def checks():
    b, bear, bull = CASES["Base"], CASES["Bear"], CASES["Bull"]
    yield "Base", b
    yield "AI takes seats and price", replace(b, ai=AI_LOSS)
    yield "AI adds more runs: EDA as in Bull", replace(b, ai=bull.ai)
    yield "Half of China sales lost from 2028", replace(b, china_lost=(0, 50, 50, 50, 50))
    yield "All of China lost from 2028", replace(b, china_lost=(0, 100, 100, 100, 100))
    yield "Chip IP as in Bear (the four cut spending)", replace(b, ip=bear.ip)
    yield "Ansys grows 5% a year", replace(b, ansys=(5, 5, 5, 5, 5))
    yield "2027 sales miss as in 2025 (6.5% low)", replace(b, ai=(-2, 2, 2, 1, 1),
                                                        ansys=(5, 10, 10, 9, 9),
                                                        ip=(9, 13, 10, 8, 8))
    yield "Margin stays at the 2027 level", replace(b, margin=(46.3,) * 5)
    yield "Stock pay stays at 9.7% of sales", replace(b, stock_pay=9.7)
    yield "All free cash buys shares", replace(b, buyback=1.0)


def stress():
    """One change to Bear at a time, each with its own exit; none is a case."""
    bear = CASES["Bear"]
    yield "AI takes seats and price", replace(
        bear, ai=AI_LOSS, margin=(45, 43, 41, 40, 40), exit=15)
    yield "30% of China sales lost", replace(bear, china_lost=(10, 20, 30, 30, 30))
    yield "Old Bear: all at once", Case(
        AI_LOSS, (6, 4, 2, 2, 3), (8, 3, -8, 0, 0), (45, 43, 41, 40, 40), 9.5, 3.5, 15,
        (10, 20, 30, 30, 30))


def stress_rows():
    for label, case in stress():
        eps = forecast(case)[-1]["eps"]
        yield label, case.exit, eps, outcome(eps, case.exit)[0]


def check_rows():
    for label, case in checks():
        eps = forecast(case)[-1]["eps"]
        yield label, eps, outcome(eps, case.exit)[0]


def main():
    print("Filed cross-checks")
    print(f"  Sales FY26 {9.774 / 7.0542 - 1:.1%}; without Ansys "
          f"{(9.774 - 3.0316) / (7.0542 - 0.7523) - 1:.1%}")
    for name, total, unassigned, part in (("Oct 25", 11.4, 2.0, 0.45), ("Oct 26", 14.0, 4.1, 0.42)):
        print(f"  Backlog {name}: due in a year {(total - unassigned) * part:.2f}")
    for name in NAMES:
        rows, *_ = result(name)
        print(f"\n{name}, exit {CASES[name].exit}x")
        for r in rows:
            print("  " + "  ".join(f"{k} {v:.1%}" if k in ("op", "after_pay") else f"{k} {v:.2f}"
                                   for k, v in r.items()))
        for price in (PRICE, LATEST):
            eps = forecast(CASES[name], price)[-1]["eps"]
            print(f"  at ${price}: EPS {eps:.2f}", {m: "{:.1%}, ${:.0f}".format(
                *outcome(eps, m, price)) for m in (15, 20, 25)})
    print()
    for label, eps, rate in check_rows():
        print(f"{label}: 2031 EPS {eps:.2f}, {rate:.1%}")
    print("\nStress tests, not cases")
    for label, multiple, eps, rate in stress_rows():
        print(f"{label}, at {multiple}x: 2031 EPS {eps:.2f}, {rate:.1%}")


if __name__ == "__main__":
    main()
