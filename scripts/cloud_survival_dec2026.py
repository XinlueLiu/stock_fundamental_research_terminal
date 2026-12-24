"""Could each large AI spender get through its own worst downturn? December 24, 2026.

Run uv run python scripts/cloud_survival_dec2026.py. US$ billions; Tencent in RMB billions. These
are simple cash sums beside the cases (decision 300), not forecasts, and they carry no return.
They start on September 30, 2026. Profit falls at once and stays down to December 2028, which
covers two years of commitments; Amazon's 2010-14 slide runs to December 2030. Dividends are paid.
There is no new borrowing, share sale or buyback, and spending that is not signed stops. Rent on
leases already running is part of operating profit. Some commitments may be too, which makes the
sums cautious. The script also measures how far each Bear's profit falls.
"""

import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

import amzn_dec2026 as amzn
import googl_dec2026 as googl
import hyperscalers_dec2026 as big4
import tcehy_dec2026 as tcehy
from mlm_dec2026 import fall

YEARS = (0.25, 1, 1)  # the fourth quarter of 2026, 2027 and 2028
LEASE_TERM = 15  # years, for leases signed but not started [est]; the filings give ranges
META_CHARGES = 13.47  # legal and severance charges in 2026, left out of its starting profit
META_WORST = 0.28  # its 2021-22 fall [filed], also tried on the others


@dataclass(frozen=True)
class Sum:
    cash: float  # cash and investments today
    made: tuple[float, ...]  # cash made in each period, after interest, tax and dividends
    dated: tuple[float, ...]  # payments the filings date
    assumed: tuple[float, ...]  # signed payments whose dates are estimates

    @property
    def balances(self):
        """Cash at the end of each period."""
        left, out = self.cash, []
        for made, dated, assumed in zip(self.made, self.dated, self.assumed, strict=True):
            left += made - dated - assumed
            out.append(left)
        return out


def steady(profit, fall_by, tax, kept, paid, years=YEARS):
    """Cash made in each period. kept: depreciation and stock pay; paid: interest, dividends."""
    year = profit * (1 - fall_by) * (1 - tax) + kept - paid
    return tuple(year * part for part in years)


def new_leases(total):
    """Rent on leases that have not started, rising evenly to the full amount by the end."""
    ends = (0, 0.25, 1.25, 2.25)
    full = total / LEASE_TERM
    return [full * (b**2 - a**2) / (2 * ends[-1])
            for a, b in zip(ends[:-1], ends[1:], strict=True)]


def msft_sum(fall_by=0.14):  # FY2008-09 [filed]
    cash = 64.5 + 25  # September 30, plus November's notes [filed]
    kept = 34.3 + 4.7 + 12.4  # FY2026 depreciation, amortization and stock pay [filed]
    dividends, interest = 29.1, 2.3  # $3.92 on 7.43B shares; interest after tax [calc]
    # June commitments: 198.8 due in FY2027, less 44.6 spent in its first quarter, then 29.9.
    signed = 198.8 - 44.6 + 29.9  # [filed]
    span = sum(YEARS)
    # Running finance leases 5.5 a year [calc]; 364.6 has not started [filed]. Notes due [filed].
    leases, notes = 5.5 * span + sum(new_leases(364.6)), 4.4 + 2.0
    made = steady(155.2, fall_by, 0.20, kept, dividends + interest, (span,))
    return Sum(cash, made, (signed + notes,), (leases,))


def googl_sum(fall_by=0.049):  # 2021-22, its largest [filed]
    # A quarter of stock pay is kept: the rest pays staff's taxes on shares that vest [est].
    kept = googl.FY26_DA + 31.5 * 0.25
    dividends, interest = 11.0, 4.5  # [calc]
    within_year, total = 213.4, 924.4  # purchases [filed]; most of the rest is due by 2031
    later = (total - within_year) / 4.25  # a year, spread evenly from October 2027 [est]
    rent = new_leases(130.5)  # not started [filed]
    dated = (within_year / 4 + 0.771,  # finance leases 0.771, 0.499 and 0.487; notes 1.0, 2.7
             within_year * 3 / 4 + 0.499 + 1.0, 0.487 + 2.7)
    assumed = (rent[0], later / 4 + googl.INVESTMENTS + rent[1], later + rent[2])
    made = steady(googl.FY26_OI, fall_by, googl.TAX, kept, dividends + interest)
    return Sum(googl.LIQUID, made, dated, assumed)


META_2027 = 121.41  # commitments due in 2027 [filed]


def meta_sum(due_2028=META_2027):
    """2028 has no filed figure, so it repeats 2027 [est]."""
    cash = 82.4 + 24.9 + 14.3  # September, then notes and preferred shares sold since [filed]
    # Depreciation, and stock pay less the share withheld for staff's taxes [calc from filed].
    kept = 26.7 + 28.4 * (1 - 12.768 / 21.053)
    dividends, interest = 6.3, 5.4  # common and preferred; interest after tax [calc]
    finance = 0.964 * 4  # finance leases a year [calc from filed]
    rent = new_leases(355.73)  # not started [filed]
    profit = big4.meta_rows("Bear")[0]["oi"] + META_CHARGES
    made = steady(profit, META_WORST, 0.16, kept, dividends + interest)
    dated = (45.85 + finance / 4, META_2027 + finance + 2.75, finance + 1.5)
    return Sum(cash, made, dated, (rent[0], rent[1], due_2028 + rent[2]))


def tencent_sum(fall_by=0.104):  # 2021-22, with 2021 rebuilt on the new basis [calc]
    cash = 231.7 + 294.0  # cash, then term deposits and other liquid holdings [filed]
    interest = 4 * 3.672 * (1 - tcehy.TAX)  # third quarter, annualized [calc from filed]
    dividends = tcehy.DPS * tcehy.BASIC
    signed = (92.7 + 280.1) / sum(YEARS)  # a year; filed at June 30 with no dates [est]
    made = steady(tcehy.FY26_OI, fall_by, tcehy.TAX, tcehy.FY26_DA + tcehy.SBC,
                  dividends + interest)
    short_loans, notes, loans = 88.7, 19.2, 17.0  # due within a year, then by 2028 [filed]
    return Sum(cash, made, (short_loans / 4, short_loans * 3 / 4, notes + loans),
               tuple(signed * part for part in YEARS))


def amzn_sum(overlap=0.0):
    """Operating profit follows 2010 to 2014. overlap: share of purchases already in costs."""
    # Note 4 of the 10-Q [filed]: the rest of 2026, then 2027 to 2030.
    property_orders = (13.955, 63.900, 25.220, 25.400, 28.941)
    purchases = (6.000, 10.152, 10.209, 8.759, 8.185)
    other = (1.446, 2.692, 1.381, 1.092, 0.982)
    leases = (3.491, 15.143, 14.290, 14.782, 13.563)  # includes leases not started
    debt = (1.413, 16.566, 19.567, 39.185, 12.489)  # principal and interest
    past = (1.406, 0.862, 0.676, 0.745, 0.178)  # operating profit, 2010 to 2014 [filed]
    made = tuple(part * (amzn.FY26_OI * p / past[0] * (1 - amzn.TAX) + amzn.FY26_DA + amzn.SBC)
                 for part, p in zip((0.25, 1, 1, 1, 1), past, strict=True))
    rows = zip(property_orders, purchases, other, leases, debt, strict=True)
    dated = tuple(a + b * (1 - overlap) + c + d + e for a, b, c, d, e in rows)
    return Sum(amzn.LIQUID, made, dated, (0, amzn.INVESTMENTS, 0, 0, 0))


SUMS = {
    "MSFT, FY2008-09 again": msft_sum(),
    "MSFT, Meta's 28%": msft_sum(META_WORST),
    "GOOGL, 2021-22 again": googl_sum(),
    "GOOGL, Meta's 28%": googl_sum(META_WORST),
    "AMZN, 2010-14 again": amzn_sum(),
    "AMZN, purchases already in costs": amzn_sum(overlap=1.0),
    "META, 2021-22 again": meta_sum(),
    "META, half as much due in 2028": meta_sum(META_2027 / 2),
    "TCEHY, 2021-22 again": tencent_sum(),
    "TCEHY, Meta's 28%": tencent_sum(META_WORST),
}


def bear_rows(ticker, name="Bear"):
    """Operating profit, depreciation with amortization, and sales: 2026 to 2031, MSFT FY26-32."""
    if ticker == "MSFT":
        filed = big4.msft.load_old().FY26
        return [(r["oi"], r["dep"] + r["amort"], r["rev"])
                for r in (filed, *big4.msft_rows(name).values())]
    if ticker == "META":
        first, *rest = [(r["oi"], r["da"], r["sales"]) for r in big4.meta_rows(name)]
        return [(first[0] + META_CHARGES, *first[1:]), *rest]
    if ticker == "TCEHY":
        first = (tcehy.FY26_OI, tcehy.FY26_DA, tcehy.SALES)
        rows = tcehy.simulate(tcehy.CASES[name])
    else:
        engine, cases = {"GOOGL": (googl, big4.GOOGL_CASES),
                         "AMZN": (amzn, big4.AMZN_CASES)}[ticker]
        first = (engine.FY26_OI, engine.FY26_DA, big4.summary(ticker, name)["sales"][0])
        rows = engine.simulate(cases[name])
    return [first, *((r["oi"], r["da"], r["sales"]) for r in rows.values())]


def falls(ticker):
    """Bear's profit, its fall, and the fall if depreciation kept its FY26 share of sales."""
    rows = bear_rows(ticker)
    share = rows[0][1] / rows[0][2]
    profit = [r[0] for r in rows]
    return profit, fall(profit), fall([r[0] + r[1] - share * r[2] for r in rows])


def main():
    for name, s in SUMS.items():
        print(f"{name}: cash {s.cash:.1f}, made {sum(s.made):.1f}, dated {sum(s.dated):.1f}, "
              f"dates estimated {sum(s.assumed):.1f}, cash at each year-end "
              f"{[round(b, 1) for b in s.balances]}")
    print("\nBear's fall in operating profit")
    for ticker in (*big4.EXIT, "TCEHY"):
        profit, (drop, low, back), (steady_drop, _, _) = falls(ticker)
        year = f"FY{low - 2000}" if ticker == "MSFT" else low
        print(f"{ticker}: {[round(p, 1) for p in profit]}, {drop:.1%}, low {year}, last year "
              f"{back:+.1%} on the low and {profit[-1] / max(profit[:low - 2025]) - 1:+.1%} on the "
              f"peak; with depreciation at its FY26 share of sales {steady_drop:.1%}")


if __name__ == "__main__":
    main()
