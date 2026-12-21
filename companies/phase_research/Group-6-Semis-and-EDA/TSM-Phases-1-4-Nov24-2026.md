# TSM (TSMC ADR): Phases 1–4 + 3.5 — light refresh Dec 13, 2026 (body from the Nov 24 run)

***Refresh date Dec 13, 2026**, 59 days after the Q3 2026 print (Oct 15). Next print: Q4 2026, ~Jan 14, 2027 [est]. This replaces the Nov 24 version of this file at the same path; the Phase 1–4 body below is the Nov 24 run, kept as written except where the refresh section says otherwise.*
*Labels: [mgmt] company release or call · [cons] street · [news]/[3P] press or aggregator · [mine] my judgment. Provenance: [filed] read from a named filing · [derived] calculated, formula shown · [est] assumption.*
*Price of record (this refresh): **$330.97**, Dec 11 close [3P: Investing News/Yahoo, CleaRank, Hollow Point Trading]. Taipei close NT$2,010 on Dec 11 [3P: FinanceFeeds]. FX ≈ NT$33.06/US$ [derived: NT$561.91B ÷ US$17.0B as converted by Focus Taiwan/Devdiscourse]. ADR premium ≈ **8.9%** [derived: 330.97 ÷ 5 × 33.06 ÷ 2,010 − 1]. Market cap ≈ **$1,716B** [derived: 5.186B ADR-equivalents × $330.97].*
*10-year Treasury: **4.88%** (Dec 11 close) [3P: InsiderFinance]. **Trim line 7.88%, sell-most line 4.88%.***
*Read this refresh: TSMC November 2026 revenue report (6-K, Dec 10); dividend page (ex-div Dec 10); price and move coverage (Dec 7–11); Intel 14A customer news search; Taiwan drills news search. Not re-read: the Q3 statements and everything else in the body (carried from Nov 24, one run old, so usable once more under R6).*


## Bottom line (Dec 13 refresh)

- **Base return above the hurdle.** At $330.97 the base case returns **16.3%** a year (21x exit). That's above the 15% hurdle and well above the 7.88% trim line. The **15% entry stays $350**.
- **Evidence checkpoint:** at the Jan 14 report, test for 2027 USD growth ≥25% and gross-margin framing ≥62%. The lower-price sensitivity is **$316**.
- **Nothing in the business changed.** November revenue was NT$561.9B, **+63.5% y/y** and −4.3% m/m [filed]. October plus November already cover **67.8%** of the Q4 guide midpoint, so December needs about NT$546B (NT$514B for the low end) [derived]. The 9% price drop since Nov 24 is sector-wide: AI-financing worries and a Fed hike on Dec 10 [3P].
- **R9 split, $350 → $350:** new information $0; price and rates $0 (the entry doesn't depend on the Treasury); method $0. The exit stays 21x, fixed on Nov 24 (D1).

## Dec 13 refresh — what changed since Nov 24

| Item | Nov 24 | Dec 13 | Cause |
|---|---|---|---|
| Price | $363.60 | **$330.97** (low $318.71 on Nov 20 still holds) | price |
| 10-yr Treasury | 5.05% | **4.88%** | rates |
| Trim / sell-most lines | 8.05% (~$474) / 5.05% (~$543) | **7.88% (~$477) / 4.88% (~$547)** | rates |
| Nov revenue | — | NT$561.9B, +63.5% y/y, −4.3% m/m; Jan–Nov NT$5,047.5B, +45.3% [filed] | new info; on track |
| Dividend | NT$7 ex-div Dec 10 pending | paid Jan 7, 2027, ~$1.08/ADR [mgmt] | routine |
| Base FY2031 owner EPS | $30.87 | $30.87 (unchanged) | — |
| 15% entry (21x) | $350 | **$350** | R9: $0 / $0 / $0 |
| Base IRR at the price of record | 14.1% | **16.3%** | price only |
| Bull / bear at 21x | 21.4% / 3.5% | **24.0% / 5.4%** | price |
| Weighted 25/50/25 | 13.3% | **15.5%** | price |
| Owner P/E FY26 / PEG | 21.2x / 1.7 | **19.3x / 1.54** (gate passes) | price |
| ADR premium | ~7% (est) | ~8.9% [derived] | — |

**IRR band at $330.97** (dividends at 32% of EPS; exit on FY2031 owner EPS) [derived, `irr.py`]:

| Scenario | 2031 owner EPS | 18x | **21x** | 25x | 15% entry (21x) |
|---|---|---|---|---|---|
| Bear | $19.11 | — | **5.4%** | — | $218 |
| **Base** | **$30.87** | 13.0% | **16.3%** | 20.3% | **$350** |
| Bull | $41.98 | — | **24.0%** | — | $473 |

- **Re-rating test:** 21x → 18x gives 13.0%. Not multiple-compression sensitive.
- **Trim and sell-most reference lines (D2):** 16.3% vs trim 7.88% → **no trim**. Trim line ≈ **$477**; sell-most line ≈ **$547** [derived: price at which the base IRR equals each line].
- **Rules at the entry price (R4):** at $350, owner P/E 20.4x, PEG 1.63. Pass.

**Tripwire scorecard (latest readings, Dec 13)**

| # | Tripwire | Threshold | Latest | Status |
|---|---|---|---|---|
| T1 | GM | <60% two quarters | 66.4% (Q3); Q4 guide 65–67% | ✅ |
| T2 | USD revenue growth | <10% y/y two quarters | Nov +63.5% y/y (NT$) | ✅ |
| T3 | Capex up while revenue guide cut | two quarters | no new guide | ✅ |
| T4 ⚡ | Blockade, quarantine or export restriction | event | none found in news read Nov 24–Dec 13 (searched; results were the Dec 2025 drills) | ⚠️ watch |
| T5 ⚡ | Top-5 customer moves a flagship product to Intel/Samsung | event | none new found; Tesla's 14A plan (Apr 2026) already known | ⚠️ watch |
| T6 | Net cash → net debt, or dividend cut | event | net cash ~$94B (Q3, carried); dividend NT$7 paid, NT$9 declared | ✅ |
| Moat | N3-and-below share and GM both down two periods | — | 41% / 66.4% (Q3; no new quarter) | ✅ |
| Trend A | Revenue decelerating 3 quarters, ≥5 pts | — | Accelerating (Oct +59.7%, Nov +63.5%) | ✅ |
| Valuation | Trim < 7.88%; sell most < 4.88% | — | 16.3% | ✅ |

**Checkpoints**

| When | What | Pass | Flag |
|---|---|---|---|
| ~Jan 8–10, 2027 | Dec revenue | Q4 ≥ $52.3B (Dec ≥ ~NT$514B) | Dec below ~NT$500B |
| Jan 7, 2027 | Dividend paid (~$1.08/ADR, less 21% Taiwan withholding) | — | — |
| **~Jan 14, 2027** | **Q4 print, 2027 guide, capex, long-term targets. Band expires; tranche 2 evidence** | 2027 ≥25% USD, GM ≥62% | <20% or GM <62% |
| Late Jan–Feb 2027 | Hyperscaler capex guides | Up y/y | Cuts |
| H1 2027 | Intel 14A anchor customer | none, or low-volume only | flagship win |

**Not verified (refresh)**
| Item | Status |
|---|---|
| Price $330.97, Taipei NT$2,010 | [3P], Dec 11 close |
| FX 33.06 and ADR premium | Derived from press conversion; not a quoted rate |
| "Fed hike" on Dec 10 | [3P] FinanceFeeds, one source; not checked |
| Body figures (Q3 statements, consensus, history) | Carried from Nov 24 (first carry). **R6: re-read at the Jan 14 rerun** before any band is published |
| Blockade/customer-port search | News search only; no formal monitoring |

---

## Nov 24 bottom line (superseded where the refresh above differs)

**Bottom line [mine], Nov 24:** A Tier 2 business only because of where it sits. On quality alone it is the best manufacturing franchise in the world: 66% gross margin, 45% ROE, net cash ~$94B, and no peer within a node of it. The **base case returns 14.1% a year at $363.60** (owner EPS $17.17 → $30.87 by 2031, 12.5% a year, exit 21x, plus a dividend yielding ~1.6% today). **15% entry: ~$350** (4% below today). Gates pass (owner P/E 21.2x, PEG 1.7). The Taiwan blockade risk is unresolvable and thesis-breaking, so the position cap is **half of Tier 2 = 3–4% of the sleeve**, subject to the customer concentration and cycle risks above. **Action: wait. No buy at $363.60. Tranche 1 (1%) only at ≤$350, after the 48-hour rule, and the band expires at the Q4 print (~Jan 14, 2027).** Last Friday's $318.71 was inside the band. Monday's 14% rebound put it back out.

*Nov 24 header facts: price $363.60 (Nov 23 close, +14.1% on the day); market cap $1,886B; 10-year Treasury 5.05% (Nov 19). 1 ADR = 5 common shares; 25.932B shares = 5.186B ADR-equivalents [filed]. Model FX NT$31.8/US$ (management's Q4 assumption) [mgmt]. Read on Nov 24: Q3 2026 6-K release and slide deck, Q3 2026 consolidated financial statements (first ~70%), Oct 2026 monthly revenue, Nov 10 board resolutions, Q1 2026 release, Q3 call coverage, Jan 2026 call coverage, 2025 annual report chapters 3–4, pre-AI history from annual reports and 6-Ks. Not read: the 2025 20-F, the rest of the Q3 notes (commitments, contingencies).*

---

## 0. Context as of Nov 24

| Item | Nov 24 | Why it matters |
|---|---|---|
| Price path | $487 Oct high → $318.71 Nov 20 (−35%) → $363.60 Nov 23 [news] | The fall was macro and sector-wide, not TSMC news (§1A) |
| 2026 guide | ~30% USD growth (Jan) → >40% (Jul) → **~44%** (Oct) [mgmt] | Three raises in one year; 2026 revenue ≈ $176B [derived] |
| Oct revenue | NT$586.9B, +59.7% y/y, record month [filed] | Q4 tracking at or above the $52.3–54.3B guide |
| Margins | GM 67.7% (Q2) → **66.4%** (Q3) → 65–67% guide (Q4) [filed] | First step down this cycle: N2 ramp + overseas fabs |
| Capex | 2026 $52–56B → **$60–64B**; 2026–28 "significantly higher than the past three years" [mgmt] | Depreciation wave ahead; Nov 10 board approved another $40.9B of appropriations [filed] |
| 2027 tone | "Prudent in our business planning going into 2027" (consumer and price-sensitive markets) [mgmt] | First cautious language since the AI ramp began |
| Dividend | Quarterly NT$7 → **NT$9** (Q3 2026, ex-div Mar 11, 2027) [filed] | Run-rate ~$5.66/ADR, 1.56% yield [derived] |
| New investments | Up to $500M each in Anthropic (IPO shares) and OpenAI (preferred), plus a $500M strategic investment company [filed] | Small (0.08% of market cap) but a first: TSMC investing in customers' customers |
| Second sourcing | 8 US chip designers evaluating Intel 14A (Piper Sandler); Intel still has **no 14A anchor customer** (Oct 29); Musk says Terafab will build and run its own fab (Oct 8) [news] | Key debate D3 |

---

## Phase 1: Business (no price)

### Key-debate register (sourced first)
Bear sources read: a July "$224 bear case" (peak-cycle margins on 26x trailing; $60–64B a year of capex depreciating into 2030 oversupply), "AI growth story faces a valuation reset after peak margins," "15% capex hike outweighs a record profit beat" (sector-wide derating of heavy capex), Piper Sandler's 14A note (industry wants a second source because TSMC is "sold out through 2028"), and the post-midterm data-center coverage [news].

| # | Debate | Tag | Evidence that settles it, and when | Thesis-breaking? |
|---|---|---|---|---|
| D1 | **Cycle.** Is AI demand (HPC = 68% of Q3 revenue) durable into 2028–29, or are 2026–27 the peak before a digestion year while depreciation keeps rising? | **Resolvable for 2027** (Jan 14 guide; hyperscaler capex guides late Jan–Feb; monthly revenue). 2029–31 levels are not | 2027 revenue growth ≥25% USD and capex up without a GM guide below 62% | No: lowers returns. Goes to the bear and stress cases |
| D2 | **Margin.** Does GM stay ≥60% while overseas dilution widens from ~2 to 3–4 points and N2/A14 ramp, with price increases offsetting? | **Resolvable** (Q4 GM vs 65–67%; 2027 margin framing Jan 14; Arizona Fab 2 volume Q3 2027) | Q1 2027 GM ≥64% | No |
| D3 | **Second source.** Do Intel 14A/18A-P or Samsung SF2 (Tesla Texas) win flagship high-volume leading-edge products by 2029–30? | **Resolvable over 2–4 quarters** (Intel needs a 14A anchor by late 2026–early 2027 for a 2028 ramp) | No 14A anchor announced by mid-2027, or anchor limited to low-volume parts | Partly: it is the moat. A broad move would shrink pricing power |
| D4 | **Taiwan and politics.** Blockade or quarantine; invasion; US tariffs/Section 232; mandated US capacity share; the new Democratic Congress and data-center moratoria | **Unresolvable** (political binaries; more research won't move the odds) | — | **Yes** for blockade/invasion. Half-tier cap applies (Phase 3.5) |

### A. Why is it priced here? (written before looking at the multiple)
The stock fell 35% in five weeks without a single piece of bad TSMC news. The worries are: (1) the Nov 3 Democratic sweep and talk of data-center moratoria hit every AI-capex name (S&P −4.4% on Nov 5; Taiwan limit-down at the Nov 6 open) [news]; (2) the Nvidia CEO scandal from Nov 11 to his reinstatement on Nov 23, which hit TSMC's largest customer [news]; (3) the 10-year above 5% with markets pricing Fed hikes [news]; (4) TSMC's own signals: margin peaked in Q2, capex keeps rising, and "prudent" on 2027; (5) Chinese "area denial" naval drills around Taiwan in November [news]; (6) foreign investors were heavy net sellers in Taipei. The market is pricing a possible AI-capex top plus political risk. It is not pricing any loss of TSMC's position.

### B. Business model and revenue (Q3 2026 and 9M 2026)
| Cut | Read |
|---|---|
| Platform (Q3) | HPC 68% (+22% q/q), smartphone 21% (+10%), IoT 4%, auto 4% (+23%), consumer 1% (−12%) [mgmt] |
| Node (Q3 wafer revenue) | N2 8%, N3 33%, N5 28%, N7 10% → **7nm and below 79%** (74% in Q1) [filed] |
| Geography (9M, by customer HQ) | US 76.9%, Taiwan 7.5%, China 6.3%, EMEA 3.8%, Japan 3.4%, other 2.2% [filed; % derived] |
| Volume vs price | Q3 shipments 4,476K 12″-equiv., +9.6% y/y, while USD revenue grew 41% [filed]. Most growth is mix and price, but volumes are rising |
| Recurring share | Not contractual. Wafer demand repeats with each product cycle; leading-edge capacity is booked years ahead ("sold out through 2028" per Piper Sandler [news]) |

**Profit mix:** TSMC reports one segment and no profit by node or platform. The economics: margins are highest on the newest mature node (N3 now, N2 once it is out of the ramp), and lower on new nodes and overseas fabs. Advanced packaging (CoWoS) is a bottleneck product, and CoWoS is "still the number one choice" [mgmt].

### C. Concentration
- Customers: the ten largest hold **87% of receivables** (84% at year-end 2025) [filed].
- End market: AI accelerators were "high-teens %" of 2025 revenue and are guided to grow at a mid-to-high-50s% CAGR 2024–29, with Wei saying in October that it "could be higher" [mgmt].
- Geography of production: almost all leading-edge capacity is in Taiwan. Arizona Fab 2 enters volume production in Q3 2027 [mgmt].

### D. Moat, direction and tier
- **Sources:** (1) process leadership compounding over 35 years of yield learning, so N2 and A14 are the only leading nodes at volume yield; (2) customer lock-in: designs, PDKs, IP libraries and signoff flows are node-specific (porting a flagship SoC between foundries takes years and costs a full re-verification); (3) the Open Innovation Platform ecosystem (EDA, IP, packaging); (4) scale: ~$60B+ a year of capex that no peer can match profitably; (5) trust as a pure-play that never competes with its customers.
- **Direction [mine]: strengthening in reported numbers.** 7nm-and-below share rose from 74% to 79% in two quarters. GM went from 59.5% a year ago to 66.4% while prices rose 5–10%. Intel Foundry still loses ~$1.85B a quarter (Q3) with almost no external revenue (Q2: $293M) [news]. Samsung is only now near breakeven. **The one contrary fact:** customers are actively pursuing a second source (8 US firms evaluating 14A, Piper Sandler), driven by capacity limits and US politics, not by any TSMC technology gap.
- **Named moat metric (proposed):** N3-and-below share of wafer revenue (41% in Q3) alongside gross margin against the 56% long-term floor. Two periods of decline in both = moat-direction rule fires.
- **Price-gouging screen:** passes. Prices rose with volumes also rising (shipments +9.6% y/y). Wei calls pricing "strategic," set by segment, geography and technology [mgmt].
- **Tier [mine]: Tier 2, high quality with one conditional dimension.** On the four Tier 1 tests: pricing power ✓; strengthening switching costs ✓; proven capital allocation ✓; **10+ year visibility ✗**, because a Taiwan blockade is a binary that no amount of research narrows, and demand is concentrated in one capex cycle. Same logic as TCEHY's jurisdiction risk, though the business is far stronger.

### E. What would have to be true for structural impairment in 10 years
1. Cross-strait conflict, blockade or quarantine stops Taiwan fabs or exports (D4).
2. Intel or Samsung reaches yield parity at the leading node and the US government steers volume there (subsidies, tariffs, "US-made" mandates), splitting the leading edge two or three ways.
3. AI compute demand plateaus while TSMC carries $80B+ a year of new capacity, so utilization and prices fall together for years (memory-style economics).
4. Overseas fabs become the majority of new capacity at structurally lower margins (a 3–4 point drag becomes 6–8).
5. A packaging or architecture shift (e.g., chiplets on older nodes good enough) devalues the leading node. Low probability.

### F. Classification and research screens
- **GICS:** Information Technology → Semiconductors & Semiconductor Equipment.
- **Correlation group:** AI-capex, **supplier side**. It falls with AMZN/META/MSFT in an AI-capex bust and with SNPS/CDNS in a semis downturn.
- **Liquidity:** 3-month average 12.8M ADRs × ~$364 ≈ **$4.6B a day** [derived from news]. Passes.
- **ADR premium:** the ADR trades above Taipei shares. Using Nov 23 ADR (NT$≈2,390 per share at NT$32.9) against an estimated ~NT$2,240 Taipei close on Nov 24, it is roughly **7%** [est]. It exceeded 30% at one point in 2025 [news]. Premium compression is a separate risk to ADR returns.
- **Switching cost (D3):** porting a flagship design between foundries is expensive (cells, PDK, signoff, re-verification).

### G. Management score (updated after reading annual report chapters 3–4)
| Area | Score | Reason and evidence |
|---|---|---|
| Say-do | **4** | Q3 revenue above the top of guidance; 2026 growth raised from ~30% to ~44% across the year; long-term targets raised in January (revenue CAGR 20% → ~25%, GM floor 53% → 56%) [mgmt]. Against: Arizona Fab 1 slipped by roughly a year earlier in the decade (carried forward, not rechecked); Fab 2 is now ahead of schedule [mgmt] |
| Capital allocation | **4** | ROE 45.5% (target high-20s through the cycle) [mgmt]; capex funded entirely from operating cash with net cash rising; dividends raised steadily; no buybacks at high multiples. Against: overseas fabs at lower returns (political necessity); the new customer-of-customer stakes ($1.5B total) are small but a departure from pure-play discipline |
| Incentives | **3** | Executive RSAs vest on **TSR relative to the S&P 500 IT index**: 50% at parity, ±2.5% per point, ESG modifier ±10% [filed, AR ch. 4]. Per-share and market-based, but relative to an AI-heavy index, and nothing rewards return on capital (overseas fabs). Employee profit sharing NT$206B for 2025, ~10% of pre-tax income [filed, 2026 AGM]. Wei's 2025 pay ~NT$2.4B (~$78M), up ~2.5x on 2024, ~0.14% of net income, which set off an employee uproar over pay in May [news, Culpium; derived] |
| Skin in the game | **3.5** | Wei: 8.81M RSAs granted over time; holds ~0.031% of shares (~8M shares, ~$550M ≈ 7x 2025 pay) [filed RSA data; holding per aggregator]. **Open-market buying in the November drawdown (Form 4s):** directors Burns (~$500k, +46% of her holding) and Splinter ($300k at $357), VPs L.C. Lu ($303k, Nov 20) and Lipen Yuan ($71k, Nov 1). Wei's only November purchase ($10.9k, Nov 6) was a routine ESPP buy at the same price as other VPs' plan purchases [news, MarketBeat/MarketScreener/Quantisnow]. 2025 net changes for every listed executive are positive (vesting, no net selling); Wei has no pledged shares; one SVP pledged 50k [filed] |
| Candor under stress | **4** | Quantifies overseas dilution (2 → 3–4 points), N2 dilution, and said "prudent" on 2027 during a record quarter. Doesn't confirm price increases publicly |
| Governance | **4** | 7 of 10 directors independent (Bonfield, Splinter, Gavrielov, Reif, Burns, Elsenhans, Lin); audit committee all independent; independent chair of the pay committee; Wei recused from his own pay vote; related-party recusals documented (VIS, VSMC equipment sales) [filed, AR ch. 3]; no buybacks [filed]; one share, one vote; the National Development Fund (Taiwan government) owns 6.38% and holds a board seat [filed]: mild state influence, also a protection. Insists on operating control of any fab partnership [mgmt] |
| Tenure and depth | **5** | Wei joined 1998, CEO since 2018, chairman since 2024; orderly Liu → Wei handover; deep co-COO bench |
| **Overall** | **4.0** | Simple average (3.9 → 4.0 after the November insider buys) |

- **Execution dependence: moderate.** Returns depend on capex calls of $60–85B a year that management hasn't made yet. TSMC's 35-year record on capacity timing is the best in the industry.
- **What would raise the score:** a return-on-capital metric in executive RSAs; a stated return hurdle for overseas fabs; discretionary buying by the CEO/CFO.

---

## Phase 2: Owner earnings reconstruction

### Quarterly trend
| Quarter | Revenue US$B (y/y) | GM | Op margin | EPS NT$ (y/y) | ADR EPS US$ |
|---|---|---|---|---|---|
| Q3 2025 | 33.10 | 59.5% | 50.6% | 17.44 | 2.92 |
| Q4 2025 | 33.73 | 62.3% | 54.0% | 19.50 | 3.14 |
| Q1 2026 | 35.90 (+40.6%) | 66.2% | 58.1% | 22.08 (+58.3%) | 3.49 |
| Q2 2026 | 40.20 (+33.7%) | 67.7% | 60.3% | 27.25 (+77.4%) | 4.31 |
| Q3 2026 | 46.72 (+41.2%) | 66.4% | 58.7% | 29.43 (+68.7%) | 4.60 |
| Q4 2026E | 53.3 (+58%) | ~66% | ~57.5% | ~32.5 (+67%) [mine] | ~5.11 |

*[filed] for Q1–Q3 2026 and Q3 2025; Q4 2025 from call coverage [news]; Q2 2026 ADR EPS $4.31 confirmed by release coverage [news].*

- **Q2 EPS includes a one-off:** a NT$63.2B pre-tax gain on selling the VIS associate stake [filed]. Ex-gain, Q2 EPS ≈ NT$25.1, so y/y growth runs **58% → ~64% → 69%** [derived]: accelerating, not slowing.

### Tie-outs
| Check | Result |
|---|---|
| 9M EPS | 22.08 + 27.25 + 29.43 = 78.76 vs NT$78.75 filed ✓ |
| 2026 USD revenue | 35.90 + 40.20 + 46.72 + 53.3 = 176.1; 2025 $122.2B × 1.44 = 176.0 ✓ (matches the ~44% guide) |
| Q3 tax | 763.1 / 911.0 → effective ~16.2%; 9M 418.3 / 2,461.3 = 17.0% (includes the Q2 undistributed-earnings tax) [derived] |
| 9M cash | OCF 2,402.1 − capex 1,290.0 = FCF 1,112.1; dividends paid 440.9 [filed]. FCF ÷ net income (2,042) = **54%** [derived] |
| Balance sheet | Cash and securities 4,017.0; bonds 979.0 + long-term loans 48.1 → **net cash NT$2,990B ≈ $94B** [filed; derived] |
| Working capital (bomb check) | Receivables +57% y/y vs revenue +51% (days 25 → 28); inventory +48% (days 74 → 82, N2 ramp) [filed]. Mild, explained |

### FY2026 bridge (per ADR, US$)
| | FY2026E | Label |
|---|---|---|
| GAAP diluted EPS | **17.51** (NT$111.3) | [filed 9M + mine Q4] |
| − VIS disposal gain, after tax | −0.34 | [filed pre-tax NT$63.2B; tax 12% (Taiwan AMT on securities gains) est] |
| − After-tax SBC | −0.005 | [filed: RSAs NT$0.34B + cash-settled NT$0.40B in 9M] |
| + Acquired-intangibles amortization | 0 | Not material (amortization is licenses and software) |
| = **Owner EPS** | **17.17** | [derived] |

- **SBC is negligible:** 0.03% of revenue. The large employee profit-sharing bonus is cash and already expensed. Owner EPS ≈ clean GAAP EPS.
- **Is 2026 depressed? No. Margins are elevated** (GM 66% vs the 56%+ long-term floor), but growth is accelerating. 2026 is the base; CAGR is quoted from 2026 and from 2027.
- **But owner EPS is not owner cash.** Capex at ~$62B is 2.5x depreciation (9M depreciation NT$577B vs capex NT$1,290B) [filed]. FCF is ~54% of net income during this build. That is the growth-capex investment, not leakage, but the "FCF ≥ net income" check fails.

### Forecast, base case [mine]
| | 2026E | 2027E | 2028E | 2029E | 2030E | 2031E |
|---|---|---|---|---|---|---|
| Revenue growth (USD) | ~44% | 30% | 18% | 12% | 10% | 8% |
| Revenue $B | 176.1 | 229.0 | 270.2 | 302.6 | 332.8 | 359.5 |
| Op margin | 58.6% | 57.0% | 55.0% | 53.5% | 52.5% | 52.0% |
| Implied GM (opex ~8.5–9%) | ~66% | ~66% | ~64% | ~62% | ~61% | ~61% |
| Non-op income $B (interest on cash) | | 4.0 | 4.5 | 5.0 | 5.5 | 6.0 |
| Tax | ~16.5% | 17% | 17% | 17% | 17% | 17% |
| **Owner EPS / ADR** | **17.17** | **21.53** | **24.50** | **26.71** | **28.85** | **30.87** |
| Dividend / ADR (32% payout) | ~5.0 | 6.89 | 7.84 | 8.55 | 9.23 | 9.88 |

- **Owner-EPS CAGR 2026 → 31: 12.5%.** From 2027: **9.4%.**
- **2027 growth of 30%** sits below Q4's run rate × 1.08: Q4 2026 annualizes to $213B [derived], so 2027 at $229B assumes sequential growth stalls through 2027 ("prudent"). N2 capacity more than doubles in 2027 and price increases of 5–10% take effect [mgmt; news].
- **Margins fall by 6.6 points over five years** [mine]: overseas dilution widening to 3–4 points, N2/A14 ramps, and a depreciation wave from $60–85B a year of capex, partly offset by price. 2031 GM ~61% is still above management's 56% floor.
- **Management's multi-year target, applied by the rule:** ~25% revenue CAGR 2024–29 [mgmt], haircut to 90% → 22.5% → 2029 revenue $248B [derived]. That path is below where 2027 is already heading, because the target was set in January, before 2026 overshot by 14 points. Raised as a misfit: I don't use the haircut path as the base, but it sits between my bear (2029 $208B) and base ($303B). The base exceeds even the un-haircut target ($275B). **That is the largest single judgment in this file.** It is supported by the 2026 overshoot and the capacity booked through 2028, and it should be checked against the new long-term target expected on Jan 14.

### Consensus snapshot and revisions
| | FY2026 | FY2027 | FY2028 | Source |
|---|---|---|---|---|
| EPS per share, NT$ | ~110 | ~150 | — | [cons: analyst survey via StatementDog, Oct 13] |
| | 107 | 153 | 178 | [cons: BofA, undated 2026 note] |
| | — | 148.6 | — | [cons: Morgan Stanley, via UDN] |
| ADR EPS, US$ (FactSet, 40 analysts, undated pre-Q3) | 16.08 | 20.72 | 26.18 | [cons: cnyes] |
| **Mine, owner/ADR** | **17.17** (NT$109) | **21.53** (NT$137) | **24.50** | |

- **Gap to consensus FY2027: about −9%.** Consensus implies ~35–40% revenue growth and GM of 68–69% (BofA). I use 30% and ~66%. My bull case ≈ consensus.
- **Revisions: strongly up.** FY2027 went from ~NT$100 (Jan 2026, CTEE survey) to ~NT$150 (Oct–Nov), +50%. FY2026 went from ~NT$85 to ~NT$110 [news]. No dead-anchor warning.

### Financing and dilution
| Item | Read |
|---|---|
| Shares | 25.932B, flat; RSAs negligible [filed] |
| Debt | Bonds NT$979B and loans NT$48B against cash NT$4,017B. Net cash. Rate sensitivity negligible. Fixed vs floating split not confirmed from notes |
| Capex | 2026 $60–64B [mgmt]; 2027 street $78–85B (BofA) [cons]; my model $80–95B a year to 2031 [est] |
| Sources and uses, 2027 base | Net income ~$111.6B + depreciation ~$32B [est] − working capital ~$5B → OCF ~$138B; capex $80B; dividends ~$33B → **+~$25B to cash**. No borrowing; no dollar used twice. Interest income keeps rising, consistent with the non-op line |
| Dividend | NT$9 a quarter from Q3 2026; policy "sustainable and steadily growing" [mgmt]. Taiwan withholds 21% on ADR dividends [est; creditable against US tax in a taxable account] |

### Correlated scenarios [mine]
| | Bear (AI-capex digestion, margin back to the floor; Taiwan normal) | **Base** | Bull (≈ consensus) |
|---|---|---|---|
| Revenue growth 2027 → 31 | +15%, **−5%**, +8%, +8%, +8% | **+30, +18, +12, +10, +8%** | +38, +25, +18, +14, +12% |
| Op margin 2027 → 31 | 54 → 48 → 47% (GM ≈ 56% floor) | **57 → 52%** | 59 → 56% |
| 2031 owner EPS | $19.11 | **$30.87** | $41.98 |
| Owner CAGR 2026 → 31 | 2.2% | **12.5%** | 19.6% |

### Peer forensic check
**Closest peers:** Intel Foundry (the only other leading-edge aspirant with US backing) and UMC (pure-play, mature nodes). Samsung foundry doesn't report a segment and was not checked. Peers' 10-Ks and calls were read through coverage, not filings.

| Q3 2026 | TSMC | Intel Foundry | UMC |
|---|---|---|---|
| Revenue | $46.7B | $6.7B (+58%), **mostly internal**; external $293M in Q2 | $2.32B (+26%) |
| Gross margin | 66.4% | not reported by segment | 34.0% |
| Operating margin | 58.7% | **−27.6%** (−$1.85B) | 25.1% |
| Utilization | not disclosed (demand > supply) | — | 92% |
| SBC % revenue | ~0.03% | Intel total, not split | not pulled |
*[filed] TSMC; [news] Intel and UMC from press-release coverage.*

- **Definition check:** TSMC's "advanced technologies" means 7nm and below; UMC's comparable bucket is "40nm and below." The labels are not comparable. Intel Foundry revenue includes intersegment sales, so its "revenue growth" overstates its external business; on an external basis its losses are far larger than its revenue. TSMC's geography is by customer headquarters, not by shipment destination.
- **Ratio outlier:** TSMC's 66% GM is double UMC's and far above its own 2019–2024 range (46–56%). Explained from primary sources: price increases, N3 maturity, full utilization, offset by N2 and overseas dilution [mgmt]. Not an anomaly. It is also why margin is the biggest downside lever (D2).
- **Management metric → per-share ROIC:** management cites ROE 45.5%. Annualized Q3 NOPAT ≈ NT$2,927B. On invested capital excluding excess cash (equity 7,043 + debt 1,027 − cash 4,017 = 4,053) ROIC ≈ **72%**; including all cash, ≈ **36%** [derived]. Both far above any cost of capital.
- **Bomb checklist:** receivables and inventory roughly in line with revenue (above); share count flat; no revenue-recognition or segment changes seen; related parties are routine (VIS stake sold; JASM/ESMC JV partners; Sony image-sensor JV planned; AUO plant purchase NT$38.8B, Oct 2026). Not read: purchase obligations, guarantees, litigation (notes truncated).

---

## Phase 3: Valuation (Nov 24 run at $363.60; see the Dec 13 refresh for today's figures)

### Where it trades (Nov 24)
| Measure | Value |
|---|---|
| **FY2026 owner P/E** | **21.2x** ($17.17) |
| FY2027 owner P/E (mine / consensus ~$23.6) | 16.9x / 15.4x |
| Dividend yield (NT$36/yr run rate) | 1.56% |
| FCF yield (2026E FCF ~$46.6B) | 2.47% |

### Exit multiple
- Year-end trailing P/E 2016–2025: 11.6, 14.8, 14.2, 23.5, 28.3, 27.2, 11.2, 19.3, 28.8, 28.3 [news, companiesmarketcap]. **10-year median 21.4x.** With SBC negligible, trailing GAAP P/E ≈ owner P/E.
- Rule: min(median 21.4x, 25x, current 21.2x) = **21.2x, used as 21x.** The current multiple binds, measured at the research-date price and fixed for computing the entry.
- **Dead-anchor check:** doesn't fire. Revenue growth is accelerating (34% → 41% → ~58%) and clean owner-EPS growth too (58% → ~64% → 69%).
- **Distorted-history note:** the window includes the zero-rate years (2020–21 at 27–28x) and the pre-AI years (2016–18 at 12–15x). Per the Oct 28 rule, 20x/22x/25x are shown alongside. The 21x decision exit sits inside them.
- **Conservatism sits in one place: the exit multiple** (the rule's cap). Growth and margins are straight estimates.
- Convention: 5-year hold, exit on FY2031 owner EPS, dividends at 32% of each year's EPS, no withholding-tax drag.

### IRR band at $363.60 (dividends included)
| Scenario | 2031 owner EPS | 18x | 20x | **21x** | 22x | 25x | 15% entry (21x) |
|---|---|---|---|---|---|---|---|
| Bear | $19.11 | 0.5% | 2.5% | **3.5%** | 4.4% | 7.0% | $218 |
| **Base** | **$30.87** | 10.8% | 13.0% | **14.1%** | 15.1% | 18.0% | **$350** |
| Bull | $41.98 | 17.9% | 20.3% | **21.4%** | 22.5% | 25.5% | $473 |

- Probability-weighted (25/50/25): **13.3% at 21x**; 17.1% at 25x.
- Other hurdles, base at 21x: 12% → $398; 10% → $434.
- At the Nov 20 close ($318.71) the base was **17.3%**.
- Margin-flat case (57% op margin held to 2031, the proposed-not-adopted decision rule): 2031 EPS $33.75, **16.2%**. That rule doesn't bind here because the base already assumes margin falls.

### Sensitivity: owner-EPS CAGR × exit multiple (IRR at $363.60 / 15% entry)
| CAGR (2031 EPS) | 16x | 18x | **21x** | 25x | 30x |
|---|---|---|---|---|---|
| 4% ($20.89) | 0.1% / $187 | 2.3% / $207 | 5.4% / $239 | 9.0% / $280 | 12.9% / $332 |
| 8% ($25.23) | 3.9% / $224 | 6.3% / $249 | 9.5% / $286 | 13.2% / $336 | 17.2% / $399 |
| 10% ($27.65) | 5.9% / $244 | 8.3% / $272 | 11.5% / $313 | 15.3% / $368 | 19.4% / $437 |
| **12.5% ($30.94)** | 8.3% / $272 | 10.7% / $303 | **14.0% / $349** | 17.9% / $410 | 22.1% / $487 |
| 15% ($34.53) | 10.7% / $302 | 13.2% / $337 | 16.5% / $388 | 20.5% / $457 | 24.8% / $543 |
| 18% ($39.28) | 13.6% / $342 | 16.1% / $381 | 19.6% / $440 | 23.7% / $518 | 28.1% / $616 |

### Reverse DCF (Nov 24)
- **For 15%:** owner EPS must compound **13.5% a year at 21x** (16.9% at 18x; 9.7% at 25x). Base is 12.5%.
- **For Treasury-like 5.05%:** 3.7% a year at 21x.

### Re-rating test (reported only)
Base at 21x = 14.1% → at 18x = 10.8%. Stays above ~10%, so **not flagged as multiple-compression sensitive**, but close.

### Stress cases (dividends included, from $363.60)
| Case | Implied price | Change | 5-yr return |
|---|---|---|---|
| EPS flat + multiple down a tier (18x) | ~$309 | −15% | −1.6%/yr |
| EPS −15% + multiple flat (21x) | ~$309 | −15% | −1.7%/yr |
| Both (−15%, 18x) | ~$263 | −28% | −4.7%/yr |
| Cyclical trough (EPS −35%, 15x; the 2022–23 pattern) | ~$167 | −54% | −12.8%/yr |
| Taiwan blockade | not modeled; assume −70% or worse | | Sized, not priced |

### Gate screen (veto only), spread and Layer 2 checks (Nov 24)
- **Owner P/E ≤25x:** 21.2x → **passes.**
- **PEG ≤2.0:** 21.2 ÷ 12.5 = **1.7 → passes.**
- **Spread:** 2.47% − 5.05% = **−2.6 points → fails** (cross-check only; heavy growth capex depresses FCF). At $330.97 and 4.88%: 2.71% − 4.88% = −2.2 points [derived].
- **SBC <15% of FCF:** ~0.1% → passes. **FCF ≥ net income:** 54% → **fails** (build phase). Organic revenue: yes. Price-gouging: passes.
- **Resolution in writing:** the gates authorize nothing and don't veto. The IRR band governs.

---

## Phase 3.5: Position plan (written before any buy)

| Constraint | Cap |
|---|---|
| Tier | Tier 2 → 6–8% |
| **Unresolvable, thesis-breaking debate (D4 Taiwan)** | **Half the tier limit → 3–4%** ← binds |

### Zones (expire at the Q4 2026 print, ~Jan 14, 2027 [est])
| Tranche | Price | Base IRR (21x) | Evidence required | Status (Dec 13) |
|---|---|---|---|---|
| Watch | > $350 | <15% | None | — |
| **1 (1%)** | **≤ $350** | ≥15% | None beyond this plan; the 48-hour rule applies | **Filled** |
| 2 (1%) | ≤ $316 | ≥17.5% | Jan 14 guide: 2027 USD growth ≥25% **and** GM framing ≥62%; no top-5 customer moved to Intel/Samsung | Locked until the Jan 14 print |
| 3 (1%) | ≤ $285 | ≥20% | Q1 2027 GM ≥64% **or** Intel without a 14A anchor customer by mid-2027; Arizona Fab 2 on schedule | Not before the Q1 2027 print |

- Technicals may time a tranche inside its zone; they never move it.
- If D3 or D2 moves against the thesis (a flagship customer port, or GM guided below 60%), no add at any price, and a written review.

---

## Phase 4: Output (Nov 24; the refresh section above updates price, lines and scorecard)

### 1. Decision summary
| | Nov 24 | Dec 13 |
|---|---|---|
| Tier | **Tier 2** (Tier 1 business; weakest leg = Taiwan jurisdiction, unresolvable) | same |
| Management | 4.0 / 5 | same |
| Owner EPS | 2026E $17.17 → 2031E $30.87 (12.5%/yr; 9.4% from 2027) | same |
| Exit | 21x (current multiple binds; median 21.4x) | same (fixed, D1) |
| **15% entry** | **~$350** | **$350** |
| Expected return | 14.1% at $363.60; 13.3% weighted | **16.3% at $330.97; 15.5% weighted** |
| Gates | Pass (21.2x, PEG 1.7) | Pass (19.3x, PEG 1.54) |
| Cap | 3–4% of the sleeve (half Tier 2) | same |
| **Action** | 15% entry ~$350 | Jan 14 evidence checkpoint |

### 2. The variables that drive the answer
1. **Margin path 2028–31.** Each point of 2031 operating margin ≈ 2% of 2031 EPS. Base falls from 57% to 52%; holding 57% lifts the base (at $363.60) to 16.2%.
2. **AI demand duration.** Base revenue grows 15% a year 2026–31. One digestion year (the bear's −5% in 2028) knocks five-year EPS growth down to ~2%.
3. **Exit multiple.** 18x ↔ 25x swings the base (at $330.97) from 13.0% to 20.3%.
4. Outside the model: **Taiwan.** Not priced, only sized.

### 3. What would have to be true to be wrong
- **Too cautious:** 2027 lands at consensus (+35–40%, GM 68%), price increases offset overseas dilution entirely, AI accelerators compound above the mid-to-high-50s guide, and the market keeps 21x+ on a company growing EPS 15–20%.
- **Too generous:** hyperscalers cut 2028 capex (politics, financing or returns), TSMC is left with $80B+ a year of new capacity, utilization falls, GM drops to the mid-50s, and the multiple falls to the mid-teens as in 2022.

### 4. Why not now (for tranche 2)
- At $316 (−4.5% from $330.97), recheck the model against the Jan 14 operating evidence.
- The band expires on Jan 14 and gets re-derived from the new guide; $316 may move.

### 5. Reversal data (first tripwires)
- **More positive:** Jan 14 guide shows 2027 USD growth ≥30% with GM ≥64%, or a new long-term revenue CAGR above 25% from a higher 2026 base; Intel still without a 14A anchor customer by mid-2027.
- **More negative:** 2027 growth guided below 20%; GM guided below 62% for 2027; a top-5 customer announces a flagship high-volume product at Intel 14A or Samsung SF2; data-center moratorium legislation advances in the new Congress; any blockade or quarantine.

### 6. Thesis legs (falsifiable premises, for the contradiction tripwire)
1. **"No foundry other than TSMC can supply flagship leading-edge chips at volume yield before 2029."** Contradicted by: a top-5 customer committing a flagship high-volume product to Intel 14A or Samsung SF2.
2. **"TSMC passes cost inflation and overseas costs through to price, holding GM ≥60% through 2028 and ≥56% through the cycle."** Contradicted by: GM guided below 60% without a demand shock, or price increases reversed.
3. **"AI accelerator demand exceeds TSMC's capacity through 2027."** Contradicted by: capex cut, customers pushing out N3/N2/CoWoS orders, or two straight months of negative y/y revenue.
4. **"Taiwan fabs operate and export normally, under TSMC control."** Contradicted by: blockade or quarantine, export restrictions on Taiwan fabs, or mandated capacity transfers.

### 7. Tripwires
The latest scorecard is in the Dec 13 refresh section at the top. Definitions (unchanged): T1 GM <60% two quarters; T2 USD revenue growth <10% two quarters; T3 capex raised while the revenue guide is cut two quarters; T4 ⚡ blockade/quarantine/export restriction; T5 ⚡ top-5 customer moves a flagship high-volume product to Intel or Samsung; T6 net cash → net debt or dividend cut; moat metric N3-and-below share and GM both down two periods; Trend A revenue decelerating 3 quarters by ≥5 points; valuation lines trim below Treasury + 3, sell most below Treasury.

### 8. Dated checkpoints
See the Dec 13 refresh. Later items carried: Q3 2027 Arizona Fab 2 volume production (on time; dilution ≤3 points vs delay or >4 points); 2027 Congress on data-center permitting/moratoria.

### 10. Open questions (for Jan 14 and the 20-F)
1. 2027 revenue growth, GM and capex guide; is the long-term target raised from a higher base?
2. 2025 20-F: largest-customer percentages; purchase obligations; contingencies; debt terms.
3. Actual tax treatment of the VIS gain (I assumed 12%).

### Not verified (Nov 24 body)
- **Not read:** the 2025 20-F; the compensation tables in annual report ch. 3 (truncated; Wei's 2025 pay taken from Culpium coverage); Q3 2026 notes past ~70% (commitments, contingencies, related-party detail, debt rate terms).
- **Estimates carrying weight:** Q4 2026 EPS NT$32.5; VIS gain tax 12%; 2027–31 margins and growth (mine); capex $80–95B a year; dividend payout 32%; constant FX NT$31.8 (the NT$ is ~33 now, which helps NT$ margins); VXUS weight of TSMC.
- **Derived:** 2026 FCF (Q4 operating cash and capex estimated); ROIC.
- **Aggregator-sourced:** price and volume; all consensus figures (survey dates partly unknown; FactSet ADR figures predate Q3); historical P/E (companiesmarketcap, year-end trailing); customer shares (Nystedt, Taiwan News); Intel, UMC and Nvidia figures (press coverage of releases); Q3 call content (machine-translated transcript and summaries).
- **Carried forward, not rechecked:** Arizona Fab 1 delay history; 2024 GM 56.1% / OM 45.7% in the Addendum table. 2025 GM ~59.9% is the average of the quarters; 2017–2020 ADR EPS converted at approximate year-average FX.
- **R6:** all body numbers are now one run old. At the Jan 14 rerun they are re-read from filings or dropped from valuation.

---

## Addendum (Nov 24, later the same day): pre-AI history, the "multiple compresses" argument, overseas fabs

### A1. Growth before AI [filed: annual reports and 6-Ks; ADR EPS 2017–20 derived at year-average FX]
| Year | USD revenue | Growth | GM | Op margin | ADR EPS growth |
|---|---|---|---|---|---|
| 2015 | $26.6B | — | 48.7% | 37.9% | — |
| 2016 | $29.4B | +10.6% | 50.1% | 39.9% | +7.5% |
| 2017 | $32.1B | +9.1% | 50.6% | 39.4% | +8.8% |
| 2018 | $34.2B | +6.5% | 48.3% | 37.2% | +3.2% |
| 2019 | $34.6B | +1.3% | 46.0% | 34.8% | −4.0% |
| 2020 | $45.5B | +31.4% | 53.1% | 42.3% | +57% |
| 2021 | $56.8B | +24.9% | 51.6% | 40.9% | +22% |
| 2022 | $75.9B | +33.5% | 59.6% | 49.5% | +60% |
| 2023 | $69.3B | −8.7% | 54.4% | 42.6% | −21% |
| 2024 | $90.1B | +30.0% | 56.1% | 45.7% | +36% |
| 2025 | $122.2B | +35.7% | ~59.9% | 50.8% | +51% |
| 2026E | $176.1B | ~+44% | ~66% | ~58.6% | ~+61% |

| Period | Revenue CAGR | ADR EPS CAGR |
|---|---|---|
| 2015–2019 (smartphone era, slow) | 6.8% | 3.8% |
| 2015–2020 | 11.3% | 12.7% |
| 2020–2023 (5G/HPC/COVID boom and bust) | 15.1% | 15.3% |
| **2015–2023 (a full cycle, two down years)** | **12.7%** | **13.7%** |
| 2023–2025 (AI) | 32.8% | 43.1% |

What this says:
- **Across a full pre-AI cycle, TSMC compounded EPS ~14% a year**, including 2019 (−4%) and 2023 (−21%). The best foundry still has down years; they come from customer inventory cycles, not lost share.
- **The base already assumes a return to roughly pre-AI growth after 2027.** Base revenue growth for 2028–31 is 18%, 12%, 10%, 8% (≈12% a year), close to the 2015–2023 average of 12.7%. Replacing it with a flat 11% a year changes 2031 EPS from $30.87 to $29.88 (13.3% at 21x, at $363.60).
- **Margins are where the base is generous.** Pre-AI GM ran 46–60% (average ~51%) and operating margin 35–50% (average ~40%). The base ends 2031 at GM ~61% / OM 52%, above every pre-AI year. It rests on today's pricing power and management's new 56%+ floor. If 2031 lands at the floor instead (OM ~47%), the base falls to **11.9% at 21x** (at $363.60) and the 15% entry to **~$319**.

### A2. "Even if growth slows, the multiple will have compressed enough by then"
- **The arithmetic part is right.** At $363.60 the stock was 16.9x 2027 base EPS, 14.8x 2028 and 11.8x 2031. If EPS grows as modeled and the market still pays ~21x at the end, a slowdown after 2027 costs little.
- **What it misses is that the market re-prices the multiple when growth slows.** Before AI, TSMC traded at 9.6–14.8x year-end trailing earnings (2015–2018) and 11.2x in 2022. The 21.4x median comes mostly from the 2019–2025 growth years. A slowdown is the event that moves the multiple from ~21x back toward ~15x, so "cheap on future earnings" and "exit at 21x" can't both be assumed for the slowdown case.
- **Tested (at $363.60):**

| Case (dividends included) | 2031 EPS | 15x | 18x | 21x |
|---|---|---|---|---|
| Base | $30.87 | — | 10.8% | 14.1% |
| Growth back to 11% after 2027, base margins | $29.88 | 6.3% | 10.0% | 13.3% |
| Growth back to 11% after 2027 and OM back to the 2024 level (45.7%) | $26.38 | 3.7% | 7.4% | 10.5% |
| Pre-AI pace from 2027 on, OM back to 45.7% | $22.66 | 0.5% | 4.0% | 7.1% |

- **Conclusion [mine]:** the argument holds if the slowdown is gradual, margins stay near today's structure, and the market keeps a ~21x multiple. If the slowdown arrives as a cyclical down year (the 2019/2023 pattern) or the multiple goes back to pre-AI levels, the price gives 4–10%. That is why the band is $350.

### A3. Overseas fabs [news unless marked]
- **Arizona:** total commitment raised to **$265B** in July 2026 (from $165B): **10 fabs, 2 advanced-packaging plants and an R&D center** [news, TrendForce/Tom's Hardware]. Fab 1 (N4) is in production with yields comparable to Taiwan; Fab 2 (N3) volume Q3 2027, ahead of schedule [mgmt]; Fab 3 under construction; the new four are for 2nm and below. A US CoWoS supply chain (GlobalFoundries interposers, Amkor) starts around 2028 [news]. A Texas campus and the Terafab talks are being evaluated [mgmt].
- **Japan:** JASM Fab 1 (mature, adding image-sensor capacity); Fab 2 slowed on weak orders, now planned for 3nm with volume in 2028 [mgmt; news].
- **Germany:** ESMC Dresden for auto and industrial [news].
- **What it changes in the model:** the margin cost is already in it (dilution ~2 points now, 3–4 later [mgmt]). The CFO frames Arizona as meeting US customer demand and keeping rivals such as Intel at bay [news]. That helps **D3**: a US-made TSMC option removes much of the reason to second-source at Intel.
- **What it doesn't change: the Taiwan cap.** Arizona is a 2028–2032 build. Even with 10 fabs, most leading-edge wafers, nearly all R&D, mask-making and most advanced packaging stay in Taiwan through 2030 [est]. **Pre-registered trigger to revisit the half-tier cap:** overseas fabs (US + Japan) disclosed at ≥25% of N3-and-below capacity, with US packaging running.

### A4. Management score revision
- Management score: 3.9 after reading the full chapters; 4.0 after checking November Form 4s (skin in the game 3 → 3.5).

### A5. Insider buying and pay structure
- **Insider buys during the selloff were real but small.** About $1.2M in total from two independent directors and two VPs, against a $1.9T company. The CEO and CFO did not make discretionary buys; Wei's Nov 6 purchase was the routine employee plan. Read it as mild confirmation, not a reason to act.
- **SBC vs profit sharing.** SBC is ~0.03% of revenue. TSMC pays with cash instead: the 2025 employee bonus and profit-sharing pool was NT$206B, ~5.4% of revenue and ~10% of pre-tax income [filed; derived]. It is already expensed, so owner EPS is honest. It flexes with profit, so it cushions margins in a downturn.
- **Low pay, long hours.** Good for margins now. The risk is retention: May 2026 brought an employee uproar over pay while the CEO's package rose ~2.5x [news]. Watch item: attrition or labor disputes at the Taiwan leading-edge fabs, or a big pay reset that moves operating expense above ~9% of revenue.

## Sources
- Dec 13 refresh: TSMC November 2026 revenue report (6-K, Dec 10): https://www.sec.gov/Archives/edgar/data/0001046179/000104617926000870/tsm-revenue20261210.htm ; dividend: https://investor.tsmc.com/english/dividends/2q26 ; Focus Taiwan (Dec 10); FinanceFeeds (Dec 10–11); Investing News / CleaRank / Hollow Point Trading (Dec 11 close); Wedbush note via Yahoo Finance (Dec 11); InsiderFinance 10-year (Dec 11)
- Q3 2026 release (6-K): https://www.sec.gov/Archives/edgar/data/0001046179/000104617926000726/a3q26e_withguidancexfinal.htm
- Q3 2026 slides (6-K): https://www.sec.gov/Archives/edgar/data/0001046179/000104617926000726/a3q26presentatione.htm
- Q3 2026 consolidated financial statements: https://investor.tsmc.com/sites/ir/financial-report/2026/TSMC%202026Q3%20Consolidated%20Financial%20Statements_E.pdf
- Q1 2026 release: https://pr.tsmc.com/english/news/3297
- Oct 2026 revenue: https://pr.tsmc.com/english/news/3349
- Nov 10 board resolutions: https://pr.tsmc.com/english/news/3352 ; https://focustaiwan.tw/business/202611110009
- Q3 call: https://www.webull.com/news/15757014150898688 ; https://longbridge.com/en/news/301950804 ; https://thenextweb.com/news/tsmc-q3-2026-record-profit-prudent-2027 ; https://xenospectrum.com/en/tsmc-q3-2026-gross-margin-capex/
- Jan 2026 long-term targets: https://finance.technews.tw/2026/01/15/key-takeaways-from-tsmcs-earnings-call-focusing-on-market-outlook-and-profitability/ ; https://creativestrategies.com/?p=10415
- Price (Nov 24): https://markets.financialcontent.com/wss/quote?Symbol=NY%3ATSM ; https://www.statmuse.com/money/ask/tsm-stock-price
- Market context: https://www.morningstar.com/stocks/ai-stock-selloff-gains-steam-election-fallout-spreads ; https://www.cnn.com/2026/11/23/markets/us-stocks-rebound-intl ; https://focustaiwan.tw/business/202611190016
- Consensus: https://statementdog.com/news/17880 ; https://money.udn.com/money/story/5607/9630905 ; https://news.cnyes.com/news/id/6537409 ; https://www.ctee.com.tw/news/20260112700032-439901
- P/E history: https://companiesmarketcap.com/tsmc/pe-ratio/
- Bear cases: https://financefeeds.com/tsmc-tsm-stock-520-bull-case-224-bear-case/ ; https://m.za.investing.com/analysis/tsmcs-ai-growth-story-faces-a-valuation-reset-after-peak-margins-200621909 ; https://analysis.org/tsmc-q2-2026-a-15-capex-hike-outweighs-a-record-profit-beat/
- Second sourcing: https://www.taipeitimes.com/News/biz/archives/2026/10/08/2003865574 ; https://www.analyticsinsight.net/news/intel-stock-plunges-after-weak-forecast-and-mounting-yield-concerns ; https://wccftech.com/intel-14a-wins-tesla-major-customers-foundry-business-gamble-pays-off/ (Apr 24, 2026)
- Peers: https://www.intc.com/news-events/press-releases/detail/1786/ ; https://wccftech.com/intel-q3-2026-earnings-data-center-nearly-matches-pc-business/ ; https://www.webull.com/news/15825665353319424
- Ownership and RSAs: https://investor.tsmc.com/static/annualReports/2025/english/pdf/2025_tsmc_ar_e_ch4.pdf
- Board and pay policy: https://investor.tsmc.com/static/annualReports/2025/english/pdf/2025_tsmc_ar_e_ch3.pdf ; 2026 AGM agenda (profit sharing): https://investor.tsmc.com/sites/ir/shareholders-meeting/2026-06-04/2026AGM_Agenda_wmn_2.pdf ; Wei pay: https://www.culpium.com/p/the-worlds-biggest-chipmaker-is-facing
- History: https://www.sec.gov/Archives/edgar/data/0001046179/000119312517009241/d275424d6k.htm ; https://www.sec.gov/Archives/edgar/data/1046179/000119312519011976/d629087d6k.htm ; https://investor.tsmc.com/sites/ir/annual-report/2020/2020Annual%20Report_E_%20.pdf ; https://investor.tsmc.com/static/annualReports/2022/english/pdf/2022_tsmc_ar_e_ch6.pdf ; https://investor.tsmc.com/english/encrypt/files/encrypt_file/reports/2024-01/894c1f6b900634fd7f369ef213bdfbf11c617297/4Q23ManagementReport.pdf
- Overseas fabs: https://www.tomshardware.com/tech-industry/tsmc-commits-another-100-billion-to-arizona-for-at-least-four-more-2nm-fabs ; https://biz.heraldcorp.com/article/10813845 ; https://www.digitimes.com/news/a20260106PD217.html
- 10-year Treasury (Nov 24 run): https://www.morningstar.com/news/dow-jones/202611198503/10-year-treasury-yield-falls-to-5051-data-talk
- Framework: claude/Investment-Framework-Migration-Nov14-2026.md ; claude/Investment-Framework-Amendments-Nov15-2026.md ; claude/Investment-Framework-Amendment-Moat-Direction-and-Entry-Gate-Nov19-2026.md ; claude/Investment-Framework-Amendment-Key-Debates-and-Peer-Forensics-Nov21-2026.md ; claude/Position-Management-Discipline-Nov22-2026.md

*Not investment advice.*
