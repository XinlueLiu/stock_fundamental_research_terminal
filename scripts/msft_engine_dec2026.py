"""Microsoft's December 15 projection engine, with two inputs the December 24 Bear needs.

A copy of the forecast part of companies/phase_research/Group-1-Hyperscalers/
MSFT_forecast_Dec15_2026.py, which stays as published. A scenario may add annual_price_hit
(margin change by year, FY28-FY32) and refi_spread (extra interest on notes that fall due and on
new debt). Without them the results are the same. msft_dec2026.py loads a fresh copy for each run.

Labels: [filed] read from a filing, release or the October 28, 2026 call; [derived] arithmetic on
filed inputs; [model] an assumption, justified next to it.
"""

# --------------------------------------------------------------------------------------
# 1. Filed inputs (USD billions unless noted)
# --------------------------------------------------------------------------------------
PRICE, TTM_OWNER = 422.28, 18.513445  # buyback-price basis used by the shared cases

# Recast segment history, 8-K 0001193125-26-380280 Ex. 99.1 (Sep 2 2026) [filed]
FY26_Q = {
    "ai": [61.672, 64.441, 67.438, 74.576],     # Agents and Infra revenue
    "azure": [22.384, 24.129, 26.008, 29.417],  # Azure (recast)
    "dc": [16.001, 16.832, 15.448, 15.431],     # Devices and Consumer revenue
}
# FY27 Q1, 10-Q 0001193125-26-436133 / 8-K 0001193125-26-436122 Ex. 99.1 [filed]
Q1 = dict(ai=76.795, azure=33.165, dc=15.484, oi=45.915, other_ex_openai=-0.234,
          pretax_ex_openai=45.953 - 0.272, tax_ex_openai=9.324 - (0.272 - 0.207),
          dep=11.1, amort=1.0, shares=7.446, capex_cash=39.367, fl_add=5.192)
# Intangibles note, 10-Q Sep 30 2026: FY27 rest 2,144; FY28 2,173; FY29 1,962; FY30 1,490;
# FY31 1,141; thereafter 8,841 [filed]. FY32 1.0 [model: ~thereafter spread over ~9 years].
AMORT = {2027: 1.0 + 2.144, 2028: 2.173, 2029: 1.962, 2030: 1.490, 2031: 1.141, 2032: 1.0}

# FY26 balance and cash items, 10-K 0001193125-26-323660 [filed]
FY26 = dict(rev=331.839, oi=155.237, dep=34.3, amort=4.7, sbc=12.405, shares=7.453,
            cash_sti=76.843, debt_face=46.136, fl_liab=66.594, espp=2.009,
            other_fin=-2.839, other_inv=-19.861, capex_cash=115.948, fl_add=24.608)
SBC_TTM = 12.556  # FY26 Q2..FY27 Q1 [derived from filed quarters]
# Debt: maturities by FY from 10-K Note 10 [filed]; Nov 4 2026 notes, 8-K
# 0001193125-26-447173 [filed: $25.0B in ten tranches 2028-2066]. Maturity months of the new
# tranches were not read: assumed November of the stated year (2028 -> FY29) [model].
DEBT_MAT = {2027: 9.250, 2028: 0.0, 2029: 2.001 + 3.0, 2030: 4.25, 2031: 0.5, 2032: 3.25}
NEW_NOTES = 25.0
COUPON_OLD = 1.405 / 46.136  # FY27 contractual interest / face, 10-K obligations table [derived]
# Blended rate: fixed tranches 4.85–6.35% (about 5.58%) plus $2B floating.
COUPON_NEW = 0.055
DEBT_EXPENSED = 0.29         # Q1 FY27: $101M of $351M coupon expensed, rest capitalized
FL_RATE = 0.045              # finance-lease weighted discount rate, 10-Q lease note [filed]
FL_TERM = 13                 # weighted average remaining finance-lease term, years [filed]
CASH_YIELD = 0.040           # Q1 annualized interest + dividends / cash + STI, rounded
DPS_RATE_FY27 = 0.98         # quarterly dividend declared Sep 15 2026 [filed]
CASH_FLOOR = 40.0            # [model] minimum cash + short-term investments before new debt

# --------------------------------------------------------------------------------------
# 2. Scenario drivers (correlated: weak demand, weak pricing, short lives, fewer buybacks
#    move together). Every value is [model] unless marked; reasons are in the report.
# --------------------------------------------------------------------------------------
YEARS = [2027, 2028, 2029, 2030, 2031, 2032]
SCEN = {
    "bear": dict(
        q2=dict(azure_g=0.47, rest_g=0.085, dc=15.7, oi=44.4, other=-0.35),
        h2=dict(azure_g=[0.38, 0.32], rest_g=0.08, dc_g=-0.06, ebitda=[0.600, 0.590]),
        azure_g=[0.22, 0.15, 0.12, 0.10, 0.09], rest_g=[0.07, 0.06, 0.05, 0.05, 0.04],
        dc_g=[0.00, 0.01, 0.01, 0.01, 0.01], mix_k=0.20, price_hit=-0.010,
        capex_fy27=[50.0, 52.0, 53.0], capex=[205, 180, 165, 160, 160],
        short_share=0.75, short_life=5, tax=0.21, share_g=0.000, dps_g=0.05, sbc_g=0.03),
    "base": dict(
        q2=dict(azure_g=0.495, rest_g=0.100, dc=16.15, oi=45.2, other=-0.30),
        h2=dict(azure_g=[0.43, 0.40], rest_g=0.105, dc_g=-0.03, ebitda=[0.613, 0.605]),
        azure_g=[0.32, 0.25, 0.20, 0.17, 0.15], rest_g=[0.10, 0.095, 0.09, 0.085, 0.08],
        dc_g=[0.03] * 5, mix_k=0.337, price_hit=0.0,
        capex_fy27=[51.0, 55.0, 58.0], capex=[235, 245, 250, 255, 260],
        short_share=0.70, short_life=6, tax=0.20, share_g=-0.003, dps_g=0.08, sbc_g=0.05),
    "bull": dict(
        q2=dict(azure_g=0.51, rest_g=0.110, dc=16.4, oi=45.7, other=-0.25),
        h2=dict(azure_g=[0.49, 0.47], rest_g=0.12, dc_g=-0.01, ebitda=[0.620, 0.615]),
        azure_g=[0.40, 0.32, 0.25, 0.21, 0.18], rest_g=[0.12, 0.115, 0.11, 0.10, 0.10],
        dc_g=[0.05] * 5, mix_k=0.505, price_hit=0.0,
        capex_fy27=[53.0, 58.0, 62.0], capex=[265, 285, 300, 310, 320],
        short_share=0.65, short_life=6, tax=0.19, share_g=-0.005, dps_g=0.10, sbc_g=0.07),
}
# EBITDA margin (OI + PP&E depreciation + intangible amortization) / revenue moves with the
# Azure share of revenue. FY25 -> FY26: +4.95 pts of share, +2.95 pts of margin (slope 0.60);
# Q1 FY26 -> Q1 FY27: +7.12 pts, +2.95 pts (0.41); average 0.505 [derived from filed]. It
# includes opex leverage. Base takes two-thirds of it (framework 7.8 haircut, by analogy),
# bull all of it, bear 0.20 less 1 point for AI price competition [model]. Capped at 68%.
EBITDA_FY26, AZURE_SHARE_FY26 = (155.237 + 34.3 + 4.7) / 331.839, 101.938 / 331.839
EBITDA_CAP = 0.68
FL_SHARE = 0.16      # finance leases in capex: CFO, Oct 28 call, $7.4B of $45.2B [derived]
FY27_SHORT = 0.75    # about three quarters of capex was short-lived [FY27 Q1 call]
DEF_TAX_K = 0.17     # deferred tax ~ 0.17 x (cash capex - book depreciation): FY26 13.9 vs 14.2
                     # filed; Q1 FY27 4.8 vs 4.6 filed [derived calibration]
WC_K = -0.07         # working capital ~ -7% of revenue growth, FY24-FY26 sum [derived]
OTHER_INV = {2027: -20.0, 2028: -10.0, 2029: -10.0, 2030: -10.0, 2031: -10.0, 2032: -10.0}
OTHER_FIN = -2.5     # FY25-FY26 average of "Other, net" financing [derived]

# --------------------------------------------------------------------------------------
# 3. Depreciation: quarterly vintages calibrated to filed depreciation
# --------------------------------------------------------------------------------------
# Calibration (FY24 15.2, FY25 22.0, FY26 34.3, Q1 FY27 11.1 filed): 60% short-lived over 6
# years with a 1-quarter in-service lag, 40% long-lived over 15 years with a 6-quarter lag,
# plus 1.0/quarter from pre-FY21 assets (run off by FY29). Fit error shown by calibrate().
HIST_CAPEX = {2021: 20.622, 2022: 23.886, 2023: 28.107, 2024: 44.477 + 11.633,
              2025: 64.551 + 20.511, 2026: 115.948 + 24.608}  # cash PP&E + lease ROU
LAG_S, LAG_L, LIFE_L, HIST_SHORT = 1, 6, 15, 0.60


def vintages(s):
    """List of (fy, quarter, capex incl. finance leases, short share, short life)."""
    v = []
    for fy, c in HIST_CAPEX.items():
        v += [(fy, i, c / 4, HIST_SHORT, 6) for i in range(4)]
    fy27 = [Q1["capex_cash"] + Q1["fl_add"]] + s["capex_fy27"]
    v += [(2027, i, fy27[i], FY27_SHORT, s["short_life"]) for i in range(4)]
    for fy, c in zip(YEARS[1:], s["capex"], strict=True):
        v += [(fy, i, c / 4, s["short_share"], s["short_life"]) for i in range(4)]
    return v


def depreciation(v):
    """Quarterly depreciation keyed (fy, q)."""
    out = {}
    for k, (fy, q, _, _, _) in enumerate(v):
        d = 0.0
        for j in range(k + 1):
            c, ss, life = v[j][2], v[j][3], v[j][4]
            a = k - j + 0.5 - LAG_S
            if 0 < a <= life * 4:
                d += ss * c / (life * 4)
            a = k - j + 0.5 - LAG_L
            if 0 < a <= LIFE_L * 4:
                d += (1 - ss) * c / (LIFE_L * 4)
        legacy = max(0.0, 1.0 * (1 - max(0, fy - 2026) / 3))
        out[(fy, q)] = d + legacy
    return out


def calibrate():
    dep = depreciation(vintages(SCEN["base"]))
    fy = {y: sum(dep[(y, q)] for q in range(4)) for y in (2024, 2025, 2026)}
    return fy, dep[(2027, 0)]


# --------------------------------------------------------------------------------------
# 4. Scenario engine
# --------------------------------------------------------------------------------------
def run(name):
    s = SCEN[name]
    dep = depreciation(vintages(s))
    depy = {y: sum(dep[(y, q)] for q in range(4)) for y in YEARS}
    rows = {}

    # FY27 quarterly: Q1 actual, Q2 guidance, Q3-Q4 drivers
    az = [Q1["azure"], FY26_Q["azure"][1] * (1 + s["q2"]["azure_g"])]
    rest26 = [a - z for a, z in zip(FY26_Q["ai"], FY26_Q["azure"], strict=True)]
    rest = [Q1["ai"] - Q1["azure"], rest26[1] * (1 + s["q2"]["rest_g"])]
    dc = [Q1["dc"], s["q2"]["dc"]]
    for i, q in enumerate((2, 3)):
        az.append(FY26_Q["azure"][q] * (1 + s["h2"]["azure_g"][i]))
        rest.append(rest26[q] * (1 + s["h2"]["rest_g"]))
        dc.append(FY26_Q["dc"][q] * (1 + s["h2"]["dc_g"]))
    rev_q = [a + r + d for a, r, d in zip(az, rest, dc, strict=True)]
    am_q = [Q1["amort"]] + [2.144 / 3] * 3
    oi_q = [Q1["oi"], s["q2"]["oi"]]
    for i, q in enumerate((2, 3)):
        oi_q.append(rev_q[q] * s["h2"]["ebitda"][i] - dep[(2027, q)] - am_q[q])
    tax_q = [None, 0.20, s["tax"], s["tax"]]  # Q2 ETR ~20% guided [filed: call]
    shares_q = [Q1["shares"] * (1 + s["share_g"] / 4) ** i for i in range(4)]
    # other income Q3-Q4 FY27 at the Q2 guided run-rate (balance-driven from FY28)
    oth_q = [Q1["other_ex_openai"], s["q2"]["other"], s["q2"]["other"], s["q2"]["other"]]
    ni_q, own_ni_q = [], []
    for i in range(4):
        if i == 0:
            ni = Q1["pretax_ex_openai"] - Q1["tax_ex_openai"]
            t = Q1["tax_ex_openai"] / Q1["pretax_ex_openai"]
        else:
            t = tax_q[i]
            ni = (oi_q[i] + oth_q[i]) * (1 - t)
        ni_q.append(ni)
        own_ni_q.append(ni + am_q[i] * (1 - t))

    # FY owner EPS = sum of quarterly per-share values (the terminal's convention a)
    rows[2027] = dict(azure=sum(az), rest=sum(rest), dc=sum(dc), rev=sum(rev_q),
                      oi=sum(oi_q), dep=depy[2027], amort=AMORT[2027], other=sum(oth_q),
                      ni=sum(ni_q), tax=s["tax"], shares=sum(shares_q) / 4,
                      owner_eps=sum(o / sh for o, sh in zip(own_ni_q, shares_q, strict=True)),
                      owner_ni=sum(own_ni_q),
                      capex=sum(c for (fy, _, c, _, _) in vintages(s) if fy == 2027),
                      q=dict(rev=rev_q, azure=az, oi=oi_q, dep=[dep[(2027, i)] for i in range(4)],
                             eps=[o / sh for o, sh in zip(own_ni_q, shares_q, strict=True)]))

    # cash, debt and leases roll forward from June 30 2026
    cash, debt, fl = FY26["cash_sti"], FY26["debt_face"], FY26["fl_liab"]
    debt_old_bal, debt_new_bal = debt, 0.0
    new_debt_total, prev_rev = 0.0, FY26["rev"]
    refi_spread = s.get("refi_spread", 0.0)
    refi_balance = 0.0
    sbc = FY26["sbc"]
    rate = DPS_RATE_FY27
    for k, y in enumerate(YEARS):
        r = rows.get(y, {})
        if y > 2027:
            p = rows[y - 1]
            r = dict(azure=p["azure"] * (1 + s["azure_g"][k - 1]),
                     rest=p["rest"] * (1 + s["rest_g"][k - 1]),
                     dc=p["dc"] * (1 + s["dc_g"][k - 1]))
            r["rev"] = r["azure"] + r["rest"] + r["dc"]
            r["dep"], r["amort"] = depy[y], AMORT[y]
            price_hit = s["annual_price_hit"][k - 1] if "annual_price_hit" in s else s["price_hit"]
            r["ebitda_m"] = min(EBITDA_CAP, EBITDA_FY26 + price_hit + s["mix_k"]
                                * (r["azure"] / r["rev"] - AZURE_SHARE_FY26))
            r["oi"] = r["rev"] * r["ebitda_m"] - r["dep"] - r["amort"]
            debt_int = (debt_old_bal * COUPON_OLD + debt_new_bal * COUPON_NEW) * DEBT_EXPENSED
            debt_int += (refi_balance + new_debt_total) * refi_spread * DEBT_EXPENSED
            r["other"] = CASH_YIELD * cash - FL_RATE * fl - debt_int
            r["tax"] = s["tax"]
            r["ni"] = (r["oi"] + r["other"]) * (1 - s["tax"])
            r["owner_ni"] = r["ni"] + r["amort"] * (1 - s["tax"])
            r["shares"] = p["shares"] * (1 + s["share_g"])
            r["owner_eps"] = r["owner_ni"] / r["shares"]
            r["capex"] = s["capex"][k - 1]
            rows[y] = r
        # cash flow
        sbc = SBC_TTM * (1 + s["sbc_g"]) ** (k + 0.25) if k else FY26["sbc"] * 1.03
        r["sbc"] = sbc
        r["capex_cash"] = (Q1["capex_cash"] + sum(s["capex_fy27"]) * (1 - FL_SHARE)
                           if y == 2027 else r["capex"] * (1 - FL_SHARE))
        r["fl_add"] = r["capex"] - r["capex_cash"]
        r["def_tax"] = DEF_TAX_K * (r["capex_cash"] - r["dep"])
        r["wc"] = WC_K * (r["rev"] - prev_rev)
        r["ocf"] = r["ni"] + r["dep"] + r["amort"] + sbc + r["def_tax"] + r["wc"]
        r["fcf"] = r["ocf"] - r["capex_cash"]
        r["fcf_sbc"] = r["fcf"] - sbc
        r["fl_principal"] = fl / FL_TERM
        # dividends: Sep payment at last year's rate, Dec-Jun at this year's declared rate
        prev_rate, rate = (0.91, DPS_RATE_FY27) if y == 2027 else (rate, rate * (1 + s["dps_g"]))
        r["dps_fy"] = prev_rate + 3 * rate
        r["dps_rate"] = rate
        basic = r["shares"] - 0.020
        r["dividends"] = r["dps_fy"] * basic
        espp = FY26["espp"] * (1 + s["sbc_g"]) ** (k + 1)
        price = PRICE * (r["owner_eps"] / TTM_OWNER)  # [model] constant multiple for buybacks
        prev_sh = FY26["shares"] if y == 2027 else rows[y - 1]["shares"]
        r["buybacks"] = sbc + espp + (prev_sh - r["shares"]) * price
        r["price_assumed"] = price
        issued = NEW_NOTES if y == 2027 else 0.0
        repaid = DEBT_MAT[y]
        # Keep November's issued notes at their contracted terms. Refinance FY28+ maturities.
        rolled = repaid if refi_spread and y >= 2028 else 0.0
        pre = (cash + r["fcf"] + OTHER_INV[y] - (1.0 if y == 2027 else 0.0)
               - r["dividends"] - r["buybacks"] + espp + OTHER_FIN + issued - repaid + rolled
               - r["fl_principal"])
        plug = max(0.0, CASH_FLOOR - pre)
        r.update(other_inv=OTHER_INV[y] - (1.0 if y == 2027 else 0.0), espp=espp,
                 other_fin=OTHER_FIN, debt_issued=issued + rolled, debt_repaid=repaid,
                 new_debt=plug, cash_begin=cash, cash_end=pre + plug)
        if y == 2027:
            debt_old_bal, debt_new_bal = FY26["debt_face"] - repaid, NEW_NOTES
        else:
            # repay old notes first except the new-note tranches scheduled in DEBT_MAT
            new_mat = {2029: 3.0, 2030: 4.25, 2032: 3.25}.get(y, 0.0)
            debt_old_bal -= repaid - new_mat
            debt_new_bal += plug - new_mat + rolled
            refi_balance += rolled
        if y == 2027:
            debt_new_bal += plug
        new_debt_total += plug
        debt = debt_old_bal + debt_new_bal
        fl = fl + r["fl_add"] - r["fl_principal"]
        cash = r["cash_end"]
        r.update(debt_end=debt, fl_end=fl, net_cash=cash - debt, net_cash_leases=cash - debt - fl)
        gap = r["owner_ni"] - r["fcf_sbc"]
        r["gap"], r["gap_pct"] = gap, gap / r["owner_ni"]
        r["bridge"] = dict(growth_capex=r["capex_cash"] - r["dep"], def_tax=-r["def_tax"],
                           wc=-r["wc"], amort_tax=-r["amort"] * r["tax"])
        prev_rev = r["rev"]
    return rows
