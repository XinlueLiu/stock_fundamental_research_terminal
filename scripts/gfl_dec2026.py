"""GFL Environmental Bear, Base and Bull, December 23, 2026; Bear, December 24, 2026.

C$ millions, calendar years; per-share results in US$ at one flat rate. Owner cash is what is
left after ALL capital spending, stock pay, the CEO's cash pay, deal costs, lease principal,
interest, cash tax and landfill closure. [filed], [mgmt] = Oct 28 call or guide, [est], [calc].
Reasoning: companies/phase_research/Group-4-Physical-Infrastructure/GFL-Phases-1-4-Dec24-2026.md.

Bear (decision 298): WM's filed 2008-11 volumes and prices repeat from 2028, as in WM's Bear, with
no deals and debt replaced at 7.5%. Oil belongs to the same recession: US crude fell 14% in 2001,
38% in 2009 and 31% in 2020 (EIA yearly averages), and SECURE's sales without oil resale fell 25%
in 2020 [filed]. Bear takes half of that slump; the full one is the stress case.
"""

from dataclasses import dataclass, replace

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 39.38, 38.70  # Dec 18 and Dec 22, 2026 closes, US$
FX = 1.4347  # C$ per US$, Bank of Canada, Dec 22, 2026
YEARS = range(2027, 2032)

# 2026 as if SECURE and this year's other deals were owned all year. The filed nine months, the
# guide of 8,065 and the 15% of sales growth already in hand for 2027 [mgmt], split [est].
US, CANADA, SECURE = 5340.0, 2380.0, 1540.0
SHARES = 468.5  # millions, diluted, filed Sep 30, 2026; includes both preferred series
PREFERRED_GROWTH = 0.5  # million shares a year: Series B keeps adding to what it converts into
NET_DEBT = 11000.0  # Dec 31, 2026 [est]: filed 11,400 at Sep 30 less fourth-quarter cash
TAX = 0.25  # [est]; statutory about 26%
PAID_SHARE = (0.25, 0.40, 0.55, 0.65, 0.75)  # of that tax paid in cash; old losses run out
LEASE_PRINCIPAL, LEASE_INTEREST = 0.014, 0.005  # of sales
CLOSURE = 0.003  # of sales, landfill closure
DIVIDEND = 0.06  # of owner cash; US$0.0676 a share now
FIXED_DEAL_COST, DEAL_COST = 40.0, 0.05  # a year, and share of deal spending
GROWTH_CAPEX_2027 = 160.0  # 50-75 for GFL and about 100 for SECURE [mgmt]


@dataclass(frozen=True)
class Case:
    price: tuple  # US and Canada, %
    us_volume: tuple  # %
    canada_volume: tuple  # %
    secure: tuple  # SECURE sales growth, %
    margin: tuple  # US and Canada after head office, %
    secure_margin: tuple  # %
    rate: tuple  # average interest on net debt, %
    leverage: tuple | None  # net debt / profit before depreciation; None = all cash repays debt
    deals: float  # C$M a year
    deal_multiple: float
    exit: float
    stakes: float  # C$M, GES and GIP
    pay: float = 2.0  # stock pay plus the CEO's cash pay, % of sales
    capex: float = 11.0  # ordinary, net of asset sales, % of sales
    growth_capex: float = 1.5  # % of sales from 2028
    paid_share: tuple = PAID_SHARE
    deal_costs: bool = True


WM_VOLUME = (-0.5, -4.2, -8.1, -2.6, -1.5)  # WM's filed 2008-11 from 2028
LIMIT, MIN_COVER = 4.50, 3.00  # net debt / EBITDA; EBITDA / interest [filed, 2025 40-F]
REGION_MARGIN, HEAD_OFFICE = 33.7, 250.0  # 2026 filed nine months: 33.6 US, 33.9 Canada; C$187M
# Owed at the end of 2026 [filed Sep 30]: (C$M, rate %, year due, year its swap ends, rate after).
# The 2033 loan floats once its swap ends; it does not have to be refinanced. 5.5% is [est].
LOANS = (
    (1064.1, 3.5, 2028.75, 0, 0), (1064.1, 4.0, 2028.67, 0, 0), (1064.1, 4.75, 2029.5, 0, 0),
    (780.3, 4.375, 2029.67, 0, 0), (1418.8, 5.009, 2033.67, 2029.75, 5.5),
    (1064.1, 4.48, 2031.5, 2030.5, 5.625), (1418.8, 6.75, 2031.08, 0, 0),
    (709.4, 6.625, 2032.33, 0, 0), (1418.8, 5.5, 2034.17, 0, 0),
    (297.9, 4.375, 2040.0, 0, 0), (528.0, 5.0, 2040.0, 0, 0),
)
SLUMP_RATE = 7.5  # [est] between GFL's 6.75% notes of 2023 and its 8.5% notes of 2019 [filed]
REVOLVER = NET_DEBT - sum(loan[0] for loan in LOANS)
BEAR_DEBT = (10300, 9700, 9250, 8850, 8450)  # rounded from the stress case's forecast


def bear_margin(price, volume):
    """The regions' margin holds, as at WM, Republic and Waste Connections in 2008-10; head
    office costs grow 4% a year, as in WM's model, on shrinking sales."""
    sales, office, rows = US + CANADA, HEAD_OFFICE, []
    for p, v in zip(price, volume, strict=True):
        sales *= 1 + (p + v) / 100
        office *= 1.04
        rows.append(REGION_MARGIN - office / sales * 100)
    return tuple(rows)


def average_rate(new_rate, debt):
    """Average interest by year when each loan is replaced at new_rate as it falls due. Debt
    repaid (or added) changes the part at the new rate, or the revolver before 2028."""
    rows, opening = [], NET_DEBT
    for i, year in enumerate(YEARS):
        closing = debt[i]
        cost = kept = 0.0
        for amount, rate, due, swap_ends, after in LOANS:
            part = min(max(due - year, 0), 1)  # part of the year before it falls due
            swapped = min(max(swap_ends - year, 0), part) if swap_ends else part
            cost += amount * (rate * swapped + after * (part - swapped)) / 100
            kept += amount * part
        average = (opening + closing) / 2
        rest = 5.5 if year < 2028 else new_rate
        rows.append((cost + (average - kept) * rest / 100) / average * 100)
        opening = closing
    return rows


def bear_rate():
    return tuple(average_rate(SLUMP_RATE, BEAR_DEBT))


# Stress case, no return: Bear with SECURE's 2020 oil slump in full (Bear until Dec 24, 2026).
# 2027 volume is WM's too; 2027 price is 5, not 3.2, because GFL's is running at 6.3 [filed].
SLUMP_PRICE = (5, 3.2, 2.9, 2.3, 1.8)
FULL_REPEAT = Case(SLUMP_PRICE, WM_VOLUME, WM_VOLUME,
                   (0, -12, -10, 0, 3), bear_margin(SLUMP_PRICE, WM_VOLUME),
                   (35.5, 33, 32, 32.5, 33), bear_rate(), None, 0, 11, 18, 1300, pay=2.3)
CASES = {
    "Bear": replace(FULL_REPEAT, secure=(0, -6, -5, 2, 3.5),
                    secure_margin=(35.5, 34.25, 33.75, 34, 34.25)),
    "Base": Case((5.5, 5, 5, 4.5, 4.5), (0.5,) * 5, (0,) * 5,
                 (5, 5, 4, 4, 4), (31.3, 31.8, 32.3, 32.7, 33), (36.5, 37.5, 37.5, 37.5, 37.5),
                 (5.15, 5.2, 5.4, 5.5, 5.5), (3.5, 3.4, 3.3, 3.3, 3.3), 1000, 9, 25, 2600),
    "Bull": Case((6, 6, 5.5, 5.5, 5), (1,) * 5, (0.5,) * 5,
                 (7, 8, 7, 6, 6), (31.5, 32.5, 33.5, 34.3, 35), (37.5, 39, 40, 40, 40),
                 (5.1, 5.1, 5.2, 5.2, 5.2), (3.5, 3.4, 3.3, 3.3, 3.3), 1000, 8, 25, 3200,
                 pay=1.6, capex=10.7, growth_capex=1.25),
}


def forecast(case, price=PRICE, fx=FX, no_new_debt=False):
    us, canada, secure, bought = US, CANADA, SECURE, 0.0
    debt, shares, rows = NET_DEBT, SHARES, []
    for i, year in enumerate(YEARS):
        base_growth = 1 + case.price[i] / 100
        us *= base_growth + case.us_volume[i] / 100
        canada *= base_growth + case.canada_volume[i] / 100
        secure *= 1 + case.secure[i] / 100
        bought *= base_growth + case.us_volume[i] / 100
        margin = case.margin[i] / 100
        new = case.deals / case.deal_multiple / margin  # a full year's sales of this year's deals
        sales = us + canada + secure + bought + new / 2
        ebitda = ((us + canada + bought + new / 2) * margin
                  + secure * case.secure_margin[i] / 100)
        full = ebitda + new / 2 * margin
        bought += new
        pay = sales * case.pay / 100
        deal_cost = (FIXED_DEAL_COST + DEAL_COST * case.deals) if case.deal_costs else 0
        growth = GROWTH_CAPEX_2027 if i == 0 else sales * case.growth_capex / 100
        if case.growth_capex == 0:
            growth = 0
        capex = sales * case.capex / 100 + growth
        # Debt at year end depends on interest paid on the average, so solve in a few passes.
        end = debt
        for _ in range(60):
            interest = (debt + end) / 2 * case.rate[i] / 100 + sales * LEASE_INTEREST
            taxable = max(ebitda - pay - deal_cost - interest - capex, 0)
            tax = taxable * TAX * case.paid_share[i]
            closure, lease = sales * CLOSURE, sales * LEASE_PRINCIPAL
            owner = ebitda - pay - deal_cost - capex - interest - tax - closure - lease
            left = owner * (1 - DIVIDEND)
            if no_new_debt:
                end = NET_DEBT
            elif case.leverage is None:
                end = debt - left
            else:
                end = full * case.leverage[i]
        spare = left + end - debt - case.deals  # buys shares; if short, shares are sold
        if i == 0:
            start = price * fx * SHARES / owner
        multiple = start + (case.exit - start) * (i + 1) / 5
        shares = shares * (1 - spare / (multiple * owner)) + PREFERRED_GROWTH
        debt = end
        rows.append(dict(year=year, sales=sales, ebitda=ebitda, margin=ebitda / sales,
                         adjusted=owner + pay + deal_cost + growth + lease, capex=capex,
                         interest=interest, tax=tax, owner=owner, debt=debt,
                         leverage=debt / full, buyback=spare, shares=shares,
                         eps=owner / shares / fx, secure=secure))
    return rows


def outcome(rows, multiple, stakes, price=PRICE, fx=FX):
    """Yearly return and the price for 15%, dividends on evenly growing owner cash."""
    first, last = rows[0]["eps"], rows[-1]["eps"]
    growth = (last / first) ** 0.25
    paid = [DIVIDEND * first * growth**i for i in range(5)]
    end = last * multiple + stakes / rows[-1]["shares"] / fx

    def value(rate):
        return sum(d / (1 + rate) ** (i + 1) for i, d in enumerate(paid)) + end / (1 + rate) ** 5

    low, high = -0.9, 1.0
    for _ in range(80):
        mid = (low + high) / 2
        low, high = (mid, high) if value(mid) > price else (low, mid)
    return low, value(0.15)


def result(name, price=PRICE):
    case = CASES[name]
    rows = forecast(case, price)
    return rows, *outcome(rows, case.exit, case.stakes, price)


def fall(profits):
    """Largest fall from an earlier peak, the year of the low, and the last year against it."""
    peaks = [max(profits[: i + 1]) for i in range(len(profits))]
    drops = [p / q - 1 for p, q in zip(profits, peaks, strict=True)]
    low = drops.index(min(drops))
    return drops[low], 2027 + low, profits[-1] / profits[low] - 1


def operating(rows):
    """EBITDA from 2027, SECURE's first full year. GFL's model has no depreciation line."""
    return [r["ebitda"] for r in rows]


def due_in(year):
    return sum(amount for amount, _, due, _, _ in LOANS if year <= due < year + 1)


def survival():
    """The full slump, with all of the oil slump, against the loan limits. No return."""
    rows = forecast(FULL_REPEAT)
    print("\nStress case, no return: full 2008-11 repeat and full oil slump")
    for r in rows:
        print(f"  {r['year']} debt / EBITDA {r['leverage']:.2f}x against {LIMIT:.2f}x; EBITDA / "
              f"interest {r['ebitda'] / r['interest']:.1f}x against {MIN_COVER}x; due "
              f"C${due_in(r['year']):,.0f}M; owner cash {r['owner']:.0f}; US${r['eps']:.2f}")
    print("  EBITDA fall {:.1%}, low {}, 2031 against it {:+.1%}".format(*fall(operating(rows))))


def checks():
    b, bear, full = CASES["Base"], CASES["Bear"], FULL_REPEAT
    yield "Base", b, FX
    yield "Price rises 1 point less each year, same margins", replace(
        b, price=tuple(p - 1 for p in b.price)), FX
    yield "Volume as in Bear", replace(
        b, us_volume=WM_VOLUME, canada_volume=WM_VOLUME), FX
    yield "Margins stay at 2027 levels", replace(b, margin=(31.3,) * 5,
                                                 secure_margin=(36.5,) * 5), FX
    yield "SECURE as in the full oil slump", replace(
        b, secure=full.secure, secure_margin=full.secure_margin), FX
    yield "Bear", bear, FX
    yield "Bear, 2027 price 3.2 as WM", replace(bear, price=(3.2, *bear.price[1:])), FX
    yield "Bear, margin 1 point lower", replace(bear, margin=tuple(m - 1 for m in bear.margin)), FX
    yield "Bear, SECURE as Base", replace(bear, secure=b.secure, secure_margin=b.secure_margin), FX
    yield "Bear, interest as Base", replace(bear, rate=b.rate), FX
    yield "Bear, exit 20x", replace(bear, exit=20), FX
    yield "Bear, full oil slump at SECURE", replace(
        bear, secure=full.secure, secure_margin=full.secure_margin), FX
    yield "Growth spending really ends", replace(b, growth_capex=0), FX
    yield "Interest as in Bear", replace(b, rate=bear.rate), FX
    yield "Whole Bear slump: volume, price and margins", replace(
        b, price=bear.price, us_volume=bear.us_volume, canada_volume=bear.canada_volume,
        margin=bear.margin), FX
    yield "Exit 22x", replace(b, exit=22), FX
    yield "Deals cost 11x", replace(b, deal_multiple=11), FX
    yield "No deals, cash buys shares", replace(b, deals=0), FX
    yield "Cash tax stays at a quarter of the full rate", replace(b, paid_share=(0.25,) * 5), FX
    yield "C$ 10% weaker for good", b, FX * 1.1
    yield "GFL's own figure: no pay, deal, growth cost", replace(
        b, pay=0, growth_capex=0, deal_costs=False), FX


def check_rows():
    for label, case, fx in checks():
        rows = forecast(case, fx=fx)
        yield label, rows[-1]["eps"], outcome(rows, case.exit, case.stakes, fx=fx)[0]


# WM's model of the same day: 2031 owner profit, cash share of it, interest, debt, EBITDA, tax.
WM_2031 = {
    "Bear": (2858, 0.85, 1049, 21514, 7823, 0.248), "Base": (4471, 0.92, 1284, 29853, 10856, 0.248),
    "Bull": (5291, 0.96, 1408, 33400, 12145, 0.248),
}


def like_for_like():
    print("\nLike for like at 2031: price / cash; whole company / cash before interest; / EBITDA; "
          "cash before interest / EBITDA")
    for name, exits in (("Bear", (18, 20)), ("Base", (25,)), ("Bull", (25,))):
        net, share, interest, debt, ebitda, tax = WM_2031[name]
        cash = net * share
        before = cash + interest * (1 - tax)
        for m in exits:
            firm = net * m + debt
            print(f"  WM {name} {m}x profit: {m / share:.1f}x, {firm / before:.1f}x, "
                  f"{firm / ebitda:.1f}x, {before / ebitda:.0%}")
        r = forecast(CASES[name])[-1]
        before = r["owner"] + r["interest"] * (1 - TAX)
        for m in (18, 22, 25):
            firm = r["owner"] * m + r["debt"]
            print(f"  GFL {name} {m}x cash: {m:.1f}x, {firm / before:.1f}x, "
                  f"{firm / r['ebitda']:.1f}x, {before / r['ebitda']:.0%}")
        full = r["owner"] - r["tax"] * (1 / PAID_SHARE[-1] - 1)
        print(f"    GFL with full tax: 25x cash is {25 * r['owner'] / full:.1f}x")


def past():
    """What GFL's own cash figure leaves out, by year, C$M [filed; 2026 = guide and est]."""
    names = ("own", "growth", "deal", "integration", "ceo", "stock", "lease", "shares", "fx")
    table = {
        2020: (360.0, 0, 60.1, 11.4, 0, 37.9, 72.7, 360.4, 1.3415),
        2021: (540.3, 0, 64.2, 25.1, 0, 45.7, 74.0, 361.6, 1.2535),
        2022: (691.3, 152.4, 55.0, 25.8, 0, 55.1, 69.8, 408.8, 1.3013),
        2023: (701.2, 275.0, 78.4, 15.3, 0, 124.8, 116.0, 417.1, 1.3497),
        2024: (820.3, 298.3, 53.2, 6.4, 26.8, 104.7, 103.8, 425.2, 1.3698),
        2025: (755.9, 324.4, 56.1, 13.4, 31.8, 151.5, 115.0, 389.4, 1.3978),
        2026: (1020.0, 230.0, 130.0, 40.0, 75.0, 116.0, 121.0, 416.0, 1.40),
    }
    for year, values in table.items():
        row = dict(zip(names, values, strict=True))
        owner = row["own"] - sum(values[1:7])
        yield year, row, owner, owner / row["shares"], owner / row["shares"] / row["fx"]


def main():
    print("Owner cash by year")
    for year, row, owner, c_share, us_share in past():
        print(f"  {year}: own {row['own']:.0f}, left out {row['own'] - owner:.0f} "
              f"({1 - owner / row['own']:.0%}), owner {owner:.0f}, C${c_share:.2f}, "
              f"US${us_share:.2f}")
    for name in NAMES:
        case = CASES[name]
        rows, *_ = result(name)
        print(f"\n{name}, exit {case.exit}x")
        for r in rows:
            print("  " + "  ".join(f"{k} {v:.1%}" if k == "margin" else f"{k} {v:.2f}"
                                   if k in ("eps", "leverage") else f"{k} {v:.0f}"
                                   for k, v in r.items()))
        last = rows[-1]
        print(f"  growth 2027-31 {(last['eps'] / rows[0]['eps']) ** 0.25 - 1:.1%}; "
              f"GFL-style conversion {rows[0]['adjusted'] / rows[0]['ebitda']:.1%} to "
              f"{last['adjusted'] / last['ebitda']:.1%}")
        print("  EBITDA from 2027: fall {:.1%}, low {}, 2031 against it {:+.1%}".format(
            *fall(operating(rows))))
        waste = [(r["sales"] - r["secure"]) * m / 100
                 for r, m in zip(rows, case.margin, strict=True)]
        print("  US and Canada alone: fall {:.1%}, low {}, 2031 against it {:+.1%}".format(
            *fall(waste)))
        for m in (15, 18, 20, 22, 25):
            firm = (m * last["owner"] + last["debt"]) / last["ebitda"]
            out = [outcome(forecast(case, p), m, s, p) for p in (PRICE, LATEST)
                   for s in (case.stakes, 0)]
            print(f"  {m}x: Dec 18 {out[0][0]:.1%} (no stakes {out[1][0]:.1%}), Dec 22 "
                  f"{out[2][0]:.1%} (no stakes {out[3][0]:.1%}); 15% price ${out[0][1]:.1f}; "
                  f"whole firm {firm:.1f}x")
        flat = forecast(case, no_new_debt=True)[-1]
        print(f"  no new debt: 2031 {flat['eps']:.2f}, shares {flat['shares']:.0f}; stakes a "
              f"share US${case.stakes / last['shares'] / FX:.2f}")
    survival()
    like_for_like()
    print("Bear margin", [round(m, 1) for m in CASES["Bear"].margin])
    print("Rates: Bear", [round(x, 2) for x in bear_rate()], "at 5.6%, Base debt",
          [round(x, 2) for x in average_rate(5.6, [r["debt"] for r in forecast(CASES["Base"])])],
          "revolver", round(REVOLVER))
    print("\nMargins before depreciation, 2007-12, % [filed; Republic 2008 adds back US$154M]")
    republic = ((3176.2, 2003.9, 313.7), (3685.1, 2416.7 - 153.9, 434.7), (8199.1, 4844.2, 880.4),
                (8106.6, 4764.8, 858.0), (8192.9, 4865.1, 825.4), (8118.3, 5005.7, 820.9))
    connections = ((958.5, 566.1, 99.6), (1049.6, 628.1, 111.1), (1191.4, 692.4, 138.0),
                   (1319.8, 749.5, 149.9), (1505.4, 857.6, 162.0), (1661.6, 956.4, 197.5))
    for who, table in (("Republic", republic), ("Waste Connections", connections)):
        print(" ", who, [round((a - b - c) / a * 100, 1) for a, b, c in table])
    print()
    for label, eps, rate in check_rows():
        print(f"{label}: 2031 US${eps:.2f}, {rate:.1%}")


if __name__ == "__main__":
    main()
