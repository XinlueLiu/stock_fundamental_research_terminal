"""WM Bear, Base and Bull, rebuilt line by line, December 23, 2026; Bear, December 24, 2026.

Run uv run python scripts/wm_dec2026.py. Reasoning: companies/phase_research/
Group-4-Physical-Infrastructure/WM-Phases-1-4-Dec24-2026.md.
US$ millions and US$ per share, calendar years. [filed] = 10-K, 10-Q or results release;
[mgmt] = said by management; [cf] = carried from the old report; [est] = assumption.
Owner profit is adjusted profit without acquisition amortization, less a normal year of the
landfill, plant and investment write-downs it leaves out.

Bear (decision 298): WM's own filed 2008-11 volumes and prices repeat in full from 2028, and debt
that falls due costs more. That was WM's ordinary downturn; 2000-03 was its worst. The same slump
without dearer refinancing (Bear until Dec 24, 2026) stays as the stress case.
"""

from dataclasses import dataclass, replace

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 236.37, 237.75  # Dec 18 and Dec 22, 2026 closes
YEARS = range(2027, 2032)

# 2026: nine months filed, by quarter, then Q4 [est]. Collection's Q4 profit is what brings the
# company to the low end of its $8,150-8,250 guide, which it says it will land within [mgmt].
SALES = {
    "collection": (5081, 5479, 5579, 5445),
    "recycling": (368, 403, 441, 420),
    "renewable": (159, 157, 167, 175),
    "healthcare": (614, 638, 651, 650),
    "corporate": (5, 7, 8, 7),
}
EBITDA = {
    "collection": (1957, 2115, 2135, 2099),
    "recycling": (72, 92, 91, 90),
    "renewable": (72, 71, 65, 80),
    "healthcare": (106, 121, 146, 150),
    "corporate": (-354, -332, -316, -310),
}
DEPRECIATION = 2304 - 292 + 690  # nine months less customer lists [filed], Q4 [est]
AMORTIZATION = (391, 307, 271, 223, 189, 160)  # 292 filed + Q4; schedule filed to 2030; [est]
ADJUSTED_9M, SHARES_9M = 5.98, 402.2  # [filed]
Q4_OTHER, Q4_TAX, Q4_SHARES = -237, 0.215, 399.5  # Q3's interest and tax rate held [est]
CATCH_UP = 27  # clean-fuel credit booked in 2026 that belongs to 2025 [filed]
SHARES = 401.5  # 2026 average [est]
START_SHARES = 399.0  # end of 2026 [est]
DEBT = 23200  # end of 2026 [est]; 23,370 at Sep 30 [filed]
LIST_TAX = 0.25  # tax saved on amortization: federal plus state

RATE = (0.041, 0.042, 0.043, 0.044, 0.045)  # 4.0% in 2026; old notes roll at higher rates [est]
# Investment credits end in 2027, clean-fuel credits in 2029 [filed]; 24.7% in 2023 without them
TAX = (0.235, 0.237, 0.237, 0.248, 0.248)
PAYOUT = 0.45  # $4.13 planned for 2027 over 2027 owner EPS
DEALS = 400  # a year [est]: 395 in 2025 [filed]; $250 signed for early 2027 [mgmt]
DEAL_SALES, DEAL_MARGIN = 0.5, 0.30  # bought at 2x sales, 6.7x EBITDA [est]
# Debt due [filed, 2025 10-K; 2031 as 2030, est], and extra points when it is replaced: 1.0, the
# rise in average Baa yields from 2007 to 2008 (6.5 to 7.5%, Moody's through FRED).
DUE = {2028: (2000, 1), 2029: (2100, 1), 2030: (1700, 1), 2031: (1700, 1)}
COVENANT = 3.75  # total debt / EBITDA, revolving credit [filed, 2025 10-K]
LEVERAGE = 2.75  # middle of the 2.5-3.0x target [mgmt]; 2.4-3.2x held in most years since 2016

# Filed record: sales, operating profit before unusual items, depreciation and amortization,
# and the customer lists and similar inside it. Unusual items = reported operating profit plus
# restructuring, goodwill impairments and "divestitures, asset impairments and unusual items":
# 2007 2,254 +10 -47; 2008 2,234 +2 -29; 2009 1,887 +50 +83; 2010 2,116 -2 -78;
# 2011 2,028 +19 +1 +9; 2012 1,851 +67 +4 +79; 2013 1,079 +18 +509 +464.
RECORD = {
    2007: (13310, 2217, 1259, 23),
    2008: (13388, 2207, 1238, 24),
    2009: (11791, 2020, 1166, 29),
    2010: (12515, 2036, 1194, 41),
    2011: (13378, 2057, 1229, 51),
    2012: (13649, 2001, 1297, 69),
    2013: (13983, 2070, 1333, 80),
    2016: (13609, 2406, 1301, 100),
    2019: (15455, 2821, 1574, 106),
    2020: (15218, 2657, 1671, 107),
    2021: (17931, 3022, 1999, 143),
    2022: (19698, 3474, 2038, 129),
    2023: (20426, 3828, 2071, 129),
    2024: (22063, 4296, 2267, 180),
    2025: (25204, 4719, 2863, 421),
}
# Nearest filed match to collection and disposal: the four regional groups (2007-10), then the
# Solid Waste segment (2011-13): net sales, operating profit, depreciation. They include some
# recycling plants and unusual items (2013 adds back 279); 2008 is on both bases.
REGIONS = {
    "2007": (11346, 2442, 1112),
    "2008, as 2007": (11283, 2428, 1076),
    "2008, as 2009": (11718, 2482, 1103),
    "2009": (10466, 2222, 1037),
    "2010": (10823, 2462, 1024),
    "2011": (11149, 2608, 1021),
    "2012": (10916, 2625, 1044),
    "2013": (11153, 2713, 1078),
}
ENERGY = {2007: 292 + 57, 2008: 323 + 56, 2009: 235 + 57, 2010: 214 + 64}  # Wheelabrator
# Collection and disposal, % a year: price that sticks, volume [filed]; whole company to 2017
YIELD = {
    2007: (3.7, -4.5), 2008: (3.2, -4.2), 2009: (2.9, -8.1), 2010: (2.3, -2.6),
    2011: (1.8, -1.5), 2012: (0.8, 0.5), 2013: (2.1, -1.0), 2015: (1.8, -1.6),
    2016: (2.4, 1.4), 2017: (2.0, 2.1), 2018: (2.3, 3.2), 2019: (2.8, 2.6),
    2020: (2.2, -5.0), 2021: (3.5, 3.0), 2022: (6.7, 1.8), 2023: (5.4, 0.9),
    2024: (4.5, -0.1), 2025: (3.8, 0.3), 2026: (3.6, -1.0),
}  # fmt: skip


@dataclass(frozen=True)
class Case:
    price: tuple  # collection and disposal: average yield, %
    volume: tuple  # %
    fuel: tuple  # fuel surcharge, points of sales; no profit in it
    margin: tuple  # collection and disposal EBITDA, % of sales
    recycling: tuple  # EBITDA
    recycling_sales: tuple  # %
    renewable: tuple  # EBITDA
    healthcare: tuple  # sales growth, %
    healthcare_margin: tuple
    corporate: float  # cost growth, %
    depreciation: tuple  # % of sales, without customer lists
    left_out: float  # write-downs left out of adjusted profit, % of it
    conversion: float  # cash after capital spending and leases, % of owner profit
    exit: float
    leverage: float = LEVERAGE
    new_debt: bool = True
    dearer: bool = False  # loans falling due cost more


# Stress case, no return: WM's own 2008-11 volumes and prices from 2028 (Bear until Dec 24, 2026)
FULL_REPEAT = Case(
    price=(3.2, 3.2, 2.9, 2.3, 1.8),
    volume=(-0.5, -4.2, -8.1, -2.6, -1.5),
    fuel=(-0.5, 0, -2.5, 0.5, 0.5),
    margin=(38.5,) * 5,  # no gain; the regions' margin did not fall in 2007-13
    # Base less $27M for each $10 a ton [mgmt], price down 36% as in 2009, less volume
    recycling=(345, 340, 305, 340, 365),
    recycling_sales=(0, -5, -25, 10, 5),
    # Base less 30%: Wheelabrator lost 27% in 2008-10, renewables 32% in 2023
    renewable=(350, 350, 300, 305, 330),
    healthcare=(2, 1, 1, 1, 1),
    healthcare_margin=(22, 22, 22, 22, 22),
    corporate=4,  # as Base
    depreciation=(10.3, 10.4, 10.9, 10.7, 10.6),
    left_out=5,
    conversion=85,
    exit=18,
)
CASES = {
    "Bear": replace(FULL_REPEAT, dearer=True),
    "Base": Case(
        price=(3.4, 3.3, 3.2, 3.2, 3.2),
        volume=(0, 0.3, 0.5, 0.5, 0.5),
        fuel=(-0.5, 0, 0, 0, 0),
        margin=(38.9, 39.3, 39.7, 40.1, 40.5),
        recycling=(370, 390, 405, 420, 435),
        recycling_sales=(4, 4, 4, 4, 4),
        renewable=(370, 415, 425, 435, 445),
        healthcare=(3.5, 3.5, 3.5, 3.5, 3.5),
        healthcare_margin=(24.5, 26, 27, 27.5, 28),
        corporate=4,
        depreciation=(10.3,) * 5,
        left_out=4,
        conversion=92,
        exit=25,
    ),
    "Bull": Case(
        price=(3.8, 3.7, 3.6, 3.5, 3.5),
        volume=(0.5, 1, 1.5, 1.5, 1.5),
        fuel=(0, 0, 0, 0, 0),
        margin=(39.1, 39.7, 40.3, 40.9, 41.5),
        recycling=(380, 415, 445, 475, 500),
        recycling_sales=(6, 6, 6, 6, 6),
        renewable=(400, 480, 510, 540, 570),
        healthcare=(5, 5, 5, 5, 5),
        healthcare_margin=(25, 27, 28.5, 29.5, 30.5),
        corporate=4,
        depreciation=(10.2, 10.1, 10.0, 9.9, 9.9),
        left_out=3,
        conversion=96,
        exit=25,
    ),
}


def year_2026():
    """Sales, EBITDA, adjusted profit and the bridge to owner EPS."""
    sales, ebitda = (sum(sum(v) for v in d.values()) for d in (SALES, EBITDA))
    q4 = sum(v[3] for v in EBITDA.values()) - (690 + 99)
    q4_eps = (q4 + Q4_OTHER) * (1 - Q4_TAX) / Q4_SHARES
    adjusted = ADJUSTED_9M + q4_eps
    lists = AMORTIZATION[0] * (1 - LIST_TAX) / SHARES
    late = CATCH_UP / SHARES
    left_out = adjusted * CASES["Base"].left_out / 100
    return dict(
        sales=sales, ebitda=ebitda, q4=q4_eps, adjusted=adjusted, lists=lists,
        late=late, left_out=left_out, owner=adjusted + lists - late - left_out,
    )  # fmt: skip


OWNER_2026 = round(year_2026()["owner"], 2)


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
    now = {k: sum(v) for k, v in SALES.items()}
    corporate, debt, shares = sum(EBITDA["corporate"]), DEBT, START_SHARES
    leverage_2026 = DEBT / year_2026()["ebitda"]
    bought, rows, start = 0, [], price / OWNER_2026
    renewable_ratio = now["renewable"] / sum(EBITDA["renewable"])
    for i, year in enumerate(YEARS):
        own = (case.price[i] + case.volume[i] + case.fuel[i]) / 100
        now["collection"] = now["collection"] * (1 + own) + DEALS * DEAL_SALES
        now["recycling"] *= 1 + case.recycling_sales[i] / 100
        now["renewable"] = case.renewable[i] * renewable_ratio
        now["healthcare"] *= 1 + case.healthcare[i] / 100
        corporate *= 1 + case.corporate / 100
        bought += DEALS * DEAL_SALES
        profits = dict(
            collection=(now["collection"] - bought) * case.margin[i] / 100 + bought * DEAL_MARGIN,
            recycling=case.recycling[i],
            renewable=case.renewable[i],
            healthcare=now["healthcare"] * case.healthcare_margin[i] / 100,
            corporate=corporate,
        )
        sales, ebitda = sum(now.values()), sum(profits.values())
        profit = ebitda - sales * case.depreciation[i] / 100
        target = leverage_2026 + (case.leverage - leverage_2026) * (i + 1) / 5
        target = target * ebitda if case.new_debt else DEBT
        interest = (RATE[i] + (dearer(year, debt) if case.dearer else 0)) * debt
        adjusted = (profit - interest) * (1 - TAX[i])
        net = adjusted * (1 - case.left_out / 100)
        cash = net * (case.conversion / 100 - PAYOUT) - DEALS
        # Cash left after dividends and deals, and debt up to the target, buys shares; when
        # debt must fall by more than the cash left, there are no buybacks.
        spent = max(0, cash + target - debt)
        debt += spent - cash
        multiple = start + (case.exit - start) * (i + 1) / 5
        # buying at `multiple` times this year's EPS, on the opening count
        end = shares * (1 - spent / (multiple * net))
        average, shares = (shares + end) / 2, end
        lists = AMORTIZATION[i + 1] * (1 - LIST_TAX)
        rows.append(
            dict(
                year=year, sales=sales, collection=now["collection"], ebitda=ebitda,
                ebitda_margin=ebitda / sales * 100, op=profit / sales * 100, interest=interest,
                depreciation=sales * case.depreciation[i] / 100,
                net=net, spent=spent, debt=debt, leverage=debt / ebitda, shares=average,
                eps=net / average, eps_with_lists=(net - lists) / average, profits=profits,
            )
        )  # fmt: skip
    return rows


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
    """Operating profit before customer lists, starting with 2026."""
    return [year_2026()["ebitda"] - DEPRECIATION, *(r["sales"] * r["op"] / 100 for r in rows)]


def survival(title, case):
    """A slump against the loan limit. No return."""
    rows = forecast(case)
    print(f"\n{title}")
    for r in rows:
        print(f"  {r['year']} debt / EBITDA {r['leverage']:.2f}x against {COVENANT}x; EBITDA / "
              f"interest {r['ebitda'] / r['interest']:.1f}x; due {DUE.get(r['year'], (2000,))[0]}; "
              f"EPS {r['eps']:.2f}")
    print("  operating profit fall {:.1%}, low {}, 2031 against it {:+.1%}".format(
        *fall(operating(rows))))


def checks():
    b, bear, bull = CASES["Base"], CASES["Bear"], CASES["Bull"]
    yield "Base", b
    yield (
        "Volume repeats 2008-11 from 2028, prices as Base",
        replace(b, volume=FULL_REPEAT.volume),
    )
    yield "Volume falls 1% every year", replace(b, volume=(-1,) * 5)
    yield "Price 0.5 point lower every year", replace(b, price=tuple(p - 0.5 for p in b.price))
    yield "Collection margin stays at 38.5%", replace(b, margin=(38.5,) * 5)
    yield (
        "Recycling and renewable profit as in Bear",
        replace(b, recycling=bear.recycling, renewable=bear.renewable),
    )
    yield "Healthcare margin stays at 22%", replace(b, healthcare_margin=(22,) * 5)
    yield "Cash 80% of owner profit", replace(b, conversion=80)
    yield "No new debt", replace(b, new_debt=False)
    yield "No write-downs left out", replace(b, left_out=0)
    yield "Volume and price as in Bull", replace(b, volume=bull.volume, price=bull.price)
    yield "Exit at 22x", replace(b, exit=22)
    yield "Bear", bear
    yield "Bear, collection margin 1 point lower", replace(bear, margin=(37.5,) * 5)
    yield "Bear, no dearer refinancing", replace(bear, dearer=False)


def check_rows():
    for label, case in checks():
        eps = forecast(case)[-1]["eps"]
        yield label, eps, outcome(eps, case.exit)[0]


def yearly(first, last, years):
    return ((last / first) ** (1 / years) - 1) * 100


def filed_checks():
    y = year_2026()
    print("2026", {k: round(v, 2) for k, v in y.items()}, "owner EPS", OWNER_2026)
    print("  segments", {k: (sum(SALES[k]), sum(EBITDA[k])) for k in SALES})
    print(f"  collection margin {sum(EBITDA['collection']) / sum(SALES['collection']):.1%}")
    print(f" depreciation {DEPRECIATION / y['sales']:.1%} of sales, debt {DEBT / y['ebitda']:.2f}x")
    last = None
    for year, (sales, profit, da, lists) in RECORD.items():
        margin = (profit + da) / sales * 100
        print(
            f"  {year}: sales {sales:,}, profit {profit:,} ({profit / sales:.1%}), before lists "
            f"{(profit + lists) / sales:.1%}, before depreciation {margin:.1f}%; depreciation "
            f"without lists {da - lists:,}, {(da - lists) / sales:.1%}"
        )
        last = last or margin
    for name, (sales, profit, da) in REGIONS.items():
        print(f"  regions {name}: before depreciation {(profit + da) / sales:.1%}")
    print("  waste-to-energy before depreciation", ENERGY)
    print(f"  margin gain 2016-25 {yearly_points(2016, 2025):.2f} points a year")
    print(f"  margin gain 2008-25 {yearly_points(2008, 2025):.2f} points a year")
    for a, b in ((2007, 2011), (2012, 2019), (2021, 2023), (2024, 2026), (2007, 2026)):
        years = [v for k, v in YIELD.items() if a <= k <= b]
        price, volume = (sum(v[i] for v in years) / len(years) for i in (0, 1))
        print(f"  {a}-{b}: price {price:.1f}, volume {volume:.1f} a year ({len(years)} years)")


def yearly_points(a, b):
    margin = {k: (p + d) / s * 100 for k, (s, p, d, _) in RECORD.items()}
    return (margin[b] - margin[a]) / (b - a)


def main():
    filed_checks()
    for name in NAMES:
        print(f"\n{name}, exit {CASES[name].exit}x")
        rows = forecast(CASES[name])
        for r in rows:
            skip = ("year", "profits")
            print(f"  {r['year']} ", "  ".join(f"{k} {v:.2f}" if v < 100 else f"{k} {v:,.0f}"
                  for k, v in r.items() if k not in skip))  # fmt: skip
        print("   2031 EBITDA", {k: round(v) for k, v in rows[-1]["profits"].items()})
        print(
            f"  sales {yearly(year_2026()['sales'], rows[-1]['sales'], 5):.1f}% a year, EPS "
            f"{yearly(OWNER_2026, rows[-1]['eps'], 5):.1f}%"
        )
        profits = operating(rows)
        print("  operating profit, 2026 first", [round(p) for p in profits],
              "fall {:.1%}, low {}, 2031 against it {:+.1%}".format(*fall(profits)))  # fmt: skip
        last = rows[-1]
        print("  whole company / EBITDA at exit", {
            m: round((m * last["net"] + last["debt"]) / last["ebitda"], 1)
            for m in (15, 18, 20, 22, 25)})  # fmt: skip
        for price in (PRICE, LATEST):
            end = forecast(CASES[name], price)[-1]["eps"]
            print(
                f"  at ${price}: EPS {end:.2f}",
                {
                    m: "{:.1%}, ${:.0f}".format(*outcome(end, m, price))
                    for m in (15, 18, 20, 22, 25)
                },
            )
        flat = forecast(replace(CASES[name], new_debt=False))[-1]["eps"]
        with_lists = rows[-1]["eps_with_lists"]
        base = OWNER_2026 - year_2026()["lists"]
        print(
            f"  no new debt: EPS {flat:.2f}, {outcome(flat, CASES[name].exit)[0]:.1%}; customer "
            f"lists as a cost: 2026 {base:.2f}, 2031 {with_lists:.2f}, "
            f"{outcome(with_lists, CASES[name].exit, base=base)[0]:.1%}"
        )
    survival("Bear against the loan limit", CASES["Bear"])
    survival("Stress case, no return: Bear without dearer refinancing", FULL_REPEAT)
    print()
    for label, eps, rate in check_rows():
        print(f"{label}: 2031 EPS {eps:.2f}, {rate:.1%}")


if __name__ == "__main__":
    main()
