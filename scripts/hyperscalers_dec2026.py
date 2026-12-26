"""Shared Bear, Base and Bull for MSFT, GOOGL, AMZN and META, December 24, 2026.

Run uv run python scripts/hyperscalers_dec2026.py. US$ billions and US$ per share.
Every case uses the same rules. Bear is one ordinary downturn in 2029, shared with the chip
companies (decisions 299 and 300). Sources, labels and reasoning are in
companies/phase_research/Group-1-Hyperscalers/Hyperscalers-Shared-Cases-Dec24-2026.md.
The Bears of December 23 stay as the "Old Bear" stress test; the chip companies' own old Bears
read their spending from OLD_BEAR_SPENDING. The company engines are the Dec 22 and 23 models.
No live price or portfolio reads.
"""

import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # when imported as scripts.*

import amzn_dec2026 as amzn
import googl_dec2026 as googl
import meta_dec2026 as meta
import meta_dec2026_r2 as meta_r2
import msft_dec2026 as msft

NAMES = ("Bear", "Base", "Bull")
# Bear at the framework's cap for slowing companies, Bull at its ceiling (decision 287).
EXIT = {ticker: {"Bear": 20, "Base": base, "Bull": 25}
        for ticker, base in (("MSFT", 25), ("GOOGL", 22), ("AMZN", 25), ("META", 22))}
# December 21 (the site's as_of) and December 22, 2026
CLOSES = {"MSFT": (msft.PRIMARY_PRICE, 458.91), "GOOGL": (googl.PRICE, 289.92),
          "AMZN": (amzn.PRICE, 272.83), "META": (meta.TERMINAL_CLOSE, 732.04)}
OLD_CUT = 0.95  # December 23 Bear: every business kept 5% less of each sale for good

# The downturn, from each company's own filed record [calc from filed]. Growth in 2029, 2030 and
# 2031 as a share of growth in 2028: the slump year and the next two, against growth before.
SLUMP = {
    "Azure": (0.64, 0.67, 0.76),  # FY2023-25 against FY2022
    "Microsoft software": (0.10, 0.63, 0.74),  # FY2009 and FY2023
    "Google ads": (0.30, 0.54, 0.76),  # 2009 and 2022
    "Google Cloud": (0.70, 0.83, 0.97),  # 2023-25 against 2022
    "AWS": (0.46, 0.64, 0.68),  # 2023-25 against 2022
    "Amazon ads": (0.37, 0.43, 0.35),  # 2022-24 against 2020-21
    "Amazon stores": (0.58, 0.72, 0.68),  # 2008-09 and 2022
    "Meta ads": (0, 0.58, 0.78),  # 2023-24 against 2019-21; the first year is META_AD_FALL
}
META_AD_FALL = -1.1  # %, 2022 [filed]
META_AD_REBOUND = (16.1, 21.7)  # %, 2023 and 2024 [filed]; a test, not Bear
# Share of the margin before depreciation lost in 2029, 2030 and 2031 [calc from filed]. Microsoft
# (FY2010), Meta and Amazon's stores (2023) were whole a year later; Google and AWS had regained
# almost none.
SQUEEZE = {"MSFT": (0.09, 0, 0), "GOOGL": (0.096, 0.094, 0), "META": (0.128, 0, 0),
           "AWS": (0.129, 0.127, 0)}
RETAIL_SQUEEZE = (1.75, 0, 0)  # points of sales: none in 2008-09, 3.5 in 2022 [calc from filed]
EXTRA_COST = 0.01  # [est] on new borrowing and notes falling due: Baa yields' rise in 2007-08

# Spending in 2027 and 2028 [est, unchanged from December 23], and each company's own change in
# the 2022-23 cut, % [calc from filed].
PLAN = {"MSFT": (205, 180), "GOOGL": (300, 300), "AMZN": (300, 300), "META": (230, 230)}
LAST_CUT = {"MSFT": 17.7, "GOOGL": 2.4, "AMZN": -17.2, "META": -13.3}
GROUP_CUT = -6.7  # %, the four together in 2023 [calc from filed]
SHARED_CUT, REBOUND = 0.20, 1.10  # decision 299


def bear_spending():
    """Cut the four's 2028 total 20% in 2029, hold it in 2030 and add 10% in 2031.

    Each company's cut leans half of the way toward how it differed from the group in 2023,
    because one episode is thin evidence. The cuts are scaled so the total is exact.
    """
    wanted = {t: SHARED_CUT * 100 - 0.5 * (LAST_CUT[t] - GROUP_CUT) for t in PLAN}
    total = sum(plan[1] for plan in PLAN.values())
    scale = SHARED_CUT * 100 * total / sum(PLAN[t][1] * wanted[t] for t in PLAN)
    out = {}
    for ticker, (first, second) in PLAN.items():
        low = second * (1 - scale * wanted[ticker] / 100)
        out[ticker] = (first, second, low, low, low * REBOUND)
    return out


BEAR_SPEND = bear_spending()


def path(first, second, line):
    """Growth, %: two years as given, then the downturn and recovery filed for that business."""
    return (first, second, *(second * share for share in SLUMP[line]))


def squeeze(lost):
    """No loss in 2027 and 2028, then the filed path."""
    return (0, 0, *lost)


# Margin before depreciation: (today's average, what sales added over two years earned).
EVIDENCE = {
    "MSFT": (0.59, 0.76),
    "GOOGL": (0.43, 0.58),
    "AWS": (0.58, 0.72),
    "Amazon stores": (0.044, 0.13),
    "Meta apps": (0.54, 0.50),
}


def halfway(line):
    return sum(EVIDENCE[line]) / 2


def recent(line):
    return EVIDENCE[line][1]


META_BULL_MARGIN = 0.60  # its recent figure is below its average, so Bull cannot use it
META_AI_SALES = (5, 12, 22, 35, 50)
# Bear holds the 2026 loss: it rose in 2022, so no filing supports a cut in a slump.
META_RL_LOSS = {"Old Bear": (15,) * 5, "Bear": (18.5,) * 5, "Base": (15,) * 5,
                "Bull": (15, 13, 11, 9, 8)}
META_PENALTY = 25.0  # New Mexico, under appeal; a stress test, paid in 2028
# Billions after tax that 2026 owner EPS leaves out besides Q1's tax benefit and Q3's settlement,
# which anchor() takes out already: Q2's legal and severance charges, and nine months of losses on
# equity stakes at 21% tax [est]. Amounts as in companies/META/adjustments.yaml.
META_LEFT_OUT = 3.025 + (1.441 + 0.732 + 0.361) * (1 - 0.21)
META_OLD_SPEND = (230, 230, 184, 147.2, 117.8)
META_OLD_COST = 4 * 0.977 / 84  # its notes today [filed, Q3 interest and face]


# The Dec 15 cases also moved asset lives, mix and tax. No rival's cases do, so all use Base's.
MSFT_SHARED = dict(short_life=6, short_share=0.70, tax=0.20)


def msft_case(name, openai_loss=0.0, cut=1.0):
    if name == "Old Bear":
        # Half of OpenAI's $40B yearly run rate leaves; Azure then fades like its rivals.
        return msft.run_case("bear", azure_loss=20.0, bear_margin=(OLD_CUT,) * 5, overrides=dict(
            MSFT_SHARED, azure_g=[0.22, 0.15, 0.10, 0.07, 0.06],
            capex=[205, 180, 144, 115, 92]))
    if name == "Bear":
        # FY28 to FY32 stand for 2027 to 2031. Devices fall 9% as in FY2009 and FY2023.
        kept = [cut * (1 - lost) for lost in squeeze(SQUEEZE["MSFT"])]
        return msft.run_case("bear", azure_loss=openai_loss, bear_margin=kept, overrides=dict(
            MSFT_SHARED, azure_g=[g / 100 for g in path(22, 15, "Azure")],
            rest_g=[g / 100 for g in path(7, 6, "Microsoft software")],
            dc_g=[0, 0.01, -0.09, 0, 0.01], capex=list(BEAR_SPEND["MSFT"]),
            refi_spread=EXTRA_COST))
    line = halfway("MSFT") if name == "Base" else recent("MSFT")
    return msft.run_case(name.lower(), new_margin=line, overrides=MSFT_SHARED)


def msft_rows(name, **stress):
    return msft_case(name, **stress).rows


def tpu_sales(first, second):
    """Chip systems sold to other companies move with cloud spending."""
    low = second * (1 - SHARED_CUT)
    return (first, second, low, low, low * REBOUND)


GOOGL_CASES = {
    "Bear": replace(
        googl.CASES["Bear"], search=path(9, 9, "Google ads"), cloud=path(45, 20, "Google Cloud"),
        tpu=tpu_sales(81, 93.2), spend=BEAR_SPEND["GOOGL"],
        margin=tuple(-100 * lost * googl.cash_margin() for lost in squeeze(SQUEEZE["GOOGL"])),
        new_cost=googl.NEW_COST + EXTRA_COST,
        tpu_margin=googl.Case.tpu_margin),  # 30%, as in Base; the old Bear had 26%
    "Base": replace(googl.CASES["Base"], new_margin=halfway("GOOGL")),
    "Bull": replace(googl.CASES["Bull"], new_margin=recent("GOOGL")),
}
AMZN_CASES = {
    "Bear": replace(
        amzn.CASES["Bear"], aws=path(30, 18, "AWS"), ads=path(13, 10, "Amazon ads"),
        stores=path(7, 6, "Amazon stores"), spend=BEAR_SPEND["AMZN"], cost=1.0,
        aws_squeeze=squeeze(SQUEEZE["AWS"]), retail_squeeze=squeeze(RETAIL_SQUEEZE),
        new_cost=amzn.NEW_COST + EXTRA_COST),
    "Base": replace(amzn.CASES["Base"], aws_new=halfway("AWS"),
                    stores_new=halfway("Amazon stores")),
    "Bull": replace(amzn.CASES["Bull"], aws_step=0, stores_step=0, aws_new=recent("AWS"),
                    stores_new=recent("Amazon stores"), robots=1.0),
}


# The December 23 Bears: spending falls 20% a year with no recovery, each with its own extra risk.
# MSFT's and META's are in msft_case() and meta_rows(). Half of the $22.5B a year that OpenAI and
# Anthropic added to AMZN's backlog never arrives.
OLD = {
    "GOOGL": replace(googl.CASES["Bear"], spend=(300, 300, 240, 192, 153.6),
                     margin=(-100 * (1 - OLD_CUT) * googl.cash_margin(),) * 5),
    "AMZN": replace(amzn.CASES["Bear"], spend=(300, 300, 240, 192, 153.6), aws_loss=11.0),
}


def meta_growth(rebound=None):
    """Bear ad growth as (volume, price): the published path to 2028, then the downturn.

    rebound: total growth in 2030 and 2031 in place of the filed shares, for a test.
    """
    old = meta.CASES["Bear"]
    totals = [100 * ((1 + v / 100) * (1 + p / 100) - 1)
              for v, p in zip(old["volume"][:2], old["yield"][:2], strict=True)]
    volume = path(*old["volume"][:2], "Meta ads")
    price = list(old["yield"][:2])
    after = path(*totals, "Meta ads")[3:] if rebound is None else rebound
    for v, total in zip(volume[2:], (META_AD_FALL, *after), strict=True):
        price.append(100 * ((1 + total / 100) / (1 + v / 100) - 1))
    return dict(old, volume=volume, **{"yield": price})


def reprice_notes(row, i):
    """Notes that have fallen due cost the new rate. The engine rolls them at the old one."""
    extra = sum(meta.MATURITY[:i]) * (0.0655 + EXTRA_COST - META_OLD_COST)
    row["interest"] += extra
    tax = max(0, row["oi"] - row["interest"]) * meta.TAX
    row["net"] += row["tax"] - tax - extra
    row["tax"] = tax


def meta_rows(name, penalty=0.0, cut=1.0, rl_loss=None, rebound=None):
    """The r2 schedule and funding with the shared margin rule in place of cost points.

    The other arguments are tests: a legal penalty paid in 2028, the share of the margin kept,
    a Reality Labs loss a year, and total ad growth in 2030 and 2031.
    """
    old, bear = name == "Old Bear", name == "Bear"
    spend = META_OLD_SPEND if old else BEAR_SPEND["META"] if bear else meta_r2.PLAN[name]
    assets, orders = meta_r2.schedule(
        spend, meta.STOCK_MIX, meta_r2.Economics(), fixed_budget=bear
    )
    start = meta.anchor()
    # Here, not in anchor(): the December 22 scripts reproduce their own dated reports.
    start["adjustment"] += META_LEFT_OUT
    rows = [meta.finish(start)]
    average = EVIDENCE["Meta apps"][0]
    new = {"Base": halfway("Meta apps"), "Bull": META_BULL_MARGIN}
    growth = meta_growth(rebound) if bear else meta.CASES["Bear" if old else name]
    for i, order in enumerate(orders[:5]):
        row = meta.operations(rows[-1], growth, i, start, 0)
        if name == "Bull":
            row["sales"] += META_AI_SALES[i]
        if old:
            apps = row["sales"] * average * OLD_CUT
        elif bear:
            apps = row["sales"] * average * cut * (1 - squeeze(SQUEEZE["META"])[i])
        else:
            apps = start["sales"] * average + (row["sales"] - start["sales"]) * new[name]
        row["rl"] = META_RL_LOSS[name][i] if rl_loss is None else rl_loss
        row["ex_da"] = row["sales"] - apps + row["rl"]
        row.update(meta.depreciation(assets, 2027 + i))
        row.update(order)
        row.update(meta.earnings(rows[-1], row, i, 0.0655 + (EXTRA_COST if bear else 0)))
        if bear:
            reprice_notes(row, i)
        row.update(meta.funding(rows[-1], row, i))
        if i == 1:
            due = META_PENALTY if old else penalty
            paid = min(due, row["cash"] - meta.FLOOR)
            row["cash"] -= paid
            row["debt"] += due - paid
        rows.append(meta.finish(row))
    return rows


def summary(ticker, name):
    """One comparable record. MSFT is FY27 to FY32; the others are 2026 to 2031."""
    if ticker == "MSFT":
        rows = msft_rows(name)
        a, b, c = rows[2027], rows[2032], rows[2031]
        years = [rows[y] for y in range(2028, 2033)]
        cash = [r["oi"] + r["dep"] + r["amort"] for r in (a, b)]
        return dict(eps=msft.cy31(rows), sales=(a["rev"], b["rev"]), cash=cash,
                    oi=(a["oi"], b["oi"]), tax=b["tax"], spend=[r["capex"] for r in years],
                    da=[r["dep"] for r in years], growth=b["owner_eps"] / c["owner_eps"] - 1,
                    convert=b["fcf_sbc"] / b["owner_ni"], debt=b["debt_end"])
    if ticker == "META":
        rows = meta_rows(name)
        a, b, c, years = rows[0], rows[5], rows[4], rows[1:]
        oi = a["oi"] + 13.47  # identified 2026 charges
        return dict(eps=b["owner"], sales=(a["sales"], b["sales"]),
                    cash=(oi + a["da"], b["oi"] + b["da"]), oi=(oi, b["oi"]), tax=meta.TAX,
                    spend=[r["spend"] for r in years], da=[r["da"] for r in years],
                    growth=b["owner"] / c["owner"] - 1, convert=b["after_sbc"] / b["net"],
                    debt=b["debt"])
    engine, cases = (googl, GOOGL_CASES) if ticker == "GOOGL" else (amzn, AMZN_CASES)
    rows = engine.simulate(OLD[ticker] if name == "Old Bear" else cases[name])
    b, years = rows[2031], list(rows.values())
    sales = (amzn.SALES if ticker == "AMZN"
             else sum(googl.SERVICES.values()) + googl.CLOUD + googl.OTHER_BETS)
    return dict(eps=b["owner"], sales=(sales, b["sales"]),
                cash=(engine.FY26_OI + engine.FY26_DA, b["ebitda"]),
                oi=(engine.FY26_OI, b["oi"]), tax=engine.TAX,
                spend=[r["spend"] for r in years], da=[r["da"] for r in years],
                growth=b["owner"] / rows[2030]["owner"] - 1,
                convert=b["fcf_sbc"] / b["net"], debt=b["debt"])


# What the four spent together under the December 23 Bears: halved by 2031. The chip companies'
# own "Old Bear" stress tests keep this path, so the new Bear above does not move them.
OLD_BEAR_SPENDING = [sum(year) for year in zip(
    *(summary(ticker, "Old Bear")["spend"] for ticker in EXIT), strict=True)]


def annual_return(ticker, eps, multiple, price=None):
    """At the December 21 close, or at another price."""
    price = price or CLOSES[ticker][0]
    if ticker == "MSFT":
        return msft.irr(price, eps, multiple)
    if ticker == "META":
        return meta.irr(multiple * eps, price)
    return (googl if ticker == "GOOGL" else amzn).irr(eps, multiple, price)


def stresses(ticker):
    """2031 EPS with one more problem on top of Bear; none of these is a case."""
    lasting = "Margins stay 5% lower for good"
    yield "Old Bear (December 23)", summary(ticker, "Old Bear")["eps"]
    if ticker == "MSFT":
        yield "Half of OpenAI's business leaves", msft.cy31(msft_rows("Bear", openai_loss=20.0))
        yield lasting, msft.cy31(msft_rows("Bear", cut=OLD_CUT))
    elif ticker == "GOOGL":
        bear = GOOGL_CASES["Bear"]
        for label, case in (
            ("AI answers take searches", replace(bear, search=path(6, 5, "Google ads"))),
            ("Chip system sales stop growing", replace(bear, tpu=googl.CASES["Bear"].tpu)),
            (lasting, replace(bear, margin=tuple(
                m - 100 * (1 - OLD_CUT) * googl.cash_margin() for m in bear.margin))),
        ):
            yield label, googl.simulate(case)[2031]["owner"]
    elif ticker == "AMZN":
        bear = AMZN_CASES["Bear"]
        for label, case in (
            ("Half of the AI labs' new orders fail", replace(bear, aws_loss=11.0)),
            (lasting, replace(bear, cost=OLD_CUT)),
        ):
            yield label, amzn.simulate(case)[2031]["owner"]
    else:
        yield "New Mexico penalty, $25B", meta_rows("Bear", penalty=META_PENALTY)[-1]["owner"]
        yield "Ads rebound 16.1% and 21.7%, as filed", meta_rows(
            "Bear", rebound=META_AD_REBOUND)[-1]["owner"]
        yield lasting, meta_rows("Bear", cut=OLD_CUT)[-1]["owner"]


def show(ticker, label, eps, multiple):
    rates = " / ".join(f"{annual_return(ticker, eps, multiple, p):.1%}" for p in CLOSES[ticker])
    print(f"| {ticker} | {label} | {multiple}x | {eps:.2f} | {rates} |")


def main():
    print("| | | 2031 EPS | 20x | 22x | 25x | Spending | Margin on new sales | "
          "Operating margin | Return on new investment | 2031 EPS growth | FCF / earnings | "
          "Debt |\n|---|---|" + "---:|" * 11)
    for ticker in ("MSFT", "GOOGL", "AMZN", "META"):
        for name in NAMES:
            r = summary(ticker, name)
            invested = sum(r["spend"]) - sum(r["da"])
            gain = (r["oi"][1] - r["oi"][0]) * (1 - r["tax"])
            new = (r["cash"][1] - r["cash"][0]) / (r["sales"][1] - r["sales"][0])
            returns = " | ".join(f"{annual_return(ticker, r['eps'], m):.1%}"
                                 for m in (20, 22, 25))
            print(f"| {ticker} | {name} | {r['eps']:.2f} | {returns} | {sum(r['spend']):,.0f} | "
                  f"{new:.0%} | {r['oi'][1] / r['sales'][1]:.1%} | {gain / invested:.1%} | "
                  f"{r['growth']:.1%} | {r['convert']:.0%} | {r['debt']:.0f} |")
    print("\nAt the December 21 and 22 closes, own exits\n")
    for ticker, exits in EXIT.items():
        for name in NAMES:
            show(ticker, name, summary(ticker, name)["eps"], exits[name])
    print("\nStress tests on top of Bear, at 20x\n")
    for ticker in EXIT:
        for label, eps in stresses(ticker):
            show(ticker, label, eps, EXIT[ticker]["Bear"])
    print("\nBase with Reality Labs still losing $18.5B a year\n")
    show("META", "Base", meta_rows("Base", rl_loss=18.5)[-1]["owner"], EXIT["META"]["Base"])
    print("\nThe four's spending in Bear:", [round(x, 1) for x in map(sum, zip(
        *BEAR_SPEND.values(), strict=True))])
    print("In the December 23 Bears:", [round(x, 1) for x in OLD_BEAR_SPENDING])


if __name__ == "__main__":
    main()
