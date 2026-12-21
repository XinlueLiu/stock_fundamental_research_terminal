# MSFT — Driver-built forecast proposal, FY27–FY32 (Dec 15, 2026)

**What this is.** A proposal for review, not an adopted forecast. It rebuilds owner EPS from
drivers on the corrected FY27 Q1 TTM base instead of rescaling the Dec 6 report's $17.23 path.
Phases run: Phase 2 (base year, forecast, cash, sources and uses) and Phase 3 for context
(exit-multiple rule, IRR, gate). No entry price, trading, sizing or portfolio content.
Phases 3.5 and 4 are not authorized and are not run.

- **Prior file:** `MSFT-Phases-1-4-Dec6-2026.md` (Dec 6 run, Dec 13 light refresh). 9 days since
  the run and 2 since the refresh; no earnings since Oct 28. The prior file is unchanged.
- **Script:** `MSFT_forecast_Dec15_2026.py` (same folder, standard library only). It reads
  `data/terminal.db` and asserts the TTM bridge equals 18.513445 before printing anything.
  Every number below comes from its output.
- **Price of record:** $422.28, the Dec 15, 2026 close (`prices`, Tiingo). Shares outstanding
  7,426.2M at Sep 30 [filed] → market cap ~$3.14T. **10-year Treasury:** 4.86% (DGS10,
  Dec 14, `treasury`, FRED).
- **Labels:** [filed] read in a filing, release or the Oct 28 call · [derived] arithmetic on
  filed inputs · [model] assumption, with its reason · [cf] carried from the Dec 6 report,
  not re-read · [3P] third party.
- **Read in full this run:** the framework (Parts 7–8), the Dec 6 report, `research-audit/MSFT.md`,
  decisions 99/100/103/111/236, `companies/MSFT/scenarios.yaml`, the Oct 28 call transcript
  (microsoft.com). Read by extraction: the FY27 Q1 10-Q and 8-K Ex. 99.1, the FY26 10-K, the
  FY26 Q1–Q4 releases, and the Sep 2 recast 8-K Ex. 99.1. Fetched from sec.gov (not in the
  local cache): the Nov 4 notes 8-K. **Not read:** the outlook slide decks, the Q2 10-Q
  (not filed yet), current consensus.

---

## Bottom line

- **Base owner EPS:** FY27 **$20.02** → FY32 **$33.07**. Calendar-2031 EPS is **$31.33**,
  against the original report's $36.08. FY27→31 CAGR 10.3%; TTM→CY2031 11.1%.
- **Why it is lower:** depreciation. The capex program (FY27 ~$209B including finance leases)
  lifts PP&E depreciation from 10.3% of revenue in FY26 to ~25% by FY32. Operating margin
  falls from 46.9% to 40.4% even as EBITDA margin rises with the Azure mix. If the FY27
  margin were held, CY2031 would be $36.25, roughly where the original report landed.
- **IRR at $422.28** (5 years, dividends + exit on CY2031): **base 12.0%**, bear 1.0%,
  bull 18.4%. All at **22.8x**, the rule exit set by the current multiple on the corrected TTM.
  The base is below the 15% threshold. **Gate:** owner P/E passes (21.1x FY27, 22.8x TTM).
  **PEG fails narrowly** at 2.06 (limit 2.0), which is a veto.
- **Cash cross-check:** owner earnings exceed FCF less SBC by 72% in FY27, shrinking to 12% in
  FY32 (base). Every year is above the 10% flag. The gap is growth capex (cash PP&E minus
  depreciation) net of deferred tax. It is explained, not forced.

---

## 1. Base year: corrected TTM (FY26 Q2 – FY27 Q1)

Read from `quarters` (decisions 100 and 103). The script asserts the total.

| Step | USD/share | Source |
|---|---:|---|
| GAAP diluted EPS, sum of four quarters | 19.156612 | [filed] Q2 5.16, Q3 4.27, Q1 4.92; Q4 = $35,766M / 7,441M [derived] |
| Remove signed after-tax OpenAI impacts | −1.106915 | [filed] +7,583 / −14 / +480 / +207 $M, per quarter's diluted shares |
| **Clean EPS** (`owner_eps`) | 18.049697 | [derived] |
| After-tax acquired-intangible amortization | +0.463748 | [derived] at each quarter's GAAP ETR |
| **Full owner EPS** (`owner_eps_full`) | **18.513445** | [derived]. GAAP already expenses SBC, so there is no second deduction |

**Flag (R3: left in, labelled, sensitivity shown).** Other income ex-OpenAI in the TTM is
+$3.542B pre-tax: Q2 −0.029, Q3 +0.961, Q4 +2.844 (includes the **$3.2B Anthropic gain**
named in the FY26 Q4 release), Q1 −0.234 [filed]. Microsoft's guided run-rate is about
−$0.3B a quarter [filed: call]. The excess is **~$0.51/share** after tax. On a TTM without it
(~$18.00), the current multiple would be 23.5x instead of 22.8x. Microsoft does not adjust for
it, so neither does the base. The IRR grid shows 23.5x as well.

---

## 2. Drivers and the assumption table

Fiscal years end June 30. Revenue uses the FY27 recast segments: Agents and Infra (A&I), split
into Azure and the rest (M365 cloud, productivity and server licensing, Industry solutions,
Frontier and support), plus Devices and Consumer (D&C). FY26 base by quarter comes from the
Sep 2 recast 8-K [filed]. The scenarios are correlated: weaker AI demand goes with weaker AI
pricing, lower mix gains, shorter asset lives, a later capex cut and fewer buybacks.

### 2.1 FY27 (Q1 actual, Q2 on guidance, H2 driven)

| Driver | Bear | Base | Bull | Evidence |
|---|---|---|---|---|
| Q2 Azure growth (cc ≈ reported) | 47% | 49.5% | 51% | [filed] guide 49–50% cc; FX "no meaningful impact". Q1 beat its 44–45% guide by ~3 pts. Bear: Q2 relies on efficiency gains "we need to find" while 3P GPU deliveries slip to H2 |
| Q2 A&I ex-Azure YoY | +8.5% | +10.0% | +11.0% | [derived] guide A&I $80.1–80.7B less the Azure guide → ~+10% |
| Q2 D&C revenue | $15.7B | $16.15B | $16.4B | [filed] guide $15.9–16.4B; Windows OEM −mid-30s, "range wider than normal" |
| Q2 operating income | $44.4B | $45.2B | $45.7B | [filed] guide: revenue $96.0–97.1B, COGS $32.7–32.9B, opex $18.5–18.6B. Bear/bull flex at ~50% of the revenue difference [model] |
| Q2 other income ex-OpenAI; ETR | −$0.35B; 20% | −$0.30B; 20% | −$0.25B; 20% | [filed] guide ~−$300M; ETR ~20% |
| H2 Azure YoY (Q3, Q4) | 38%, 32% | 43%, 40% | 49%, 47% | [filed] "strong prior-year comparable" (FY26 Q3 40%, Q4 42% recast); 3P capacity shifts into H2; demand exceeds supply [model rates] |
| H2 A&I ex-Azure YoY | +8% | +10.5% | +12% | [filed] M365 commercial cloud guided ~19% cc for Q2, "accelerate through the year". Industry solutions slows; P&SL declines [model] |
| H2 EBITDA margin (Q3, Q4) | 60.0%, 59.0% | 61.3%, 60.5% | 62.0%, 61.5% | [derived] FY26 Q3 58.5%, Q4 57.7%; Q1 FY27 +3.0 pts YoY; Q2 guide implies ~60.3% |
| Capex incl. finance leases, Q2/Q3/Q4 | 50/52/53 | 51/55/58 | 53/58/62 | [filed] Q2 "over $50B"; calendar-2026 ~$170B; H2 "accelerate". Q1 = $39.367B cash + $5.192B leases [filed] |

**FY27 by quarter, base:** revenue 92.28 / 96.57 / 97.96 / 106.05; operating margin
49.8% / 46.8% / 46.4% / 45.0%; owner EPS 5.00 / 4.90 / 4.93 / 5.18 = **$20.02**. The Q2
margin sits "down slightly YoY" against 47.1%, as guided.

### 2.2 FY28–FY32

| Driver | Bear | Base | Bull | Reason |
|---|---|---|---|---|
| Azure growth FY28→32 | 22, 15, 12, 10, 9% | 32, 25, 20, 17, 15% | 40, 32, 25, 21, 18% | [model] Commercial RPO $677B (+73%), ~30% due within 12 months, duration 2.3 years [filed]. No multi-year target exists, so no 7.8 haircut applies. Bear = AI demand or pricing disappoints (D2/D3); bull = capacity sells out at today's pace |
| A&I ex-Azure growth | 7, 6, 5, 5, 4% | 10, 9.5, 9, 8.5, 8% | 12, 11.5, 11, 10, 10% | [model] FY27 Q1 +11.1% [derived]; seats +5%, ARPU-led [filed]. Bear = D1 (front end moves off Office; seats flatten) |
| D&C growth | 0–1% | 3% | 5% | [model] FY26 recast +1.2% [derived]; ads +12% ex-TAC vs Windows OEM down |
| EBITDA margin rule | FY26 58.5% + 0.20 × Δ Azure share − 1 pt | + 0.337 × Δ share | + 0.505 × Δ share (cap 68%) | [derived] slope 0.60 (FY25→26) and 0.41 (Q1→Q1), average 0.505; includes opex leverage. Base takes two-thirds (7.8 haircut by analogy). Bear subtracts 1 pt for AI price competition [model] |
| → EBITDA margin FY28 / FY32 | 59.5% / 60.9% | 62.4% / 65.9% | 65.1% / 68.0% | output |
| Capex incl. leases FY28→32 ($B) | 205, 180, 165, 160, 160 | 235, 245, 250, 255, 260 | 265, 285, 300, 310, 320 | [model] Commitments limit any cut: $364.6B of uncommenced leases FY27–FY34, $194.1B purchase commitments, $34.6B construction [filed]. Capex/revenue falls from 53% (FY27) to 28/35/36% (FY32) |
| Finance-lease share of capex | 16% | 16% | 16% | [derived] CFO: $7.4B of $45.2B in Q1. The lease note shows $5.192B; see Not verified |
| Short-lived share / life (FY28+ vintages) | 75% / 5 yrs | 70% / 6 yrs | 65% / 6 yrs | [filed] "roughly three quarters" short-lived in Q1 (used for all FY27 vintages); servers "two to six years" (10-K). The July outlook mentions a "useful life update" that the filings read here do not describe |
| GAAP tax rate | 21% | 20% | 19% | [filed] ETR 19.4% FY26, 20.3% Q1, ~20% Q2 guide |
| Diluted shares per year | 0% | −0.3% | −0.5% | [filed] 7,466M → 7,446M YoY (−0.27%). Buybacks = SBC + ESPP + retirements at a constant-multiple price [model] |
| Dividend growth (declared rate) | 5% | 8% | 10% | [filed] $0.91 → $0.98 (+7.7%) Sep 2026; $0.83 → $0.91 (+9.6%) Sep 2025 |
| SBC growth | 3% | 5% | 7% | [filed] FY26 $12.4B (+3.6%), TTM $12.6B. Cash flow only; GAAP already expenses it |

### 2.3 Common to all scenarios

| Item | Value | Label |
|---|---|---|
| Intangible amortization FY27–FY31 | 3.144, 2.173, 1.962, 1.490, 1.141 | [filed] 10-Q intangibles note (FY27 = Q1 $1.0B + $2.144B) |
| Amortization FY32 | 1.0 | [model] $8.841B "thereafter" spread over ~9 years |
| Depreciation engine | 60% short-lived over 6 years (1-quarter lag) and 40% long-lived over 15 years (6-quarter lag) for FY21–FY26 vintages, plus a legacy run-off | [derived] calibrated to filed depreciation: FY24 14.7 vs 15.2, FY25 22.2 vs 22.0, FY26 34.4 vs 34.3, Q1 FY27 10.8 vs 11.1 (±3%). The fit is not unique: 5-year lives with longer lags fit about as well |
| Other income ex-OpenAI, FY28+ | 4.0% × cash+STI − 4.5% × finance-lease liability − 29% × gross debt coupon | [derived] Q1: interest income $744M on ~$70.7B (4.2%); lease rate 4.5% [filed]; ~$101M of a ~$351M coupon expensed (the rest capitalized) |
| New notes | $25.0B issued Nov 4, 2026; fixed 4.85–6.35%; blended 5.5% | [filed] 8-K 0001193125-26-447173. Tranche maturity months not read: assumed November [model] |
| Debt maturities | FY27 9.25; FY29 2.0 + 3.0 new; FY30 4.25 new; FY31 0.5; FY32 3.25 new | [filed] 10-K Note 10 plus the 8-K tranches |
| Deferred tax | 0.17 × (cash PP&E − book depreciation) | [derived] FY26 13.9 vs 14.2 filed; Q1 4.8 vs 4.6. Reverses when depreciation exceeds capex |
| Working capital | −7% × Δ revenue | [derived] FY24–FY26 sum |
| Other investing | FY27 −$20B (−$12.9B in Q1, "to facilitate the purchase of components"; FY26 −$19.9B) plus the −$1.0B unfunded OpenAI commitment; −$10B a year after | [filed] history; [model] forward |
| Cash floor before new debt | $40B cash + STI | [model] never binds |

---

## 3. Owner EPS paths

| Owner EPS (USD) | FY27 | FY28 | FY29 | FY30 | FY31 | FY32 | **CY2031** |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bear | 18.89 | 17.86 | 17.36 | 17.13 | 17.47 | 19.42 | **18.45** |
| **Base** | **20.02** | **22.16** | **24.50** | **26.79** | **29.58** | **33.07** | **31.33** |
| Bull | 20.77 | 25.42 | 30.34 | 34.53 | 38.93 | 44.26 | **41.59** |

CY2031 = half FY31 + half FY32, as in the original report. FY27 is the first year after the base
TTM ($18.51) and is not depressed: it is the anchor.

### Base P&L (USD B)

| | FY27 | FY28 | FY29 | FY30 | FY31 | FY32 |
|---|---:|---:|---:|---:|---:|---:|
| Azure | 147.6 | 194.8 | 243.6 | 292.3 | 342.0 | 393.3 |
| A&I ex-Azure | 183.7 | 202.0 | 221.2 | 241.1 | 261.6 | 282.5 |
| D&C | 61.6 | 63.4 | 65.3 | 67.3 | 69.3 | 71.4 |
| **Revenue** | 392.9 | 460.3 | 530.1 | 600.7 | 672.9 | 747.2 |
| Growth | 18.4% | 17.2% | 15.2% | 13.3% | 12.0% | 11.0% |
| Azure share | 37.6% | 42.3% | 45.9% | 48.7% | 50.8% | 52.6% |
| EBITDA margin | 61.1% | 62.4% | 63.7% | 64.6% | 65.3% | 65.9% |
| PP&E depreciation | 52.7 | 80.0 | 107.7 | 137.3 | 164.9 | 189.3 |
| Depreciation / revenue | 13.4% | 17.4% | 20.3% | 22.9% | 24.5% | 25.3% |
| Intangible amortization | 3.14 | 2.17 | 1.96 | 1.49 | 1.14 | 1.00 |
| **Operating income** | 184.2 | 205.3 | 227.8 | 249.1 | 273.4 | 302.2 |
| Operating margin | 46.9% | 44.6% | 43.0% | 41.5% | 40.6% | 40.4% |
| Other income ex-OpenAI | −1.13 | −2.09 | −3.43 | −3.79 | −2.80 | −0.35 |
| Clean net income (20% tax) | 146.4 | 162.6 | 179.5 | 196.2 | 216.5 | 241.5 |
| + after-tax amortization = owner earnings | 148.9 | 164.3 | 181.1 | 197.4 | 217.4 | 242.3 |
| Diluted shares (B) | 7.438 | 7.415 | 7.393 | 7.371 | 7.349 | 7.327 |
| **Owner EPS** | 20.02 | 22.16 | 24.50 | 26.79 | 29.58 | 33.07 |
| Growth | 12.4% | 10.7% | 10.5% | 9.4% | 10.4% | 11.8% |

The base never needs new debt. Cash builds after FY29. FY32 other income turns nearly flat
because interest on that cash offsets lease interest.

**Bear** (operating margin 45.6% → 31.5%): FY28 revenue +11.5% while depreciation rises $31B.
Owner EPS falls through FY30. The FY32 rebound comes from capex cuts and from interest on
$379B of cash that buybacks do not use. **Bull** (47.5% → 44.5%): revenue +21% in FY28 and
an EBITDA margin capped at 68% from FY30.

**Consensus check [cf, not re-read]:** FY27 non-GAAP $20.39 (Nov 7, 3P, carried twice) is
about $20.7 on the owner basis. The base is ~3% lower, and the difference is H2 depreciation.
FY28 consensus ~$24.6 [cf] (~$24.9 owner) is ~11% above the base. The base FY28 margin falls
2.3 pts on +$27B of depreciation. The consensus margin assumption was not read.

---

## 4. Cash: capex, FCF, sources and uses

### Base (USD B)

| | FY27 | FY28 | FY29 | FY30 | FY31 | FY32 |
|---|---:|---:|---:|---:|---:|---:|
| Capex incl. finance leases | 208.6 | 235.0 | 245.0 | 250.0 | 255.0 | 260.0 |
| of which cash PP&E | 177.1 | 197.4 | 205.8 | 210.0 | 214.2 | 218.4 |
| of which finance-lease additions (noncash) | 31.4 | 37.6 | 39.2 | 40.0 | 40.8 | 41.6 |
| Operating cash flow | 231.8 | 273.3 | 315.0 | 357.2 | 401.3 | 447.8 |
| · deferred tax inside OCF | 21.2 | 20.0 | 16.7 | 12.4 | 8.4 | 4.9 |
| · working capital inside OCF | −4.3 | −4.7 | −4.9 | −4.9 | −5.1 | −5.2 |
| **FCF** (OCF − cash PP&E) | 54.7 | 75.9 | 109.2 | 147.2 | 187.1 | 229.4 |
| SBC | 12.8 | 13.3 | 14.0 | 14.7 | 15.4 | 16.2 |
| **FCF less SBC** | 41.9 | 62.6 | 95.2 | 132.5 | 171.7 | 213.2 |
| Cash + STI, begin | 76.8 | 70.3 | 71.2 | 93.9 | 148.7 | 240.1 |
| Other investing | −21.0 | −10.0 | −10.0 | −10.0 | −10.0 | −10.0 |
| Dividends | −28.6 | −30.7 | −33.1 | −35.6 | −38.4 | −41.3 |
| Buybacks (incl. withholding) | −21.9 | −26.8 | −28.8 | −30.7 | −32.9 | −35.5 |
| Stock issued (ESPP) | +2.1 | +2.2 | +2.3 | +2.4 | +2.6 | +2.7 |
| Other financing | −2.5 | −2.5 | −2.5 | −2.5 | −2.5 | −2.5 |
| Notes issued / repaid | +25.0 / −9.2 | 0 / 0 | 0 / −5.0 | 0 / −4.2 | 0 / −0.5 | 0 / −3.2 |
| Finance-lease principal | −5.1 | −7.1 | −9.5 | −11.8 | −13.9 | −16.0 |
| New debt needed | 0 | 0 | 0 | 0 | 0 | 0 |
| **Cash + STI, end** | 70.3 | 71.2 | 93.9 | 148.7 | 240.1 | 363.6 |
| Debt (face), end | 61.9 | 61.9 | 56.9 | 52.6 | 52.1 | 48.9 |
| Finance-lease liabilities, end | 92.9 | 123.4 | 153.1 | 181.3 | 208.1 | 233.7 |
| Net cash (debt) | 8.4 | 9.3 | 37.0 | 96.0 | 188.0 | 314.7 |
| Net cash incl. leases | −84.5 | −114.0 | −116.0 | −85.2 | −20.2 | 80.9 |
| DPS paid in FY (USD) | 3.85 | 4.16 | 4.49 | 4.85 | 5.23 | 5.65 |

FY27 FCF of $54.7B is consistent with "free cash flow positive in FY27" [filed: call] and with
Q1's $18.6B. Operating leases (the larger share of the $364.6B uncommenced) run through
operating expense and sit inside the EBITDA margin, not capex.

**Bear:** FCF 54.8 → 183.3, cash 74.3 → 379.2, net cash incl. leases −79 → +151, no new
debt. **Bull:** FCF 53.6 → 281.2. Cash dips to 59.3 in FY28 (net debt 2.6 before leases), then
reaches 399.5, with no new debt. **R5:** none of the cash built from FY29 is credited in the
IRR. That uncredited cash is conservatism, and it is large in the later years of every case.

### Cash cross-check: owner earnings vs FCF less SBC (all years flag > 10%)

| Base | FY27 | FY28 | FY29 | FY30 | FY31 | FY32 |
|---|---:|---:|---:|---:|---:|---:|
| Owner earnings | 148.9 | 164.3 | 181.1 | 197.4 | 217.4 | 242.3 |
| FCF less SBC | 41.9 | 62.6 | 95.2 | 132.5 | 171.7 | 213.2 |
| **Gap (% of owner)** | **72%** | **62%** | **47%** | **33%** | **21%** | **12%** |
| Explained by: cash PP&E − depreciation | +124.5 | +117.4 | +98.1 | +72.7 | +49.3 | +29.1 |
| − deferred tax | −21.2 | −20.0 | −16.7 | −12.4 | −8.4 | −4.9 |
| − working capital | +4.3 | +4.7 | +4.9 | +4.9 | +5.1 | +5.2 |
| − tax on amortization | −0.6 | −0.4 | −0.4 | −0.3 | −0.2 | −0.2 |

Bear gap: 70%, 56%, 26%, 1%, −15%, −17%. The sign turns once cash capex falls below
depreciation. Bull: 74% → 18%.

**Read:** the gap is the build-out, not an earnings-quality problem in the definition. The
risk is that owner earnings assume the depreciation lives are right. If AI assets last fewer
years than booked, book earnings overstate the steady state; that is what the bear's 5-year
lives test. Separately, finance-lease additions (~$31–42B a year) are capex in all but cash.
Subtracting lease principal widens the gap a little more. The filed TTM shows the same pattern:
FCF less SBC of $47.4B against $137.8B of owner earnings (sum of `owner_net_income_full`).

---

## 5. Original report vs proposal

| Owner EPS | FY27 | FY28 | FY29 | FY30 | FY31 | FY32 | CY2031 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original (Dec 6; SBC deducted twice) | 19.21 | 23.32 | 26.41 | 29.88 | 33.83 | 38.32 | 36.08 |
| Original non-GAAP + after-tax amortization (reference only, not adopted) | 20.64 | 24.83 | 28.01 | 31.57 | 35.62 | 40.22 | 37.92 |
| **Proposal base** | 20.02 | 22.16 | 24.50 | 26.79 | 29.58 | 33.07 | **31.33** |
| Proposal bear / bull CY2031 | | | | | | | 18.45 / 41.59 |

| Item | Original | Proposal | Why |
|---|---|---|---|
| Base TTM | $17.06 report / $17.23 yaml | **$18.513445** | OpenAI inputs corrected; SBC no longer deducted twice (audit, decision 100) |
| Method | Non-GAAP EPS: FY27 [mine], FY28 consensus, then +13% a year | Segments → EBITDA margin → depreciation from capex → tax → shares | The original never modelled depreciation, so a 13% EPS CAGR coexisted with a capex/revenue ratio near 50% |
| FY27 | 20.30 non-GAAP | 20.02 owner (~19.6 non-GAAP) | H2 depreciation +$5B YoY a quarter; margins about flat YoY |
| FY28 | 24.60 consensus (+21%) | 22.16 (+10.7%) | Depreciation rises $27B against +$67B of revenue; operating margin −2.3 pts |
| FY29+ | +13% a year | +9–12% a year | Depreciation/revenue climbs from 13% to 25%. With the FY27 margin held, CY2031 = $36.25 |
| SBC | 3.4% of the path, deducted again | Expensed once in GAAP | +$1.84 at CY2031 |
| Dividends | $3.92 +10% a year | $0.98/qtr declared, +8% a year | Filed rate and its recent growth |
| Exit multiple | 25x (TTM 25.9x on the wrong base) | **22.8x** | The current multiple on the corrected TTM at $422.28 now binds |
| Price | $441.60 (Dec 10) | $422.28 (Dec 15) | Tiingo close in `prices` |

**IRR walk, original → proposal base:**

| Step | IRR |
|---|---:|
| Original: $441.60, 25x, CY2031 $36.08, report dividends | 16.2% (reproduces the report) |
| Price → $422.28 | 17.3% |
| Exit 25x → 22.8x | 15.2% |
| Dividends → $0.98/qtr +8% | 15.1% |
| Remove the second SBC deduction (CY2031 → $37.92) | 16.2% |
| **Driver-built base path (CY2031 → $31.33)** | **12.0%** |

R9 split of the change: the price/rate lines move the result one way; the method correction
(SBC basis) and the new model move it the other. This is one method correction plus a rebuild
from filings, not two corrections in a row.

---

## 6. Phase 3 for context (no entry price)

### 6.1 Exit multiple (rule 7.4)

**10-year owner P/E history.** Method: each daily close in `prices` divided by the TTM
`owner_eps_full` from the four latest quarters filed by that day. The filed date is the first
10-Q or 10-K `NetIncomeLoss` fact for that period end in `facts`.

| Variant | Window | Median | P25–P75 |
|---|---|---:|---|
| A: terminal series as stored | 2017-08-02 → 2026-12-15 (n = 2,356) | 32.4x | 27.0–35.6x |
| B: A with FY25 quarters on the ex-OpenAI basis (filed non-GAAP EPS + amortization) | same | **32.4x** | 27.0–35.5x |
| C: B without windows containing an ETR-outlier quarter (FY17 Q4, FY18 Q2, FY19 Q4, FY22 Q1) | 2019-01-30 → (n = 1,479) | 33.1x | 28.2–35.2x |

**Limits:**
- Prices start 2017-01-03 and the first full TTM is known on 2017-08-02, so the window is
  9.4 years.
- The owner series has basis breaks (decision 99): OpenAI losses before FY25 are not removed,
  and tax one-offs (TCJA in FY18 Q2, and others) are not adjusted, only excluded in C.
- The median does not bind in any variant, so these breaks do not change the result.

| Test | Value |
|---|---|
| 10-year median (B) | 32.4x |
| Cap | 25x |
| Current multiple on corrected TTM ($422.28 / $18.513) | **22.81x** (23.46x without the ~$0.51 non-operating excess) |
| Deceleration test (two consecutive quarters) | **Not triggered.** Revenue YoY 16.7 → 18.3 → 17.7 → **18.8%**. Same-basis owner EPS (Microsoft non-GAAP + amortization) YoY 21.4 → 19.1 → 20.4 → **16.4%**: one deceleration after an acceleration. FY26 Q4 is flattered by the $3.2B Anthropic gain. Without it (taxed at ~20%, an assumption; the release gives no after-tax figure), Q4 is ~12% and Q1 FY27 re-accelerates. Neither reading has two in a row |
| **Exit multiple** | **22.8x** (fixed at the research date) |

### 6.2 IRR (Dec 15, 2026 → Dec 2031; dividends + exit on CY2031 owner EPS; at $422.28)

| Scenario | CY2031 EPS | 20x | 22x | **22.8x (rule)** | 23.5x (TTM ex-excess) | 25x |
|---|---:|---:|---:|---:|---:|---:|
| Bear | 18.45 | −1.6% | 0.3% | **1.0%** | 1.6% | 2.8% |
| **Base** | 31.33 | 9.2% | 11.2% | **12.0%** | 12.6% | 14.0% |
| Bull | 41.59 | 15.4% | 17.6% | **18.4%** | 19.1% | 20.6% |

Calendar dividends: base 4.00, 4.32, 4.66, 5.04, 5.44 (Mar/Jun/Sep at last September's rate,
Dec at the new rate). No probability weights: `scenarios.yaml` leaves them null.

**The base is below the 15% threshold (12.0%). The threshold is reported apart from the gate.**

| Check | Result |
|---|---|
| Gate: owner P/E ≤ 25x | **Pass**: 21.1x FY27 base, 22.8x TTM |
| Gate: PEG ≤ 2.0 (FY27 P/E ÷ FY27→31 owner CAGR 10.3%) | **Fail: 2.06** (TTM basis 22.8 / 11.1 = 2.05). A veto, narrow |
| Reverse DCF | 15% at 22.8x needs owner EPS to compound **14.1%/yr** from TTM to CY2031; the base gives 11.1% |
| Re-rating test (one step down, 22x) | Base 11.2%, above 10%: not flagged as multiple-compression sensitive |
| Stress (5-yr, ex dividends) | EPS flat at 20x: $370, −2.6%/yr · EPS −15% at 22.8x: $359, −3.2%/yr · both: $315, −5.7%/yr |
| Spread cross-check | TTM FCF less SBC $47.4B / $3.14T = 1.51%, minus 4.86% = **−3.35%**. Not usable: not a normalized FCF year (capex ramp) |
| Trim and sell-most lines (Treasury +3 = 7.86%; Treasury 4.86%) | Base 12.0% is above both |

---

## 7. What would change this most

1. **Revenue per capex dollar.** Base Azure FY32 is $393B on ~$1.45T of FY27–32 capex.
   Azure growth ±5 pts in every year FY28–32 moves base CY2031 to $38.12 / $25.45 (from
   $31.33), with the margin rule moving alongside.
2. **Asset lives.** 5-year short-lived lives on FY27+ vintages (base otherwise unchanged) raise
   depreciation 3–15% a year and cut CY2031 to $28.95 (−$2.38). Microsoft's "useful life
   update" is unread.
3. **Pre-depreciation margin with the mix.** The slope comes from two data points.

---

## Framework questions (R1)

1. **The PEG fails at 2.06 on a 10.3% owner CAGR.** That CAGR is depressed by depreciation in
   the build-out years. The rule is applied as written (veto). It is flagged because owner EPS
   in a capex up-cycle understates steady-state growth.
2. **Cash cross-check in capex-heavy years.** All six base years flag above 10%. The rule
   says investigate, not reject; the bridge above is the investigation.
3. **Non-operating gains in the base.** The ~$0.51 excess (Anthropic etc.) moves the current
   multiple from 22.8x to 23.5x, and that multiple sets the exit. Open: whether
   non-OpenAI investment gains belong in owner EPS (R3 keeps them in for now).

## Not verified

- **Depreciation calibration is not unique.** 6-year and 5-year lives with different lags fit
  history equally well. The "useful life update" (July 29 outlook, via the Sep 2 deck) is not
  described in the 10-K or 10-Q text read here. Pending.
- **Capex definition.** CFO $45.2B including $7.4B finance leases vs $39.367B cash + $5.192B
  lease-note ROU = $44.6B (and $46.8B on the CFO's lease figure). Unreconciled, as in the audit.
  PP&E in accounts payable rose $6.9B → $26.7B in FY26, so FY26 cash capex understates accrual
  capex by ~$19.8B.
- **"Other investing … to facilitate the purchase of components"**: −$19.9B FY26, −$12.9B Q1.
  Its nature (prepayment that becomes PP&E, or recoverable) is not disclosed. The forward
  −$20B/−$10B is an assumption.
- **New notes:** amounts and coupons are [filed] (8-K fetched from sec.gov, not in the local
  cache). Maturity months, floating spreads and the expensed share of interest are assumptions.
- **Consensus** ($20.39 FY27, ~$24.6 FY28) is carried from the Dec 6 report (second carry).
  Usable once; re-read before the Jan 27 print.
- **Q2 guidance** comes from the microsoft.com transcript; the outlook slides were not read.
- **Microsoft's Anthropic stake** (and any ~$1.0B Nov 2026 placement, [3P] in the report) is
  not in the cash model.
- **10-year median:** 9.4-year window, mixed-basis owner history (decision 99), ETR-outlier
  exclusion done by a rule rather than from filed one-off amounts.
- **Q1 FY27 model depreciation** ($10.8B) is $0.3B under the filed $11.1B. Q1 operating
  income is actual, so this affects only the FY27 cash line.

## Things in existing data that look wrong or misleading

1. **`owner_eps_full` history mixes bases.** FY25 quarters still include OpenAI losses
   (Microsoft's FY25 net impact was −$3.6B; quarterly amounts are filed in the FY26 releases'
   comparatives: +523, +939, +583, +1,575 $M). `adjustments.yaml` starts at FY26 Q1, so FY25
   owner EPS is understated by ~$0.07–0.21 a quarter. FY18 Q2 (TCJA, −$0.87 owner EPS) and the
   FY19 Q4 and FY22 Q1 tax benefits are also unadjusted, and no `bases:` break is declared.
2. **The TTM base includes the $3.2B Anthropic gain** and other investment gains (~$0.51/share
   above run-rate). This follows the definition, but it lifts the multiple that sets the exit.
3. **`net_cash` uses cash and equivalents only.** At Sep 30 it is −$15.2B, but cash +
   short-term investments ($64.5B) less debt ($35.5B) is +$29.0B. This is a terminal-wide
   definition (DATA_NOTES), not an error, but it is misleading for MSFT.
4. **`scenarios.yaml`** still carries `own_history_cap: 31` [cf] and a 25x base exit. The local
   history gives a 32.4x median, so the cap does not bind. On the corrected TTM at today's
   price, the current multiple (22.8x) binds instead of 25x. The yaml was not edited, as
   instructed.
5. **The Dec 6 report's FY27 Q1 bridge** ($4.66) deducts SBC from non-GAAP EPS that already
   expenses it. This is known (decision 100) and repeated here for completeness.

## Sources

- Microsoft 10-Q, quarter ended Sep 30, 2026 (0001193125-26-436133): income statement,
  Notes 3 (other income), 6 (PP&E), 8 (intangibles schedule), 9 (debt), 10 (tax), 11 (RPO),
  12 (leases), 14 (equity), 16 (segments); MD&A cash flows.
- 8-K Oct 28, 2026 Ex. 99.1 (0001193125-26-436122); FY26 Q4 8-K Ex. 99.1 (0001193125-26-323632);
  FY26 Q1–Q3 releases (0001193125-25-256310, 0001193125-26-027198, 0001193125-26-191457).
- 10-K FY2026 (0001193125-26-323660): cash flows, Notes 6, 9, 10, 11, 13; contractual obligations.
- 8-K Sep 2, 2026 Ex. 99.1 (0001193125-26-380280): FY27 segments, recast FY25–FY26 quarters, Q1 outlook.
- 8-K Nov 4, 2026 (0001193125-26-447173): $25.0B notes (fetched from sec.gov).
- FY27 Q1 earnings call transcript, Oct 28, 2026:
  https://www.microsoft.com/en-us/investor/events/fy-2027/earnings-fy-2027-q1
- `data/terminal.db`: `quarters`, `facts`, `prices` (Tiingo, Dec 15 close), `treasury` (FRED DGS10, Dec 14).
- Project: `docs/project/research-audit/MSFT.md`; DECISIONS 99, 100, 103, 111, 236; the Dec 6 report.

*Research only. Not investment advice.*
