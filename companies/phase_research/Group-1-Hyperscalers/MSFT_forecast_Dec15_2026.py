"""MSFT driver-built forecast proposal, FY27-FY32 (fiscal years end June 30).

Reproduces every number in MSFT-Forecast-Proposal-Dec15-2026.md. Standard library only.
Run from anywhere:  python3 MSFT_forecast_Dec15_2026.py

Labels: [filed] read from a filing, release or the Oct 28 2026 call; [derived] arithmetic on
filed inputs (formula in the code); [model] a model assumption, justified next to it.
Owner EPS = GAAP EPS - signed after-tax OpenAI impacts + after-tax acquired-intangible
amortization (decisions 100, 103). GAAP already expenses SBC: no second SBC deduction.
"""

import sqlite3
import statistics
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DB = ROOT / "data" / "terminal.db"
B = 1e9

# --------------------------------------------------------------------------------------
# 1. Filed inputs (USD billions unless noted)
# --------------------------------------------------------------------------------------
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
COUPON_NEW = 0.055           # blended: fixed tranches 4.85-6.35% (~5.58%) + $2B floating [derived/model]
DEBT_EXPENSED = 0.29         # Q1 FY27: ~$101M of ~$351M gross coupon expensed, rest capitalized [derived]
FL_RATE = 0.045              # finance-lease weighted discount rate, 10-Q lease note [filed]
FL_TERM = 13                 # weighted average remaining finance-lease term, years [filed]
CASH_YIELD = 0.040           # Q1 interest+dividends 744M x4 / avg cash+STI 70.7B = 4.2% [derived], rounded down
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
FY27_SHORT = 0.75    # "roughly three quarters of our capex was for short-lived assets" [filed: call]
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
              2025: 64.551 + 20.511, 2026: 115.948 + 24.608}  # cash PP&E + finance-lease ROU [filed]
LAG_S, LAG_L, LIFE_L, HIST_SHORT = 1, 6, 15, 0.60


def vintages(s):
    """List of (fy, quarter, capex incl. finance leases, short share, short life)."""
    v = []
    for fy, c in HIST_CAPEX.items():
        v += [(fy, i, c / 4, HIST_SHORT, 6) for i in range(4)]
    fy27 = [Q1["capex_cash"] + Q1["fl_add"]] + s["capex_fy27"]
    v += [(2027, i, fy27[i], FY27_SHORT, s["short_life"]) for i in range(4)]
    for fy, c in zip(YEARS[1:], s["capex"]):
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
    rest26 = [a - z for a, z in zip(FY26_Q["ai"], FY26_Q["azure"])]
    rest = [Q1["ai"] - Q1["azure"], rest26[1] * (1 + s["q2"]["rest_g"])]
    dc = [Q1["dc"], s["q2"]["dc"]]
    for i, q in enumerate((2, 3)):
        az.append(FY26_Q["azure"][q] * (1 + s["h2"]["azure_g"][i]))
        rest.append(rest26[q] * (1 + s["h2"]["rest_g"]))
        dc.append(FY26_Q["dc"][q] * (1 + s["h2"]["dc_g"]))
    rev_q = [a + r + d for a, r, d in zip(az, rest, dc)]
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
                      owner_eps=sum(o / sh for o, sh in zip(own_ni_q, shares_q)),
                      owner_ni=sum(own_ni_q),
                      capex=sum(c for (fy, _, c, _, _) in vintages(s) if fy == 2027),
                      q=dict(rev=rev_q, azure=az, oi=oi_q, dep=[dep[(2027, i)] for i in range(4)],
                             eps=[o / sh for o, sh in zip(own_ni_q, shares_q)]))

    # cash, debt and leases roll forward from June 30 2026
    cash, debt, fl = FY26["cash_sti"], FY26["debt_face"], FY26["fl_liab"]
    new_debt_total, prev_rev = 0.0, FY26["rev"]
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
            r["ebitda_m"] = min(EBITDA_CAP, EBITDA_FY26 + s["price_hit"] + s["mix_k"]
                                * (r["azure"] / r["rev"] - AZURE_SHARE_FY26))
            r["oi"] = r["rev"] * r["ebitda_m"] - r["dep"] - r["amort"]
            debt_int = (debt_old_bal * COUPON_OLD + debt_new_bal * COUPON_NEW) * DEBT_EXPENSED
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
        pre = (cash + r["fcf"] + OTHER_INV[y] - (1.0 if y == 2027 else 0.0)
               - r["dividends"] - r["buybacks"] + espp + OTHER_FIN + issued - repaid
               - r["fl_principal"])
        plug = max(0.0, CASH_FLOOR - pre)
        r.update(other_inv=OTHER_INV[y] - (1.0 if y == 2027 else 0.0), espp=espp,
                 other_fin=OTHER_FIN, debt_issued=issued, debt_repaid=repaid, new_debt=plug,
                 cash_begin=cash, cash_end=pre + plug)
        if y == 2027:
            debt_old_bal, debt_new_bal = FY26["debt_face"] - repaid, NEW_NOTES
        else:
            # repay old notes first except the new-note tranches scheduled in DEBT_MAT
            new_mat = {2029: 3.0, 2030: 4.25, 2032: 3.25}.get(y, 0.0)
            debt_old_bal -= repaid - new_mat
            debt_new_bal += plug - new_mat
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


# --------------------------------------------------------------------------------------
# 5. Database reads: TTM bridge, price, Treasury, owner P/E history
# --------------------------------------------------------------------------------------
def q(con, sql, *a):
    return con.execute(sql, a).fetchall()


def ttm_bridge(con):
    per = ["2026Q2", "2026Q3", "2026Q4", "2027Q1"]
    get = lambda m, v, p: q(con, "select value from quarters where ticker='MSFT' and metric=? "
                            "and view=? and fiscal_period=?", m, v, p)[0][0]
    gaap = sum(get("eps_diluted", "reported", p) for p in per)
    clean = sum(get("owner_eps", "clean", p) for p in per)
    amort = sum(get("amortization_after_tax_per_share", "clean", p) for p in per)
    full = sum(get("owner_eps_full", "clean", p) for p in per)
    return gaap, clean - gaap, clean, amort, full


def pe_history(con, price_rows):
    """Daily close / TTM owner EPS (full) known on that date. Returns dict of variants."""
    eps = dict(q(con, "select \"end\", value from quarters where ticker='MSFT' and "
                 "metric='owner_eps_full' and view='clean' and period_type='Q'"))
    etr = dict(q(con, "select \"end\", value from quarters where ticker='MSFT' and "
                 "metric='tax_rate' and view='reported' and period_type='Q'"))
    filed = dict(q(con, "select \"end\", min(filed) from facts where ticker='MSFT' and "
                   "concept='NetIncomeLoss' and form in ('10-Q','10-K') group by \"end\""))
    # FY25 quarters on the same basis as FY26+ (ex-OpenAI): Microsoft's filed non-GAAP EPS
    # (prior-year columns of the FY26 releases) + the terminal's after-tax amortization/share.
    fy25_ngaap = {"2024-09-30": 3.37, "2024-12-31": 3.35, "2025-03-31": 3.54, "2025-06-30": 3.86}
    am = dict(q(con, "select \"end\", value from quarters where ticker='MSFT' and "
                "metric='amortization_after_tax_per_share' and view='clean' and period_type='Q'"))
    eps_b = dict(eps)
    for e, v in fy25_ngaap.items():
        eps_b[e] = v + am[e]
    ends = sorted(e for e in eps if e in filed)
    outlier = {e for e in ends if etr.get(e) is not None and not 0.10 <= etr[e] <= 0.30}
    out = {"A": [], "B": [], "C": []}
    for d, px in price_rows:
        known = [e for e in ends if filed[e] <= d]
        if len(known) < 4:
            continue
        last4 = known[-4:]
        # require four consecutive quarters
        if (date.fromisoformat(last4[-1]) - date.fromisoformat(last4[0])).days > 280:
            continue
        a = sum(eps[e] for e in last4)
        b = sum(eps_b[e] for e in last4)
        out["A"].append((d, px / a))
        out["B"].append((d, px / b))
        if not outlier & set(last4):
            out["C"].append((d, px / b))
    return out, sorted(outlier)


# --------------------------------------------------------------------------------------
# 6. Valuation helpers
# --------------------------------------------------------------------------------------
def irr(price, flows):
    lo, hi = -0.9, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        pv = sum(f / (1 + mid) ** (t + 1) for t, f in enumerate(flows))
        lo, hi = (mid, hi) if pv > price else (lo, mid)
    return (lo + hi) / 2


def cal_dividends(rows):
    """Calendar 2027..2031 dividends: Mar/Jun/Sep at last Sep's rate, Dec at the new rate."""
    rates = {2026: DPS_RATE_FY27}
    for y in YEARS:
        rates[y] = rows[y]["dps_rate"]
    # rows[2027]["dps_rate"] is the rate declared Sep 2026; FY28's is declared Sep 2027, etc.
    return [3 * rates[y] + rates[y + 1] for y in range(2027, 2032)]


# --------------------------------------------------------------------------------------
# 7. Report
# --------------------------------------------------------------------------------------
ORIG = {"owner": [19.21, 23.32, 26.41, 29.88, 33.83, 38.32],
        "ngaap": [20.30, 24.60, 27.80, 31.41, 35.50, 40.11], "cy31": 36.08,
        "ttm": 17.06, "base": 17.233164}


def fmt(x, d=2):
    return f"{x:,.{d}f}"


def main():
    global PRICE, TTM_OWNER
    con = sqlite3.connect(DB)
    gaap, openai, clean, amort, full = ttm_bridge(con)
    assert abs(full - 18.513445) < 5e-6, full
    TTM_OWNER = full
    PRICE, pdate = q(con, "select close, date from prices where ticker='MSFT' order by date "
                     "desc limit 1")[0]
    t10, tdate = q(con, "select value, date from treasury where series='DGS10' order by date "
                   "desc limit 1")[0]
    price_rows = q(con, "select date, close from prices where ticker='MSFT' and date >= "
                   "'2016-12-15' order by date")

    print("## TTM bridge (FY26 Q2 - FY27 Q1), USD/share")
    for k, v in [("GAAP diluted", gaap), ("Remove net OpenAI gains", openai),
                 ("Clean EPS (owner_eps)", clean), ("After-tax amortization", amort),
                 ("Full owner EPS", full)]:
        print(f"| {k} | {v:.6f} |")
    print(f"\nPrice {PRICE} on {pdate}; DGS10 {t10}% on {tdate}; TTM P/E {PRICE / full:.2f}x")

    fy, q1 = calibrate()
    print("\n## Depreciation calibration (model vs filed)")
    print(f"FY24 {fy[2024]:.1f} vs 15.2 | FY25 {fy[2025]:.1f} vs 22.0 | FY26 {fy[2026]:.1f} vs "
          f"34.3 | Q1 FY27 {q1:.2f} vs 11.1")

    # Other income ex-OpenAI inside the TTM, pre-tax: FY26 Q2 9.971-10.000, Q3 0.942+0.019,
    # Q4 3.444-0.600 (incl. the $3.2B Anthropic gain, FY26 Q4 release), FY27 Q1 0.038-0.272
    # [filed: releases and 10-Q/10-K]; run-rate = Q2 FY27 guide -0.3 x 4 [filed: call].
    ttm_oth = (9.971 - 10.0) + (0.942 + 0.019) + (3.444 - 0.600) + (0.038 - 0.272)
    excess = (ttm_oth - (-1.2)) * (1 - 0.194) / 7.448
    print(f"\nTTM other income ex-OpenAI {ttm_oth:.3f}B vs run-rate -1.2B: excess "
          f"${excess:.2f}/share after tax at FY26 ETR 19.4%; TTM ex-excess "
          f"{full - excess:.2f}, P/E {PRICE / (full - excess):.2f}x")

    res = {n: run(n) for n in SCEN}
    for n, rows in res.items():
        qd = rows[2027]["q"]
        print(f"\n## {n.upper()} — FY27 by quarter (Q1 actual; Q2 on guidance)")
        for key, lab in [("rev", "Revenue"), ("azure", "Azure"), ("oi", "Operating income"),
                         ("dep", "Depreciation (model)"), ("eps", "Owner EPS")]:
            print(f"| {lab} | " + " | ".join(fmt(x) for x in qd[key]) + " |")
        print("| Op. margin | " + " | ".join(f"{o / r:.1%}" for o, r in zip(qd["oi"], qd["rev"]))
              + " |")
        print(f"\n## {n.upper()} — P&L (USD B; EPS USD)")
        print("| | " + " | ".join(f"FY{y % 100}" for y in YEARS) + " |")
        print("|---|" + "---:|" * len(YEARS))
        for key, lab, d in [("azure", "Azure", 1), ("rest", "Agents & Infra ex-Azure", 1),
                            ("dc", "Devices & Consumer", 1), ("rev", "Revenue", 1),
                            ("dep", "PP&E depreciation", 1), ("amort", "Intangible amort.", 2),
                            ("oi", "Operating income", 1), ("other", "Other inc. ex-OpenAI", 2),
                            ("ni", "Clean net income", 1), ("shares", "Diluted shares (B)", 3),
                            ("owner_eps", "Owner EPS", 2)]:
            print(f"| {lab} | " + " | ".join(fmt(rows[y][key], d) for y in YEARS) + " |")
        print("| Revenue growth | " + " | ".join(
            f"{rows[y]['rev'] / (rows[y - 1]['rev'] if y > 2027 else FY26['rev']) - 1:.1%}"
            for y in YEARS) + " |")
        print("| Azure share of revenue | " + " | ".join(
            f"{rows[y]['azure'] / rows[y]['rev']:.1%}" for y in YEARS) + " |")
        print("| Operating margin | " + " | ".join(f"{rows[y]['oi'] / rows[y]['rev']:.1%}"
                                                  for y in YEARS) + " |")
        print("| EBITDA margin (OI+dep+amort) | " + " | ".join(
            f"{(rows[y]['oi'] + rows[y]['dep'] + rows[y]['amort']) / rows[y]['rev']:.1%}"
            for y in YEARS) + " |")
        print("| Owner EPS growth | " + " | ".join(
            f"{rows[y]['owner_eps'] / (rows[y - 1]['owner_eps'] if y > 2027 else 17.810057) - 1:.1%}"
            for y in YEARS) + " |")
        print(f"\n### {n.upper()} — cash, sources and uses (USD B)")
        print("| | " + " | ".join(f"FY{y % 100}" for y in YEARS) + " |")
        print("|---|" + "---:|" * len(YEARS))
        for key, lab in [("capex", "Capex incl. finance leases"), ("capex_cash", "Cash PP&E"),
                         ("fl_add", "Finance-lease additions (noncash)"), ("ocf", "Operating cash flow"),
                         ("def_tax", "  of which deferred tax"), ("wc", "  of which working capital"),
                         ("fcf", "FCF (OCF - cash PP&E)"), ("sbc", "SBC"),
                         ("fcf_sbc", "FCF less SBC"), ("owner_ni", "Owner earnings (full)"),
                         ("gap", "Owner - (FCF-SBC)"), ("cash_begin", "Cash+STI, begin"),
                         ("other_inv", "Other investing"), ("dividends", "Dividends"),
                         ("buybacks", "Buybacks"), ("espp", "Stock issued (ESPP)"),
                         ("other_fin", "Other financing"), ("debt_issued", "Notes issued"),
                         ("debt_repaid", "Notes repaid"), ("fl_principal", "Finance-lease principal"),
                         ("new_debt", "New debt needed (plug)"), ("cash_end", "Cash+STI, end"),
                         ("debt_end", "Debt (face), end"), ("fl_end", "Finance-lease liab., end"),
                         ("net_cash", "Net cash (debt)"), ("net_cash_leases", "Net cash incl. leases")]:
            print(f"| {lab} | " + " | ".join(fmt(rows[y][key], 1) for y in YEARS) + " |")
        print("| Gap % of owner | " + " | ".join(f"{rows[y]['gap_pct']:.0%}" for y in YEARS) + " |")
        print("| Capex / revenue | " + " | ".join(f"{rows[y]['capex'] / rows[y]['rev']:.0%}"
                                                 for y in YEARS) + " |")
        print("| DPS paid in FY | " + " | ".join(fmt(rows[y]["dps_fy"]) for y in YEARS) + " |")
        print("| Gap bridge: cash capex - dep | " + " | ".join(
            fmt(rows[y]["bridge"]["growth_capex"], 1) for y in YEARS) + " |")
        print("| Gap bridge: - deferred tax | " + " | ".join(
            fmt(rows[y]["bridge"]["def_tax"], 1) for y in YEARS) + " |")
        print("| Gap bridge: - working capital | " + " | ".join(
            fmt(rows[y]["bridge"]["wc"], 1) for y in YEARS) + " |")
        print("| Gap bridge: - tax on amort. | " + " | ".join(
            fmt(rows[y]["bridge"]["amort_tax"], 1) for y in YEARS) + " |")

    # owner P/E history
    hist, outl = pe_history(con, price_rows)
    print("\n## Owner P/E history (daily close / TTM owner EPS known that day)")
    print(f"ETR outlier quarters excluded in C: {outl}")
    for k, lab in [("A", "terminal series as stored (mixed basis)"),
                   ("B", "FY25 quarters on the ex-OpenAI basis"),
                   ("C", "B, excluding windows that contain an ETR-outlier quarter")]:
        v = [x for _, x in hist[k]]
        print(f"{k} {lab}: {hist[k][0][0]}..{hist[k][-1][0]}, n={len(v)}, median "
              f"{statistics.median(v):.1f}x, p25 {statistics.quantiles(v, n=4)[0]:.1f}x, "
              f"p75 {statistics.quantiles(v, n=4)[2]:.1f}x")
    med = statistics.median(x for _, x in hist["B"])

    cur = PRICE / full
    exit_rule = min(med, 25.0, cur)
    print(f"\nExit rule: min(median B {med:.1f}, 25, current {cur:.2f}) = {exit_rule:.2f}x")

    print("\n## IRR (Dec 15 2026 -> Dec 2031), dividends + exit on CY2031 owner EPS")
    mults = [20.0, 22.0, round(exit_rule, 1), round(PRICE / (full - excess), 1), 25.0]
    print("| Scenario | FY31 | FY32 | CY2031 EPS | " + " | ".join(f"{m}x" for m in mults) + " |")
    for n, rows in res.items():
        cy = 0.5 * rows[2031]["owner_eps"] + 0.5 * rows[2032]["owner_eps"]
        divs = cal_dividends(rows)
        irrs = [irr(PRICE, divs[:-1] + [divs[-1] + m * cy]) for m in mults]
        print(f"| {n} | {rows[2031]['owner_eps']:.2f} | {rows[2032]['owner_eps']:.2f} | "
              f"{cy:.2f} | " + " | ".join(f"{x:.1%}" for x in irrs) + " |")
        print(f"|   dividends CY27-31 | " + ", ".join(f"{d:.2f}" for d in divs) + " |")
    b = res["base"]
    g = (b[2031]["owner_eps"] / b[2027]["owner_eps"]) ** 0.25 - 1
    pe27 = PRICE / b[2027]["owner_eps"]
    print(f"\nGate: FY27 base owner P/E {pe27:.1f}x; TTM {cur:.1f}x; FY27->31 CAGR {g:.1%}; "
          f"PEG {pe27 / (min(g, 0.20) * 100):.2f}")
    g28 = (b[2031]["owner_eps"] / b[2028]["owner_eps"]) ** (1 / 3) - 1
    print(f"FY28->31 CAGR {g28:.1%}; TTM->CY2031 CAGR "
          f"{((0.5 * b[2031]['owner_eps'] + 0.5 * b[2032]['owner_eps']) / full) ** (1 / 5) - 1:.1%}")
    # reverse DCF: constant owner-EPS growth from TTM that gives 15% at the rule multiple
    divs = cal_dividends(b)
    lo, hi = -0.2, 0.5
    for _ in range(100):
        mid = (lo + hi) / 2
        cy = full * (1 + mid) ** 5
        r = irr(PRICE, divs[:-1] + [divs[-1] + exit_rule * cy])
        lo, hi = (mid, hi) if r < 0.15 else (lo, mid)
    print(f"Reverse DCF: owner EPS must compound {lo:.1%}/yr from TTM to CY2031 for 15% at "
          f"{exit_rule:.1f}x (base path: "
          f"{((0.5 * b[2031]['owner_eps'] + 0.5 * b[2032]['owner_eps']) / full) ** 0.2 - 1:.1%})")
    mcap = PRICE * 7.426194552
    print(f"Spread: TTM FCF-SBC 47.401 / mkt cap {mcap:,.0f} = {47.401 / mcap:.2%}; minus 10y "
          f"{t10}% = {47.401 / mcap - t10 / 100:.2%}")
    for lab, e, m in [("EPS flat, 20x", full, 20.0), ("EPS -15%, current multiple", full * 0.85, cur),
                      ("EPS -15%, 20x", full * 0.85, 20.0)]:
        px = e * m
        print(f"Stress {lab}: price {px:.0f}, 5-yr return {(px / PRICE) ** 0.2 - 1:.1%}/yr "
              f"(ex dividends)")

    print("\n## Original report vs proposal (owner EPS)")
    print("| | FY27 | FY28 | FY29 | FY30 | FY31 | FY32 | CY2031 |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    print("| Original owner EPS (double SBC) | " + " | ".join(fmt(x) for x in ORIG["owner"])
          + f" | {ORIG['cy31']:.2f} |")
    ng = [x + AMORT[y] * 0.8 / 7.43 for x, y in zip(ORIG["ngaap"], YEARS)]
    print("| Original non-GAAP + after-tax amort. (reference only) | "
          + " | ".join(fmt(x) for x in ng) + f" | {0.5 * ng[4] + 0.5 * ng[5]:.2f} |")
    for n, rows in res.items():
        e = [rows[y]["owner_eps"] for y in YEARS]
        print(f"| Proposal {n} | " + " | ".join(fmt(x) for x in e)
              + f" | {0.5 * e[4] + 0.5 * e[5]:.2f} |")
    # IRR walk from the original report's base to this proposal's base, one change at a time
    od = [3.92 * 1.10 ** k for k in range(1, 6)]  # report: $3.92 growing 10%, untaxed
    bd = cal_dividends(b)
    cy_b = 0.5 * b[2031]["owner_eps"] + 0.5 * b[2032]["owner_eps"]
    ref = 0.5 * ng[4] + 0.5 * ng[5]
    steps = [("Original: $441.60, 25x, CY31 36.08, report dividends", 441.60, od, 36.08, 25.0),
             ("Price of record -> $422.28 (Dec 15 close)", PRICE, od, 36.08, 25.0),
             ("Exit 25x -> 22.8x (current multiple on corrected TTM)", PRICE, od, 36.08, 22.8),
             ("Dividends -> declared $0.98/qtr +8%", PRICE, bd, 36.08, 22.8),
             (f"Remove the second SBC deduction -> CY31 {ref:.2f}", PRICE, bd, ref, 22.8),
             (f"Driver-built base path -> CY31 {cy_b:.2f}", PRICE, bd, cy_b, 22.8)]
    print("\n## IRR walk (original -> proposal base)")
    for lab, px, dv, e, m in steps:
        print(f"| {lab} | {irr(px, dv[:-1] + [dv[-1] + m * e]):.1%} |")

    # what the depreciation ramp costs: base with the FY27 operating margin held
    m27 = b[2027]["oi"] / b[2027]["rev"]
    held = []
    for y in (2031, 2032):
        r = b[y]
        oi = r["rev"] * m27
        held.append(((oi + r["other"]) * (1 - r["tax"]) + r["amort"] * (1 - r["tax"])) / r["shares"])
    print(f"\nBase with FY27 operating margin {m27:.1%} held: FY31 {held[0]:.2f}, FY32 "
          f"{held[1]:.2f}, CY2031 {sum(held) / 2:.2f} (vs {0.5 * b[2031]['owner_eps'] + 0.5 * b[2032]['owner_eps']:.2f})")
    print("Base depreciation / revenue: " + ", ".join(
        f"FY{y % 100} {b[y]['dep'] / b[y]['rev']:.1%}" for y in YEARS) + f"; FY26 {34.3 / 331.839:.1%}")


if __name__ == "__main__":
    main()
