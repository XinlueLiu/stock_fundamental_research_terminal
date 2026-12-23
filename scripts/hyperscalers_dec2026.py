"""Shared Bear, Base and Bull for MSFT, GOOGL, AMZN and META, December 23, 2026.

Run uv run python scripts/hyperscalers_dec2026.py. US$ billions and US$ per share.
Every case uses the same rules; sources, labels and reasoning are in
companies/phase_research/Group-1-Hyperscalers/Hyperscalers-Shared-Cases-Dec23-2026.md.
The company engines are the Dec 22 and 23 models. No live price or portfolio reads.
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
BEAR_CUT = 0.95  # every business keeps 5% less of each sale before depreciation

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
META_RL_LOSS = {"Bear": (15,) * 5, "Base": (15,) * 5, "Bull": (15, 13, 11, 9, 8)}
META_PENALTY = 25.0  # New Mexico, under appeal; paid in 2028 in Bear only
META_SPEND = {"Bear": (230, 230, 184, 147.2, 117.8)}


# The Dec 15 cases also moved asset lives, mix and tax. No rival's cases do, so all use Base's.
MSFT_SHARED = dict(short_life=6, short_share=0.70, tax=0.20)


def msft_case(name):
    if name == "Bear":
        # Half of OpenAI's $40B yearly run rate leaves; Azure then fades like its rivals.
        return msft.run_case("bear", azure_loss=20.0, bear_margin=BEAR_CUT, overrides=dict(
            MSFT_SHARED, azure_g=[0.22, 0.15, 0.10, 0.07, 0.06],
            capex=[205, 180, 144, 115, 92]))
    line = halfway("MSFT") if name == "Base" else recent("MSFT")
    return msft.run_case(name.lower(), new_margin=line, overrides=MSFT_SHARED)


def msft_rows(name):
    return msft_case(name).rows


GOOGL_CASES = {
    "Bear": replace(googl.CASES["Bear"], spend=(300, 300, 240, 192, 153.6),
                    margin=(-100 * (1 - BEAR_CUT) * googl.cash_margin(),) * 5),
    "Base": replace(googl.CASES["Base"], new_margin=halfway("GOOGL")),
    "Bull": replace(googl.CASES["Bull"], new_margin=recent("GOOGL")),
}
AMZN_CASES = {
    # Half of the $22.5B a year that OpenAI and Anthropic added to backlog never arrives.
    "Bear": replace(amzn.CASES["Bear"], spend=(300, 300, 240, 192, 153.6), aws_loss=11.0),
    "Base": replace(amzn.CASES["Base"], aws_new=halfway("AWS"),
                    stores_new=halfway("Amazon stores")),
    "Bull": replace(amzn.CASES["Bull"], aws_step=0, stores_step=0, aws_new=recent("AWS"),
                    stores_new=recent("Amazon stores"), robots=1.0),
}


def meta_rows(name):
    """The r2 schedule and funding with the shared margin rule in place of cost points."""
    path = META_SPEND.get(name, meta_r2.PLAN[name])
    assets, orders = meta_r2.schedule(path, meta.STOCK_MIX, meta_r2.Economics())
    rows = [meta.finish(meta.anchor())]
    start = rows[0]
    average = EVIDENCE["Meta apps"][0]
    new = {"Base": halfway("Meta apps"), "Bull": META_BULL_MARGIN}
    for i, order in enumerate(orders[:5]):
        row = meta.operations(rows[-1], meta.CASES[name], i, start, 0)
        if name == "Bull":
            row["sales"] += META_AI_SALES[i]
        apps = row["sales"] * average * BEAR_CUT if name == "Bear" else (
            start["sales"] * average + (row["sales"] - start["sales"]) * new[name])
        row["rl"] = META_RL_LOSS[name][i]
        row["ex_da"] = row["sales"] - apps + row["rl"]
        row.update(meta.depreciation(assets, 2027 + i))
        row.update(order)
        row.update(meta.earnings(rows[-1], row, i, 0.0655))
        row.update(meta.funding(rows[-1], row, i))
        if name == "Bear" and i == 1:
            paid = min(META_PENALTY, row["cash"] - meta.FLOOR)
            row["cash"] -= paid
            row["debt"] += META_PENALTY - paid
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
    rows = engine.simulate(cases[name])
    b, years = rows[2031], list(rows.values())
    sales = (amzn.SALES if ticker == "AMZN"
             else sum(googl.SERVICES.values()) + googl.CLOUD + googl.OTHER_BETS)
    return dict(eps=b["owner"], sales=(sales, b["sales"]),
                cash=(engine.FY26_OI + engine.FY26_DA, b["ebitda"]),
                oi=(engine.FY26_OI, b["oi"]), tax=engine.TAX,
                spend=[r["spend"] for r in years], da=[r["da"] for r in years],
                growth=b["owner"] / rows[2030]["owner"] - 1,
                convert=b["fcf_sbc"] / b["net"], debt=b["debt"])


def annual_return(ticker, eps, multiple):
    if ticker == "MSFT":
        return msft.irr(msft.PRIMARY_PRICE, eps, multiple)
    if ticker == "META":
        return meta.irr(multiple * eps, meta.TERMINAL_CLOSE)
    return (googl if ticker == "GOOGL" else amzn).irr(eps, multiple)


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


if __name__ == "__main__":
    main()
