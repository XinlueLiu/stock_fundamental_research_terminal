"""Qualcomm Bear, Base and Bull on the hyperscalers' spending paths, December 24, 2026.

Run uv run python scripts/qcom_dec2026.py. US$ billions and US$ per share, fiscal
years to late September. Data-centre sales are a share of the four hyperscalers' yearly
spending: a yardstick, not a claim about who pays. Stock pay is a cost.
"""

import sys
from dataclasses import dataclass, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

import avgo_dec2026 as avgo

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 168.85, 161.79  # Dec 18 and Dec 22, 2026 closes
OWNER_2026 = 7.73  # companies/QCOM/scenarios.yaml
SALES_2026, SHARES, NET_DEBT = 43.12, 1.073, 7.4  # filed
DEPRECIATION, RATE, TAX = 1.2, 0.05, 0.13
DIVIDEND, WORKING_CAPITAL = 3.68, 0.15  # $0.92 a quarter, held flat
LIFE = 7  # [est] years; depreciation closes a seventh of its gap to capital spending a year
OTHER_SALES, UNALLOCATED = 0.2, 0.3  # [est]
STOCK_PAY = (4.2, 4.3, 4.5, 4.7, 4.9)  # after tax; Q1 FY27 guide is $0.99 a share a quarter
LEAVING = (1.4, 0.3, 0, 0, 0)  # [est] the customer moving to its own modems; chips only


@dataclass(frozen=True)
class Case:
    android: tuple
    auto: tuple
    iot: tuple
    share: tuple  # data-centre sales, % of the four's spending
    dc_margin: tuple  # before depreciation, %
    core_margin: tuple  # other chips, before depreciation, %
    licensing: tuple
    licence_margin: float
    capex: float
    exit: float
    stock_pay: tuple = STOCK_PAY
    tax: float = TAX
    buyback: float = 1.0


CASES = {
    # The chip downturn in tsm_dec2026.py. Phones fall 10% and IoT 15%, then both regain 10%.
    # Filed falls in FY2023 were 22% and 19%, but phones had jumped 41% the year before; no such
    # jump comes first here [est]. The margin loses three points and regains two.
    "Bear": Case((16, 16, 14.4, 14.4, 15.8), (7.8, 8.4, 9, 9.5, 10), (7.2, 7.2, 6.1, 6.1, 6.7),
                 (0.45, 0.7, 0.7, 0.7, 0.7), (0, 5, 8, 8, 8), (27.5, 27, 24, 24, 26),
                 (5.4, 5.3, 5.2, 5.1, 5.0), 70, 2.6, 12),
    "Base": Case((17, 17.5, 18, 18.5, 19), (8.4, 9.6, 10.5, 11.5, 12.5),
                 (7.7, 8.4, 9.1, 9.8, 10.5), (0.47, 0.85, 1.15, 1.25, 1.3),
                 (5, 14, 20, 23, 23), (28.5, 30, 31.3, 31.3, 31.3),
                 (5.5, 5.5, 5.5, 5.6, 5.6), 72, 2.9, 17),
    "Bull": Case((18, 19.3, 20.5, 21.5, 22.5), (8.8, 10.3, 12, 13.5, 15),
                 (8, 9.5, 11.5, 13, 14.5), (0.5, 0.95, 1.3, 1.6, 1.9), (8, 18, 24, 27, 28),
                 (29.5, 31.5, 33.5, 33.5, 33.5), (5.6, 5.7, 5.9, 6.0, 6.2), 73, 3.5, 20),
}


def forecast(name, case=None, paths=None, price=PRICE):
    c = case or CASES[name]
    four = paths or avgo.big4_spending(name)
    shares, debt, dep, last = SHARES, NET_DEBT, DEPRECIATION, SALES_2026
    rows = []
    for i, year in enumerate(range(2027, 2032)):
        data = four[i] * c.share[i] / 100
        core = c.android[i] + LEAVING[i] + c.auto[i] + c.iot[i]
        sales = core + data + c.licensing[i] + OTHER_SALES
        dep += (c.capex - dep) / LIFE
        chip_profit = core * c.core_margin[i] / 100 + data * c.dc_margin[i] / 100 - dep
        before_pay = chip_profit + c.licensing[i] * c.licence_margin / 100 - UNALLOCATED
        net = (before_pay - debt * RATE) * (1 - c.tax) - c.stock_pay[i]
        cash = net + dep - c.capex - WORKING_CAPITAL * (sales - last) - DIVIDEND * shares
        if i == 0:
            start = price * shares / net
        multiple = start + (c.exit - start) * (i + 1) / 5
        if cash > 0:
            shares -= c.buyback * cash / (multiple * net / shares)
            debt -= (1 - c.buyback) * cash
        else:
            debt -= cash
        last = sales
        rows.append(dict(year=year, data=data, core=core, sales=sales,
                         chip_margin=chip_profit / (core + data),
                         op=(before_pay - c.stock_pay[i] / (1 - c.tax)) / sales, dep=dep,
                         net=net, cash=cash, debt=debt, shares=shares, eps=net / shares,
                         non_gaap=(net + c.stock_pay[i]) / shares))
    return rows


def outcome(eps, multiple, price=PRICE):
    """Yearly return, and the price for 15%, with the dividend held flat."""
    def worth(rate):
        paid = sum(DIVIDEND / (1 + rate) ** y for y in range(1, 6))
        return paid + eps * multiple / (1 + rate) ** 5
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
    b = CASES["Base"]
    yield "Base", {}
    yield "Data centre stays at 2027's share", dict(case=replace(b, share=(0.47,) * 5))
    yield "Data centre at guide ($15B in 2029), then flat", dict(
        case=replace(b, share=tuple(100 * x / f for x, f in zip(
            (5, 9.5, 15, 15, 15), avgo.big4_spending("Base"), strict=True))))
    yield "Data-centre margin stops at 12%", dict(case=replace(b, dc_margin=(5, 10, 12, 12, 12)))
    yield "Samsung takes back $3B from 2028", dict(
        case=replace(b, android=(17, 14.5, 15, 15.5, 16)))
    yield "Other chips' margin 4 points lower from 2028", dict(
        case=replace(b, core_margin=(28.5, 26, 27.3, 27.3, 27.3)))
    yield "Cars and IoT hit the 2029 targets ($10B, $14B)", dict(
        case=replace(b, auto=(8.4, 9.6, 10.5, 11.5, 12.5), iot=(7.7, 10.5, 14, 14.7, 15.4)))
    yield "Tax 17%", dict(case=replace(b, tax=0.17))
    yield "Stock pay back to 2026's $3.0B", dict(case=replace(b, stock_pay=(3.0,) * 5))
    yield "Half of spare cash goes to deals that earn nothing", dict(deals=True)
    yield "The four spend as in Bear", dict(paths=avgo.big4_spending("Bear"))
    yield "The four spend as in Bull", dict(paths=avgo.big4_spending("Bull"))


def stress():
    """One change to Bear at a time, each with its own exit; none is a case."""
    bear = CASES["Bear"]
    yield "Samsung takes back $3B from 2028", replace(
        bear, android=(16, 13, 11.7, 11.7, 12.9)), None
    yield "Phones fall 22% and IoT 19%, all of FY2023's fall", replace(
        bear, android=(16, 16, 12.5, 12.5, 13.7), iot=(7.2, 7.2, 5.8, 5.8, 6.4)), None
    yield "AI customers buy less of its chips", replace(
        bear, share=(0.45, 0.7, 0.7, 0.6, 0.5)), None
    yield "Old Bear: all at once, and the four halve spending", Case(
        (16, 15.5, 15, 14.7, 14.5), (7.8, 8.4, 9, 9.5, 10), (7.2, 7.2, 7.3, 7.4, 7.5),
        (0.45, 0.7, 0.7, 0.6, 0.5), (0, 5, 8, 8, 8), (27.5, 27, 27, 27, 27),
        (5.4, 5.3, 5.2, 5.1, 5.0), 70, 2.6, 12), avgo.published_spending("Bear")


def stress_rows():
    for label, case, paths in stress():
        eps = forecast("Bear", case, paths)[-1]["eps"]
        yield label, case.exit, eps, outcome(eps, case.exit)[0]


def check_rows():
    for label, change in checks():
        if change.pop("deals", False):
            # Cash spent on deals neither buys shares nor pays debt.
            rows = forecast("Base", case=replace(CASES["Base"], buyback=0.5))
            spent = 0.5 * sum(r["cash"] for r in rows[:-1])
            eps = (rows[-1]["net"] - spent * RATE * (1 - TAX)) / rows[-1]["shares"]
        else:
            eps = forecast("Base", **change)[-1]["eps"]
        yield label, eps, outcome(eps, CASES["Base"].exit)[0]


def main():
    for name in NAMES:
        rows, *_ = result(name)
        print(f"\n{name}, exit {CASES[name].exit}x")
        for r in rows:
            print("  " + "  ".join(f"{k} {v:.1%}" if k in ("op", "chip_margin")
                                   else f"{k} {v:.2f}" for k, v in r.items()))
        for price in (PRICE, LATEST):
            eps = forecast(name, price=price)[-1]["eps"]
            print(f"  at ${price}: EPS {eps:.2f}", {m: "{:.1%}, ${:.0f}".format(
                *outcome(eps, m, price)) for m in (12, 15, 17, 20, 25)})
    print()
    for label, eps, rate in check_rows():
        print(f"{label}: 2031 EPS {eps:.2f}, {rate:.1%}")
    print("\nStress tests, not cases")
    for label, multiple, eps, rate in stress_rows():
        print(f"{label}, at {multiple}x: 2031 EPS {eps:.2f}, {rate:.1%}")


if __name__ == "__main__":
    main()
