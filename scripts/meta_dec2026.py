"""META research only. Run `uv run python scripts/meta_dec2026.py` for Markdown.

USD billions, billion diluted shares, pre-Class-C. Sources and conventions:
META-Phases-1-4-Dec22-2026.md. No live company, price or portfolio reads.
"""

import json
from dataclasses import dataclass
from pathlib import Path
from statistics import median

# JSON subset of YAML so the research file is portable without a parser dependency.
INPUT = json.loads(Path(__file__).with_suffix(".yaml").read_text())
CASES = INPUT["cases"]
FX = 1.12  # Nov 6 euro prospectus translation
NEW_FACE = 15 + 9 * FX
NEW_CASH = 14.9 + 8.96 * FX
COUPON = (3.25 * 5.85 + 3.25 * 6.25 + 4 * 6.55 + 1.75 * 7.35 + 2.75 * 7.5
          + FX * (1.75 * 4.3 + 1.25 * 4.65 + 4.9 + 1.75 * 5.4 + 1.75 * 6.05 + 1.5 * 6.4)) / 100
PREF = 14.375 * .065
FORWARD = .046 * 622.91875
CONVERSION = .014375 * 1.6
NET_ISSUE = (.047 - .021) * 4 / 3
DPS = .525 * 4
TAX = .16
FLOOR = 11.222  # one Q3 cash balance, not a covenant
MATURITY = (2.75, 1.5, 1, 5, 3 + 3.25 + 1.75 * FX)
LEASE = .964 * 4
# Neither gross balance movements nor installed stock identify the purchase mix.
HIGH_MIX = (133.626 - 98.040) / (133.626 - 98.040 + 68.223 - 55.568)
STOCK_MIX = 133.626 / (133.626 + 68.223)
MIXES = {"Prior": .45, "Stock": STOCK_MIX, "High": HIGH_MIX}
AMORT = (1.162, .771, .039, .027, 0)  # FY25 K, thereafter timing unknown
Q4_SPEND = 140 - 83.055 - 2.769


def spending(name, start):
    if name == "Stress":
        return [250 + 25 * i for i in range(5)]
    if name == "Bear":
        return [start + delta for delta in INPUT["bear_increments"]]
    decline = INPUT[f"{name.lower()}_decline"]
    return [start * (1 - decline) ** max(0, i - (name == "Base")) for i in range(5)]


@dataclass(frozen=True)
class Vintage:
    kind: str
    cost: float
    start: float
    life: float

    def charge(self, year):
        overlap = min(year + 1, self.start + self.life) - max(year, self.start)
        return self.cost * max(0, overlap) / self.life


def opening():
    # No class-level accumulated depreciation: spread it over depreciable gross.
    gross = 326.489 - 89.499 - 3.764
    remaining = 1 - 73.267 / gross
    server_run = 5.34 * 4
    other_run = (6.81 - 5.34) * 4
    # Two equal legacy server cohorts preserve Q3 run rate AND opening net book.
    years = 133.626 * remaining / server_run
    for left in (2 * years - 5.5, 5.5):
        yield Vintage("legacy_server", server_run * 5.5 / 2, 2026.75 + left - 5.5, 5.5)
    yield Vintage("legacy_other", (gross - 133.626) * remaining, 2026.75,
                  (gross - 133.626) * remaining / other_run)


def vintages(path, life, mix, lag):
    yield from opening()
    # CIP already on balance sheet. Q4 and later purchases are incremental only.
    # Both September CIP and Q4 purchases first commission in 2027.
    for year, purchases in enumerate([89.499 + Q4_SPEND - .964, *[x - LEASE for x in path]], 2026):
        start = year + 1 + lag
        yield Vintage("server", purchases * mix, start, life)
        yield Vintage("long", purchases * (1 - mix), start + 1, 27.5)
        # Separate steady-state ROU additions proxy; principal itself is not PP&E.
        yield Vintage("rou", .964 if year == 2026 else LEASE, year + 1, 15.1)


def depreciation(assets, year):
    charges = {kind: sum(v.charge(year) for v in assets if v.kind == kind)
               for kind in ("legacy_server", "legacy_other", "server", "long", "rou")}
    charges["legacy"] = charges.pop("legacy_server") + charges.pop("legacy_other")
    # New server budget in this year commissions next year; compare like timing.
    due = sum(v.cost for v in assets if v.kind in ("server", "legacy_server")
              and year + 1 <= v.start + v.life < year + 2)
    return dict(**charges, amort=AMORT[year - 2027], due=due,
                da=sum(charges.values()) + AMORT[year - 2027])


def anchor():
    # Nine months filed plus Q4 guidance midpoints. No consensus EPS plug.
    sales = 181.712 + 74.5
    q4_interest = .977 + COUPON * 2 / 12 - .934
    q4_net = (74.5 - (177 - 127.077) - q4_interest) * (1 - TAX)
    diluted = (2.568 * 3 + 2.573 + NET_ISSUE / 8) / 4
    net = 52.481 + q4_net
    correction = -8.03 + 3.57 * 2.573
    cfo = 96.873 + q4_net + 7.154 + 7.363
    # Use only the forecast quarter on top of actual September liquidity.
    cash = 82.449 + cfo - 96.873 - Q4_SPEND + NEW_CASH + 14.3 - 1.361 - 4.064
    return dict(sales=sales, ads=sales - 2.987 - 1.097 - 1.276 - .955, rl=18.5,
                da=19.509 + 7.154, sbc=21.053 + 7.363, oi=sales - 177,
                interest=2.322 - 2.538 + q4_interest, other=-1.126 - (2.538 - 2.322),
                tax=1.028 + q4_net * TAX / (1 - TAX),
                net=net, pref=PREF * 2 / 12, shares=diluted, adjustment=correction,
                cfo=cfo, spend=140, withheld=12.768 + 4.064, dividends=4.06 + 1.361,
                cash=cash, debt=84 + NEW_FACE, draw=25 + NEW_FACE, equity=14.3)


def operations(prev, case, i, costs, extra):
    volume, price = case["volume"][i], case["yield"][i]
    ads = prev["ads"] * (1 + volume / 100) * (1 + price / 100)
    sales = ads + costs["sales"] - costs["ads"]
    # Cost pool excludes RL, non-cash D&A and the identified Q2/Q3 shocks.
    ratio = (costs["ex_da"] - costs["rl"] - 13.47) / costs["sales"]
    ex_da = sales * (ratio + case["cost_points"] / 100) + 15 + extra
    return dict(ads=ads, sales=sales, ex_da=ex_da, rl=15, volume=volume, price=price,
                sbc=costs["sbc"] * sales / costs["sales"])


def earnings(prev, row, i, rate):
    # Refinance scheduled notes at par; fund incremental shortfalls at year end.
    new = prev["debt"] - 84 - NEW_FACE
    interest = .977 * 4 + COUPON + rate * new - prev["cash"] * (.934 * 4 / 82.449)
    oi = row["sales"] - row["ex_da"] - row["da"]
    tax = max(0, oi - interest) * TAX
    shares = 2.556 + .021 + NET_ISSUE * (.75 + i)
    shares += .046 * (1 / 8 if i == 0 else 1)
    shares += CONVERSION * (0, 0, 4.5 / 12, 1, 1)[i]
    return dict(oi=oi, interest=interest, other=0, tax=tax, net=oi - interest - tax, shares=shares,
                pref=PREF * (1, 1, 7.5 / 12, 0, 0)[i], adjustment=0)


def funding(prev, row, i):
    legal = 12.7 / 10
    cfo = row["net"] + row["sbc"] + row["da"] - legal
    fcf = cfo - row["spend"]
    withheld = row["sbc"] * 12.768 / 21.053
    equity = FORWARD if i == 0 else 0
    dividends = DPS * row["shares"]
    preferred_cash = PREF * (14 / 12, 1, 7.5 / 12, 0, 0)[i]
    before = prev["cash"] + fcf + equity - withheld - dividends - preferred_cash
    draw = max(0, FLOOR - before)
    return dict(cfo=cfo, withheld=withheld, equity=equity, dividends=dividends, legal=legal,
                preferred_cash=preferred_cash, cash=before + draw, debt=prev["debt"] + draw,
                draw=draw, roll=MATURITY[i])


def finish(row):
    row["gaap"] = (row["net"] - row["pref"]) / row["shares"]
    row["owner"] = row["gaap"] + row["adjustment"] / row["shares"]
    row["margin"] = 100 * row["oi"] / row["sales"]
    row["fcf"] = row["cfo"] - row["spend"]
    row["net_debt"] = row["debt"] - row["cash"]
    row["ex_da"] = row["sales"] - row["oi"] - row["da"]
    row["cash_cost"] = row["ex_da"] - row["sbc"]
    row["foa"] = row["oi"] + row["rl"]
    row["after_sbc"] = row["fcf"] - row["sbc"]
    return row


def forecast(case="Base", capex=None, start=INPUT["reference"], life=5.5, mix=HIGH_MIX,
             lag=0, rate=.0655, extra=0):
    path = spending(capex or case, start)
    assets = list(vintages(path, life, mix, lag))
    rows = [finish(anchor())]
    for i, spend in enumerate(path):
        row = operations(rows[-1], CASES[case], i, rows[0], extra)
        row.update(depreciation(assets, 2027 + i))
        row.update(spend=spend, budget=(spend - LEASE) * mix)
        row.update(earnings(rows[-1], row, i, rate))
        row.update(funding(rows[-1], row, i))
        finish(row)
        row["growth"] = 100 * (row["owner"] / rows[-1]["owner"] - 1)
        rows.append(row)
    return rows


# Phase 3 only. Ten year-end closes / same-year terminal clean quarterly EPS sums.
HISTORY = (32.981, 28.659, 17.316, 23.978, 27.087, 24.386, 12.111, 22.073, 24.518, 22.225)
QUOTE = 712.46
TERMINAL_CLOSE = 722.49  # Dec 21 comparison only, not the frozen framework snapshot
STAKES = 32.624


def pv(exit_value, rate=.15):
    return sum(DPS / (1 + rate) ** t for t in range(1, 6)) + exit_value / (1 + rate) ** 5


def irr(exit_value, price=QUOTE):
    if exit_value < 0 or price <= 0:
        raise ValueError("IRR needs nonnegative terminal equity and a positive price")
    lo, hi = -.999, 1
    while pv(exit_value, hi) > price:
        hi *= 2
    for _ in range(70):
        mid = (lo + hi) / 2
        if pv(exit_value, mid) > price:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def ceiling(rows):
    return min(median(HISTORY), 25, QUOTE / rows[1]["owner"], 20)


def terminal(row, multiple):
    return row["owner"] * multiple + STAKES / row["shares"]


def gate(rows, price):
    base = rows[1]["owner"]
    growth = 100 * ((rows[-1]["owner"] / base) ** .25 - 1)
    pe = price / base
    peg = pe / min(20, growth) if growth > 0 else None
    return pe, peg, peg is not None and pe <= 25 and peg <= 2


def grid(rows):
    for growth in (0, .10, .20):
        eps = rows[1]["owner"] * (1 + growth) ** 4
        values = [terminal({**rows[-1], "owner": eps}, m) for m in (18, 20, 22)]
        yield [f"{growth:.0%}", *(f"{irr(v):.2%} / {pv(v):.2f}" for v in values)]


def table(headers, records):
    yield "| " + " | ".join(headers) + " |"
    yield "|" + "---|" * len(headers)
    for record in records:
        yield "| " + " | ".join(f"{x:.2f}" if isinstance(x, float) else str(x)
                                for x in record) + " |"


def annual():
    for name in CASES:
        rows = forecast(name)
        yield f"#### {name}"
        yield ""
        fields = [
            "volume", "price", "ads", "sales", "rl", "foa", "cash_cost", "sbc", "da",
            "oi", "margin", "interest", "other", "tax", "net", "pref", "shares", "gaap",
            "adjustment", "owner", "growth", "legacy", "server", "long", "rou", "amort",
            "budget", "due", "legal", "cfo", "spend", "fcf", "after_sbc", "withheld",
            "dividends", "preferred_cash", "equity", "roll", "draw", "cash", "debt", "net_debt",
        ]
        yield from table([name, *map(str, range(2026, 2032))],
                         ([k, *(r.get(k, "—") for r in rows)] for k in fields))
        yield ""


def comparison():
    for name in CASES:
        rows = forecast(name)
        end = rows[-1]
        cap = ceiling(rows)
        values = [terminal(end, m) for m in (18, 20, 22, 25, cap)]
        yield [name, end["owner"], 100 * ((end["owner"] / rows[1]["owner"]) ** .25 - 1),
               *[100 * irr(v) for v in values[:4]], pv(values[2]), cap,
               100 * irr(values[-1]), pv(values[-1])]


def sensitivities():
    for label, kwargs in [
        ("High only", dict(capex="Bear")), ("Base", {}), ("Cuts only", dict(capex="Bull")),
        ("Q4 low ×4", dict(start=(135 - 85.824) * 4)),
        ("Q4 high ×4", dict(start=(145 - 85.824) * 4)),
        ("5y", dict(life=5)), ("+1y", dict(lag=1)), ("+100bp", dict(rate=.0755)),
        ("Rent", dict(extra=355.73 / 30)), ("Stock mix", dict(mix=STOCK_MIX)),
    ]:
        rows = forecast(**kwargs)
        end = rows[-1]
        yield [label, rows[1]["spend"], sum(r["spend"] for r in rows[1:]), end["da"],
               end["interest"], end["net_debt"], end["fcf"], end["owner"],
               100 * irr(terminal(end, 22)), pv(terminal(end, 22))]


def valuation():
    yield from table(["Case", "EPS", "CAGR%", "18×", "20×", "22×", "25×", "PV22", "Cap",
                      "IRR%", "PVcap"], comparison())
    yield ""
    yield from table(["Base-ops", "FY27", "Σspend", "DA", "Int", "ND", "FCF", "EPS",
                      "IRR22%", "PV22"], sensitivities())
    yield ""
    yield from table(["FY27–31 CAGR", "18×", "20×", "22×"], grid(forecast()))


def terminal_cases(fixed_operations):
    for label, mix in MIXES.items():
        for case in CASES:
            ops = "Base" if fixed_operations else case
            end = forecast(ops, capex=case, mix=mix)[-1]
            # Match terminal conventions: no stake value, same common distributions.
            rate = irr(22 * end["owner"], TERMINAL_CLOSE)
            yield [label, case, end["da"], end["owner"], 100 * rate, end["budget"],
                   end["due"], end["budget"] - end["due"]]


def terminal_tables():
    for fixed, title in [(False, "Correlated cases"), (True, "Base operations, spend only")]:
        yield f"#### {title} — Dec 21, 22× without stakes"
        yield ""
        yield from table(["Mix", "Spend", "D&A", "EPS", "IRR %", "Budget", "Due", "Surplus"],
                         terminal_cases(fixed))
        yield ""


if __name__ == "__main__":
    print("\n".join([*annual(), *terminal_tables(), *valuation()]))
