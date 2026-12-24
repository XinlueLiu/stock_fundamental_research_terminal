"""Intuitive Surgical Bear, Base and Bull, December 24, 2026.

Run uv run python scripts/isrg_dec2026.py.
US$ millions, procedures in thousands, US$ per share, calendar years. Owner profit counts stock pay
as a cost and leaves out acquisition amortization, tariff refunds and the $450M settlement.
[filed] = Q3 2026 10-Q and release or 2025 10-K unless stated; [mgmt] = Q3 call; the rest [est].
Bear is one ordinary cut in hospital budgets in 2029 (decision 301). Base and Bull are those of
decision 293.
"""

from dataclasses import dataclass, replace

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 417.49, 431.72  # Dec 18 and Dec 22, 2026 closes
YEARS = range(2027, 2032)
REGIONS = ("US", "Europe", "Asia", "Other")

# 2026: nine months filed, fourth quarter from the company's own guidance
OWNER_2026 = 9.31  # see bridge()
OWNER_9M = 2426.0  # GAAP 2,162.4 to owner profit; see bridge()
SHARES_9M, SHARES_END = 356.2, 349.2  # filed average; Oct count 346.6 plus 2.6 of dilution
SALES_2026 = 11966.0
STOCK_PAY_2026 = 865.0  # guide midpoint [mgmt]
NON_GAAP_OP_2026 = 0.690 * SALES_2026 - 3039.2 * 1.12  # guided gross margin and cost growth
REFUNDS, INTEREST_2026, MINORITY = 63.7, 305.0, 15.0  # filed; guide; filed 11.2 in nine months
DEPRECIATION_2026 = 754.0  # 559 filed in nine months, plus 195

# Procedures: US filed 1,639 and rest 1,003 in nine months; Q4 +10% and +20%. The split of the
# rest by region is not filed: by installed base [est].
PROCEDURES = {"US": 2241.0, "Europe": 630.0, "Asia": 575.0, "Other": 164.0}
BASE = {"US": 7040.0, "Europe": 2546.0, "Asia": 2253.0, "Other": 695.0}  # Sep filed, plus 440
ION_PROCEDURES, ION_BASE, ION_ADDS = 192.0, 1200.0, 180.0
PER_PROCEDURE, PER_ION = 1.86, 2.20  # instruments, $ thousands; filed, and derived for Ion
PLACED_2026, LEASE_SHARE_2026, SYSTEM_PRICE = 2075.0, 0.55, 1.64
LEASED, PER_LEASED = 4090.0, 0.279  # leased systems at year-end; $M of rent per system a year
LEASED_KEPT = 0.45  # leased systems added net per one placed, 2024-26 filed 73%, 47%, 42%
BUYOUT, OTHER_SYSTEMS = 0.052, 141.0  # $M a year per leased system; Ion sales and the rest
PER_SERVICE = 0.1458  # $M of service sales per installed system
RETIRED = 110.0

LEASE_ASSETS, LEASE_LIFE, LEASE_LEAVE = 2617.0, 6.5, 0.16  # cost; years; share leaving a year
LEASE_COST = 0.75  # $M moved from inventory per leased system
PROPERTY_DEPRECIATION, PROPERTY_LIFE, UNFINISHED = 391.0, 9.0, 638.0
TAX, CASH, CASH_RATE = 0.215, 6800.0, 0.035
WORKING_CAPITAL, SMALL_DEALS = 0.10, 100.0  # of each extra dollar of sales; a year
US_SOFT_TISSUE, COMPANY_MARKET = 7000.0, 8000.0  # Medtronic Nov 2026; Intuitive Jan 2025


@dataclass(frozen=True)
class Case:
    us: tuple  # da Vinci procedure growth, %
    europe: tuple
    asia: tuple
    other: tuple
    ion: tuple
    per_procedure: tuple  # change in instrument sales per procedure, %
    trade_ins: tuple
    system_price: float  # change a year, %
    lease_share: tuple  # of placements, %
    per_service: tuple  # change in service sales per system, %
    margin: tuple  # before stock pay, depreciation and legal cost, %
    stock_pay: tuple  # % of sales
    legal: float  # % of sales
    exit: float
    busier: float = 2.0  # growth in procedures per system, %
    capex: float = 5.0  # % of sales
    lease_life: float = LEASE_LIFE
    buyback: float = 1.0  # part of free cash after small deals


CASES = {
    # Base until 2028. 2029 takes the middle of three filed slumps (2012-14, 2019-20, 2021-22):
    # margin before stock pay and depreciation -5.4 points, stock pay +0.9 points, placements -16%
    # (trade-ins are set to give that) and instrument sales per procedure -3.8%. US procedures grow
    # 6%, as in 2014. 15% of the lost margin is back after one year and 42% after two.
    "Bear": Case(
        (9.5, 9, 6, 7.5, 7),
        (18, 16, 13, 14, 13),
        (18, 17, 14, 15, 14),
        (20, 18, 15, 16, 15),
        (22, 17, 12, 12, 10),
        (-0.5, -0.5, -3.8, 0.5, 0.5),
        (650, 700, 625, 575, 600),
        0.0,
        (56, 57, 58, 59, 60),
        (3, 2.5, 2, 2, 2),
        (46.2, 46.5, 41.1, 41.9, 43.4),
        (7.1, 7.0, 7.9, 7.8, 7.5),
        0.25,
        20,
    ),
    "Base": Case(
        (9.5, 9, 8.5, 7.5, 7),
        (18, 16, 15, 14, 13),
        (18, 17, 16, 15, 14),
        (20, 18, 17, 16, 15),
        (22, 17, 14, 12, 10),
        (-0.5, -0.5, 0.5, 0.5, 0.5),
        (650, 700, 700, 650, 600),
        0.0,
        (56, 57, 58, 59, 60),
        (3, 2.5, 2, 2, 2),
        (46.2, 46.5, 46.8, 47, 47.2),
        (7.1, 7.0, 6.9, 6.8, 6.7),
        0.25,
        25,
    ),
    "Bull": Case(
        (11, 11, 10.5, 10, 9.5),
        (20, 19, 18, 17, 16),
        (20, 20, 19, 18, 17),
        (22, 21, 20, 19, 18),
        (28, 24, 20, 17, 15),
        (1, 1, 1.5, 1.5, 1.5),
        (700, 800, 850, 800, 750),
        1.0,
        (55, 55, 55, 55, 55),
        (4, 3.5, 3, 3, 3),
        (47, 48, 48.8, 49.4, 50),
        (7.0, 6.7, 6.4, 6.2, 6.0),
        0.25,
        25,
    ),
}


def bridge():
    """2026 owner profit and EPS: nine months from GAAP, fourth quarter from guidance."""
    steps = {
        "GAAP, nine months": 2162.4,
        "Settlement after tax": 347.0,
        "Other one-offs": 6.9,
        "Acquisition amortization": 31.1,
        "Stock-pay tax windfall": -103.2,
        "Internal asset transfer tax": 32.1,
        "Tariff refunds": -50.0,
    }
    q4_sales = SALES_2026 - 8711.8
    q4_op = NON_GAAP_OP_2026 - 3564.5
    q4 = (q4_op + INTEREST_2026 - 241.9) * (1 - 0.22) - 4 - (STOCK_PAY_2026 - 632.0) * 0.76
    profit = sum(steps.values()) + q4
    return steps, q4_sales, q4_op, q4, profit, profit / ((3 * SHARES_9M + SHARES_END) / 4)


def forecast(case, price=PRICE):
    growth = dict(zip(REGIONS, (case.us, case.europe, case.asia, case.other), strict=True))
    procedures, base = dict(PROCEDURES), dict(BASE)
    ion, ion_base, leased = ION_PROCEDURES, ION_BASE, LEASED
    per_procedure, per_service, system_price = PER_PROCEDURE, PER_SERVICE, SYSTEM_PRICE
    sales, shares, cash, lease_assets = SALES_2026, SHARES_END, CASH, LEASE_ASSETS
    property_dep, rows = PROPERTY_DEPRECIATION, []
    for i, year in enumerate(YEARS):
        installed = sum(base.values())
        for r in REGIONS:
            procedures[r] *= 1 + growth[r][i] / 100
            base[r] *= (1 + growth[r][i] / 100) / (1 + case.busier / 100)
        ion *= 1 + case.ion[i] / 100
        per_procedure *= 1 + case.per_procedure[i] / 100
        instruments = sum(procedures.values()) * per_procedure + ion * PER_ION

        net_adds = sum(base.values()) - installed
        placed = net_adds + case.trade_ins[i] + RETIRED
        leases = placed * case.lease_share[i] / 100 + ION_ADDS / 2
        system_price *= 1 + case.system_price / 100
        rent_price = PER_LEASED * system_price / SYSTEM_PRICE
        average_leased = leased + leases * LEASED_KEPT / 2
        leased += leases * LEASED_KEPT
        systems = (
            placed * (1 - case.lease_share[i] / 100) * system_price
            + average_leased * (rent_price + BUYOUT)
            + OTHER_SYSTEMS
        )

        per_service *= 1 + case.per_service[i] / 100
        service = (installed + net_adds / 2 + ion_base + ION_ADDS / 2) * per_service
        ion_base += ION_ADDS
        before, sales = sales, instruments + systems + service

        moved = leases * LEASE_COST
        start = lease_assets
        lease_assets += moved - lease_assets * LEASE_LEAVE
        lease_dep = (start + lease_assets) / 2 / case.lease_life
        capex = sales * case.capex / 100
        new = capex + (UNFINISHED / 3 if i < 3 else 0)
        property_dep += (new - property_dep) / PROPERTY_LIFE
        dep = lease_dep + property_dep

        stock_pay = sales * case.stock_pay[i] / 100
        op = sales * (case.margin[i] - case.legal) / 100 - dep - stock_pay
        net = (op + cash * CASH_RATE) * (1 - TAX) - MINORITY
        free = net + stock_pay + dep - capex - moved - WORKING_CAPITAL * (sales - before)
        # Buybacks first cancel the year's stock pay; the rest shrinks the count, at a multiple
        # moving evenly from today's forward figure to the exit.
        if i == 0:
            first = price * shares / net
        multiple = first + (case.exit - first) * (i + 1) / 5
        spent = case.buyback * (free - SMALL_DEALS)
        opening = shares
        shares *= 1 - (spent - stock_pay) / (multiple * net)
        cash += free - SMALL_DEALS - spent - (347 if i == 0 else 0)  # settlement, after tax
        average = (opening + shares) / 2
        rows.append(
            dict(
                year=year,
                sales=sales,
                instruments=instruments,
                systems=systems,
                service=service,
                op=op / sales,
                company_op=(op + stock_pay + sales * case.legal / 100) / sales,
                dep=dep,
                lease_dep=lease_dep,
                moved=moved,
                free=free,
                after_pay=free - stock_pay,
                net=net,
                shares=average,
                eps=net / average,
                procedures=sum(procedures.values()),
                us=procedures["US"],
                base=sum(base.values()),
                placed=placed,
                per_procedure=per_procedure,
            )
        )
    return rows


def outcome(eps, multiple, price=PRICE):
    """Yearly return and the price for 15%. Intuitive pays no dividend."""
    return (eps * multiple / price) ** 0.2 - 1, eps * multiple / 1.15**5


def result(name, price=PRICE):
    """The case's rows, its yearly return and its price for 15%."""
    rows = forecast(CASES[name], price=price)
    return rows, *outcome(rows[-1]["eps"], CASES[name].exit, price)


def checks():
    b, bear, bull = CASES["Base"], CASES["Bear"], CASES["Bull"]
    yield "Base", b
    yield "US procedures as in Bear", replace(b, us=bear.us)
    yield (
        "Europe, Asia and other as in the rivals test",
        replace(b, europe=OLD_BEAR.europe, asia=OLD_BEAR.asia, other=OLD_BEAR.other),
    )
    yield (
        "All procedures as in Bull",
        replace(b, us=bull.us, europe=bull.europe, asia=bull.asia, other=bull.other),
    )
    yield "Asia stops growing", replace(b, asia=(0, 0, 0, 0, 0))
    yield (
        "Instrument prices as in the rivals test",
        replace(b, per_procedure=OLD_BEAR.per_procedure),
    )
    yield (
        "Margin and stock pay as in Bear",
        replace(b, margin=bear.margin, stock_pay=bear.stock_pay),
    )
    yield (
        "Company margin about 37% from 2028 (mid of its range)",
        replace(b, margin=(46.2, 43.5, 43.8, 44, 44.2)),
    )
    yield "Leased systems written off over 5 years", replace(b, lease_life=5.0)
    yield "70% of systems leased", replace(b, lease_share=(60, 65, 70, 70, 70))
    yield "Legal cost 0.9% of sales, as in 2016-26", replace(b, legal=0.9)
    yield "Half of free cash buys shares", replace(b, buyback=0.5)


# The Bear of decision 293: rivals break the near-monopoly, so it keeps its 18x
OLD_BEAR = Case(
    (7.5, 5, 3.5, 3, 3),
    (15, 11, 8, 6, 6),
    (12, 8, 5, 4, 4),
    (16, 12, 9, 8, 8),
    (15, 10, 7, 5, 5),
    (-3, -3, -2, -2, -2),
    (500, 450, 450, 450, 450),
    -2.0,
    (57, 59, 61, 63, 65),
    (1, 0, 0, 0, 0),
    (45, 43.5, 42.5, 42, 42),
    (7.4, 7.5, 7.5, 7.5, 7.5),
    1.0,
    18,
    busier=1.0,
)


def stress():
    bear, old = CASES["Bear"], OLD_BEAR
    yield "Rivals win abroad and instrument prices fall", replace(
        bear, europe=old.europe, asia=old.asia, other=old.other,
        per_procedure=old.per_procedure, system_price=old.system_price, exit=OLD_BEAR.exit)
    yield "Old Bear: rivals, price cuts and fading US growth", old


def stress_rows(price=PRICE):
    """Each test has its own exit, which prices the buybacks too. None is a case."""
    for label, case in stress():
        eps = forecast(case, price)[-1]["eps"]
        yield label, case.exit, eps, outcome(eps, case.exit, price)[0]


def check_rows():
    for label, case in checks():
        eps = forecast(case)[-1]["eps"]
        yield label, eps, outcome(eps, case.exit)[0]


def main():
    steps, q4_sales, q4_op, q4, profit, eps = bridge()
    print("2026 bridge", {k: round(v, 1) for k, v in steps.items()})
    print(
        f"  nine months {sum(steps.values()):.0f}, per share "
        f"{sum(steps.values()) / SHARES_9M:.2f}; Q4 sales {q4_sales:.0f} "
        f"({q4_sales / 2866.2 - 1:.1%}), company operating profit {q4_op:.0f} "
        f"({q4_op / q4_sales:.1%}), owner profit {q4:.0f}; 2026 {profit:.0f}, EPS {eps:.2f}"
    )
    print(
        f"  company margin without refunds {(NON_GAAP_OP_2026 - REFUNDS) / SALES_2026:.1%}, "
        f"before depreciation "
        f"{(NON_GAAP_OP_2026 - REFUNDS + DEPRECIATION_2026) / SALES_2026:.1%}"
    )
    for name in NAMES:
        rows, *_ = result(name)
        print(f"\n{name}, exit {CASES[name].exit}x")
        for r in rows:
            print(
                "  "
                + "  ".join(
                    f"{k} {v:.1%}"
                    if k in ("op", "company_op")
                    else f"{k} {v:.2f}"
                    if k in ("eps", "per_procedure")
                    else f"{k} {v:.0f}"
                    for k, v in r.items()
                )
            )
        last = rows[-1]
        print(
            f"  EPS growth {(last['eps'] / eps) ** 0.2 - 1:.1%}, sales "
            f"{(last['sales'] / SALES_2026) ** 0.2 - 1:.1%}, procedures "
            f"{(last['procedures'] / sum(PROCEDURES.values())) ** 0.2 - 1:.1%}; US share of "
            f"soft tissue {last['us'] / US_SOFT_TISSUE:.0%}, of the company's market "
            f"{last['procedures'] / COMPANY_MARKET:.0%}"
        )
        for price in (PRICE, LATEST):
            end = forecast(CASES[name], price)[-1]["eps"]
            print(
                f"  at ${price}: EPS {end:.2f}, for 15% {price * 1.15**5 / end:.1f}x",
                {
                    m: "{:.1%}, ${:.0f}".format(*outcome(end, m, price))
                    for m in (15, 18, 20, 22, 25)
                },
            )
    print()
    for label, end, rate in check_rows():
        print(f"{label}: 2031 EPS {end:.2f}, {rate:.1%}")

    print("\nStress tests, not cases")
    for label, multiple, eps, rate in stress_rows():
        print(f"{label}, at {multiple}x: 2031 EPS {eps:.2f}, {rate:.1%}")


if __name__ == "__main__":
    main()
