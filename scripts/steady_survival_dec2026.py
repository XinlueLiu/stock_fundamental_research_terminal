"""Could each of the eight steady growers get through its own worst downturn? December 24, 2026.

Run uv run python scripts/steady_survival_dec2026.py. US$ billions. These are simple cash sums
beside the cases (decision 301), not forecasts, and they carry no return. Each starts from the
balance sheet of September 2026 and assumes no new borrowing, no share sales and no buybacks.
Dividends are kept, and unused credit lines are shown separately. The script also measures how far
each Bear's profit falls, or how slowly it grows.

[filed] = the September 2026 10-Q or 10-K (Constellation: the Q3 2026 report) unless a year is
given. Nine-month figures scaled to a year are [calc]; the rest is [est].
"""

import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

import axon_dec2026 as axon
import cnswf_dec2026 as cnswf
import isrg_dec2026 as isrg
import ma_dec2026 as ma
import nflx_dec2026 as nflx
import spgi_dec2026 as spgi
import v_dec2026 as v
from mlm_dec2026 import fall

# 2026 operating profit after stock pay, before acquisition amortization, from each model
MA_OPERATING = ma.SALES - sum(ma.costs_2026().values())
V_OPERATING = v.SALES - v.ADJUSTED_COSTS
SPGI_OPERATING = spgi.base_year()[1] / 1000
# 2025, 10-K 0000064040-26-000013 [filed]; Mobility is in both. Without it depreciation is 0.096
# (8-K/A 0001104659-26-080571) and stock pay about 0.224 [calc]: three years make under 0.1 less.
SPGI_DEPRECIATION, SPGI_STOCK_PAY = 0.110, 0.236
CNSWF_CASH = cnswf.OWNER_2026 * cnswf.SHARES / 1000  # free cash flow to shareholders instead
ISRG_OPERATING = (isrg.NON_GAAP_OP_2026 - isrg.REFUNDS - isrg.STOCK_PAY_2026) / 1000
AXON_OPERATING = axon.EBITDA_2026 - axon.DEP_2026 - axon.STOCK_PAY_2026 - axon.REFUND
AXON_OPERATING -= axon.LEFT_OUT_2026
AAPL_OPERATING = 158.063 - 2.83  # filed, less tariff refunds [calc]
NFLX_OPERATING = nflx.SALES - nflx.CONTENT - nflx.OTHER_COSTS


@dataclass(frozen=True)
class Sum:
    cash: float  # cash and short-term investments today
    yearly: float  # cash made or used in each year of the slump
    years: float
    due: float  # debt and other fixed payments over it
    line: float = 0.0  # unused bank credit line

    @property
    def left(self):
        return self.cash + self.yearly * self.years - self.due

    @property
    def with_line(self):
        return self.left + self.line


def year_of_cash(operating, drop, interest, tax, stock_pay, depreciation, capex, dividends):
    """Stock pay and depreciation are costs that use no cash."""
    profit = operating * (1 - drop) - interest
    return profit * (1 - tax) + stock_pay + depreciation - capex - dividends


def ma_sum(lawsuits=False):
    year = year_of_cash(
        MA_OPERATING, drop=0.156,  # 2019-20 [filed]; 2008's lawsuit costs are left out
        interest=0.66, tax=ma.TAX[0],  # net, at the Q3 rate [calc]
        stock_pay=0.60, depreciation=1.25,  # 0.525 and 0.934 in nine months [filed]
        capex=1.52, dividends=3.08,  # 1.141 with software, and 2.311, in nine months [filed]
    )
    cash = 10.147 + 0.317  # cash and investments [filed]
    notes = 0.75 + sum(due for due, _ in ma.NOTES[:3])  # November 2026, then 2027-29 [filed]
    set_aside = 0.262  # accrued for lawsuits [filed]
    # The 2008 lawsuit costs were 2.483 on sales of 4.992 [filed]; the same share of 2026 sales
    extra = 2.483 / 4.992 * ma.SALES if lawsuits else 0
    return Sum(cash, year, 3, due=notes + set_aside + extra, line=8.0)  # to November 2030 [filed]


def v_sum(lawsuits=False):
    year = year_of_cash(
        V_OPERATING, drop=0.085,  # fiscal 2019-20 [filed]
        interest=-v.OTHER[0], tax=v.TAX[0],
        stock_pay=0.93, depreciation=1.40, capex=1.67,  # fiscal 2026 [filed]
        dividends=3.12 * v.SHARES / 1000,  # declared rate for fiscal 2027 [filed]
    )
    cash = 12.938 + 1.145 + 0.628  # cash, short-term investments, lawsuit escrow [filed]
    notes = sum(due for due, _ in v.NOTES[:3])  # fiscal 2027-29 [filed]
    set_aside, biocatch = 0.99, 2.4  # accrued for lawsuits; agreed purchase [filed]
    # Fiscal 2012's lawsuit charge was 4.1 on sales of 10.421 [filed]; the same share of 2026
    extra = 4.1 / 10.421 * v.SALES if lawsuits else 0
    return Sum(cash, year, 3, due=notes + set_aside + biocatch + extra, line=7.0)  # to May 2028


def spgi_sum(cme_sells=False):
    minority = 0.43  # profit paid to partners, not cut in the slump [est]
    year = year_of_cash(
        SPGI_OPERATING, drop=0.25,  # 2007-09 [filed]
        interest=spgi.INTEREST_2026 / 1000, tax=spgi.TAX,
        stock_pay=SPGI_STOCK_PAY, depreciation=SPGI_DEPRECIATION,
        capex=0.13,  # 0.093 in nine months [filed]
        dividends=3.88 * spgi.SHARES / 1000,  # $3.88 a share [filed]
    ) - minority
    paper = 0.70  # commercial paper [filed]
    notes = 1.748 + 0.774 + 2.723  # 2027, 2028 and 2029, carrying values [filed]
    # CME can make S&P buy its 27% of the index business at fair value; carried at 5.348 [filed]
    put = 5.348 if cme_sells else 0
    # The 2.0 credit line to December 2029 also backs the commercial paper [filed].
    return Sum(2.441, year, 3, due=paper + notes + put, line=2.0 - paper)


SPGI_DEBT, SPGI_LIMIT = 13.062, 4.0  # total debt; most debt to cash flow allowed [filed]


def spgi_leverage():
    return SPGI_DEBT / (SPGI_OPERATING * (1 - 0.25) + SPGI_DEPRECIATION)


CNSWF_FALL = 1 - cnswf.FCFA2S[2022] / cnswf.FCFA2S[2020]  # its cash flow, 2020-22 [filed]


def cnswf_sum(years, drop=0.0):
    """Its profit never fell in 2013-25 [filed], so cash flow stays flat unless a fall is given.
    No business is bought."""
    year = CNSWF_CASH * (1 - drop) - 4.0 * cnswf.SHARES / 1000  # $4 a share of dividends [filed]
    # Payments due within a year, and in years 2 to 5 [filed]. They include suppliers, held-back
    # deal payments and the Topicus owners' right to sell; money owed by customers is not counted.
    due = 3.733 + (3.162 if years > 1 else 0)
    return Sum(2.693, year, years, due, line=1.085 - 0.013)  # the parent's line [filed]


def isrg_sum():
    leased = 0.85  # robots built for lease, moved out of stock; 0.67 in nine months [filed, est]
    year = year_of_cash(
        ISRG_OPERATING, drop=0.286,  # 2012-14 [filed]
        interest=-0.24,  # earns interest; 0.24 in nine months [filed], so cautious
        tax=isrg.TAX, stock_pay=isrg.STOCK_PAY_2026 / 1000,
        depreciation=isrg.DEPRECIATION_2026 / 1000,
        capex=0.50, dividends=0,  # 0.329 in nine months [filed]
    ) - leased
    # Purchase commitments, December 2025 [filed]. No borrowing was found in the 10-Q.
    return Sum(2.978 + 1.064, year, 3, due=2.53)


def axon_sum(drop, to_2031=False):
    """0.31 is 2015-17; 1.0 is 2007-11, when it was a tiny company [filed, before stock pay]."""
    coupons, capex = axon.COUPONS, 0.11  # capex 0.083 in nine months [filed]
    staff_tax = 0.22  # tax paid when staff shares vest; 0.167 in nine months [filed]
    left_out = 0.04  # deal and legal costs [filed, est]
    year = axon.EBITDA_2026 * (1 - drop) - coupons - capex - staff_tax - left_out
    skydio, notes_2030, convertible = 0.72, 1.0, 1.15  # the first is a maximum [filed]
    cash = 1.459 + 0.182  # cash and short-term investments [filed]
    if to_2031:  # holders can ask for their money about March 20, 2031
        # The credit line can end 91 days earlier, on share-price conditions [filed]: not counted.
        return Sum(cash, year, 4.5, due=skydio + notes_2030 + convertible)
    return Sum(cash, year, 3.5, due=skydio + notes_2030, line=0.491)  # line available [filed]


def aapl_sum():
    year = year_of_cash(
        AAPL_OPERATING, drop=0.157,  # fiscal 2015-16 [filed]
        interest=-1.2, tax=0.17,  # it earns more interest than it pays [est]
        stock_pay=13.8, depreciation=12.0,  # filed; depreciation was 13.4, so cautious
        capex=9.0, dividends=15.7,  # fiscal 2026 [filed]
    )
    notes, paper = 9.991 + 9.300 + 5.175, 1.997  # fiscal 2027-29 [filed]
    return Sum(36.305 + 20.417, year, 3, due=notes + paper)


NFLX_MARGIN_LOST = (376 / 3205 - 50 / 3609) * nflx.SALES / NFLX_OPERATING  # 11.7% to 1.4% [filed]
NFLX_FALL = 1 - 50 / 376  # 2011-12 [filed]


def nflx_sum(drop):
    interest = 0.55  # notes at 0.74 a year less interest earned [filed, est]
    content = 2.8  # paid for shows above their cost; 2.21 in nine months [filed]
    year = year_of_cash(
        NFLX_OPERATING, drop, interest, tax=0.17,
        stock_pay=0.54, depreciation=0.41, capex=0.93,  # 0.405, 0.306, 0.694 in nine months [filed]
        dividends=0,
    ) - content
    # Notes from November 2026 to November 2029 [filed]
    notes = 1.0 + 1.476 + 1.6 + 1.9 + 2.049 + 2.263
    return Sum(8.194 + 0.029, year, 3, due=notes, line=3.0)  # line to April 2029 [filed]


NFLX_LIMIT = 3.0  # least EBITDA to interest its credit line allows [filed]


def nflx_cover(drop):
    return (NFLX_OPERATING * (1 - drop) + 0.41) / 0.76  # interest on the notes [est]


SUMS = {
    "MA, 2019-20 for three years": ma_sum(),
    "MA, and lawsuits on the scale of 2008": ma_sum(lawsuits=True),
    "V, 2019-20 for three years": v_sum(),
    "V, and lawsuits on the scale of 2012": v_sum(lawsuits=True),
    "SPGI, 2007-09 for three years": spgi_sum(),
    "SPGI, and CME sells its 27%": spgi_sum(cme_sells=True),
    "CNSWF, first year": cnswf_sum(1),
    "CNSWF, five years": cnswf_sum(5),
    "CNSWF, five years, cash flow down as in 2020-22": cnswf_sum(5, CNSWF_FALL),
    "ISRG, 2012-14 for three years": isrg_sum(),
    "AXON, 2015-17, to the 2030 notes": axon_sum(0.31),
    "AXON, 2015-17, to March 2031": axon_sum(0.31, to_2031=True),
    "AXON, profit gone, to the 2030 notes": axon_sum(1.0),
    "AAPL, 2015-16 for three years": aapl_sum(),
    "NFLX, 2011-12's lost margin for three years": nflx_sum(NFLX_MARGIN_LOST),
    "NFLX, 2011-12's 87% fall for three years": nflx_sum(NFLX_FALL),
}


def operating(ticker, name="Bear"):
    """Operating profit after stock pay, 2026-31, US$ billions; Constellation's is cash flow."""
    model, first, unit = {
        "MA": (ma, MA_OPERATING, 100), "V": (v, V_OPERATING, 1),
        "SPGI": (spgi, SPGI_OPERATING, 1000), "ISRG": (isrg, ISRG_OPERATING, 1000),
        "AXON": (axon, AXON_OPERATING, 1), "CNSWF": (cnswf, CNSWF_CASH, 1000),
    }[ticker]
    rows = model.result(name)[0]
    if ticker == "CNSWF":
        return [first, *(r["cash"] / unit for r in rows)]
    return [first, *(r["op"] * r["sales"] / unit for r in rows)]


def slowest(path):
    """The smallest yearly growth and its year."""
    growth = [b / a - 1 for a, b in zip(path, path[1:], strict=False)]
    return min(growth), 2027 + growth.index(min(growth))


def main():
    for name, s in SUMS.items():
        print(f"{name}: cash {s.cash:.1f}, over the slump {s.yearly * s.years:+.1f}, due "
              f"{s.due:.1f}, left {s.left:.1f}, with the credit line {s.with_line:.1f}")
    print(f"SPGI: debt {spgi_leverage():.1f}x profit before depreciation, limit {SPGI_LIMIT:.0f}x")
    for name, drop in (("lost margin", NFLX_MARGIN_LOST), ("87% fall", NFLX_FALL)):
        print(f"NFLX, {name}: profit before depreciation {nflx_cover(drop):.1f}x interest, "
              f"at least {NFLX_LIMIT:.0f}x needed")
    print("\nBear's operating profit")
    for ticker in ("MA", "V", "SPGI", "CNSWF", "ISRG", "AXON"):
        path = operating(ticker)
        drop, low, back = fall(path)
        pace, when = slowest(path)
        size = f"falls {-drop:.1%}, low {low}, 2031 {back:+.1%}" if drop else "never falls"
        print(f"{ticker}: {[round(x, 2) for x in path]}, {size}; slowest year {when}, {pace:+.1%}")


if __name__ == "__main__":
    main()
