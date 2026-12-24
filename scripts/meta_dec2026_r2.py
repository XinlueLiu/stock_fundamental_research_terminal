"""Offline META scenario revision. Run with uv run python scripts/meta_dec2026_r2.py."""

import json
from dataclasses import dataclass, replace
from pathlib import Path

import meta_dec2026 as old

PLAN = json.loads(Path(__file__).with_suffix(".yaml").read_text())


@dataclass(frozen=True)
class Economics:
    life: float = 5.5
    reuse: float = 0
    unit_cost: float = 1
    utilization_gain: float = 0
    rent: bool = False
    product: float = 0
    recovery: float = 0

    def refresh(self, retired):
        return retired * (1 - self.reuse) * self.unit_cost / (1 + self.utilization_gain)


def allocate(assets, year, budget, mix, econ):
    # Order a year before the service window. Protect the long build, not the mix.
    due = sum(v.cost for v in assets if v.kind in ("server", "legacy_server")
              and year + 1 <= v.start + v.life < year + 2)
    server = (budget - old.LEASE) * mix
    refresh = econ.refresh(due)
    top = max(refresh - server, 0)
    expansion = max(server - refresh, 0)
    swap = expansion * PLAN["rent_fraction"] if econ.rent and year == 2027 else 0
    return dict(due=due, server_plan=server, refresh=refresh, top=top, swap=swap,
                expansion=expansion - swap, long_build=budget - old.LEASE - server,
                spend=budget + top - swap)


def schedule(path, mix, econ, *, fixed_budget=False):
    # Extend flat budgets for two refresh tests only, not earnings extrapolation.
    assets = list(old.vintages([*path, path[-1], path[-1]], econ.life, mix, 0))
    orders = []
    for i, cohort in enumerate(assets):
        if cohort.kind != "server" or cohort.start < 2028:
            continue
        year = cohort.start - 1
        order = allocate(assets, year, path[min(year - 2027, 4)], mix, econ)
        if fixed_budget and order["top"]:
            # Pay for replacement servers out of the same year's long-lived build.
            long_build = order["long_build"] - order["top"]
            if long_build < 0:
                raise ValueError(f"{year}: spending cannot cover server replacements")
            order["long_build"] = long_build
            order["spend"] -= order["top"]
            assets[i + 1] = replace(assets[i + 1], cost=long_build)
        assets[i] = replace(cohort, cost=order["refresh"] + order["expansion"])
        order["commissioned"] = sum(v.cost for v in assets if v.kind in ("server", "long")
                                    and v.start == year)
        orders.append(order)
    return assets, orders


def simulate(case, mix, econ=Economics(), path=None):
    assets, orders = schedule(PLAN[case] if path is None else path, mix, econ)
    rows = [old.finish(old.anchor())]
    for i, order in enumerate(orders[:5]):
        # Service starts with the displaced cohort. Optional profit is exit-only.
        rent = orders[0]["swap"] * PLAN["rent_rate"] if i else 0
        extra = rent - (econ.product + econ.recovery if i == 4 else 0)
        row = old.operations(rows[-1], old.CASES[case], i, rows[0], extra)
        row["rl"] -= econ.recovery if i == 4 else 0
        row.update(old.depreciation(assets, 2027 + i))
        row.update(order, rent=rent)
        row.update(old.earnings(rows[-1], row, i, .0655))
        row.update(old.funding(rows[-1], row, i))
        rows.append(old.finish(row))
    return rows


def productivity(rows, i):
    # Match first service to the order year; don't assign FY26 shocks to new assets.
    prev, now = rows[i - 1:i + 1]
    capital = now["commissioned"]
    nopat = (now["oi"] - prev["oi"]) * (1 - old.TAX)
    cash = nopat + now["da"] - prev["da"]
    return [capital, (now["sales"] - prev["sales"]) / capital, nopat,
            100 * nopat / capital, cash, capital / cash if cash > 0 else "—"]


def annual():
    for case in old.CASES:
        rows = simulate(case, old.STOCK_MIX)
        yield f"**{case}**"
        yield ""
        fields = ["sales", "spend", "refresh", "expansion", "long_build", "top", "da",
                  "margin", "oi", "interest", "tax", "shares", "owner", "cfo", "fcf",
                  "after_sbc", "withheld", "dividends", "preferred_cash", "equity",
                  "roll", "draw", "cash", "debt"]
        records = [[k, *(r[k] for r in rows[1:])] for k in fields]
        records.insert(2, ["spend/sales %", *(100 * r["spend"] / r["sales"] for r in rows[1:])])
        labels = ["commissioned", "Δsales/$", "ΔNOPAT", "return %", "Δcash", "years"]
        data = [productivity(rows, i) for i in range(2, 6)]
        records.extend([label, "—", *col] for label, col in zip(labels, zip(*data, strict=True),
                                                                strict=True))
        yield from old.table(["FY", *map(str, range(2027, 2032))], records)
        yield ""


def coverage():
    for label, mix in old.MIXES.items():
        for case in old.CASES:
            _, orders = schedule(PLAN[case], mix, Economics())
            yield [label, case, *[x[k] for x in orders[4:] for k in ("server_plan", "due", "top")]]


def recovery_factor(life, rate):
    # Full year-end receipts plus a prorated last receipt, no residual value.
    years = range(1, int(life) + 2)
    return 1 / sum(min(1, life + 1 - y) / (1 + rate)**y for y in years)


def breakeven():
    for case, life in [("Bear", 5.5), ("Base", 5.5), ("Base", 5), ("Bull", 5.5)]:
        rows = simulate(case, old.STOCK_MIX, Economics(life=life))
        capital, _, _, _, cash, _ = productivity(rows, 5)
        long = rows[3]["long_build"]
        required = []
        for rate in (0, .15):
            # Long assets wait a second year from cash outlay to first receipt.
            required.append((capital - long) * recovery_factor(life, rate)
                            + long * (1 + rate) * recovery_factor(27.5, rate))
        yield [case, life, capital, cash, *required, cash - required[1]]


def stresses():
    for label, case, econ, path in [
        ("Uncut", "Bear", Economics(), PLAN["Bull"]),
        ("Base", "Base", Economics(), None),
        ("5y", "Base", Economics(life=5), None),
        ("Reuse 20%", "Base", Economics(reuse=.2), None),
        ("Cost −20%", "Base", Economics(unit_cost=.8), None),
        ("Util +20%", "Base", Economics(utilization_gain=.2), None),
        ("Service", "Base", Economics(rent=True), None),
        ("RL", "Base", Economics(recovery=PLAN["rl_recovery"]), None),
        ("Other", "Bull", Economics(product=PLAN["product_profit"]), None),
    ]:
        rows = simulate(case, old.STOCK_MIX, econ, path)
        end = rows[-1]
        yield [label, sum(r["spend"] for r in rows[1:]), end["refresh"], end["top"],
               end["da"], end["net_debt"], end["after_sbc"], end["owner"],
               *productivity(rows, 5)[3:]]


def gate(rows, price):
    pe, peg, passed = old.gate(rows, price)
    ratio = "—" if peg is None else f"{peg:.2f}"
    return f"{pe:.2f}/{ratio}/{'Y' if passed else 'N'}"


def comparison():
    for label, mix in old.MIXES.items():
        for case in old.CASES:
            rows = simulate(case, mix)
            prior = old.forecast(case, mix=mix)[-1]
            end = rows[-1]
            value = end["owner"] * 22
            yield [label, case, prior["owner"], end["da"] - prior["da"],
                   end["interest"] - prior["interest"], end["owner"],
                   100 * old.irr(value, old.TERMINAL_CLOSE), old.pv(value),
                   gate(rows, old.TERMINAL_CLOSE), gate(rows, old.pv(value))]


def framework():
    for label, mix in old.MIXES.items():
        for case in old.CASES:
            rows = simulate(case, mix)
            cap = old.ceiling(rows)
            value = old.terminal(rows[-1], cap)
            yield [label, case, rows[1]["owner"], cap, 100 * old.irr(value), old.pv(value),
                   gate(rows, old.QUOTE), gate(rows, old.pv(value))]


def tables():
    yield from annual()
    for headers, records in [
        ("Mix Case B31 D31 +31 B32 D32 +32 B33 D33 +33", coverage()),
        ("Case Life Capital Δcash At0% At15% Surplus15", breakeven()),
        ("Test Σspend Refresh Top DA ND FCF−SBC EPS Return% Δcash Years", stresses()),
        ("Mix Case OldEPS ΔDA ΔInt EPS IRR22% PV22 Gate@close Gate@PV", comparison()),
        ("Mix Case EPS27 Cap IRR% PV Gate@close Gate@PV", framework()),
    ]:
        yield from old.table(headers.split(), records)
        yield ""


if __name__ == "__main__":
    print("\n".join(tables()))
