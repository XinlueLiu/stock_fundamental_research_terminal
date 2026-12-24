"""S&P Global Bear, Base and Bull by division, December 24, 2026.

Run uv run python scripts/spgi_dec2026.py.
US$ millions and US$ per share, calendar years. Owner profit is the company's adjusted profit
(stock pay already a cost, acquisition amortization and CME's 27% of the index business left out)
less a normal year of the restructuring and legal costs it leaves out. [filed] = Q3 2026 10-Q and
release, FY2025 recast of July 6, 2026; [mgmt] = company guide; the rest [est].
Bear takes the four hyperscalers' spending from their own Bear (decisions 299 to 301). Nothing else
changed since decision 292.
"""

import sys
from dataclasses import dataclass, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

from hyperscalers_dec2026 import BEAR_SPEND

NAMES = ("Bear", "Base", "Bull")
PRICE, LATEST = 461.33, 466.73  # Dec 18 and Dec 22, 2026 closes
YEARS = range(2027, 2032)
GUIDE_EPS = 17.83  # adjusted, guide midpoint [mgmt]
# 2026: nine months filed, fourth quarter [est] so that the total meets the guide of +7.4-8.4%
AI_DEBT, ORDINARY, RECURRING = 250, 2420, 2390  # ratings: AI 5% of sales [est], see summary
INDICES, ENERGY, DATA = 2175, 2650, 4995
ELIMINATED = 0.0147  # sales between divisions, part of the divisions' total; filed 2026 rate
CORPORATE, CORPORATE_GROWTH = 165, 0.03  # guide 160-170 [mgmt]
MARGIN_2026 = (65.9, 71.5, 46.7, 34.0)  # nine months filed 67.2, 72.1, 47.9, 35.0
INTEREST_2026, INTEREST = 410, (445, 465, 490, 520, 540)  # guide; cheap notes roll to about 5.5%
TAX = 0.225  # guide 22-23% [mgmt]
CME, OTHER_MINORITY = 0.27, 103  # filed share; the rest of a 2026 total near 430 [est]
OTHER_MINORITY_GROWTH = 0.06
LEFT_OUT = 1.2  # yearly restructuring, legal and deal costs, % of sales; own 10-year median
AVERAGE_SHARES_2026, SHARES = 292.3, 282.0  # [calc] from the guide; end of 2026 [est]
PAYOUT = 0.22  # dividends, part of owner EPS; $3.88 in 2026 [filed]
OWNER_2026 = 17.36  # guide 17.83 less 0.47 of left-out costs [calc]
FOUR_2026 = 769
FOUR = {"Bear": tuple(round(sum(year)) for year in zip(*BEAR_SPEND.values(), strict=True)),
        "Base": (1065, 1075, 1068, 1063, 1082), "Bull": (1095, 1190, 1255, 1290, 1300)}


@dataclass(frozen=True)
class Case:
    four: tuple  # the four hyperscalers' spending; AI-related rating fees move with it
    ordinary: tuple  # other fees on new debt, growth, %
    recurring: tuple  # yearly ratings fees, growth, %
    indices: tuple
    energy: tuple
    data: tuple  # Market Intelligence, growth, %
    margin: tuple  # by year: ratings, indices, energy, data, %
    exit: float
    cash: float  # cash left per dollar of owner profit, after replacing shares paid to staff
    left_out: float = LEFT_OUT


CASES = {
    "Bear": Case(FOUR["Bear"], (2, 0, -35, 10, 15), (5, 4, 0, 2, 4), (5, 4, -8, 0, 8),
                 (5, 4, 2, 2, 3), (5, 3, 1, 0, 2),
                 ((65.5, 71, 46.5, 34), (65, 70, 46, 33.5), (58, 66, 45.5, 32),
                  (58.5, 65, 45.5, 31.5), (60.5, 67, 46, 32)), 20, 0.90),
    "Base": Case(FOUR["Base"], (4, 5, 5, 5, 5), (6,) * 5, (7, 9, 9, 9, 9),
                 (6,) * 5, (6,) * 5,
                 ((66.2, 71.7, 47.2, 34.8), (66.6, 72, 47.7, 35.6), (67, 72.3, 48.2, 36.4),
                  (67.3, 72.6, 48.6, 37.2), (67.6, 72.9, 49, 38)), 25, 0.95),
    "Bull": Case(FOUR["Bull"], (7, 7, 7, 7, 7), (7, 7.5, 8, 8, 8), (11, 12, 12, 11, 11),
                 (7, 7.5, 7.5, 7.5, 7.5), (7, 8, 8, 8, 8),
                 ((66.7, 72, 47.7, 35.3), (67.6, 72.7, 48.7, 36.8), (68.4, 73.4, 49.6, 38.2),
                  (69.2, 74, 50.4, 39.6), (70, 74.5, 51, 41)), 25, 0.95),
}


def profit(divisions, margins, corporate, interest, other_minority, left_out):
    """Sales, adjusted operating profit, adjusted net profit and owner net profit."""
    sales = sum(divisions) * (1 - ELIMINATED)
    parts = [d * m / 100 for d, m in zip(divisions, margins, strict=True)]
    operating = sum(parts) - corporate
    net = (operating - interest) * (1 - TAX) - CME * parts[1] * (1 - TAX) - other_minority
    return sales, operating, net, net - sales * left_out / 100 * (1 - TAX)


def base_year(left_out=LEFT_OUT):
    return profit((AI_DEBT + ORDINARY + RECURRING, INDICES, ENERGY, DATA), MARGIN_2026,
                  CORPORATE, INTEREST_2026, OTHER_MINORITY, left_out)


def forecast(case, price=PRICE):
    ordinary, recurring, indices, energy, data = ORDINARY, RECURRING, INDICES, ENERGY, DATA
    shares, corporate, minority, rows = SHARES, CORPORATE, OTHER_MINORITY, []
    for i, year in enumerate(YEARS):
        ai = AI_DEBT * case.four[i] / FOUR_2026
        ordinary *= 1 + case.ordinary[i] / 100
        recurring *= 1 + case.recurring[i] / 100
        indices *= 1 + case.indices[i] / 100
        energy *= 1 + case.energy[i] / 100
        data *= 1 + case.data[i] / 100
        corporate *= 1 + CORPORATE_GROWTH
        minority *= 1 + OTHER_MINORITY_GROWTH
        ratings = ai + ordinary + recurring
        sales, operating, net, owner = profit((ratings, indices, energy, data), case.margin[i],
                                              corporate, INTEREST[i], minority, case.left_out)
        spare = owner * (case.cash - PAYOUT)
        # Buybacks run through the year, at a multiple moving evenly from today's forward figure
        # to the exit; EPS uses average shares, as filed.
        if i == 0:
            start = price * shares / owner
        multiple = start + (case.exit - start) * (i + 1) / 5
        end = shares * (1 - spare / (multiple * owner))
        average = (shares + end) / 2
        shares = end
        rows.append(dict(year=year, ai=ai, transaction=ai + ordinary, recurring=recurring,
                         ratings=ratings, indices=indices, energy=energy, data=data, sales=sales,
                         op=operating / sales, adjusted=net / average, eps=owner / average,
                         shares=shares, multiple=multiple))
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
    yield "Left-out costs not counted", replace(b, left_out=0)
    yield "Ratings fall, as in Bear", replace(
        b, four=bear.four, ordinary=bear.ordinary, recurring=bear.recurring,
        margin=tuple((x[0], *y[1:]) for x, y in zip(bear.margin, b.margin, strict=True)))
    yield "Ratings keep growing, as in Bull", replace(
        b, four=bull.four, ordinary=bull.ordinary, recurring=bull.recurring,
        margin=tuple((x[0], *y[1:]) for x, y in zip(bull.margin, b.margin, strict=True)))
    yield "AI borrowing fees vanish from 2029", replace(b, four=(1065, 1075, 0, 0, 0))
    yield "Markets fall: index business as in Bear", replace(
        b, indices=bear.indices,
        margin=tuple((x[0], y[1], *x[2:]) for x, y in zip(b.margin, bear.margin, strict=True)))
    yield "Clients cut data seats, as in Bear", replace(
        b, data=bear.data,
        margin=tuple((*x[:3], y[3]) for x, y in zip(b.margin, bear.margin, strict=True)))
    yield "Margins stay at 2026 levels", replace(b, margin=(MARGIN_2026,) * 5)
    yield "Cash is 85% of profit", replace(b, cash=0.85)
    yield "Exit at 20×", replace(b, exit=20)


def check_rows():
    for label, case in checks():
        eps = forecast(case)[-1]["eps"]
        yield label, eps, outcome(eps, case.exit)[0]


def main():
    sales, operating, net, owner = base_year()
    print(f"2026: sales {sales:.0f}, margin {operating / sales:.1%}, adjusted EPS "
          f"{net / AVERAGE_SHARES_2026:.2f} (guide {GUIDE_EPS}), left out "
          f"{(net - owner) / AVERAGE_SHARES_2026:.2f} a share, owner EPS "
          f"{GUIDE_EPS - (net - owner) / AVERAGE_SHARES_2026:.2f}")
    for name in NAMES:
        case = CASES[name]
        rows, *_ = result(name)
        print(f"\n{name}, exit {case.exit}x, sales a year "
              f"{(rows[-1]['sales'] / sales) ** 0.2 - 1:.1%}")
        before = dict(sales=sales, ratings=AI_DEBT + ORDINARY + RECURRING)
        for r in rows:
            growth = {k: f"{r[k] / before[k] - 1:.1%}" for k in ("sales", "ratings")}
            before = r
            print("  " + "  ".join(f"{k} {v:.1%}" if k == "op" else f"{k} {v:.2f}"
                                   if k in ("adjusted", "eps", "multiple")
                                   else f"{k} {v:.0f}" for k, v in r.items()), growth)
        for price in (PRICE, LATEST):
            end = forecast(CASES[name], price)[-1]["eps"]
            print(f"  at ${price}: EPS {end:.2f}", {m: "{:.1%}, ${:.0f}".format(
                *outcome(end, m, price)) for m in (20, 22, 25, 30)})
    print()
    for label, eps, rate in check_rows():
        print(f"{label}: 2031 EPS {eps:.2f}, {rate:.1%}")


if __name__ == "__main__":
    main()
