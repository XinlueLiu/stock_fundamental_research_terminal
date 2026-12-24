"""Martin Marietta Bear, Base and Bull, rebuilt line by line, December 24, 2026.

Run uv run python scripts/mlm_dec2026.py.
US$ millions and US$ per share, calendar years. [filed] = 10-K, 10-Q, 8-K or results release;
[mgmt] = said by management; [news]; [est] = assumption; [calc] = worked out from filed figures.
Sources and reasoning: companies/phase_research/Group-4-Physical-Infrastructure/
MLM-Phases-1-4-Dec24-2026.md. All case inputs are [est].
Owner profit is adjusted profit from continuing operations without the amortization of bought
customer lists and names, less a normal year of the site write-offs it leaves out. Bought permits
and use rights stay a cost, like depletion, as at Vulcan. Stock pay is already a cost inside it.

Bear (decision 298): one recession from 2028, about half of 2008-11, shared by MLM, VMC, ROAD, WM
and GFL. Tons -6, -11.5, +2.5, +2.5%; price +3, +2.5, +1, +3%. Filed like for like:
- 2008-11, MLM: tons -11.6, -23.0, +5.3, -3.5%; price +6.9, +2.1, -3.4, +2.7%.
- 2002-04, MLM: tons -2.6, +4.5, +1.2%; price +2.4, +1.3, +3.2%. Vulcan's tons -8% in 2002, +7% in
  2003. 2022-24: MLM's tons -8% and Vulcan's -7% over two years, with prices still rising.
- Recovery: MLM's tons averaged +2.3% a year in 2010-13, +2.8% in 2003-04 and +4% in 2021.
"""

from dataclasses import dataclass, replace

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 545.24, 549.43  # Dec 18 and Dec 22, 2026 closes
YEARS = range(2027, 2032)

# 2026: nine months filed; the rest is what the November guide implies [mgmt]
ADJUSTED_9M, SHARES_9M, NET_9M, GUIDE_NET = 12.48, 61.9, 592, 800
SHARES_Q4 = 71.2  # 71.118 at Oct 30 plus awards [filed]
BRIDGE_FEE = 27  # loan commitment for Lhoist, booked as interest and not taken out [filed]
TAX, LIST_TAX = 0.21, 0.246  # guide [mgmt]; statutory rate, filed, for amortization
# Yearly amortization: 25 before 2026 deals, split as in 2025 (21 of 26 is lists and names); then
# filed values and lives of what was bought in 2026: permits, customer lists, use rights and other
LISTS_OLD, RIGHTS_OLD = 25 * 21 / 26, 25 * 5 / 26
LISTS_NEW, RIGHTS_NEW = 2007 / 23, 3849 / 85 + 234 / 20
AMORTIZATION = LISTS_OLD + RIGHTS_OLD + LISTS_NEW + RIGHTS_NEW
LHOIST_PART = 5969 / 6090  # of the 2026 intangibles [filed]
LHOIST_DAYS = 132 / 365  # Aug 21 to Dec 31
WRITE_OFFS = 0.01  # of owner profit: 18.8 (2018), 50 (2024), 21 (2025) over 2016-25 [filed]

TONS_2026 = 198.5 * 1.13  # guide midpoints [mgmt]
PRICE_2026 = 23.30 * 0.975
CASH_GROSS_2026 = 1590 + 78 + 477 + 170  # guide, inventory mark-up, depreciation, Q4 [est]
FREIGHT = 4337 / 172.6 - 22.85  # billed freight a ton, no profit in it [calc]
FULL_YEAR_TONS = 4.5  # Quikrete's January-February and New Frontier to May 15 [est]
OTHER_2026, OTHER_PROFIT_2026 = 1070, 106 + 52  # guide plus depreciation [est]
BETWEEN = -0.16  # sales between product lines, share of other materials [calc]
HERITAGE_2026, HERITAGE_PROFIT_2026 = 585, 164 + 52  # magnesia and Ohio lime; Q4 [est]
LHOIST_IN_2026, LHOIST_SALES_2026 = 290, 1754 * 1.045  # [news]; full year, first half +4.8%
LHOIST_FULL_2026 = 780  # 786 in 2025, first half flat on the year before [calc, filed]
EBITDA_2026 = 2475  # guide midpoint [mgmt]
OFFICE_2026 = EBITDA_2026 - (
    CASH_GROSS_2026 + OTHER_PROFIT_2026 + HERITAGE_PROFIT_2026 + LHOIST_IN_2026
)  # head office, selling and small items: the balancing line [calc]

DEBT = 12300  # end of 2026, net of cash: 12,683 at Sep 30 less Q4 paydown [est]
START_SHARES = 71.2
DIVIDEND = 3.36  # a share [filed]
RATE = (0.050, 0.051, 0.051, 0.052, 0.052)  # 4.9% now [calc]; 3.5% notes roll in 2027, 2.4-2.5%
# notes in 2030-31
# Loan agreement of Aug 18, 2026, section 5.09 [filed]: debt over EBITDA of 3.75x from Q1 2028.
# Its EBITDA adds back stock pay, and up to 500 of receivables borrowing is left out of debt.
COVENANT, RECEIVABLES, STOCK_PAY = 3.75, 500, 65  # stock pay [est], 49 in nine months [filed]
# Debt due [filed], and extra points on what cash does not repay: 1.0, the rise in average Baa
# yields from 2007 to 2008 (6.5 to 7.5%, Moody's through FRED). RATE already rolls the 2027 notes.
DUE = {2027: (794 + 420, 0), 2029: (750 + 1500, 1), 2030: (475, 1), 2031: (900, 1)}
COST_FIXED = 0.25  # share of cash cost that does not move with tons, 2009 record [calc]
FX_EXPOSURE = 0.03  # [est], no geographic profit breakout for the combined company
TRACK_COST = 13  # third-party rail track maintenance in 2025 [filed], below operating profit


@dataclass(frozen=True)
class Case:
    volume: tuple  # aggregates like for like, %
    price: tuple  # %
    cost: tuple  # cash cost a ton at steady volume, %
    other: tuple  # other building materials EBITDA
    heritage: tuple  # magnesia and Ohio lime EBITDA
    lhoist: tuple  # EBITDA after its own overhead, with savings
    office: float  # cost growth, %
    depreciation: tuple  # without acquisition amortization
    capex: tuple  # % of sales
    exit: float
    leverage: float  # debt over EBITDA held once reached
    fixed: float = COST_FIXED
    working_capital: float = 0.15  # of each extra dollar of sales [est]
    new_debt: bool = True  # permits borrowing after deleveraging, subject to the target
    fx: float = 0  # change in foreign currency against dollar, as a fraction
    cash_conversion: float | None = None  # one-change test; replaces the cash build
    dearer: bool = False  # loans falling due cost more
    sell_shares: bool = True  # sells stock when the loan limit is broken


CASES = {
    "Bear": Case(
        volume=(-3, -6, -11.5, 2.5, 2.5),
        price=(3, 3, 2.5, 1, 3),
        cost=(3.5, 3, 1.5, 2, 3),
        # the smaller lines lose half of what they lose in a full repeat
        other=(156.5, 150, 133.5, 139.5, 143),
        heritage=(217.5, 217, 211.5, 221.5, 231.5),
        lhoist=(805, 830, 800, 837.5, 860),
        office=2,
        depreciation=(875, 895, 900, 905, 915),  # kept rising in 2020 and 2023-24
        capex=(8, 7.5, 7, 7.5, 7.5),
        exit=18,
        leverage=2.5,
        dearer=True,
    ),
    "Base": Case(
        volume=(-1, 1, 1, 1, 1),
        price=(5, 5, 4.5, 4.5, 4.5),
        cost=(3.5,) * 5,
        other=(163, 170, 177, 184, 191),
        heritage=(225, 234, 243, 253, 263),
        lhoist=(820, 880, 935, 965, 990),
        office=3.5,
        depreciation=(875, 910, 945, 985, 1025),
        capex=(8.5, 9, 9, 9, 9),
        exit=22,
        leverage=2.25,
    ),
    "Bull": Case(
        volume=(1, 2, 2, 2, 2),
        price=(6.5, 6.5, 6, 5.5, 5.5),
        cost=(3.5,) * 5,
        other=(170, 182, 195, 208, 222),
        heritage=(230, 245, 261, 278, 296),
        lhoist=(840, 930, 1010, 1060, 1110),
        office=3.5,
        depreciation=(875, 915, 960, 1005, 1055),
        capex=(8.5, 9, 9, 9, 9),
        exit=25,
        leverage=2.25,
    ),
}
# Stress case, no return: MLM's own 2008-11 volumes in full, with its prices except 2028: that
# year's 6.9% rise came with a 12% jump in cash cost on dear diesel, so 2028 takes 3% on each
FULL_REPEAT = Case(
    volume=(-3, -12, -23, 5, -3),
    price=(3, 3, 2, -3, 3),
    cost=(3.5, 3, 0, 2, 3),
    other=(150, 130, 90, 95, 95),
    heritage=(210, 200, 180, 190, 200),
    # sales fall 14% in 2029, as MLM's own lime and magnesia did in 2009 [filed]
    lhoist=(790, 780, 665, 710, 730),
    office=2,
    depreciation=(875, 890, 860, 850, 850),
    capex=(8, 7, 5.5, 6, 6.5),
    exit=18,
    leverage=2.5,
)


def year_2026():
    """The bridge to 2026 owner EPS, and the same year as if Lhoist were owned throughout."""
    q4 = GUIDE_NET - NET_9M  # the guide has no deal costs or mark-ups left for Q4
    shares = (3 * SHARES_9M + SHARES_Q4) / 4
    adjusted = (ADJUSTED_9M * SHARES_9M + q4) / shares
    fee = BRIDGE_FEE * (1 - TAX) / shares
    amortization = LISTS_OLD + LISTS_NEW * (
        LHOIST_PART * LHOIST_DAYS + (1 - LHOIST_PART) * 0.6
    )  # permits and use rights stay a cost
    lists = amortization * (1 - LIST_TAX) / shares
    left_out = WRITE_OFFS * (adjusted + fee + lists)
    ebitda = EBITDA_2026 + LHOIST_FULL_2026 - LHOIST_IN_2026 + 20  # 20: other 2026 deals [est]
    full = owner_profit(ebitda, 855, 0.05 * 12550, TRACK_COST) / SHARES_Q4
    return dict(
        q4=q4 / SHARES_Q4, shares=shares, adjusted=adjusted, fee=fee, lists=lists,
        left_out=-left_out, owner=adjusted + fee + lists - left_out,
        full_year=full, full_ebitda=ebitda, amortization=amortization,
    )  # fmt: skip


RIGHTS_COST = (RIGHTS_OLD + RIGHTS_NEW) * (1 - LIST_TAX) * (1 - WRITE_OFFS)  # after tax


def owner_profit(ebitda, depreciation, interest, track_cost):
    before = ebitda - depreciation - interest - track_cost
    # amortization saves tax at 24.6%, the rest is taxed at 21%; permits and rights stay a cost
    net = (before - AMORTIZATION) * (1 - TAX) + AMORTIZATION * (1 - LIST_TAX)
    return net * (1 - WRITE_OFFS) - RIGHTS_COST


OWNER_2026 = round(year_2026()["owner"], 2)
PAYOUT = DIVIDEND / OWNER_2026


def dearer(year, debt):
    """Extra interest, as a share of debt, on loans that fell due and were not repaid from cash."""
    due = cost = 0
    for when, (amount, points) in DUE.items():
        part = 1 if when < year else 0.5 if when == year else 0
        due += amount * part
        cost += amount * part * points / 100
    unpaid = max(0, 1 - max(0, DEBT - debt) / due) if due else 0
    return cost * unpaid / debt


def forecast(case, price=PRICE):
    tons, ton_price = TONS_2026 + FULL_YEAR_TONS, PRICE_2026
    unit = PRICE_2026 - CASH_GROSS_2026 / TONS_2026
    fixed_pool, variable = tons * unit * case.fixed, unit * (1 - case.fixed)
    office, debt, shares = OFFICE_2026, DEBT, START_SHARES
    sales_before = (tons * (PRICE_2026 + FREIGHT) + OTHER_2026 * (1 + BETWEEN)
                    + HERITAGE_2026 + LHOIST_SALES_2026)
    rows = []
    translation = 1 + FX_EXPOSURE * case.fx
    for i, year in enumerate(YEARS):
        tons *= 1 + case.volume[i] / 100
        ton_price *= 1 + case.price[i] / 100
        fixed_pool *= 1 + case.cost[i] / 100
        variable *= 1 + case.cost[i] / 100
        unit = variable + fixed_pool / tons
        stone = tons * (ton_price - unit)
        office *= 1 + case.office / 100
        parts = dict(stone=stone, other=case.other[i], heritage=case.heritage[i],
                     lhoist=case.lhoist[i], office=office)  # fmt: skip
        ebitda = sum(parts.values()) * translation
        # sales of the smaller lines move with their profit at half the pace [est]
        stone_sales = tons * (ton_price + FREIGHT)
        other_sales = OTHER_2026 * (1 + BETWEEN) * half(case.other[i], OTHER_PROFIT_2026)
        heritage_sales = HERITAGE_2026 * half(case.heritage[i], HERITAGE_PROFIT_2026)
        lhoist_sales = LHOIST_SALES_2026 * half(case.lhoist[i], LHOIST_FULL_2026)
        sales = (stone_sales + other_sales + heritage_sales + lhoist_sales) * translation
        interest = (RATE[i] + (dearer(year, debt) if case.dearer else 0)) * debt
        track_cost = TRACK_COST * 1.035 ** (i + 1)
        net = owner_profit(ebitda, case.depreciation[i], interest, track_cost)
        capex = case.capex[i] / 100 * sales
        change_in_working_capital = case.working_capital * (sales - sales_before)
        cash = net + RIGHTS_COST + case.depreciation[i] - capex - change_in_working_capital
        if case.cash_conversion is not None:
            cash = case.cash_conversion * net
        sales_before = sales
        if i == 0:
            start = price / (net / shares)
        dividends = net * PAYOUT
        left = cash - dividends
        multiple = start + (case.exit - start) * (i + 1) / 5
        debt -= left
        target = case.leverage * ebitda
        # Only add debt as the previously financed EBITDA base grows. No catch-up borrowing.
        debt_room = max(0, case.leverage * (ebitda - rows[-1]["ebitda"])) if i else 0
        spending_room = max(0, left) + (debt_room if case.new_debt else 0)
        spent = min(max(0, target - debt), spending_room)
        raised = 0
        allowed = COVENANT * (ebitda + STOCK_PAY) + RECEIVABLES
        if case.sell_shares and year >= 2028 and debt > allowed:  # to stay inside its loans
            raised = debt - allowed
        debt += spent - raised
        # Stock pay is carried as an economic cash cost, equivalent to neutralizing its dilution.
        # In a breach, proxy the issue price with that year's stressed earnings at the multiple.
        transaction_price = multiple * net / shares
        end = shares - (spent - raised) / transaction_price
        average, shares = (shares + end) / 2, end
        profit = ebitda - case.depreciation[i]
        rows.append(dict(
            year=year, sales=sales, tons=tons, price=ton_price, unit=unit,
            per_ton=ton_price - unit, ebitda=ebitda, margin=ebitda / sales * 100, profit=profit,
            op=profit / sales * 100, interest=interest, net=net, cash=cash, capex=capex,
            depreciation=case.depreciation[i], amortization=AMORTIZATION, track_cost=track_cost,
            dividends=dividends, working_capital=change_in_working_capital,
            cash_rate=cash / net * 100, spent=spent, raised=raised, debt=debt,
            leverage=debt / ebitda, loan_leverage=(debt - RECEIVABLES) / (ebitda + STOCK_PAY),
            shares=average, end_shares=end, eps=net / average,
            parts=parts, segment_sales=(stone_sales, other_sales, heritage_sales, lhoist_sales),
        ))  # fmt: skip
    return rows


def half(profit, first):
    return 1 + (profit / first - 1) / 2


def outcome(end, multiple, price=PRICE, base=None):
    """Yearly return and the price for 15%, dividends paid yearly on evenly growing EPS."""
    base = base or OWNER_2026
    growth = (end / base) ** 0.2

    def worth(rate):
        paid = sum(base * growth**y * PAYOUT / (1 + rate) ** y for y in range(1, 6))
        return paid + end * multiple / (1 + rate) ** 5

    low, high = -0.9, 1.0
    for _ in range(80):
        mid = (low + high) / 2
        low, high = (mid, high) if worth(mid) > price else (low, mid)
    return low, worth(0.15)


def result(name, price=PRICE):
    rows = forecast(CASES[name], price)
    return rows, *outcome(rows[-1]["eps"], CASES[name].exit, price)


def fall(profits):
    """Largest fall from an earlier peak, the year of the low, and the last year against it."""
    peaks = [max(profits[: i + 1]) for i in range(len(profits))]
    drops = [p / q - 1 for p, q in zip(profits, peaks, strict=True)]
    low = drops.index(min(drops))
    return drops[low], 2026 + low, profits[-1] / profits[low] - 1


def operating(rows):
    """Operating profit after all amortization; 2026 as if Lhoist were owned all year."""
    first = year_2026()["full_ebitda"] - 855 - AMORTIZATION
    return [first, *(r["profit"] - AMORTIZATION for r in rows)]


def survival():
    """MLM's full 2008-11 repeat without selling shares. No return."""
    rows = forecast(replace(FULL_REPEAT, sell_shares=False))
    print("\nStress case, no return: full 2008-11 repeat, no share sale")
    for r in rows:
        limit = 4.25 if r["year"] == 2027 else COVENANT
        gap = max(0, r["debt"] - RECEIVABLES - limit * (r["ebitda"] + STOCK_PAY))
        print(f"  {r['year']} debt / EBITDA {r['leverage']:.2f}x, on the loan terms "
              f"{r['loan_leverage']:.2f}x against {limit}x, short by ${gap:,.0f}M; EBITDA / "
              f"interest {r['ebitda'] / r['interest']:.1f}x; due {DUE.get(r['year'], (0,))[0]}; "
              f"cash after dividends {r['cash'] - r['dividends']:,.0f}; EPS {r['eps']:.2f}")
    print("  operating profit fall {:.1%}, low {}, 2031 against it {:+.1%}".format(
        *fall(operating(rows))))


def checks():
    b, bear = CASES["Base"], CASES["Bear"]
    yield "Base", b
    yield "Slump volumes and prices from 2028", replace(
        b, volume=(-1, *bear.volume[1:]), price=(5, *bear.price[1:]),
        cost=(3.5, *bear.cost[1:]))  # fmt: skip
    yield "Price 1 point lower every year", replace(b, price=tuple(p - 1 for p in b.price))
    yield "Price 1 point higher every year", replace(b, price=tuple(p + 1 for p in b.price))
    yield "Volume flat after 2027", replace(b, volume=(-1, 0, 0, 0, 0))
    yield "Volume down 1% a year", replace(b, volume=(-1,) * 5)
    yield "Lhoist stays at its 2025 profit", replace(b, lhoist=(786,) * 5)
    yield "Capital spending 10% of sales", replace(b, capex=(10,) * 5)
    yield "Cash after investment is 80% of owner profit", replace(b, cash_conversion=0.80)
    yield "No new debt", replace(b, new_debt=False)
    yield "Foreign currencies 10% weaker", replace(b, fx=-0.10)
    yield "Leverage held at 2.5x", replace(b, leverage=2.5)
    yield "Exit at 25x", replace(b, exit=25)
    yield "Exit at 18x", replace(b, exit=18)
    yield "Bear", bear
    yield "Bear, tons fall again in 2031 (-1.5%)", replace(bear, volume=(*bear.volume[:4], -1.5))
    yield "Bear, no dearer refinancing", replace(bear, dearer=False)
    yield "Bear, price 1 point lower in 2028-31", replace(
        bear, price=(3, *(p - 1 for p in bear.price[1:])))


def check_rows():
    for label, case in checks():
        eps = forecast(case)[-1]["eps"]
        yield label, eps, outcome(eps, case.exit)[0]


def yearly(first, last, years):
    return ((last / first) ** (1 / years) - 1) * 100


# Filed record, aggregates: tons, price a ton, gross profit; cash gross profit where known
RECORD = {
    2016: (158.6, 12.88, 558.3), 2017: (157.7, 13.46, 601.9), 2018: (170.8, 13.71, 606.8),
    2019: (191.1, 14.33, 807.9), 2020: (186.5, 14.77, 848.5), 2021: (201.2, 15.08, 904.8),
    2022: (207.7, 16.68, 983.8), 2023: (198.8, 19.84, 1378.1), 2024: (191.1, 21.80, 1449.0),
    2025: (198.5, 23.30, 1677.0),
}  # fmt: skip


def filed_checks():
    y = year_2026()
    print("2026", {k: round(v, 2) for k, v in y.items()}, "owner EPS", OWNER_2026)
    print(f"  cash gross a ton {CASH_GROSS_2026 / TONS_2026:.2f}, tons {TONS_2026:.1f}, price "
          f"{PRICE_2026:.2f}, head office {OFFICE_2026:.0f}, new amortization "
          f"{LISTS_NEW + RIGHTS_NEW:.0f}, freight {FREIGHT:.2f}")
    trailing = 515 + 1809  # 2025 Q4 plus 2026 nine months [filed], both continuing operations
    print(f"  Sep 30 trailing leverage {12683 / trailing:.2f}x; annualized portfolio "
          f"{12683 / y['full_ebitda']:.2f}x; "
          f"{DEBT / y['full_ebitda']:.2f}x end of 2026; value over EBITDA "
          f"{(PRICE * 71.2 + 12683) / y['full_ebitda']:.1f}x")
    print(f"  Lhoist price: {13500 / 786:.1f}x announced, {12887 / 786:.1f}x at closing, "
          f"{13500 / 871:.1f}x with savings; return "
          f"{(786 - 90) * 0.79 / 12887:.1%}, with savings {(871 - 90) * 0.79 / 12887:.1%}")
    for a, b in ((2016, 2021), (2021, 2025), (2016, 2025)):
        (t1, p1, g1), (t2, p2, g2) = RECORD[a], RECORD[b]
        per = g2 / t2 - g1 / t1
        print(f"  {a}-{b}: tons {yearly(t1, t2, b - a):.1f}%, price {yearly(p1, p2, b - a):.1f}%, "
              f"gross profit +{g2 - g1:.0f}: from profit a ton {per * t1:.0f}, tons "
              f"{(t2 - t1) * g1 / t1:.0f}, both {(t2 - t1) * per:.0f}; a ton {g1 / t1:.2f} to "
              f"{g2 / t2:.2f}")


def main():
    filed_checks()
    for name in NAMES:
        case = CASES[name]
        rows = forecast(case)
        print(f"\n{name}, exit {case.exit}x")
        for r in rows:
            print(f"  {r['year']} ", "  ".join(
                f"{k} {v:.2f}" if abs(v) < 100 else f"{k} {v:,.0f}"
                for k, v in r.items() if k not in ("year", "parts", "segment_sales")))
            print("   EBITDA by line", {k: round(v) for k, v in r["parts"].items()},
                  "sales by line (stone/other/heritage/Lhoist)",
                  tuple(round(s) for s in r["segment_sales"]))
        profits = operating(rows)
        print("   operating profit, full-year 2026 first", [round(p) for p in profits],
              "fall {:.1%}, low {}, 2031 against it {:+.1%}".format(*fall(profits)))
        eps = [r["eps"] for r in rows]
        print(f"  EPS a year {yearly(OWNER_2026, eps[-1], 5):.1f}%, last two years "
              f"{yearly(eps[2], eps[4], 2):.1f}%")
        for price in (PRICE, LATEST):
            end = forecast(case, price)[-1]["eps"]
            print(f"  at ${price}: EPS {end:.2f}", {
                m: "{:.1%}, ${:.0f}".format(*outcome(end, m, price))
                for m in (15, 18, 20, 22, 25)})  # fmt: skip
        last = rows[-1]
        print("  value over EBITDA", {m: round((last["eps"] * m * last["end_shares"] + last["debt"])
              / last["ebitda"], 1) for m in (15, 18, 20, 22, 25)})  # fmt: skip
        flat = forecast(replace(case, new_debt=False))[-1]
        print(f"  no new debt: EPS {flat['eps']:.2f}, "
              f"{outcome(flat['eps'], case.exit)[0]:.1%}, leverage {flat['leverage']:.1f}x")
    survival()
    print()
    for label, eps, rate in check_rows():
        print(f"{label}: 2031 EPS {eps:.2f}, {rate:.1%}")


if __name__ == "__main__":
    main()
