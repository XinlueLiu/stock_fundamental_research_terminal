"""Axon Bear, Base and Bull, December 24, 2026.

Run uv run python scripts/axon_dec2026.py.
US$ billions and US$ per share, calendar years. Owner profit counts stock pay as a cost, once:
no cash is credited for it and no extra shares are added for it. Acquisition amortization and
investment gains are left out. [filed] = Q3 2026 10-Q or release unless stated; the rest [est].
Bear is one ordinary squeeze on police budgets in 2029 (decision 301). Base and Bull are those of
decision 293.
"""

from dataclasses import dataclass, replace

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 440.81, 431.99  # Dec 18 and Dec 22, 2026 closes
YEARS = range(2027, 2032)
NINE_MONTHS = (1.1894, 0.7272, 0.3177, 0.3860)  # filed: software, TASER, sensors, platform
FOURTH = (0.465, 0.260, 0.115, 0.160)  # [est] split of the $1.00B guide midpoint [mgmt]
LINES = tuple(a + b for a, b in zip(NINE_MONTHS, FOURTH, strict=True))
SALES = sum(LINES)
EBITDA_2026 = 0.6793 + 0.2475  # filed nine months; guide midpoint [mgmt]
STOCK_PAY_2026 = 0.585  # guide midpoint [mgmt]
REFUND = 0.0181  # tariff refund for 2025 costs, filed
LEFT_OUT_2026 = 0.042  # deal, legal and stock-plan payroll tax costs; 0.0336 filed in nine months
DEP_2026, INTEREST_2026 = 0.079, 0.080  # filed nine months 0.055 to 0.058 and 0.062
TAX = 0.23  # 24.7% federal and state, less research credits, plus lost relief on executive pay
SHARES_2026, SHARES = 83.1, 84.0  # millions: 2026 average; Q3 filed 83.7 plus Skydio's 0.3
CASH, DEBT = 1.00, 2.90  # end 2026: 1.65 filed + 0.45 Q4 free cash - 1.10 Skydio; filed
COUPONS = 0.113  # filed Q3 run rate; the 2031 convertible pays none
CASH_RATE, NEW_DEBT_RATE = 0.035, 0.0625
# BB yield on Dec 22, 2026 (6.96%) plus a point [FRED, est]
BEAR_DEBT_RATE = 0.08
NOTES_DUE = (0.0, 0.0, 0.0, 1.0, 1.15)  # filed; the first at 6.125%
OWNER_2026 = 1.14  # see base_year()
US_SHARE, OFFICERS = 0.82, 824_200  # filed nine months; BLS police jobs, 2025


@dataclass(frozen=True)
class Case:
    software: tuple  # growth, %
    taser: tuple
    sensors: tuple
    platform: tuple  # drones, counter-drone, fleet cameras
    software_margin: tuple  # gross margin before stock pay, %
    device_margin: tuple
    running: tuple  # operating costs before stock pay and depreciation, % of sales
    stock_pay: tuple  # % of sales (Base's with a cost share); $ billions with stock_dollars
    exit: float
    left_out: float = 0.7  # deal, legal and payroll tax costs Axon leaves out, % of sales
    working: float = 0.20  # of each extra dollar of sales
    capex: float = 3.5  # % of sales
    stock_dollars: bool = False
    buyback: float = 0.5  # part of spare cash; the rest repays notes
    cost_share: float | None = None  # running costs saved per dollar of sales below Base
    debt_rate: float = NEW_DEBT_RATE


CASES = {
    # Base until 2028. Axon has no budget recession on record, so 2029-30 follow two sellers to
    # local government in 2009-10 [filed]: devices as Motorola's government sales (-10%, +5%),
    # software as Tyler's repeat sales (16%, 12%). 17 cents of running cost go with each lost
    # dollar, as at Tyler in 2010. Stock pay keeps Base's dollars.
    "Bear": Case(
        (34, 29, 16, 12, 17),
        (10, 9, -10, 5, 7),
        (10, 9, -10, 5, 7),
        (45, 32, -10, 5, 16),
        (75, 75.5, 75.5, 75.5, 76),
        (45, 46, 46, 46, 47),
        (34, 33.8, 33.3, 32.8, 32.3),
        (14, 12.5, 11.5, 10.7, 10),
        20,
        cost_share=0.17,
        debt_rate=BEAR_DEBT_RATE,
    ),
    "Base": Case(
        (34, 29, 24, 20, 17),
        (10, 9, 8, 8, 7),
        (10, 9, 8, 8, 7),
        (45, 32, 25, 20, 16),
        (75, 75.5, 76, 76.5, 77),
        (45, 46, 47, 48, 48.5),
        (34, 33.8, 33.3, 32.8, 32.3),
        (14, 12.5, 11.5, 10.7, 10),
        25,
    ),
    "Bull": Case(
        (37, 34, 29, 25, 21),
        (13, 12, 10, 10, 9),
        (12, 12, 10, 10, 9),
        (65, 42, 32, 25, 20),
        (76, 77, 78, 78.5, 79),
        (46, 48, 50, 51, 52),
        (34, 33, 31.8, 30.8, 30),
        (0.60,) * 5,
        25,
        working=0.15,
        stock_dollars=True,
    ),
}


def base_year():
    """2026 profit after stock pay, corrected."""
    before = EBITDA_2026 - DEP_2026 - INTEREST_2026
    return {
        "Axon's own figure": before * (1 - TAX) / SHARES_2026 * 1000,
        "stock pay": -STOCK_PAY_2026 * (1 - TAX) / SHARES_2026 * 1000,
        "2025 tariff refund": -REFUND * (1 - TAX) / SHARES_2026 * 1000,
        "costs left out every year": -LEFT_OUT_2026 * (1 - TAX) / SHARES_2026 * 1000,
    }


def forecast(case, price=PRICE):
    # With a cost share, running costs and stock pay start from Base's dollars.
    base = forecast(CASES["Base"], price) if case.cost_share is not None else None
    lines, last, shares, cash, coupons, rows = list(LINES), SALES, SHARES, CASH, COUPONS, []
    borrowed = 0.0
    for i, year in enumerate(YEARS):
        growth = (case.software[i], case.taser[i], case.sensors[i], case.platform[i])
        lines = [x * (1 + g / 100) for x, g in zip(lines, growth, strict=True)]
        sales, devices = sum(lines), sum(lines[1:])
        gross = lines[0] * case.software_margin[i] / 100 + devices * case.device_margin[i] / 100
        running = sales * case.running[i] / 100
        if base:
            full = base[i]["sales"]
            running = full * case.running[i] / 100 - case.cost_share * (full - sales)
        ebitda = gross - running
        dep = sales * (2.2 + 0.1 * (i + 1)) / 100
        left_out = sales * case.left_out / 100
        stock_pay = case.stock_pay[i] * (1 if case.stock_dollars else sales / 100)
        if base and not case.stock_dollars:
            stock_pay = case.stock_pay[i] * full / 100
        interest = coupons + borrowed * case.debt_rate - cash * CASH_RATE
        op = ebitda - dep - left_out - stock_pay
        net = (op - interest) * (1 - TAX)
        # Stock pay is treated as cash spent buying back the shares it creates.
        spare = net + dep - case.capex * sales / 100 - case.working * (sales - last)
        if i == 0:
            start = price * shares / net / 1000
        multiple = start + (case.exit - start) * (i + 1) / 5
        spent = case.buyback * max(spare, 0)
        shares *= 1 - spent / (multiple * net)
        cash += spare - spent - NOTES_DUE[i]
        if NOTES_DUE[i] == 1.0:
            coupons -= 0.06125
        if cash < 0.5:  # keep half a billion; borrow the rest
            borrowed, cash = borrowed + 0.5 - cash, 0.5
        rows.append(
            dict(
                year=year,
                sales=sales,
                growth=sales / last - 1,
                gross=gross / sales,
                ebitda=ebitda / sales,
                stock_pay=stock_pay,
                op=op / sales,
                net=net,
                reported=spare + stock_pay,
                spare=spare,
                shares=shares,
                eps=net / shares * 1000,
                net_debt=DEBT - sum(NOTES_DUE[: i + 1]) + borrowed - cash,
                lines=[round(x, 2) for x in lines],
            )
        )
        last = sales
    return rows


def outcome(eps, multiple, price=PRICE):
    """Yearly return and the price for 15%. Axon pays no dividend."""
    return (eps * multiple / price) ** 0.2 - 1, eps * multiple / 1.15**5


def result(name, price=PRICE):
    """The case's rows, its yearly return and its price for 15%."""
    rows = forecast(CASES[name], price=price)
    return rows, *outcome(rows[-1]["eps"], CASES[name].exit, price)


def checks():
    b, bear, bull = CASES["Base"], CASES["Bear"], CASES["Bull"]
    yield "Base", b
    yield "Software as in Bear", replace(b, software=bear.software)
    yield "Software as in Bull", replace(b, software=bull.software)
    yield "Drones and counter-drone as in Bear", replace(b, platform=bear.platform)
    yield "Device margin stays at 45%", replace(b, device_margin=(45,) * 5)
    yield "Operating costs stay at 34% of sales", replace(b, running=(34,) * 5)
    yield "Stock pay stays at 14% of sales", replace(b, stock_pay=(14,) * 5)
    yield "Stock pay flat at $600M", replace(b, stock_pay=(0.6,) * 5, stock_dollars=True)
    yield "Half of each extra sales dollar tied up", replace(b, working=0.5)
    yield "All spare cash buys shares", replace(b, buyback=1.0)
    yield "Bull sales, margins and stock pay", replace(bull, working=b.working)


# The Bear of decision 293: pricing power breaks, so it keeps its 18x
OLD_BEAR = Case(
    (28, 19, 14, 11, 10),
    (4, -3, 0, 3, 4),
    (4, -3, 0, 3, 4),
    (25, 12, 10, 10, 8),
    (74, 73, 73, 73, 73),
    (43, 41, 41, 42, 42),
    (34.9, 35.5, 35.5, 35, 34.5),
    (14.5, 13.5, 12.5, 12, 11.5),
    18,
    working=0.30,
)


def stress():
    bear = CASES["Bear"]
    yield "Stock pay stays at 14% of Base's sales", replace(bear, stock_pay=(14,) * 5)
    yield (
        "Drones stop growing after 2027",
        replace(bear, platform=(45, 0, -10, 0, 0), exit=OLD_BEAR.exit),
    )
    yield "Old Bear: privacy votes, price cuts, slower software", OLD_BEAR


def stress_rows(price=PRICE):
    """Each test has its own exit, which prices the buybacks too. None is a case."""
    for label, case in stress():
        eps = forecast(case, price)[-1]["eps"]
        yield label, case.exit, eps, outcome(eps, case.exit, price)[0]


def check_rows():
    for label, case in checks():
        eps = forecast(case)[-1]["eps"]
        yield label, eps, outcome(eps, case.exit)[0]


# Growth check, beside the cases and never a reason to buy by itself. Similar companies' 2025
# operating margin after stock pay, acquisition amortization added back [filed, calc].
PEERS = {"Tyler": 0.194, "Garmin": 0.263, "Motorola Solutions": 0.276}
MATURE = sum(PEERS.values()) / len(PEERS)
# Sales growth 2032-36 and the 2036 margin: the peer average in Base; Bull is there already.
LATER = {"Base": ((13, 12, 11, 10, 9), MATURE), "Bull": ((16, 14, 13, 11, 10), max(PEERS.values()))}


def mature_multiple(price=PRICE, margin=MATURE):
    """Price over what 2026 sales would earn at a mature margin."""
    return price * SHARES / 1000 / (SALES * margin * (1 - TAX))


def ten_years(name, price=PRICE, multiple=25):
    """2036 EPS and the ten-year return, on from the case's 2031."""
    last = result(name, price)[0][-1]
    sales, shares, margin, (growth, goal) = last["sales"], last["shares"], last["op"], LATER[name]
    step, case = (goal - margin) / 5, CASES[name]
    for g in growth:
        before, sales, margin = sales, sales * (1 + g / 100), margin + step
        net = sales * margin * (1 - TAX)
        # The notes are repaid by 2031, so all spare cash buys shares, at the exit multiple.
        spare = net + sales * (2.7 - case.capex) / 100 - case.working * (sales - before)
        shares *= 1 - spare / (multiple * net)
    eps = net / shares * 1000
    return eps, (eps * multiple / price) ** 0.1 - 1


def main():
    for price in (PRICE, LATEST):
        print(f"At ${price}: {mature_multiple(price):.0f}x mature earnings ({MATURE:.1%} margin)")
        for name in LATER:
            print(f"  {name}: 2036 EPS {{:.2f}}, {{:.1%}} a year".format(*ten_years(name, price)))
    bridge = base_year()
    print(
        "2026 per share:",
        {k: round(v, 2) for k, v in bridge.items()},
        f"= {sum(bridge.values()):.2f}",
    )
    print(
        f"2026 sales {SALES:.3f}, lines {[round(x, 3) for x in LINES]}; US sales per police "
        f"job ${SALES * US_SHARE * 1e9 / OFFICERS:,.0f}"
    )
    for name in NAMES:
        rows, *_ = result(name)
        print(
            f"\n{name}, exit {CASES[name].exit}x; sales growth a year "
            f"{(rows[-1]['sales'] / SALES) ** 0.2 - 1:.1%}; 2031 US sales per police job "
            f"${rows[-1]['sales'] * US_SHARE * 1e9 / OFFICERS:,.0f}"
        )
        for r in rows:
            print(
                "  "
                + "  ".join(
                    f"{k} {v}"
                    if k in ("year", "lines")
                    else f"{k} {v:.1%}"
                    if k in ("growth", "gross", "ebitda", "op")
                    else f"{k} {v:.2f}"
                    for k, v in r.items()
                )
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
    print(f"\n2031 EPS needed for 15% at 25x: {PRICE * 1.15**5 / 25:.2f}")
    for label, eps, rate in check_rows():
        print(f"{label}: 2031 EPS {eps:.2f}, {rate:.1%}")

    print("\nStress tests, not cases")
    for label, multiple, eps, rate in stress_rows():
        print(f"{label}, at {multiple}x: 2031 EPS {eps:.2f}, {rate:.1%}")


if __name__ == "__main__":
    main()
