"""Offline MSFT December 2026 research model (FY27-FY32, fiscal years end June 30).

Reuses the December 15 driver model (msft_engine_dec2026.py) through a fresh import for
each run, adds the short-equipment fleet/capacity module, the revised margin cases, the
FY27+ long-lived useful-life sensitivity and the Phase 3 return tables. Standard library
only. Run from the repo root: uv run python scripts/msft_dec2026.py
"""

from __future__ import annotations

import importlib.util
import sys
from dataclasses import dataclass
from pathlib import Path

if __package__:
    from scripts.msft_fleet import FleetYear, fleet, retiring
else:  # direct script execution puts scripts/ on sys.path
    from msft_fleet import FleetYear, fleet, retiring

ENGINE = Path(__file__).with_name("msft_engine_dec2026.py")

YEARS = tuple(range(2027, 2033))
FLEET_YEARS = tuple(range(27, 33))
MULTIPLES = (20.0, 22.0, 22.8, 25.0)
# Dec 21 / Dec 18 Tiingo snapshots and Dec 18 DGS10. Dated links and
# filing references: MSFT-Phases-1-4-Dec22-2026.md, Sources and reproduction.
PRIMARY_PRICE = 458.76
COMPARISON_PRICE = 452.15
TREASURY = 0.0498
DPS = 3.92
TTM_OWNER = 18.513445
SHARES_OUT = 7.426194552
BUYBACK_PRICE = 422.28
OLD_CY31 = 31.33
TTM_FCF_SBC = 47.401
OLD_LIFE_L = 15
NEW_LIFE_L = 25
OLD_LAG_L = 6
FLEET_LIFE = 22


@dataclass(frozen=True)
class CaseResult:
    case: str
    rows: dict[int, dict]
    fleet: dict[int, FleetYear]
    purchases: list[float]
    demand: dict[int, float]
    scenario: dict


def load_old():
    """A fresh isolated module instance: no state crosses runs."""
    spec = importlib.util.spec_from_file_location("msft_engine_dec2026", ENGINE)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {ENGINE}")
    module = importlib.util.module_from_spec(spec)
    # The public research tree is scanned as text; never leave bytecode there.
    previous = sys.dont_write_bytecode
    try:
        sys.dont_write_bytecode = True
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = previous
    module.PRICE = BUYBACK_PRICE
    module.TTM_OWNER = TTM_OWNER
    return module


def adjusted_long_life(dep, vintages, long_life=NEW_LIFE_L):
    """Replace only the long-life charge rate on FY27+ vintages, from +6q service on."""
    out = dict(dep)
    if long_life == OLD_LIFE_L:
        return out
    delta_rate = (1 / long_life - 1 / OLD_LIFE_L) / 4
    for j, (fy, _q, capex, short_share, _short_life) in enumerate(vintages):
        if fy < 2027:
            continue
        delta = capex * (1 - short_share) * delta_rate
        # Both useful lives extend beyond FY32, so only the service lag binds.
        for k in range(j + OLD_LAG_L, len(vintages)):
            fyk, qk = vintages[k][0], vintages[k][1]
            out[(fyk, qk)] = out[(fyk, qk)] + delta
    return out


def _attach_depreciation(module, *, long_life, q1_actual_dep):
    base_depreciation = module.depreciation

    def wrapped(vintages):
        dep = adjusted_long_life(base_depreciation(vintages), vintages, long_life)
        if q1_actual_dep:
            dep[(2027, 0)] = module.Q1["dep"]
        return dep

    module.depreciation = wrapped


def run_case(
    case,
    *,
    margin="new",
    long_life=NEW_LIFE_L,
    fleet_life=FLEET_LIFE,
    yield_change=0.0,
    use_ceiling=True,
    bear_rest=False,
    bull_budgets=False,
    capex_flat=False,
    short_life=None,
    azure_loss=0.0,
    q1_actual_dep=True,
    overrides=None,
    new_margin=None,
    bear_margin=None,
):
    """One isolated model run. Variants change one input unless explicitly combined.

    bear_margin: share of FY26's margin before depreciation kept in each year, FY28-FY32.
    """
    base_module = load_old()
    scenario = base_module.SCEN[case]
    _attach_depreciation(base_module, long_life=long_life, q1_actual_dep=q1_actual_dep)
    scenario.update(overrides or {})
    if bull_budgets:
        scenario["capex_fy27"] = list(base_module.SCEN["bull"]["capex_fy27"])
        scenario["capex"] = list(base_module.SCEN["bull"]["capex"])
    if capex_flat:
        budget = (
            base_module.Q1["capex_cash"]
            + base_module.Q1["fl_add"]
            + sum(scenario["capex_fy27"])
        )
        scenario["capex"] = [budget] * 5
    if bear_rest:
        scenario["rest_g"] = list(base_module.SCEN["bear"]["rest_g"])
    if short_life is not None:
        scenario["short_life"] = short_life

    unconstrained = base_module.run(case)
    demand = {year - 2000: unconstrained[year]["azure"] for year in YEARS}
    for year in range(28, 33):
        demand[year] -= azure_loss

    purchases = [
        capex * short_share
        for _fy, _q, capex, short_share, _life in base_module.vintages(scenario)
    ]
    fleet_rows = fleet(
        purchases, demand, life=fleet_life, yield_change=yield_change
    )
    # Convert constrained levels back to the old engine's growth inputs. A
    # one-year capacity shortfall does not permanently erase the demand.
    sales = {y: f.realized if use_ceiling else demand[y] for y, f in fleet_rows.items()}
    if min(sales.values()) <= 0:
        raise ValueError("The growth-based engine requires positive Azure sales")
    scenario["azure_g"] = [sales[y] / sales[y - 1] - 1 for y in range(28, 33)]

    if margin == "new":
        if case == "bear":
            scenario["price_hit"] = -0.01
            scenario["mix_k"] = 0.0
        elif case == "bull":
            scenario["price_hit"] = 0.0
            scenario["mix_k"] = 0.337
        elif case == "base":
            scenario["mix_k"] = 0.0
            probe = unconstrained[2027]
            fy27_margin = (probe["oi"] + probe["dep"] + probe["amort"]) / probe["rev"]
            scenario["price_hit"] = fy27_margin - base_module.EBITDA_FY26
        else:
            raise ValueError(f"unknown case {case}")
    elif margin != "old":
        raise ValueError(f"unknown margin rule {margin}")
    if new_margin is not None:
        set_new_margin(base_module, scenario, case, new_margin)
    elif bear_margin is not None:
        scenario["mix_k"] = 0.0
        scenario["annual_price_hit"] = [
            (share - 1) * base_module.EBITDA_FY26 for share in bear_margin
        ]

    rows = base_module.run(case)
    return CaseResult(
        case=case,
        rows=rows,
        fleet=fleet_rows,
        purchases=purchases,
        demand=demand,
        scenario=scenario,
    )


def set_new_margin(module, scenario, case, target):
    """Scale the Azure-mix slope so sales added from FY27 to FY32 earn the target margin."""
    module.EBITDA_CAP = 1.0
    rows = module.run(case)  # sales do not depend on margins
    first, last = rows[2027], rows[2032]
    start = (first["oi"] + first["dep"] + first["amort"]) / first["rev"]
    end = target + (start - target) * first["rev"] / last["rev"]
    share = first["azure"] / first["rev"]
    slope = (end - start) / (last["azure"] / last["rev"] - share)
    scenario["mix_k"] = slope
    scenario["price_hit"] = (
        start - module.EBITDA_FY26 - slope * (share - module.AZURE_SHARE_FY26)
    )


def cy31(rows):
    return 0.5 * (rows[2031]["owner_eps"] + rows[2032]["owner_eps"])


def cash_flows(cy31_eps, multiple):
    return [DPS] * 4 + [DPS + multiple * cy31_eps]


def pv(cy31_eps, multiple, rate=0.15):
    return sum(f / (1 + rate) ** (t + 1) for t, f in enumerate(cash_flows(cy31_eps, multiple)))


def irr(price, cy31_eps, multiple):
    lo, hi = -0.999, 5.0
    if not pv(cy31_eps, multiple, hi) <= price <= pv(cy31_eps, multiple, lo):
        raise ValueError("IRR outside the modeled range")
    for _ in range(64):
        mid = (lo + hi) / 2
        if pv(cy31_eps, multiple, mid) > price:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def _fmt_table(headers, rows, aligns=None):
    aligns = aligns or ["---"] + ["---:"] * (len(headers) - 1)
    lines = [
        "| " + " | ".join(headers) + " |",
        "|" + "|".join(aligns) + "|",
    ]
    lines += ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows]
    return "\n".join(lines)


def _pct(x, digits=1):
    return f"{x * 100:.{digits}f}%"


def _num(x, digits=2):
    return f"{x:,.{digits}f}"


def _funding_flag(rows):
    plugs = [(y, rows[y]["new_debt"]) for y in YEARS if rows[y]["new_debt"] > 1e-9]
    if not plugs:
        return "no funding plug"
    return "funding plug (credit flag): " + ", ".join(
        f"FY{y % 100} ${amount:,.1f}B" for y, amount in plugs
    )


def _operating_table(result, label):
    rows = result.rows
    lines = [f"### {label} — operating"]
    headers = ["Metric", *[f"FY{y % 100}" for y in YEARS]]
    data = []
    specs = [
        ("Revenue", "rev", 1),
        ("NI ex marks", "ni", 1),
        ("Owner EPS", "owner_eps", 2),
        ("Effective tax ex marks", "tax", None),
        ("Shares (B)", "shares", 3),
        ("Depreciation", "dep", 1),
        ("SBC", "sbc", 1),
        ("Capex incl. finance leases", "capex", 1),
        ("Finance-lease additions", "fl_add", 1),
        ("FCF less SBC", "fcf_sbc", 1),
        ("Less lease principal", "fl_principal", 1),
    ]
    for name, key, digits in specs:
        if key == "tax":
            values = [_pct(1 - r["ni"] / (r["oi"] + r["other"])) for r in rows.values()]
        elif key == "fl_principal":
            values = [f"({abs(rows[y][key]):,.1f})" for y in YEARS]
        else:
            values = [_num(rows[y][key], digits) for y in YEARS]
        data.append([name, *values])
    data.append([
        "EBITDA margin",
        *[_pct((rows[y]["oi"] + rows[y]["dep"] + rows[y]["amort"]) / rows[y]["rev"])
          for y in YEARS],
    ])
    data.append(["Operating margin", *[_pct(rows[y]["oi"] / rows[y]["rev"]) for y in YEARS]])
    lines.append(_fmt_table(headers, data))
    lines.append(f"Funding: {_funding_flag(rows)}.")
    return "\n".join(lines)


def _cash_table(result, label):
    rows = result.rows
    lines = [f"### {label} — cash, debt and lease reconciliation"]
    headers = ["Metric", *[f"FY{y % 100}" for y in YEARS]]
    specs = [
        ("Cash + STI, begin", "cash_begin"),
        ("FCF (OCF less cash PP&E)", "fcf"),
        ("Other investing", "other_inv"),
        ("Less dividends", "dividends"),
        ("Less buybacks", "buybacks"),
        ("Stock issued (ESPP)", "espp"),
        ("Other financing", "other_fin"),
        ("Debt issued", "debt_issued"),
        ("Less debt repaid", "debt_repaid"),
        ("Less finance-lease principal", "fl_principal"),
        ("New debt plug", "new_debt"),
        ("Cash + STI, end", "cash_end"),
        ("Debt face, end", "debt_end"),
        ("Finance-lease liability, end", "fl_end"),
        ("Net cash (debt)", "net_cash"),
        ("Net cash incl. leases", "net_cash_leases"),
    ]
    data = [[name, *[_num(rows[y][key], 1) for y in YEARS]] for name, key in specs]
    lines.append(_fmt_table(headers, data))
    lines.append(f"Funding: {_funding_flag(rows)}.")
    return "\n".join(lines)


def _fleet_table(result, label):
    rows = result.rows
    fl = result.fleet
    lines = [f"### {label} — short-equipment fleet proxy (22-quarter central)"]
    headers = ["Metric", *[f"FY{y}" for y in FLEET_YEARS]]
    data = [
        ["Opening", *[_num(fl[y].opening, 1) for y in FLEET_YEARS]],
        ["Commissioned", *[_num(fl[y].commissioned, 1) for y in FLEET_YEARS]],
        ["Retiring", *[_num(fl[y].retiring, 1) for y in FLEET_YEARS]],
        ["Renewal (min)", *[_num(fl[y].renewal, 1) for y in FLEET_YEARS]],
        ["Closing", *[_num(fl[y].closing, 1) for y in FLEET_YEARS]],
        ["Average active cost", *[_num(fl[y].average, 1) for y in FLEET_YEARS]],
        ["Unconstrained demand", *[_num(result.demand[y], 1) for y in FLEET_YEARS]],
        ["Ceiling", *[_num(fl[y].ceiling, 1) for y in FLEET_YEARS]],
        ["Realized Azure", *[_num(fl[y].realized, 1) for y in FLEET_YEARS]],
        ["Required yield", *[
            "—" if y == 27 else _pct(fl[y].required_yield, 2) for y in FLEET_YEARS
        ]],
        ["Sales / proxy ceiling", *[_pct(fl[y].utilization, 1) for y in FLEET_YEARS]],
        ["Net additions", *[
            _num(fl[y].commissioned - fl[y].retiring, 1) for y in FLEET_YEARS
        ]],
        ["Net additions / opening", *[
            _pct((fl[y].commissioned - fl[y].retiring) / fl[y].opening, 1)
            if fl[y].opening else "—" for y in FLEET_YEARS
        ]],
        ["Commissioned / retiring", *[
            _pct(fl[y].commissioned / fl[y].retiring, 1) if fl[y].retiring else "—"
            for y in FLEET_YEARS
        ]],
    ]
    lines.append(_fmt_table(headers, data))
    lines.append(
        "Azure realized path matches rows: "
        + ", ".join(f"FY{y % 100} {rows[y]['azure']:.1f}" for y in YEARS)
    )
    return "\n".join(lines)


def _endpoint_table(results):
    headers = [
        "Case", "CY31 EPS", "FY32 EPS", "ΔNOPAT FY28-32", "Capex FY28-32",
        "ΔNOPAT / capex", "FY32 cash", "FY32 debt", "FY32 leases",
    ]
    data = []
    for label, result in results:
        rows = result.rows
        d_nopat = (rows[2032]["oi"] - rows[2027]["oi"]) * (1 - rows[2032]["tax"])
        capex = sum(rows[y]["capex"] for y in range(2028, 2033))
        data.append([
            label,
            _num(cy31(rows), 2),
            _num(rows[2032]["owner_eps"], 2),
            _num(d_nopat, 1),
            _num(capex, 1),
            _pct(d_nopat / capex, 1),
            _num(rows[2032]["cash_end"], 1),
            _num(rows[2032]["debt_end"], 1),
            _num(rows[2032]["fl_end"], 1),
        ])
    return _fmt_table(headers, data)


def _retirement_table(results):
    header = [
        "Case", "FY33", "FY34", "FY35", "FY32 short purchases",
        "FY33 @20% cheaper", "FY34 @20% cheaper", "FY35 @20% cheaper",
    ]
    data = []
    for label, result in results:
        vals = [retiring(result.purchases, year, life=FLEET_LIFE) for year in (33, 34, 35)]
        fy32_short = sum(result.purchases[44:48])
        data.append([
            label,
            *[_num(v, 1) for v in vals],
            _num(fy32_short, 1),
            *[_num(v * 0.8, 1) for v in vals],
        ])
    return _fmt_table(header, data)


def _valuation_tables(results):
    base = dict(results)["Base"]
    base_cy31 = cy31(base.rows)
    lines = [
        "## Phase 3 valuation",
        f"Primary price ${PRIMARY_PRICE:.2f} (Dec 21, 2026); comparison "
        f"${COMPARISON_PRICE:.2f} (Dec 18); DGS10 {TREASURY * 100:.2f}% (Dec 18). "
        f"Flat ${DPS:.2f} DPS for 5 years; no stakes; CY31 = half FY31 + half FY32.",
        "",
        "### IRR at primary price (and 15% entry / PV15)",
    ]
    headers = ["Case", "CY31 EPS", *[f"{m:g}x IRR" for m in MULTIPLES]]
    data = []
    for label, result in results:
        cy = cy31(result.rows)
        data.append([label, _num(cy, 2), *[
            _pct(irr(PRIMARY_PRICE, cy, m), 2) for m in MULTIPLES
        ]])
    lines.append(_fmt_table(headers, data))
    headers = ["Case", "CY31 EPS", *[f"{m:g}x PV15" for m in MULTIPLES]]
    data = []
    for label, result in results:
        cy = cy31(result.rows)
        data.append([label, _num(cy, 2), *[
            f"${pv(cy, m):,.2f}" for m in MULTIPLES
        ]])
    lines.append(_fmt_table(headers, data))

    lines.append("### Comparison at $452.15 (22x / 22.8x only) and old $31.33")
    headers = [
        "Case", "CY31 EPS", "22x @458.76", "22x @452.15",
        "22.8x @458.76", "22.8x @452.15",
    ]
    data = []
    for label, result in results:
        cy = cy31(result.rows)
        data.append([
            label, _num(cy, 2),
            _pct(irr(PRIMARY_PRICE, cy, 22.0), 1),
            _pct(irr(COMPARISON_PRICE, cy, 22.0), 1),
            _pct(irr(PRIMARY_PRICE, cy, 22.8), 1),
            _pct(irr(COMPARISON_PRICE, cy, 22.8), 1),
        ])
    data.append([
        "Old Dec15 base", _num(OLD_CY31, 2), "—", "—",
        _pct(irr(PRIMARY_PRICE, OLD_CY31, 22.8), 1),
        _pct(irr(COMPARISON_PRICE, OLD_CY31, 22.8), 1),
    ])
    lines.append(_fmt_table(headers, data))

    entry22 = pv(base_cy31, 22.0)
    fy27_eps = base.rows[2027]["owner_eps"]
    fy31_eps = base.rows[2031]["owner_eps"]
    fy27_growth = (fy31_eps / fy27_eps) ** 0.25 - 1
    ttm_growth = (base_cy31 / TTM_OWNER) ** 0.2 - 1
    lines.append("### Gate at observed price and at the Base 22x 15% entry line")
    headers = ["Basis", "Price", "Owner P/E", "Growth", "PEG", "Gate (P/E <= 25, PEG <= 2)"]
    data = []
    for basis, eps, growth in [
        ("FY27 base", fy27_eps, fy27_growth),
        ("TTM", TTM_OWNER, ttm_growth),
    ]:
        for price_label, price in [
            ("observed", PRIMARY_PRICE),
            ("22x entry", entry22),
        ]:
            pe = price / eps
            peg = pe / (min(growth, 0.20) * 100) if growth > 0 else float("inf")
            passed = pe <= 25 and peg <= 2.0
            data.append([
                f"{basis} @ {price_label}", _num(price, 2), f"{pe:.1f}x",
                _pct(growth, 1), f"{peg:.2f}", "Pass" if passed else "Fail",
            ])
    lines.append(_fmt_table(headers, data))

    lines.append("### Reverse DCF at 15% (observed price)")
    headers = ["Exit multiple", "Required CY31 EPS", "Required TTM growth", "Base TTM growth"]
    data = []
    div_pv = sum(DPS / (1.15) ** t for t in range(1, 6))
    for multiple in MULTIPLES:
        req_eps = (PRIMARY_PRICE - div_pv) * 1.15**5 / multiple
        req_growth = (req_eps / TTM_OWNER) ** 0.2 - 1
        data.append([
            f"{multiple:g}x", _num(req_eps, 2), _pct(req_growth, 1), _pct(ttm_growth, 1),
        ])
    lines.append(_fmt_table(headers, data))

    lines.append("### Treasury lines and cash cross-check (Base, 22x)")
    trim_rate = TREASURY + 0.03
    trim_price = pv(base_cy31, 22.0, trim_rate)
    sell_price = pv(base_cy31, 22.0, TREASURY)
    mcap = PRIMARY_PRICE * SHARES_OUT
    lines.append(_fmt_table(
        ["Line", "Price", "Return at $458.76"],
        [
            ["15% entry (PV15)", f"${entry22:,.2f}", _pct(irr(PRIMARY_PRICE, base_cy31, 22.0))],
            [f"Trim line (Treasury + 3 = {trim_rate * 100:.2f}%)",
             f"${trim_price:,.2f}", _pct(irr(PRIMARY_PRICE, base_cy31, 22.0))],
            [f"Sell-most line (Treasury = {TREASURY * 100:.2f}%)",
             f"${sell_price:,.2f}", _pct(irr(PRIMARY_PRICE, base_cy31, 22.0))],
        ],
    ))
    ttm_yield = TTM_FCF_SBC / mcap
    entry_yield = TTM_FCF_SBC / (entry22 * SHARES_OUT)
    lines.append(
        f"Cash cross-check: TTM FCF-SBC ${TTM_FCF_SBC:.3f}B / market cap "
        f"${mcap:,.2f}B = {_pct(ttm_yield, 2)}; spread vs {TREASURY * 100:.2f}% = "
        f"{_pct(ttm_yield - TREASURY, 2)}. At 22x entry: yield {_pct(entry_yield, 2)}, "
        f"spread {_pct(entry_yield - TREASURY, 2)}."
    )

    lines.append("### Framework stresses (5-year, ex dividends, at $458.76)")
    headers = ["Stress", "Exit EPS", "Exit multiple", "Exit price", "5-yr return"]
    data = []
    for label, eps, multiple in [
        ("EPS flat, 20x", TTM_OWNER, 20.0),
        ("EPS -15%, 22x", TTM_OWNER * 0.85, 22.0),
        ("Both: EPS -15%, 20x", TTM_OWNER * 0.85, 20.0),
    ]:
        exit_price = eps * multiple
        data.append([
            label, _num(eps, 2), f"{multiple:g}x", f"${exit_price:,.2f}",
            _pct((exit_price / PRIMARY_PRICE) ** 0.2 - 1, 1),
        ])
    lines.append(_fmt_table(headers, data))

    lines.append("### Growth sensitivity (FY27 owner EPS; Base CY31/FY31 scaling)")
    headers = ["FY27->FY31 owner CAGR", "CY31 EPS", *[f"{m:g}x IRR / PV15" for m in MULTIPLES]]
    data = []
    scaling = base_cy31 / fy31_eps
    for growth in (0.0, 0.05, fy27_growth, 0.10, 0.15, 0.20):
        cy = fy27_eps * (1 + growth) ** 4 * scaling
        data.append([
            _pct(growth, 1), _num(cy, 2),
            *[f"{irr(PRIMARY_PRICE, cy, m):.2%} / ${pv(cy, m):,.2f}" for m in MULTIPLES],
        ])
    lines.append(_fmt_table(headers, data))
    return "\n\n".join(lines)


def _variant_table(variants):
    headers = [
        "Variant", "CY31 EPS", "FY32 EPS", "22x IRR", "22x PV15", "FY32 cash",
        "FY32 debt", "FY32 leases", "Min util (FY28-32)",
    ]
    data = []
    for label, result in variants:
        rows = result.rows
        cy = cy31(rows)
        min_util = min(result.fleet[y].utilization for y in range(28, 33))
        data.append([
            label,
            _num(cy, 2),
            _num(rows[2032]["owner_eps"], 2),
            _pct(irr(PRIMARY_PRICE, cy, 22.0), 2),
            f"${pv(cy, 22.0):,.2f}",
            _num(rows[2032]["cash_end"], 1),
            _num(rows[2032]["debt_end"], 1),
            _num(rows[2032]["fl_end"], 1),
            _pct(min_util, 1),
        ])
    return _fmt_table(headers, data)


def _flat_capex_detail(result):
    headers = [
        "Year", "Unconstrained demand", "Ceiling", "Realized Azure", "Utilization",
        "Headroom", "Idle capacity",
    ]
    data = []
    for year in range(28, 33):
        row = result.fleet[year]
        data.append([
            f"FY{year}", _num(result.demand[year], 1), _num(row.ceiling, 1),
            _num(row.realized, 1), _pct(row.utilization, 1),
            _pct(1 - row.utilization, 1), _num(row.ceiling - row.realized, 1),
        ])
    min_headroom = min(1 - result.fleet[y].utilization for y in range(28, 33))
    return _fmt_table(headers, data) + (
        f"\nMinimum utilization headroom FY28-32: {_pct(min_headroom, 1)}."
    )


def tables():
    central = [
        ("Bear", run_case("bear")),
        ("Base", run_case("base")),
        ("Bull", run_case("bull")),
    ]
    yield "## Central cases (25y long life on FY27+ vintages; actual Q1 dep; 22q fleet)"
    for label, result in central:
        yield ""
        yield _operating_table(result, label)
        yield ""
        yield _cash_table(result, label)
        yield ""
        yield _fleet_table(result, label)
    yield ""
    yield "## Endpoints, return on gross investment and post-exit renewals"
    yield ""
    yield _endpoint_table(central)
    yield ""
    yield _retirement_table(central)
    yield ""
    yield _valuation_tables(central)

    # Attribution and one-factor Base stress tests.
    base_25 = central[1][1]
    base_15 = run_case("base", long_life=15)
    old_margin_15 = run_case("base", margin="old", long_life=15)
    old_q1 = run_case("base", margin="old", long_life=15, q1_actual_dep=False)
    flat_capex = run_case("base", capex_flat=True)
    variants = [
        ("Base central (25y, flat margin)", base_25),
        ("Base 15y (flat margin)", base_15),
        ("Old margin + 15y", old_margin_15),
        ("Old margin + 25y", run_case("base", margin="old")),
        ("No ceiling", run_case("base", use_ceiling=False)),
        ("5y book short life", run_case("base", short_life=5)),
        ("20q service life", run_case("base", fleet_life=20)),
        ("24q service life", run_case("base", fleet_life=24)),
        ("Yield -10%/yr", run_case("base", yield_change=-0.10)),
        ("Yield +10%/yr", run_case("base", yield_change=0.10)),
        ("Bear with Bull budgets (Bear mix)", run_case("bear", bull_budgets=True)),
        ("Azure demand -$40B/yr FY28+", run_case("base", azure_loss=40.0)),
        ("A&I ex-Azure at Bear growth", run_case("base", bear_rest=True)),
        ("Flat capex FY28-32 at FY27 budget", flat_capex),
    ]
    yield ""
    yield "## Base one-factor tests and attribution"
    yield ""
    yield _variant_table(variants)
    yield ""
    yield "### Flat capex FY28-32: Azure realized vs demand"
    yield ""
    yield _flat_capex_detail(flat_capex)
    yield ""
    yield "### Depreciation attribution (Base)"
    headers = ["Run", *[f"FY{y % 100}" for y in YEARS]]
    data = []
    for label, result in [
        ("Base 25y", base_25),
        ("Base 15y", base_15),
        ("Old margin + 15y", old_margin_15),
        ("Old model Q1 (15y, old margin)", old_q1),
    ]:
        data.append([label, *[_num(result.rows[y]["dep"], 2) for y in YEARS]])
    yield _fmt_table(headers, data)
    yield ""
    yield (
        "Note: old model Q1 schedule control uses q1_actual_dep=False; the other runs use "
        "the filed Q1 actual $11.1B. All rows retain 22q fleet capacity unless named."
    )


def main():
    print("\n".join(tables()))


if __name__ == "__main__":
    main()
