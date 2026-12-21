# ASML (NASDAQ ADR): Phases 1–4 + 3.5 — light refresh Dec 13, 2026 (body from the Nov 24 run)

*Refresh date **Dec 13, 2026**, 60 days after the Q3 2026 print (Oct 14). Next print: Q4 2026, **Jan 27, 2027** [3P: Yahoo earnings date]. This replaces the Nov 24 version of this file at the same path; the body below is the Nov 24 run, kept as written except where the refresh section says otherwise.*
*Labels: [mgmt] company release or call · [cons] street · [news]/[3P] press or aggregator · [mine] my judgment. Provenance: [filed] read from a named filing · [derived] calculated, formula shown · [est] assumption.*
*Price of record (this refresh): **$1,313.11** (Nasdaq, Dec 11 close, +5.3%) [3P: Yahoo, MarketBeat, Finviz] and **€1,214.80** (Amsterdam, Dec 11 close) [3P: Yahoo]. Implied FX **€1 = $1.081** [derived: 1,313.11 ÷ 1,214.80; Google showed 1.0786 at 20:27 UTC]. Market cap ≈ €468B [3P]. 52-week range $1,010–$2,000 [3P].*
*10-year Treasury: **4.88%** (Dec 11 close) [3P: InsiderFinance].*
*Read this refresh: price and FX coverage (Dec 11); MATCH Act coverage Nov 27–Dec 10 (Reuters via AJOT, IO+, TrendForce, Bloomberg Law, The Edge); ASML statement (Dec 9). Not re-read: the Q3 release and everything else in the body (carried from Nov 24, one run old; R6 applies at the Jan 27 rerun).*

## Bottom line (Dec 13 refresh)

- **Wait. No buy at $1,313.11.** In euros the base case returns **11.4%** a year at a 25x exit (it was 10.6% at €1,258). The weighted figure is ~9.2%. Both are below the 15% hurdle.
- **The 15% entry in euros is unchanged at ~€1,022** (the gate binds just below the IRR price of €1,039). **In dollars it moves to ~$1,105** (was ~$1,125), only because the euro fell from $1.10 to $1.081. R9 split: new information $0; price/rates **−$19 (FX)**; method $0.
- **The gate still vetoes at today's price:** owner P/E 29.7x on FY2026, PEG 2.05.
- **The main new information is political.** MATCH Act provisions were put into the FY2027 defense authorization bill released Dec 8 [3P: Reuters via AJOT]. It isn't law. The Dutch government is lobbying hard against it [3P]. ASML called out "unintended consequences" and said the effect depends on scope, effective dates and guidance [mgmt via Reuters]. **If it's enacted with a servicing ban, tripwire T4 fires and the tranche-2 condition fails.** The base case doesn't yet assume China goes to zero (open question below).
- **Macro:** the Fed hiked to 4.00–4.25% on Dec 9 [3P], and the euro hit a 2026 low (~1.075) [3P].

## Dec 13 refresh — what changed since Nov 24

| Item | Nov 24 | Dec 13 | Cause |
|---|---|---|---|
| Price | $1,383.78 / €1,258 | **$1,313.11 / €1,214.80** | price |
| FX | 1.10 | **1.081** | rates (FX) |
| 10-yr Treasury | 5.05% | 4.88% | rates |
| MATCH Act | Dutch rejected it Nov 18; inclusion in the NDAA under discussion | **Provisions included in the NDAA text released Dec 8**; not enacted; Dutch minister lobbying in Washington; a report says it could slip to 2027 [3P: IO+, Dec 8] | new info: risk up |
| Base 2031 owner EPS | €80.30 | €80.30 (unchanged) | — |
| 15% entry | ~$1,125 (gate; €1,022) | **~$1,105 (gate; €1,022 unchanged)** | FX only |
| Base IRR at the price of record (25x, in €) | 10.6% | **11.4%** | price |
| Bear / bull at 25x | −3.4% / 15.8% | ~−2.8% / ~16.7% [derived, scaled paths] | price |
| Weighted 25/50/25 | 8.4% | **~9.2%** | price |
| Owner P/E FY2026 / PEG | 30.8x / 2.1 | **29.7x / 2.05** (gate fails) | price |

**IRR band at €1,214.80** (exit on 2031 owner EPS; dividends at 18% of EPS; in euros, constant FX) [derived, `irr.py`]:

| Scenario | 2031 owner EPS | 22x | **25x** | 30x | 15% entry (25x) |
|---|---|---|---|---|---|
| Bear | €40.94 | — | **~−2.8%** | — | ~€530 ≈ $573 |
| **Base** | **€80.30** | 8.7% | **11.4%** | 15.4% | **€1,039 ≈ $1,123 (IRR); gate binds at €1,022 ≈ $1,105** |
| Bull | €100.96 | — | **~16.7%** | — | ~€1,306 ≈ $1,412 |

*Bear and bull here scale the base path to the Nov 24 end-points; the Nov 24 bear had a 2029 dip, so this run's bear IRR is approximate.*

- **Re-rating test:** 25x → 22x takes the base to 8.7%. **Multiple-compression sensitive** (unchanged).
- **USD view:** at constant FX the dollar return equals the euro return. Every 1% a year of euro recovery adds ~1 point.
- **Rules at the entry (R4):** at €1,022 the FY2026 owner P/E is 25.0x (gate at the limit); PEG 1.72. After Jan 27, FY2027 becomes the current year and the band is re-cut.

**Tripwires**

| # | Tripwire | Latest (Dec 13) | Status |
|---|---|---|---|
| T1 | GM <52% two quarters | 57.5% (Q3) | ✅ |
| T2 | Sales down y/y two quarters with a guide cut | +55% (Q3); Q4 guide intact | ✅ |
| T3 | Capex up while sales guide cut | no new guide | ✅ |
| T4 ⚡ | China sales or servicing ban (MATCH Act or Dutch rule) | **Provisions in the NDAA text (Dec 8); not enacted** | ⚠️ **escalated watch**. Fires on enactment |
| T5 ⚡ | Non-ASML EUV tool exposes production wafers | none reported | ⚠️ watch |
| T6 | Net cash → net debt, or dividend cut | net cash ~€10.7B (Q3, carried) | ✅ |
| Moat | GM <56% and installed base down two periods | no new quarter | ✅ |
| Trend A | Sales decelerating 3 quarters, ≥5 pts | accelerating to Q3 (likely fires mid-2027 by construction; see body) | ✅ |
| Trend B | Disclosure cut | fired at adoption (bookings dropped); next backlog update Jan 27 | ⚠️ |

**Checkpoints**

| When | What | Pass | Flag |
|---|---|---|---|
| **Mid–late Dec 2026** | **NDAA votes with MATCH provisions; Trump–Xi meeting Dec 14–15 [3P]; Dutch/EU response** | Provisions dropped or delayed | Enacted with a DUV servicing ban → T4 fires; rerun with China near zero |
| ~Jan 14, 2027 | TSMC Q4 print and 2027 capex | Capex up | Capex cut or a price win over ASML |
| **Jan 27, 2027** | **Q4 print, 2027 outlook, year-end backlog. Band expires** | 2027 ≥+20%, GM ≥57% | <+15% or GM <55% |
| Jun 10, 2027 | Capital Markets Day | 2030 >€65B, GM ≥58% | Lower litho-intensity view |

**Open research questions**
1. **China base case:** if the MATCH Act passes with a servicing ban, should the base assume China near zero by 2031 (the open question from Nov 24)? Rerun the model rather than guess; the Nov 24 run put a rough entry near ~$1,000.
2. Still open: the Tier 1 vs Tier 2 reading of "10+ year visibility".

**Not verified (refresh)**
| Item | Status |
|---|---|
| Price and FX | [3P], Dec 11; FX derived from the two listings |
| MATCH Act status | Press only; bill text not read |
| Fed hike Dec 9 | [3P] (TradingNEWS) |
| Bear/bull IRRs | Scaled approximations, not the full Nov 24 paths |
| Body figures | Carried from Nov 24 (first carry); R6 re-read due at the Jan 27 rerun |

---

## Nov 24 bottom line (superseded where the refresh above differs)

**Bottom line [mine], Nov 24:** A top-tier moat and Tier 1 on business quality, but the price already assumes the boom continues. **Base case returns 10.6% a year at $1,383.78** (owner EPS €40.88 → €80.30 by 2031, 14.5% a year; 9.5% a year from 2027; exit capped at 25x; dividends 0.6%). **15% entry: ~$1,125** (the 25x gate binds just below the IRR price of $1,143), **19% below today.** Gates fail today (owner P/E 30.8x, PEG 2.1). Probability-weighted return 8.4%. **Action: wait. No buy at $1,383.78. Tranche 1 only at ≤$1,125. The band expires at the Q4 print (~Jan 27, 2027).** Most of the gain since late 2024 came from earnings doubling, and today's price already reflects that doubling.

*Nov 24 header facts: 1 ADR = 1 ordinary share; model in EUR; FX €1 = $1.10 (Nov 19) [news]; price $1,383.78 = €1,258 (Nov 23 close, +9.3%); market cap ≈ €479B / $527B (~381M shares [est]); 10-year Treasury 5.05% (Nov 19). Read on Nov 24: Q3 2026 release and slide deck (6-K), Q2 2026 and Q1 2026 releases, Q4/FY2025 release, Q3 call coverage, 2025 remuneration report, 2030 targets (Nov 2024 Investor Day), FY2015–2020 statements of operations (6-K/20-F), peer releases (Lam, KLA, Applied). Not read: the 2025 20-F notes, the full Q3 transcript.*

---

## 0. Context (as of Nov 24)

| Item | Nov 24 | Why it matters |
|---|---|---|
| Price path | ~$700 (late 2024) → $1,999.96 high (Jun 30, 2026) → $1,266 (Nov 20, −37%) → $1,383.78 (Nov 23) [news] | The fall since June is sector-wide (midterms, Nvidia CEO, rates), not ASML news |
| 2026 guide | €34–39B (Jan) → €36–40B (Apr) → €43–45B (Jul) → **€44–45B** (Oct), GM ~56% [filed] | Four raises; the year lands ~36% above 2025 |
| Q3 2026 | Sales €11.66B (+55% y/y), GM 57.5%, op margin 44.4%, net income €4.96B incl. a €510M Mistral mark-up [filed; news] | Record quarter; margins at the top of the cycle so far |
| Supply | Planned 2027 and 2028 capacity "will not fully meet" demand; EUV ~65 tools (2026) → +30% (2027) → +30% (2028) + maybe a dozen more; some customers want 2029–30 slots and ASML is holding off [mgmt; news] | Sold out through 2028. Upside is capped by capacity; it also cushions a slowdown |
| Pricing | Value-based price increases agreed with main customers: little effect in 2026, partial in 2027, full from 2028 [mgmt]. TSMC is resisting; some Chinese customers took ~10% on DUV (The Information) [news] | First real price push in years. Key debate D2 |
| China | 23% of Q3 system sales (14% in Q2); ~20% for 2026. CXMT/YMTC stockpiled about three years of DUV tools [mgmt; news] | China demand likely falls in 2027–28 |
| Politics | US MATCH Act would make allies match US curbs on DUV sales **and servicing** in China within 150 days; the Dutch government formally rejected it on Nov 18 [news] | The main policy risk is DUV, not EUV (update Dec 13: provisions now in the NDAA text) |
| Disclosure | Quarterly bookings no longer reported from 2026; backlog updated yearly (€38.8B at end-2025; record Q4 2025 bookings €13.2B) [filed] | The best leading indicator is gone (Trend Trigger B, §7) |
| Capital return | €12B buyback for 2026–28; ~€6.3B done in 9M 2026 (€4.1B in Q3 alone); dividend €1.88 a quarter (€1.60 a year ago) [filed; derived] | Buying back heavily at €1,300–1,500 |
| Next events | Q4 print Jan 27, 2027; Capital Markets Day **Jun 10, 2027** with new long-term targets [mgmt] | The 2030 target (€44–60B) is already met at the low end in 2026 |

---

## Phase 1: Business (no price)

### A. Falsification case first
What would make ASML a bad investment from here, written before any bull case:

1. **Capacity arrives at the top.** ASML adds ~60% EUV capacity over 2027–28 and opens a new Eindhoven site from 2029, just as AI capex digests. This happened at small scale in 2024: bookings halved in Q3 2024 and the 2025 range was cut. Fixed costs rise into falling volumes, margins fall from the high-50s back to ~51%, and the multiple compresses from ~30x to ~20x. Morningstar's own bear puts 2029 EPS at €57 against €77 base [news].
2. **Customers squeeze the tools.** TSMC (Taiwan was 32% of Q3 system sales) skips High-NA for A14, A13 and A12 through 2029, reuses low-NA tools across nodes, and is pushing back on price. Etch and deposition gain share of fab spend as transistors go 3D (GAA, backside power, 3D DRAM). Litho's share of wafer-fab-equipment spend falls and value-based pricing doesn't stick.
3. **China goes to near zero.** The MATCH Act or a Dutch change bans DUV sales and servicing of the 300+ tools in China. China's 20% of systems (~€6–9B a year) and part of installed-base revenue disappear, while China's own DUV tools (Aishengna) take the mature-node market by ~2030.
4. **The early warning is gone.** With bookings no longer reported, a downturn shows up first as a guidance cut.
5. **Few buyers at the leading edge.** EUV buyers are TSMC, Samsung, Intel, SK Hynix, Micron (plus Rapidus and Musk's Terafab). Intel Foundry and Samsung Foundry are both struggling; if either retreats, a big share of EUV demand concentrates in one price-resistant customer.

What the bear case does **not** need: a Chinese EUV competitor. That is the least likely of the risks (§E).

### B. Common bear arguments, re-checked
| Argument | Verdict | Evidence |
|---|---|---|
| "Too top of the food chain" (first hit when capex is cut) | **Right about orders, wrong about revenue** | Bookings are very volatile (Q3 2024 €2.6B vs Q4 2025 €13.2B). But revenue hasn't fallen in any year since 2015 (lowest +2.6% in 2024) because backlog runs 1–2 years and service keeps growing. The last revenue decline was 2012 (−16%) [filed]. The real cycle risk is ahead: capacity arriving into a digestion (A1) |
| "TSMC can squeeze more out of existing machines" | **Right, and now visible** | TSMC skips High-NA through 2029 and is resisting price increases [news]. But ASML has turned the squeeze into revenue: productivity upgrades for installed tools are its fastest-growing line (installed base +~50% in 2026), and throughput gains (NXE:3800E/F, 220 → 260 wafers/hour) are priced in under value-based pricing [mgmt; news]. So far the squeeze has limited how many tools customers buy, not how much they spend. This is key debate D2 |
| "Can't expand production quickly" | **True, and it cuts both ways** | Sold out for 2027–28: limits upside in the boom, but stretches the backlog and supports pricing |
| Maintenance revenue and China can't reach EUV | **Right** | Installed Base Management ~€12.3B in 2026 (~28% of sales) [mgmt]. Non-China ≈ 80% of 2026 systems |

**Since late 2024 [derived]:** 2024 EPS was €19.24; 2026 owner EPS is ~€41 (+113%). At ~$700 the stock traded at roughly 34x trailing earnings, and its ~2x since then roughly matches the earnings growth. The gain came from earnings doubling, not from the market re-rating the stock.

### C. Key-debate register (sourced from real bear cases)
Bear sources read: Morningstar's bear scenario (sales stall 2029–30, as in late 2024), Reuters' analysis of the "sold out" outlook (AI financing doubts, Eindhoven capacity not until 2029), the TSMC price-resistance reporting (The Information via Reuters/TrendForce), the MATCH Act coverage, and SemiAnalysis on litho intensity and ASML's wafer-capacity model [news].

| # | Debate | Tag | Evidence that settles it, and when | Thesis-breaking? |
|---|---|---|---|---|
| D1 | **Cycle.** Does AI demand absorb ASML's +30%/+30% capacity through 2029–30, or does it arrive into a digestion? | **Resolvable for 2027** (Jan 27 outlook; KLA sees 2027 WFE >$200B vs mid-$150B in 2026 [news]); 2029–30 level unresolvable | 2027 sales guided ≥+20% with GM ≥57% | No: lowers returns. Goes into the bear and stress cases |
| D2 | **Litho intensity and pricing.** Does litho keep its share of fab spend and does value-based pricing stick against TSMC? | **Resolvable 2027–28** (2027 GM; Jun 10 CMD litho-intensity view; 2028 GM with pricing "fully visible") | GM ≥57% in 2027 and ≥58% in 2028 without a demand shock | **Partly**: pricing power is a Tier 1 leg. Failure → Tier 2 |
| D3 | **China.** Post-stockpile normalization, MATCH Act sales/servicing ban, domestic DUV substitution | **Partly resolvable** (MATCH Act path — now in the NDAA text, Dec 8; 2027 China share in the Jan outlook); long-run substitution unresolvable | China guided ≤20% for 2027 with total growth intact; MATCH Act stalls | No: China is ≤20% and non-China is supply-constrained |
| D4 | **Execution and High-NA.** Can ASML ramp 30% a year while High-NA (~$380–400M a tool) becomes a profitable next leg (Intel 14A; Samsung from 2028; TSMC ~2030)? | **Resolvable** over 2027–29 | Q4 shipments on plan; one non-Intel High-NA production commitment by 2028 | No |

**Half-tier rule for unresolvable debates:** doesn't fire. No unresolvable debate breaks the thesis. A Taiwan blockade (ASML's largest customer region) would hit near-term earnings hard but wouldn't damage the moat; it is sized, not priced (§3.5).

### D. Why is it priced here? (written before looking at the multiple)
The stock is down 37% from June to Nov 20 without bad ASML news. Investors are worried about: (1) the Nov 3 midterm sweep and data-center moratorium talk, which hit every AI-capex name (ASML −8% on Nov 5) [news]; (2) the Nvidia CEO scandal from Nov 11 to 23; (3) the 10-year above 5% with Fed hikes priced, plus record tech credit-default-swap spreads on AI financing [news]; (4) "sold out" meaning growth is capped by capacity while expectations were high (it fell 12% in October despite raising guidance) [news]; (5) China after the stockpile, plus the MATCH Act; (6) TSMC pushing back on price. **The market is pricing a possible peak in the cycle plus rate risk. It is not pricing any loss of ASML's position.**

### E. China's EUV gap, in plain terms
EUV is hard in four places at once:
1. **Light source.** A CO₂ laser hits ~50,000 tin droplets a second to make 13.5nm light. Throughput scales with power. ASML has run 250W sources in production since 2018, its current sources are ~600W, and it is working toward 1,000W. China's best public results: the Shenzhen state team at ~100W, with conversion efficiency of 3.42% against ~5.5% needed; startup Langdao Silex showed a >15W prototype in October and says mass production is 3–5 years away [news, Tom's Hardware, TrendForce].
2. **Optics.** EUV needs multilayer mirrors flat to atomic levels. Only Zeiss makes them, ASML owns 24.9% of Zeiss SMT, and Zeiss supplies only ASML. China has to build this from scratch.
3. **Stages, overlay, uptime.** Wafer and mask stages accelerate hard while aligning to ~1–2nm, and the tool has to run 24/7. The Shenzhen prototype makes EUV light but **has not exposed a wafer** [news].
4. **Ecosystem.** Masks, pellicles, resists and inspection, and ASML's 800+ suppliers.

**Where China stands [mine]:** on the light source, roughly where ASML was in the early-to-mid 2010s, so about a decade behind on the hardest part and further behind on the whole system. Beijing targets EUV chip output by 2028; Reuters' sources say 2030 is more realistic [news]. Even then it would be ASML's ~2018 technology, sold only to Chinese fabs that ASML can't sell EUV to anyway.

**So the China risk to ASML isn't an EUV competitor. It is losing China's DUV buying**, through sanctions or local substitution. Domestic immersion DUV: ~5 tools in 2026 and ~20 planned for 2027, against ASML's ~130 a year and ~98.7% share of immersion [news]. Even if China gets there, ~80% of ASML's systems revenue is outside China, and those customers are short of capacity.

### F. Business model and revenue (2026)
| Cut | Read |
|---|---|
| Lines (2026E) | EUV systems ~€16–17B (>+45%), non-EUV systems ~€15–16B (~+20%), **Installed Base Management ~€12.3B (~+50%; ~28% of sales)** [mgmt; derived] |
| End use | Q1 2026 systems 49% logic / 51% memory (memory was 35% in Q3 2025) [mgmt]: DRAM is moving to EUV |
| Region (Q3 systems) | Taiwan 32%, Korea 31%, China 23%, US 13% [mgmt via news] |
| Units | 113 new + 8 used in Q3 (86 + 5 in Q2) [filed] |
| Recurring share | Installed base (service contracts recurring; upgrades semi-recurring). Systems are booked 1–2 years ahead |
| Profit mix | No segment profit. EUV gross margin has risen to the corporate average; High-NA is still dilutive; services/upgrades are high-margin (they drove Q2 and Q3 beats) [mgmt] |

### G. Concentration
- Customers: the top few logic and memory makers dominate. Taiwan (≈TSMC) 32% and Korea (Samsung, SK Hynix) 31% of Q3 systems. Customer percentages not checked in the 20-F.
- End market: AI accelerators and HBM/DRAM now drive both logic and memory orders.
- Production: Veldhoven (Netherlands), Wilton (US), San Diego (Cymer light sources), Berlin; optics from Zeiss (Germany). No Taiwan-style jurisdiction binary at ASML itself.

### H. Moat, direction and tier
- **Sources:** (1) monopoly in EUV and ~90%+ of lithography by value; (2) a 30-year ecosystem (Zeiss optics, Cymer light source, 800+ suppliers) no one can replicate quickly; (3) the installed base: every tool sold adds a 20–30-year service and upgrade annuity; (4) customer co-development: nodes are designed around ASML's roadmap; (5) scale in R&D (~€4.8B a year).
- **Direction [mine]: strengthening.** Pricing power is being used for the first time in years (customers are accepting increases); GM went from 51.6% a year ago to 57.5%; EUV is spreading to DRAM; China's tools are years behind. **Contrary facts:** TSMC's pushback on price and High-NA; Chinese DUV localization beginning.
- **Named moat metric (proposed):** gross margin against the 56–60% 2030 target band, plus installed-base sales growth. Two periods of decline in both = the moat-direction rule fires.
- **Price-gouging screen:** passes. Prices are rising while volumes rise (units up ~30% q/q in Q3).
- **Tier [mine]: Tier 1, borderline.** Four tests: pricing power ✓; strengthening switching costs ✓; proven capital allocation ✓ (Cymer, the Zeiss stake, HMI; buybacks mostly well-timed until 2026); **10+ year visibility: ✓ for the franchise** (there is no substitute for EUV through the 2030s, and the installed base grows with every tool), **✗ for the earnings level** in any given year (it is a capex-cycle business; Morningstar's 2029 range is €57–77). **Weakest part: earnings depend on customers' capex cycle and on US export policy.** Read as predictable earnings levels, "10+ year visibility" gives Tier 2 (open question, Phase 4 §9).

### I. What would have to be true for structural impairment in 10 years
1. A credible second EUV source: China at volume and selling abroad, or a new patterning approach (e.g., nanoimprint, electron-beam) taking critical layers. Low probability before 2035.
2. Litho intensity collapses: 3D architectures (3D DRAM, stacked transistors) shift most value to etch and deposition, and EUV layer counts plateau.
3. Export controls cut ASML off from China entirely **and** a US-China decoupling splits the market so allied customers buy fewer tools.
4. AI compute demand plateaus for years while ASML carries ~120 EUV tools a year of capacity.
5. Execution failure on the next generation (Hyper-NA in the 2030s) or the loss of Zeiss.

### J. Classification and research screens
- **GICS:** Information Technology → Semiconductors & Semiconductor Equipment.
- **Correlation group:** AI-capex, **supplier side** (with TSM). It falls with AMZN/META/MSFT in an AI-capex bust and with TSM and SNPS/CDNS in a semis downturn. Memory is now ~half of ASML's systems, which adds memory cyclicality.
- **Liquidity:** ADR ~1.5M shares a day × ~$1,384 ≈ **$2.1B a day**, plus Amsterdam [derived]. Passes.
- **ADR:** New York registry shares, the same ordinary shares, 1:1; no ADR premium issue (unlike TSM). Dutch dividend withholding 15% [est], creditable against US tax. A USD investor also carries FX: if EUR/USD returns from ~1.08 toward ~1.16, that adds ~1.4 points a year in USD; a further fall takes it away.
- **Design trends that drive litho demand:** AI dies at the reticle limit (High-NA halves the exposure field, which pushes stitching and chiplets), more metal layers, backside power. They bear on High-NA adoption and litho intensity (D2, D4).

### K. Management score
| Area | Score | Reason and evidence |
|---|---|---|
| Say-do | **4** | 2025 target (€30–40B, GM 54–56%) landed at €32.7B but **GM 52.8%, below the band** [filed]. Oct 2024 guide cut. 2026 guided conservatively, then raised four times. Ramp executed: Q3 at the top of the range |
| Capital allocation | **4** | TTM ROIC ~110% ex-cash, ~52% with all cash [derived]. Cymer (light source) and the 24.9% Zeiss SMT stake were strategic wins. €8.6B of buybacks in 2021 and €4.6B in 2022 look well-timed now; ~€6.3B in 9M 2026 at €1,000–1,500 is expensive. **Mistral AI (€1.7B for ~11%)** is outside the core, small (0.3% of market cap) and so far marked up €510M [news] |
| Incentives | **4** | LTI 2025–27: **ROAIC 35%**, relative TSR 25%, technology leadership 20%, ESG 20%; three-year performance plus two-year holding. STI: EBIT margin 60%, customer 20%, strategy 20% [filed, remuneration report]. Return-on-capital and per-share metrics carry most of the weight (better than TSMC). ESG at 20% is soft |
| Skin in the game | **3** | Ownership guideline 4x salary for the CEO (Fouquet 5.77x: 7,040 shares ≈ €8.9M ≈ 1.3x his 2025 pay of €7.0M); all board members meet guidelines [filed]. Shares come from grants; no open-market buying (normal for Dutch boards) |
| Candor under stress | **3.5** | Quantifies pricing timing and China share; said openly they would rather not be negotiating price cuts in a downturn [news]. Against: **dropped quarterly bookings** in 2026, the most useful leading indicator; the Oct 2024 results were released a day early by mistake |
| Governance | **4** | Dutch two-tier board with an independent Supervisory Board (chair Nils Andersen); remuneration policy passed with 91.4%; CEO pay ratio 46:1 [filed]. Against: a preference-share foundation as an anti-takeover device [carried forward, not rechecked] |
| Tenure and depth | **4** | Fouquet joined 2008, CEO since April 2024 after an orderly handover from Wennink/van den Brink; CFO Dassen since 2018. Watch: technology leadership after van den Brink's retirement |
| **Overall** | **3.8** | Simple average (26.5 / 7) |

- **Execution dependence: moderate to high.** Returns depend on a 30%-a-year capacity ramp, the new Eindhoven site (2029), High-NA adoption and the pricing talks, none of which has happened yet.
- **What would raise the score:** restoring bookings or backlog disclosure each quarter; a buyback that flexes with valuation; open-market buying by board members; GM inside the 56–60% band in 2027.

---

## Phase 2: Owner earnings reconstruction

### Quarterly trend
| Quarter | Sales €B (y/y) | Installed base €B | GM | Op margin | Net income €B | Diluted EPS € |
|---|---|---|---|---|---|---|
| Q3 2025 | 7.52 | ~2.0 | 51.6% | 32.8% | 2.13 | 5.48 |
| Q4 2025 | 9.72 (+5%) | 2.13 | 52.2% | ~35% | 2.84 | 7.34 |
| Q1 2026 | 8.77 (+13%) | 2.49 | 53.0% | 36.0% | 2.76 | 7.14 |
| Q2 2026 | 9.33 (+21%) | 2.76 | 54.0% | 37.1% | 2.92 | 7.58 |
| Q3 2026 | 11.66 (+55%) | 3.29 | 57.5% | 44.4% | 4.96 (incl. €0.51 Mistral) | 12.93 |
| **Q4 2026E** | **14.7 (+51%)** | ~3.7 | ~57% | ~46% | ~5.64 | **~14.85** [mine] |

*[filed] for Q3 2025–Q3 2026 except: Q1 2026 diluted EPS estimated from basic €7.15; Q1/Q2 2025 sales (€7.74B, €7.69B) used for y/y are carried forward, not rechecked; Q3 2025 IBM per call coverage. Q4E = midpoint €14.7B × 57% GM − €1.6B opex + €0.06B other, 17.5% tax, 380M shares [mine].*

- **Q3's €510M Mistral mark-up** [news, finsee]: non-operating, non-recurring, removed below. Q3 pre-tax ≈ 4,960 ÷ (1 − 16.1%) = €5.91B against operating income of €5.17B, so ~€0.74B is non-operating, of which €0.51B is Mistral [derived]. Assumed tax-exempt (Dutch participation exemption [est]); that is consistent with the 16.1% quarterly rate against ~17% guidance. Core Q3 EPS ≈ **€11.60**.

### Tie-outs
| Check | Result |
|---|---|
| TTM sales | 9.718 + 8.767 + 9.326 + 11.662 = 39.47 vs aggregator TTM 39.47 ✓ |
| TTM net income | 2.840 + 10.635 = 13.475 vs 13.474 ✓ |
| 9M GM | (4,645 + 5,035 + 6,700) / 29,755 = 55.05% vs 55.0% reported ✓ |
| FY2026 | Sales 44.46 inside the €44–45B guide; GM 55.7% vs "around 56%" ✓ |
| Q3 cash | OCF 11,798 − capex 447 = FCF 11,351 [filed] ✓. OCF is 2.4x net income because non-current contract liabilities (customer down payments) rose from €3.6B to **€9.3B** in one quarter [news, finsee] |
| Balance sheet | Cash + short-term investments €12.7B; debt ~€2.0B after a €1.0B repayment → **net cash ~€10.7B** [filed; news] |
| **Bomb check: receivables** | €9.9B, up 65%, = 85% of the quarter's sales (38% at year-end) [filed; news]. Probably down-payment invoices (deposits billed but not yet paid). **Watch Q4: receivables must turn into cash** |
| Inventory | €11.9B, flat q/q while sales rose 25% (turns improving) [filed] |

### FY2026 bridge (€ per share)
| | FY2026E | Label |
|---|---|---|
| GAAP diluted EPS | **42.50** | [filed 9M + mine Q4] |
| − Mistral mark-up, after tax | −1.33 | [news €509.7M ÷ 383.5M diluted; tax-exempt est] |
| − After-tax SBC | −0.48 | [aggregator TTM SBC €218M; 2026 est €220M × 0.83 ÷ 383.3M] |
| + Acquired-intangibles amortization | +0.18 | [est ~€85M a year; Cymer/HMI/Berliner Glas] |
| = **Owner EPS** | **40.88** | [derived] |

- **SBC is small** (~1.6% of net income). Owner EPS ≈ GAAP EPS minus the Mistral gain.
- **Is 2026 depressed? No.** It is a record year mid-ramp: GM 55.7% for the year but 57%+ in H2, and pricing doesn't arrive until 2027–28. Base = 2026. CAGR is quoted from both 2026 and 2027 (the step-up rule: 2027 includes a cyclical jump).

### Forecast, base case [mine]
| | 2026E | 2027E | 2028E | 2029E | 2030E | 2031E |
|---|---|---|---|---|---|---|
| Sales growth | +36% | +25% | +15% | **+3%** (digestion-lite) | +6% | +7% |
| Sales €B | 44.5 | 55.6 | 63.9 | 65.8 | 69.8 | 74.7 |
| Gross margin | 55.7% | 57.5% | 58.5% | 57.0% | 57.5% | 58.0% |
| Op margin (R&D +8%/yr, SG&A +6%/yr) | 41.8% | 45.5% | 47.3% | 45.3% | 45.6% | 46.0% |
| Avg diluted shares (M; −1.5%/yr) | 383.3 | 376.7 | 371.0 | 365.4 | 360.0 | 354.6 |
| **Owner EPS €** | **40.88** | **55.83** | **67.64** | **67.68** | **73.29** | **80.30** |
| Dividend € (18% payout) | 7.52 | 10.05 | 12.18 | 12.18 | 13.19 | 14.45 |

- **Owner-EPS CAGR 2026 → 31: 14.5%. From 2027: 9.5%.** Sales CAGR 2026–31: 10.9%.
- **Why a slow 2029 in the base:** ASML's pattern is a flat-ish year after each surge (2016 +8%, 2019 +8%, 2024 +3%) [filed history below]. The base includes one, without a decline.
- **Management target, applied by the rule:** the 2030 range (€44–60B, GM 56–60%) is from November 2024 and is already met at the low end in 2026. The top end implies 7.8% a year from 2026; haircut to 90% → 2030 ≈ **€58B**. Raised as a misfit: my base 2030 (€69.8B) is **16% above management's own (stale) top end**. It is supported by the capacity plan (EUV ~65 → ~110–120 tools a year by 2028) and pricing; new targets are due Jun 10, 2027. **This is the largest judgment in the file.** The bear (2030 €45B) sits at the low end of the old range.

### Pre-AI history [filed: 6-K/20-F 2015–2020; aggregator 2021–25]
| Year | Sales €B | Growth | GM | Op margin | Diluted EPS € | EPS growth |
|---|---|---|---|---|---|---|
| 2012 | 4.73 | −16% | 42.4% | 24.4% | ~2.6 | ~−22% |
| 2015 | 6.29 | +7% | 46.1% | 24.9% | 3.21 | +16% |
| 2016 | 6.88 | +9% | 45.7% | 25.6% | 3.64 | +13% |
| 2017 | 8.96 | +30% | 44.9% | 27.2% | 4.79 | +32% |
| 2018 | 10.94 | +22% | 46.0% | 27.1% | 6.08 | +27% |
| 2019 | 11.82 | +8% | 44.7% | 23.6% | 6.15 | +1% |
| 2020 | 13.98 | +18% | 48.6% | 29.0% | 8.48 | +38% |
| 2021 | 18.61 | +33% | 52.7% | 35.1% | 14.34 | +69% |
| 2022 | 21.17 | +14% | 50.5% | 30.7% | 14.13 | −1% |
| 2023 | 27.56 | +30% | 51.3% | 32.8% | 19.89 | +41% |
| 2024 | 28.26 | +3% | 51.3% | 31.9% | 19.24 | −3% |
| 2025 | 32.67 | +16% | 52.8% | 34.6% | 24.71 | +28% |

- **2015–2025: sales +17.9% a year, EPS +22.6% a year** [derived]. EPS was flat or slightly down in 2019, 2022 and 2024 (−3% at worst). The last real drawdown in earnings was 2012–13.
- **The base assumes slower growth than ASML's own decade (14.5% vs 22.6%) but higher margins than any pre-2026 year** (GM 57–58.5% vs a 45–53% history). As with TSM, **margins are where the base is generous**: it rests on pricing power being used and on management's 56–60% band. 2012 sales/op-margin and EPS are carried forward, not rechecked.

### Consensus snapshot and revisions (Nov 24; not refreshed)
| | FY2026 | FY2027 | FY2028 | Source |
|---|---|---|---|---|
| EPS € | 41.41 (24 analysts) | 56.43 (27; range 37.43–63.89) | ~64.9 (€24.0B net income ÷ ~370M shares) | [cons: Yahoo, Nov 2026; Simply Wall St 33 analysts; FY28 per share derived] |
| Sales €B | 44.49 | 57.39 (38) | 65.1 | [cons: same] |
| Morningstar | — | — | 2029 EPS €77 base / €57 bear; fair value €1,800 | [cons, Oct 2026] |
| **Mine, owner** | **40.88** | **55.83** | **67.64** | |

- **Gap to consensus:** FY2027 −1%, FY2028 +4%. I'm at consensus. My bull is above it.
- **Revisions: strongly up.** FY2027 €37.13 (~Mar 2026) → €51.72 (~Sep) → €56.43 (Nov), +52%. FY2026 €29.51 → €41.41, +40% [cons, Yahoo snapshots]. No dead-anchor warning.

### Financing and dilution
| Item | Read |
|---|---|
| Shares | Diluted 383.5M in Q3, −1.1% y/y [news]. Model −1.5%/yr base, −0.5% bear, −2% bull |
| Debt | ~€2.0B of euro bonds (0.25% 2030, 0.625% 2029, 1.625% 2027 per bond pages) [news; not checked against the 20-F]. Fixed-rate. Rate sensitivity negligible |
| Customer deposits | Large and rising (non-current €9.3B). They are owed in tools and **unwind in a downturn** (2023 OCF fell to €5.4B while net income was €7.8B) [aggregator] |
| Sources and uses, 2027–31 base | Net income €126.6B; dividends €22.6B; buybacks ~€46B (1.5%/yr of shares at a price rising 10%/yr); capex ~€10B [est]. **~€50B of cash builds, not credited in the IRR.** No borrowing; no euro used twice |
| Dividend | €1.88 a quarter (€7.52 run rate); 2025 total €7.50 (+17%) [filed] |

### Correlated scenarios [mine]
| | Bear (AI digestion 2028–29 + China DUV/servicing ban) | **Base** | Bull (≈ consensus/Morningstar) |
|---|---|---|---|
| Sales growth 2027 → 31 | +15, −5, **−12**, +6, +8% | **+25, +15, +3, +6, +7%** | +29, +18, +8, +8, +8% |
| Gross margin | 56 → 51 → 53% | **57.5 → 58%** | 58.5 → 60% |
| Opex growth | R&D +4%, SG&A +3% (R&D protected) | R&D +8%, SG&A +6% | same as base |
| Buybacks | −0.5%/yr | −1.5%/yr | −2%/yr |
| 2031 owner EPS | €40.94 (2029 €32.69) | **€80.30** | €100.96 |
| CAGR 2026 → 31 | 0% | **14.5%** | 19.8% |

*My bear is harsher than Morningstar's (2029 EPS €32.7 vs €57) because it adds a China ban on top of the digestion. A −12% sales year hasn't happened since 2012.*

### Peer forensic check
**Closest peers:** Lam Research (etch/deposition; the main rival for fab spend in the litho-intensity debate) and KLA (process control; closest margin profile). Applied Materials added for scale. Read from press releases and coverage, not 10-Ks.

| Latest quarter | ASML (Q3, Sep) | Lam (Sep Q) | KLA (Sep Q) | Applied (Jul Q) |
|---|---|---|---|---|
| Revenue | €11.66B (+55%) | $8.22B (+22% q/q) | $4.14B (+29%) | $9.12B (+25%) |
| Gross margin | 57.5% | 52.3% | ~62% (Dec-quarter guide 61.8%) | 50.3% |
| Operating margin | 44.4% | 40.0% | 46.1% (non-GAAP) | 33.7% |
| Service/installed base share | 28% (IBM) | 30% ("customer support") | 21% (service) | ~20% (AGS $1.78B) |
| China share | 23% of **systems** | 35% of revenue | to low-20s% in 2027 | ~26–28% |
*[filed] ASML; [news] peers from release coverage.*

- **Definition check:** ASML's China figure is a share of *system* sales only; peers report share of total revenue. ASML's "Installed Base Management" includes field upgrades (semi-cyclical), Lam's "customer support" includes Reliant legacy-equipment sales, and KLA's "service" is pure service. They are not comparable 1:1. ASML's lower China share is mostly because EUV is barred there.
- **Ratio outlier:** ASML's 57.5% GM is above its own 2015–2025 range (45–53%). Explained from primary sources: high-margin upgrades, EUV maturing, volume leverage [mgmt]. Not an anomaly; it is also the biggest downside lever (D2).
- **Peer commentary:** KLA raised 2026 WFE to the mid-$150Bs and sees >$200B in 2027 [news], which supports ASML's 2027. Lam's China share jumped from 26% to 35% in one quarter [news]: China pull-forward across the industry, which is a 2027–28 risk for all of them. Applied expects its equipment business to grow >30% in 2026 [news].
- **Lithography intensity:** ASML 2026 systems ≈ €32B ≈ $35B against WFE of ~$155B → **~23% of fab equipment spend** [derived; WFE definitions vary]. That is the figure to track at the June CMD.
- **Management metric → per-share ROIC:** management's LTI uses ROAIC. TTM NOPAT ≈ €15.22B × 0.83 = €12.6B; on invested capital ex-cash (equity €22.1B + debt €2.0B − cash €12.7B = €11.3B) → **~110%**; including all cash → **~52%** [derived].
- **Bomb checklist:** receivables jump (above, watch); Mistral mark-ups flowing through net income (strip them each quarter); bookings disclosure dropped; the 2026 restructuring charge (1,700 jobs) not sized; goodwill €4.6B (Cymer/HMI), stable. Not read: 20-F notes on purchase obligations, guarantees, tax.

---

## Phase 3: Valuation (Nov 24 run at $1,383.78 = €1,258; see the Dec 13 refresh for today)

### Where it trades (Nov 24)
| Measure | Value |
|---|---|
| **FY2026 owner P/E** | **30.8x** (€40.88) |
| FY2027 / FY2028 owner P/E (base) | 22.5x / 18.6x |
| Dividend yield | 0.6% |
| FCF yield | TTM 4.4% (inflated by deposits); normalized ≈ owner earnings ~3.3% |

### Exit multiple
- Year-end trailing P/E 2016–2025: 27.3, 28.4, 20.4, 41.0, 46.9, 46.1, 36.2, 34.6, 33.4, 37.5 [news, companiesmarketcap]. **10-year median 35.4x.**
- Rule: min(median 35.4x, 25x, current 30.8x) = **25x. The 25x cap binds**, measured at the research-date price and fixed for computing the entry.
- **Dead-anchor check:** doesn't fire. Growth is accelerating (13% → 21% → 55% → ~51%).
- **Distorted history:** 2019–21 sat at 41–47x (zero rates). 20x/22x/25x shown per the Oct 28 rule; the decision exit is 25x.
- **Misfit, raised separately (not used to soften the base):** ASML has ended a year below 25x only once in ten years (2018, 20.4x). The cap is the most conservative input in the file. At 30x the base is 14.6% (15.4% at €1,214.80). The rule says a high history never lifts the exit; that is applied as written.
- **Conservatism sits in one place: the exit multiple** (the cap). Growth and margins are straight estimates.
- Convention: 5-year hold, exit on 2031 owner EPS, dividends at 18% of each year's EPS, no withholding-tax drag, constant FX, residual cash not credited.

### IRR band at €1,258 (dividends included)
| Scenario | 2031 owner EPS | 18x | 20x | 22x | **25x** | 30x | 35x | 15% entry (25x) |
|---|---|---|---|---|---|---|---|---|
| Bear | €40.94 | −9.4% | −7.6% | −5.8% | **−3.4%** | 0.1% | 3.2% | $587 (at 1.10) |
| **Base** | **€80.30** | 3.7% | 5.9% | 7.9% | **10.6%** | 14.6% | 18.2% | **$1,143** (at 1.10) |
| Bull | €100.96 | 8.6% | 10.9% | 13.0% | **15.8%** | 20.0% | 23.7% | $1,433 (at 1.10) |

- Probability-weighted (25/50/25) at 25x: **8.4%**.
- Other hurdles, base at 25x: 12% → $1,301; 10% → $1,422 (at 1.10).
- At the Nov 20 close ($1,266.22) the base was **12.6%**.
- Crediting the 2031 residual cash (€113–183 a share; proposed-not-adopted rule): base 11.8–12.5%. Holding GM at 58.5% from 2028 on: 10.9%.

### Sensitivity: owner-EPS CAGR 2026–31 × exit multiple (IRR at €1,258 / 15% entry in $ at 1.10)
| CAGR (2031 EPS) | 20x | 22x | **25x** | 30x | 35x |
|---|---|---|---|---|---|
| 4% (€49.7) | −3.9% / $574 | −2.1% / $629 | 0.4% / $710 | 4.1% / $846 | 7.3% / $982 |
| 8% (€60.1) | −0.2% / $691 | 1.7% / $756 | 4.3% / $855 | 8.1% / $1,019 | 11.4% / $1,183 |
| 10% (€65.8) | 1.7% / $756 | 3.6% / $828 | 6.2% / $936 | 10.1% / $1,116 | 13.5% / $1,296 |
| 12% (€72.0) | 3.5% / $825 | 5.5% / $904 | 8.2% / $1,022 | 12.1% / $1,219 | 15.5% / $1,416 |
| **15% (€82.2)** | 6.3% / $940 | 8.3% / $1,030 | **11.0% / $1,165** | 15.1% / $1,389 | 18.6% / $1,614 |
| 18% (€93.5) | 9.1% / $1,067 | 11.1% / $1,169 | 13.9% / $1,322 | 18.1% / $1,578 | 21.7% / $1,834 |

*Dollar entry prices in this table are at €1 = $1.10. At today's 1.081, multiply by 0.983.*

### Reverse DCF (Nov 24)
- **For 15%:** owner EPS must compound **19.1% a year at 25x** (14.9% at 30x; 24.4% at 20x). Base is 14.5%.
- **For Treasury-like 5.05%:** 8.8% a year at 25x.

### Re-rating test (reported only)
Base at 25x = 10.6% → at 22x = 7.9%. Below ~10%: **flagged multiple-compression sensitive.** (Dec 13: 11.4% → 8.7%, same flag.)

### Stress cases (dividends included, from $1,383.78)
| Case | Implied price | Change | 5-yr return |
|---|---|---|---|
| EPS flat + multiple down a tier (25x) | ~$1,124 | −19% | −3.4%/yr |
| EPS −15% + multiple flat (30.8x) | ~$1,176 | −15% | −2.6%/yr |
| Both (−15%, 25x) | ~$955 | −31% | −6.5%/yr |
| Cyclical trough (EPS −25%, 20x; the 2018/2022 lows) | ~$674 | −51% | −12.6%/yr |
| Taiwan blockade (largest customer region) | not modeled; assume −50% or worse near term | | Sized, not priced |

### Gate screen (veto only), spread and Layer 2 checks (Nov 24)
- **Owner P/E ≤25x:** 30.8x → **fails**, and above the 30x absolute cap. **Veto at that price.** (Dec 13: 29.7x, still fails.)
- **PEG ≤2.0:** 30.8 ÷ 14.5 = **2.1 → fails.** (Dec 13: 2.05.)
- **At the IRR entry (€1,039):** 25.4x, so it still fails by a hair. **The gate binds at €1,022** ($1,124 at 1.10; **$1,105 at 1.081**).
- **Note:** after the Jan 27 print FY2027 becomes the current year. On FY2027 owner EPS (€55.83) the gate allows up to ~€1,396. The band is re-cut at that print anyway.
- **Spread:** normalized ~3.3% − 5.05% = **−1.8 points → fails** (cross-check only).
- **SBC <15% of FCF:** ~1% ✓. **FCF ≥ net income:** TTM 157% ✓ (deposit-driven; it reverses in a downturn). Organic ✓. Price-gouging ✓.
- **Resolution in writing:** the IRR band (15% at €1,039) and the gate (€1,022) agree within 2%. The binding entry is €1,022.

---

## Phase 3.5: Position plan (written before any buy)

| Constraint | Cap |
|---|---|
| Tier | Tier 1 → 10–12% (Tier 2 → 6–8% if the visibility test is read strictly) |
| Unresolvable thesis-breaking debate | None → no extra cap |
| **Pair rule** | **ASML + TSM count as one correlated position, like MA/V and SNPS/CDNS: 4% max each, 8% combined** ← binds |
| Drawdown tolerance | Trough (−51%) on a 4% position = −2.0 points of portfolio value. The pair falls together in a semis downturn: ~−50% on 8% ≈ −4 points |
| **Planned size** | **4% maximum** (1.5% + 1.5% + 1.0%), at least one earnings print between tranches |

### Zones (expire at the Q4 2026 print, Jan 27, 2027) — USD updated for FX on Dec 13
| Tranche | Price (ADR) | Base IRR (25x) | Evidence required |
|---|---|---|---|
| Watch | > ~$1,105 (€1,022) | <15% or gate fails | None. Today $1,313.11 |
| **1 (1.5%)** | **≤ ~$1,105 (€1,022)** | ≥15%, gate passes | None beyond this plan |
| 2 (1.5%) | ≤ ~$1,010 (€935) | ≥17.5% | Jan 27 outlook: 2027 sales ≥+20% and GM ≥57%; China ≤20%; MATCH Act not enacted |
| 3 (1.0%) | ≤ ~$911 (€843) | ≥20% | 2027 GM tracking ≥57% **or** a non-Intel High-NA production commitment; no customer pushing out 2027–28 slots |

*Nov 24 USD zones were $1,125 / $1,028 / $927 at €1 = $1.10; the euro zones are unchanged [derived: ÷ 1.10, × 1.081].*

- Technicals may time a tranche inside its zone; they never move it.
- No add at any price while D2 is moving against the thesis (GM guided below 55% without a demand shock, or ASML conceding price) until a written review.
- **Ranking against TSM (ranking rule: bear-case return and tier):** TSM bear 5.4% at 21x (Dec 13) vs ASML bear ~−2.8% at 25x; ASML ranks higher on tier. If only one supplier gets bought, TSM inside its band is the better risk/return; ASML is the better business.

---

## Phase 4: Output

### 1. Decision summary
| | Nov 24 | Dec 13 |
|---|---|---|
| Tier | **Tier 1, borderline** (weakest part: capex-cycle earnings and export policy) | same |
| Management | 3.8 / 5 | same |
| Owner EPS | 2026E €40.88 → 2031E €80.30 (14.5%/yr; 9.5% from 2027) | same |
| Exit | 25x (the cap binds; median 35.4x; current 30.8x) | same (fixed, D1) |
| **15% entry** | **~$1,125** (gate; €1,022) | **~$1,105 (€1,022)** |
| Expected return | 10.6% base; 8.4% weighted | **11.4% base; ~9.2% weighted** |
| Gates | Fail (30.8x, PEG 2.1) | Fail (29.7x, PEG 2.05) |
| Cap | 4% max (pair rule) | same |
| **Action** | Wait | **Wait; MATCH Act vote is the near-term event** |

### 2. The variables that drive the answer
1. **Exit multiple.** 22x ↔ 30x swings the base from 8.7% to 15.4% (at €1,214.80). The framework's cap is what keeps today's price out.
2. **Margin path 2027–31.** The base takes GM to 57–58.5%, above every year before 2026. A return to ~52% (the 2022–25 average) turns the base into roughly the 8% CAGR row: 4–5% at 25x.
3. **The 2029–30 digestion.** One −12% year (the bear) leaves 2031 EPS where 2026 is.
4. Outside the model: Taiwan, and a full China ban (in the bear only).

### 3. What would have to be true to be wrong
- **Too cautious:** pricing lands fully in 2028, customers keep buying through 2030 (Morningstar's >€80B 2030 sales), EPS compounds ~20%, and the market keeps a ~30x multiple.
- **Too generous:** AI capex digests in 2028–29 just as capacity peaks, TSMC wins the price fight, China goes to zero, and the multiple falls to ~20x as in 2018 and 2022.

### 4. Why not now
- **Upside to a 15% price:** none at $1,313.11. It is ~19% above the band.
- **Downside to the next zone:** −16% to ~$1,105 (tranche 1); −23% to ~$1,010; −31% to ~$911.
- **Expected wait:** unknown. The 52-week low is ~$1,010 [3P]. A strong Jan 27 outlook would move the band up (FY2027 becomes the base year).
- **Price where the answer flips:** ~$1,105 (€1,022). It moves only by rerunning this in writing after the Jan 27 print.

### 5. Reversal data (first tripwires)
- **More positive:** the Jan 27 outlook guides 2027 sales ≥+25% with GM ≥57.5% and quantifies price increases; the Jun 10 CMD raises 2030 targets above ~€65B with GM ≥58%; the MATCH Act is dropped from the NDAA.
- **More negative:** 2027 sales guided below +15%, or GM below 55%; customers pushing out 2027–28 slots; the MATCH Act or a Dutch rule bans servicing in China; TSMC publicly secures price concessions; the June CMD lowers its litho-intensity outlook.

### 6. Thesis legs (falsifiable premises, for the contradiction tripwire)
1. **"ASML is the only supplier of production EUV through 2031."** Contradicted by: a non-ASML EUV tool exposing production wafers at a customer, or another patterning method qualified for a critical leading-edge layer.
2. **"Customers accept value-based pricing: GM ≥57% in 2027 and ≥58% in 2028 without a demand shock."** Contradicted by: GM guided below 55% with demand intact, or ASML conceding price to TSMC.
3. **"Demand exceeds ASML's capacity through 2028."** Contradicted by: management saying 2028 capacity now meets demand, or customers deferring delivery slots.
4. **"Lithography keeps its share of fab equipment spend (EUV layers rising in logic and DRAM)."** Contradicted by: a lower litho-intensity outlook at the Jun 10 CMD, or two years of ASML systems growth below WFE growth.
5. **"China's decline is absorbed elsewhere."** Contradicted by: a China sales/servicing ban **and** a total 2027–28 guide cut in the same period.

### 7. Tripwires
The latest scorecard is in the Dec 13 refresh at the top. Definitions (unchanged): T1 GM <52% two quarters; T2 sales down y/y two quarters with a full-year guide cut; T3 capacity added while the sales guide is cut two quarters; T4 ⚡ China sales or servicing ban; T5 ⚡ non-ASML EUV tool exposes production wafers; T6 net cash → net debt or dividend cut; moat GM <56% and installed base down two periods; Trend A sales decelerating three quarters by ≥5 points (misfit: very likely to fire mid-2027 by construction, applied as written, review compares growth with the Jan 27 guide); Trend B disclosure cut (fired at adoption: quarterly bookings dropped). Trim and sell-most reference lines: Treasury + 3 and Treasury.

### 8. Dated checkpoints
See the Dec 13 refresh. Later items carried: Apr 2027 Q1 print and AGM (shipments on plan vs slot deferrals); 2027–28 High-NA adoption (Intel 14A volume; Samsung DRAM 2028; TSMC ~2030); 2028 China (first wafer on a domestic EUV tool; ~20 domestic DUV tools delivered in 2027).

### 9. Open questions
1. **Tier:** franchise visibility (Tier 1) or earnings-level visibility (Tier 2)?
2. **China base case** if the MATCH Act passes (see the refresh).
3. Jan 27: 2027 sales, GM, China share, backlog, size of price increases, the next buyback.
4. 2025 20-F: contract-liability detail, debt terms, the Mistral accounting, the restructuring charge.
5. Whether the 25x cap should have an exception for businesses with a 10-year minimum multiple above 25x. Applied as written today.

### Not verified (Nov 24 body)
- **Not read:** the 2025 20-F notes; the full Q3 transcript (call content from coverage); Q4 2025/Q1 2026 cash flow statements.
- **Estimates carrying weight:** Q4 2026 EPS €14.85; Mistral gain tax-exempt; SBC €220M; amortization ~€85M; 2027–31 growth and margins (mine); buyback pace; 18% payout; constant FX; ~381M shares outstanding.
- **Derived:** Q3 non-operating split; core Q3 EPS; ROIC; litho share of WFE; consensus FY2028 per share; sources and uses.
- **Aggregator-sourced:** price and volume; FX; consensus and revisions; historical P/E (companiesmarketcap); 2021–25 annual figures and SBC (stockanalysis); China share by quarter; EUV/non-EUV split for Q3; peer figures; China EUV and DUV figures.
- **Carried forward, not rechecked:** Q1/Q2 2025 sales; 2012 figures; the preference-share foundation.
- **R6:** all body numbers are now one run old; re-read at the Jan 27 rerun.

## Sources
- Dec 13 refresh: price Yahoo Finance (ASML, ASML.AS), MarketBeat, Finviz, GuruFocus (Dec 11); FX Google Finance, TradingNEWS (Dec 9–11); MATCH Act: Reuters via AJOT (Dec 9), IO+ (Dec 8), TrendForce (Nov 27), Bloomberg Law, The Edge Malaysia (Dec 10), Let's Data Science (Dec); 10-year InsiderFinance (Dec 11)
- Q3 2026 release (6-K): https://www.sec.gov/Archives/edgar/data/0000937966/000162828026065813/pressreleasefinancialresul.htm
- Q3 2026 presentation (6-K): https://www.sec.gov/Archives/edgar/data/0000937966/000162828026065813/a2026_10x14xpresentation.htm
- Q2 2026 release: https://www.sec.gov/Archives/edgar/data/0000937966/000162828026048235/pressreleasefinancialresul.htm ; https://www.investing.com/news/earnings/asml-q2-outlook-tops-on-ai-chip-demand-lifts-fullyear-forecast-4792148
- Q1 2026 release: https://www.asml.com/en/news/press-releases/2026/q1-2026-financial-results ; call: https://finance.yahoo.com/markets/stocks/articles/asml-q1-earnings-call-highlights-060921813.html ; https://quartr.com/events/asml-holding-n-v-asml-q1-2026-investor-call_3YH2NGc4
- Q4/FY2025 release: https://www.asml.com/en/news/press-releases/2026/q4-2025-financial-results ; https://www.mobileworldlive.com/ai-cloud/asml-boosts-full-year-forecast-as-orders-surge/
- Q3 call coverage: https://finsee.ai/earnings/asml/2026/q3/en/ ; https://quartr.com/events/asml-holding-n-v-asml-q3-2026-pre-recorded_3YH2ckn7 ; https://stocktwits.com/news-articles/markets/equity/asml-ceo-says-china-competition-risk-is-pretty-low-country-still-has-a-long-long-way-to-go/cZxfwgURBqm ; https://www.thestar.com.my/tech/tech-news/2026/10/14/asml-forecasts-q4-sales-above-expectations-on-ai-chip-demand ; https://www.benzinga.com/node/62364842 ; https://techpowerup.com/353702/asml-shipments-to-china-surge-to-23-of-system-sales-in-q3-2026 ; https://aiweekly.co/alerts/asml-q3-china-equipment-sales-soar-109-qoq-to-23-of-system-shipments-as-memory
- Sold-out analysis: https://www.khaleejtimes.com/business/asmls-sold-out-outlook-forces-investors-to-look-beyond-demand
- Pricing and TSMC: https://www.trendforce.com/news/2026/07/16/news-asml-reportedly-seeks-higher-tool-prices-as-tsmc-pushes-back-mature-duv-tools-could-see-10-hike/ ; https://live.euronext.com/en/financial-news/asml-has-room-raise-prices-cfo-says ; https://www.trendforce.com/news/2026/04/23/news-tsmc-unveils-latest-roadmap-a12-a13-set-for-2029-without-high-na-euv-a16-volume-production-delayed-to-2027/
- China tools: https://www.tomshardware.com/tech-industry/semiconductors/chinese-chipmaking-tool-roadmap-examined ; https://www.trendforce.com/news/?p=65319 ; https://tribune.com.pk/story/2620759/china-starts-production-of-home-grown-immersion-duv-chipmaking-tools-source ; https://www.thestar.com.my/business/business-news/2026/04/17/chinas-euv-goals-not-likely-this-decade
- MATCH Act (Nov 24): https://ioplus.nl/en/posts/dutch-reject-us-match-act-over-asml-export-controls ; https://thenextweb.com/news/dutch-government-pushes-back-on-us-match-act-over-asml-chip-tool-curbs ; https://www.trendforce.com/news/2026/08/25/news-u-s-may-push-near-total-asml-china-ban-on-duv-sales-and-servicing-amid-chinas-domestic-lithography-push/
- 2030 targets: https://live.euronext.com/en/products/equities/company-news/2024-11-14-asml-provides-updated-view-market-opportunities-2024
- Remuneration: https://ourbrand.asml.com/m/2aab148d7a4a5d62/original/asml-2025-remuneration-report.pdf
- Mistral: https://www.bloomberg.com/news/articles/2025-09-09/asml-pumps-1-3-billion-into-mistral-in-boost-for-european-ai ; https://www.techzine.eu/news/applications/144205/asml-maintains-stake-in-mistral-with-400-million/
- History: https://www.sec.gov/Archives/edgar/data/937966/000093796620000003/a20200122q4presentatione.htm ; https://www.sec.gov/Archives/edgar/data/937966/000093796621000007/asml-20201231.htm ; https://www.sec.gov/Archives/edgar/data/937966/000093796616000017/a20-fasml2015.htm ; https://stockanalysis.com/stocks/asml/financials/ ; https://stockanalysis.com/stocks/asml/financials/cash-flow-statement/
- Consensus: https://sg.finance.yahoo.com/quote/ASML/analysis ; https://finance.yahoo.com/quote/ASML.AS/analysis/ ; https://simplywall.st/stocks/pe/semiconductors/bvl-asmlus/asml-holding-shares/future ; Morningstar: https://global.morningstar.com/en-gb/stocks/asml-earnings-long-term-prospects-vastly-improved
- P/E history: https://www.companiesmarketcap.com/asml/pe-ratio/
- Price and FX (Nov 24): https://markets.financialcontent.com/wss/quote?Symbol=NQ%3AASML ; https://www.fxstreet.com/news/euro-stuck-under-110-as-weak-us-data-fails-to-slow-the-dollar-202611192225
- Peers: https://finviz.com/news/405807/lam-research-corporation-reports-financial-results-for-the-quarter-ended-september-27-2026 ; https://www.trivano.com/persbericht/769362-769362.html ; https://marketbeat.com/instant-alerts/transcript-kla-q1-earnings-call-highlights-2026-10-28/ ; https://www.securities.io/kla-posts-fiscal-q1-revenue-of-4-14-billion-above-guidance-midpoint/ ; https://www.appliedmaterials.com/us/en/newsroom/press-releases/081326-applied-materials-announces-third-quarter-2026-results.html
- Framework: claude/Investment-Framework-Migration-Nov14-2026.md ; claude/Investment-Framework-Amendments-Nov15-2026.md ; claude/Investment-Framework-Amendment-Key-Debates-and-Peer-Forensics-Nov21-2026.md ; claude/Position-Management-Discipline-Nov22-2026.md ; claude/TSM-Phases-1-4-Nov24-2026.md

*Not investment advice.*
