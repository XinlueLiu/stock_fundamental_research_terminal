# GOOGL — Phased Research, Phases 1–4 (Nov 22, 2026; light refresh Dec 13, 2026)

Full rerun under the framework as amended through Nov 22, 2026, refreshed Dec 13 with no new print. **Supersedes** GOOGL-Phases-1-4-Q3-2026, GOOGL-Segment-Model-Addendum, GOOGL-Analyst-Reports-Review and GOOGL-Sourced-Model (Oct 28–29), and closes GOOGL-Framework-Gap-Check-Nov22-2026.

- **Price of record (Dec 13 refresh): $273.47**, the Dec 10 close [D: Dec 9 close $282.54 × (1 − 3.21%); 3P Gotrade, TradingKey]. GOOG was trading at $264.64 at 3:41pm on Dec 11 (−1.38%) [3P Schwab]; the GOOGL Dec 11 close wasn't obtained.
- **10-year Treasury 5.01%** (Dec 7–8) [3P]. Trim line 8.01%, sell-most line 5.01%.
- The Nov 22 body below used $265.29 (Nov 20 close) and a 5.05% Treasury.
- **Provenance tags:** [F] filed, read from a named primary source · [D] derived (formula shown or in model2.py) · [E] estimate. **Owner tags:** mgmt / cons / mine.
- **Model:** model2.py (kept locally; scenario inputs listed in §2.6).

---

## Bottom line (Dec 13)

**Wait. Not in the band.**
- The 15% entry stays **$205** (base, 20x). It is **$212 with the SpaceX and Anthropic stakes credited at book**, which is what the framework's stake rule calls for.
- At $273.47 the base case returns ~**8.5%** a year (~9.3% with the stakes).
- Gate Zero still applies until the Q4 print on **Feb 3, 2027**.

**Open question: should the band rise to ~$246–270 to credit SpaceX, Anthropic and Waymo?**
- Under the rules, **no**. Crediting the stakes at book after tax adds ~$15 a share in year 5, which is ~$7 to the entry.
- A generous sum-of-the-parts that also strips Other Bets losses out of earnings and adds Waymo at its last private round gets to **~$221–222**.
- To reach $246 the stakes would need to be worth ~$1.0 trillion more in year 5 than today's book. To reach $270, ~$1.6 trillion more. That means underwriting the stakes rising several-fold: a bull case on speculative assets. Details in the refresh section.

## Dec 13 refresh — what changed since Nov 22

| Item | Nov 22 | Dec 13 | Cause |
|---|---|---|---|
| Print since | — | **None.** Next is Q4 2026 on **Feb 3, 2027** (EPS est. $3.22, revenue est. $138.8B) [3P Benzinga] | — |
| Price | $265.29 | $273.47 (range since: ~$262–295) [3P] | price |
| 10-yr | 5.05% | 5.01% | rates |
| Base IRR at the price (20x) | 9.2% | **8.5%** [D: (1.092 × (265.29 / 273.47)^0.2) − 1] | price |
| 15% entry (20x) | $205 | **$205** unchanged ($212 with stakes at book) | the entry doesn't depend on price at a fixed 20x exit; the stake credit is a method addition (below) |
| Exit multiple | 20x (dead-anchor cap on Services) | unchanged. The current multiple at $273 is ~25.3x trailing core, which doesn't bind | — |
| Gate at today's price | P/E 19.0x, PEG 1.79 | P/E 19.6x on the 2027 base; **PEG 1.85** (≤2.0) — pass, narrower | price |
| Trim / sell-most prices (informational) | ~$280 / ~$322 | same (price-independent) | — |

**New since Nov 22 (none of it moves the model):**
1. **Gemini agent for businesses:** phased global rollout started Dec 9 [3P Gotrade, citing Google Cloud]. A data point on D6 (does agentic work route through Google?). No monetization figure.
2. **Securities class action:** Rosen Law Firm announced a class action on behalf of Alphabet shareholders on Dec 5 [3P Schwab/Newsfile]. The claims and class period weren't read. Recorded under D4; settle at the 10-K.
3. **Meta nearing an AI chip-leasing deal with Crux AI** [3P Finimize headline, not read]. Crux AI is the unconsolidated JV that Alphabet backstops and that sits in Cloud backlog ($16.8B, §1.6). If confirmed, it's TPU demand from a third party (D2), and also more backstopped exposure (bomb checklist).
4. **Google Georgia data center campus, ~$17B** [3P Finimize headline]. Consistent with the >$300B 2027 capex assumption.
5. **AI-stock selling continued in December** (OpenAI sales-miss reports Dec 3–4) [3P]. Price-only for GOOGL.

**Stake credit.**
- **Rule:** Part 3 #12 of the migration doc says to strip investment stakes out of operating earnings, value the core business, and credit the stakes separately at book or market. The exit value adds stripped-out stakes at book. The Nov 22 run excluded stake gains from core EPS (correct) but **didn't add the stakes back in the exit value**. Adding them is applying the rule as written, not a softening.
- **Book values at Sep 30, 2026:**
  - SpaceX: 555.0M shares, $83.73B at the 13F value; $75.2B of it sale-restricted [3P FourWeekMBA from the 10-Q and 13F].
  - Non-marketable equity: $135.2B, "primarily one private company" (Anthropic), with initial cost $48.6B [3P from the 10-Q].
- **Total ≈ $218.9B pre-tax (≈ $17.9 a share).** After tax on the gains at 21% (≈ $35.6B), it's ≈ **$183B, or $15.0 a share** [D; ~12.2B shares].
- **Effect on the entry:** $15.0 ÷ 1.15⁵ ≈ +$7.5, so **$205 → $212**. IRR at $273.47 goes 8.5% → ~9.3%.
- **Waymo** is consolidated in Other Bets, so it isn't a separate stake. A sum-of-the-parts that strips Other Bets' −$9.6B TTM loss from core EPS (+$0.62 a share × 20x = +$12.4 at exit) and adds Waymo at an assumed $60–90B gets the entry to **~$221–222** [D/E]. That's an optional view, not the rule.
- **What $246 / $270 would need:** +$82 / +$131 a share of extra year-5 value, i.e. **~$1.0T / ~$1.6T** of stake value on top of the core. That's six to nine times today's book.
- **My read:** the rule supports $212. The $246–270 band would make speculative stakes carry the buy decision, the same pattern as the "bull case justifies the buy" warning (Nov 19). If the stake credit is adopted, the action card entry becomes $212.

---

## Phase 1 — Business (written before price)

### 1.1 Key-debate register (from a real bear case)
**Bear sources read:**
- Seeking Alpha, D. Schönberger, Nov 20, 2026, "A 30% decline from all-time high is probably not enough": DCF $212, negative FCF, uncertain AI returns.
- ThesisCheck teardown (Aug 23, 2026, sourced to the Q2 10-Q / 10-K / proxy): equity issuance, ATM, preferred, buyback halt, $811B commitments, credit-derivative backstops, founder control, remedies.
- Bear sections of the Morgan Stanley (bear $225, 15x), Morningstar and CFRA reports (Oct 29).

| # | Debate | Tag | Thesis-breaking? | Evidence that settles it, and when |
|---|---|---|---|---|
| D1 | AI answers monetize below blue links, so Search revenue lags query growth permanently | **Resolvable** | Yes, if structural | 10-Q paid clicks and CPC each quarter; Search growth once comps ease (Q1–Q2 2027 prints, late Apr / late Jul 2027); AI Mode ad rollout. Q3: clicks +8%, CPC +4% [F 10-Q] |
| D2 | The $300B+/yr build earns its cost of capital (Cloud + TPU) | **Partly resolvable** | Return-lowering in the base; thesis-breaking only if Cloud margin collapses | 2027 capex guide (Q4 call, Feb 3, 2027); Cloud margin with rented third-party compute (Q4, Q1); backlog growth per quarter |
| D3 | The build is funded by shareholders (equity + debt), not cash flow | **Resolvable** | No (return-lowering) | Q4 call 2027 funding plan; whether the ATM is replenished after the $27.6B remaining [F]; first quarter of positive FCF |
| D4 | Antitrust remedies: DOJ search appeal and cross-appeal; ad-tech behavioral remedies (Sept 2026) with Google appealing liability; EU DMA. **Dec 13: plus a securities class action (Dec 5) [3P]** | **Unresolvable** (appellate timelines into 2027–28) | **No** on current terms: both US remedies are behavioral; divestiture was denied [F 10-Q Note 10] | Appellate rulings; a structural order (Chrome/AdX divestiture or a default-payment ban) would re-tag this |
| D5 | Frontier-model position after DeepMind departures (Dean, Jumper, Shazeer; Hassabis to chairman) | **Unresolvable** | No (Gemini app 1B MAU; Gemini 4 shipped) | Only time; recorded, not researched further |
| D6 (added Nov 22, from the video review) | Agents bypass Search for commercial-intent queries (shopping, travel, insurance); AI answers monetize at lower margin because of compute cost; branded-keyword "toll" revenue (est. 20–35% of Search) at risk if agents or new devices skip the results page | **Unresolvable** (multi-year; early peer evidence only) | **Potentially yes** | Peer data: Meta Muse (25% of users shop, ~$200 average; EU launch Dec 7), OpenAI shopping, adoption of Google's own agents (Spark; Gemini agent for business, Dec 9) and whether ads run inside them |
| D2 add | Capex "air pocket": supply overshoots demand; AI-lab customers are multi-cloud and price-sensitive; Meta, SpaceX, Oracle and neoclouds add supply | Partly resolvable | Return-lowering | Cloud pricing and margin, backlog additions, any contract cuts |

**Sizing consequence** (original five debates): no debate is both unresolvable and thesis-breaking, so the half-tier cap for unresolvable debates does **not** apply to them. D6 (added Nov 22) is unresolvable and potentially thesis-breaking, so the half-tier cap applies (§3.5).

### 1.2 Why is it priced here
The market's current worry, in its own terms:
- The core profit engine (Search) slowed from 19% to 12% while queries hit a five-year high. That looks like AI answers monetizing worse.
- The company is spending ~$200B this year and much more next year, has had negative free cash flow two quarters running, stopped buybacks, and is selling stock and preferred to fund the build.
- Q3 also missed EPS on a SpaceX mark, and the November AI-led correction hit every AI-capex name.

The stock is down ~33% from its $408.61 high [F 52-week range].

### 1.3 Classification
- **GICS:** Communication Services / Interactive Media & Services [F CFRA].
- **Correlation group:** **AI-capex megacap** (with AMZN, META, MSFT; TCEHY counted with them).
- **Liquidity:** far above the $20M/day screen [E].
- **Tier: Tier 2** (unchanged). Pricing power and network effects pass; 10-year earnings visibility fails while D1 is open; capital allocation is weakest (D2/D3).

### 1.4 Profit mix (by profit, not revenue) [F four quarterly releases]
| Segment, TTM Q4'25–Q3'26 | Revenue | Op. income | Margin |
|---|---|---|---|
| Google Services | $376.3B | $159.4B | 42.4% |
| Google Cloud | $93.2B | $31.8B | 34.2% |
| Other Bets | $1.5B | –$9.6B | — |
| Alphabet-level (shared AI R&D etc.) | — | –$24.7B | — |
| Total operating income | | $157.0B | |

- Services is 83% of segment profit; Cloud is 17% and rising fast.
- Cloud now includes TPU system (hardware) sales, recognized at a point in time, so it isn't like-for-like with GCP history.

### 1.5 Segment growth trend [F/D]
| YoY | Q4'25 | Q1'26 | Q2'26 | Q3'26 |
|---|---|---|---|---|
| Search & other | +16.7% | +19.1% | +16.8% | +12.0% |
| Google Services | +14.0% | +16.0% | +14.5% | +10.6% |
| Google Cloud | +47.8% | +63.4% | +81.8% | +102.6% |
| Total revenue | +18.0% | +21.8% | +24.2% | +24.7% |

**Trend tripwire watch:** Services (≥20% of profit) has decelerated two quarters in a row (16.0 → 14.5 → 10.6, –5.4 pts), and management guided Q4 Search lower again (lapping + FX) [F call].
- If Q4 decelerates, **Trend A fires at the Q4 print** (three decelerating quarters, ≥5 pts).
- That means no buy before the review classifies the cause.

### 1.6 Moat metric (moat-direction rule)
- **Named metric:** **Search paid clicks YoY and cost-per-click** (10-Q), with Cloud backlog as the second metric.
- **Reading:** paid clicks +8% in Q3 (+11% for nine months), CPC +4% (+4%) [F 10-Q]. Clicks are still growing, so by the rule's definition the moat is **not shrinking**. Decelerating click growth is a watch item; two quarters of negative paid-click growth would mark it shrinking.
- **Cloud backlog:** $560.8B Cloud / $567.7B total, "just over 55%" recognized within 24 months [F 10-Q]. It includes $16.8B from Crux AI, an unconsolidated equity-method JV that Alphabet backstops [F].

### 1.7 Concentration and impairment
- **Revenue concentration:** advertising was >70% of 2025 revenue [F 10-K via ThesisCheck]. Cloud backlog customer concentration isn't disclosed. TPU customers include Anthropic (also an investee), Meta and Oracle [secondary: Morningstar/Argus].
- **Structural impairment in 10 years requires one of:**
  - AI-mediated answers permanently below blue-link monetization **and** agents transacting outside Google's auction (D1);
  - the build failing to cover depreciation (D2);
  - a structural antitrust order (D4).

### 1.8 Management score (2026 proxy, DEF 14A Apr 24, 2026; insider data; calls)
| Area | Score | Reason and evidence |
|---|---|---|
| Say-do | 4 | "Lapping" warnings proved right (Q2 call → Q3 deceleration); Cloud delivered far above plan. Capex guide raised twice in 2026 ($175–185B → $195–205B) [F releases] |
| Capital allocation | 3 | Strong history (Android, YouTube, DoubleClick; shares –9% in five years). Now: $0 buybacks, $61.9B of equity + preferred raised in 2026, debt $46.5B → $125.1B, Other Bets –$9.6B TTM; Morningstar sees ROIC falling 33% → 24% [F 10-Q; MStar] |
| Incentives | 2 | The only financial metric is relative TSR vs the S&P 100 (0–200%); nothing on ROIC, FCF or capex discipline. CEO 2026 award ~$385M target incl. Waymo/Wing units. Say-on-pay 80.75%, est. ~41% among non-Class-B votes [F proxy; secondary estimate] |
| Skin in the game | 3 | Founders own 89% of Class B; Pichai holds 227,560 Class A [F proxy]. Routine 10b5-1 selling by founders and CEO, no open-market buys [secondary]. Pledging and hedging prohibited [F] |
| Candor under stress | 4 | Q3 call named FX, lapping, Cloud margin headwinds, FCF pressure and AI Mode's lower monetization. No TPU revenue figure, no AI Mode monetization timeline |
| Governance | 2 | Page 27.4% + Brin 25.3% = 52.7% of votes; insiders 54.3% [F proxy]. Equal-voting proposal: 31.1% as voted, ~96% est. of outside votes. Related parties small (hangar licenses ~$10M; KPCB co-investments) [F proxy] |
| Tenure and depth | 3 | Pichai 11 years as CEO; CFO since 2024; AI-research bench thinning (D5) |
| **Average** | **3.0** | Execution dependence is high (2027–30 capex decisions not yet made), so capital allocation, incentives and governance are double-weighted: **2.8** |

**What would raise it:** a capex-return metric in pay; a stated payback hurdle for the build; buybacks resuming from FCF, not debt.


---

## Phase 2 — Earnings reconstruction (rebuilt from filings)

### 2.1 Primary documents read
- Q4'25, Q1'26, Q2'26 and Q3'26 earnings releases (SEC 8-K exhibits / IR PDFs).
- Q3'26 10-Q: debt Note 6, equity Note 11, commitments Notes 4 and 10, legal Note 10, MD&A.
- 2026 proxy.
- 2025 10-K notes not re-read this run (see Not verified).

### 2.2 Tie-out [D]
- Q1 + Q2 + Q3 operating income: 39.696 + 40.770 + 40.576 = **121.042**, equal to the nine-month figure [F] ✔
- SBC 6.751 + 7.957 + 8.630 = 23.338 ✔; capex 35.674 + 44.924 + 51.355 = 131.953 ✔; OCF 45.790 + 39.069 + 42.290 = 127.149 ✔
- **Cash:** Dec-25 $126.8B → Sep-26 $265.1B.
  - **Dec 13 resolved:** the $265.1B = $56.3B cash + $208.8B marketable securities. Marketable securities include $90.4B of marketable equity, which includes $75.2B of restricted SpaceX shares (13F value of the whole SpaceX position: $83.73B).
  - Liquid cash and debt securities ≈ $56.3B + $133.6B ≈ **$189.9B** [3P FourWeekMBA from the 10-Q; D]. The model's ~$190B is confirmed.

### 2.3 Earnings bridge: GAAP → core (= owner) EPS
Alphabet reports GAAP only. GAAP already expenses SBC, and acquired-intangible amortization is immaterial. So owner EPS = GAAP EPS less equity-security gains and losses after tax (21% assumed) [D].

| Quarter | GAAP EPS [F] | Equity gain (loss), pre-tax [F] | Core EPS [D] |
|---|---|---|---|
| Q4'25 | 2.82 | 2.302 | 2.67 |
| Q1'26 | 5.11 | 36.915 | 2.73 |
| Q2'26 | 9.11 | 99.031 | 2.75 |
| Q3'26 | 2.12 | (8.664) | 2.67 |
| **TTM** | | | **10.83** |

- Core still includes fines (Q3 DMA $1.0B, Q2 PriceRunner ~$2.1B), left in as recurring legal cost.
- Trailing core P/E: 24.5x at $265.29; **25.3x at $273.47** [D].

### 2.4 Consensus snapshot and revisions [F Yahoo Finance, Nov 22; not refreshed Dec 13]
| | 2026 | 2027 |
|---|---|---|
| Avg EPS (analysts) | $19.54 (47), GAAP incl. gains | **$14.89 (51)** |
| 30 / 60 / 90 days ago | 20.60 / 20.62 / 20.60 | 15.14 / 14.92 / 14.84 |
| Revenue | $499.7B | $636.4B |

- **Revision direction:** 2027 EPS cut 1.7% in the 30 days after the print; flat over 90 days. Not a cut chain.
- **Reports:** MS 2027 –2% to $14.93; CFRA held $14.97; Morningstar raised to $17.27.
- **Q4 2026 consensus (Dec):** EPS $3.22, revenue $138.8B [3P Benzinga].

### 2.5 Peer forensic check
Peers: **MSFT** (cloud, search), **META** (ads), **AMZN** (cloud, ads). Peer figures were carried forward from earlier project files on Nov 22. The **Dec 12 AMZN and META reruns** add: AWS share of big-3 incremental cloud revenue 33.1%; AWS margin 38.6%; Meta capex 54% of revenue (incl. finance leases); Meta leases not yet commenced $355.7B; Amazon $164.9B.

| Q3 2026 (MSFT Q1 FY27) | GOOGL | MSFT | META | AMZN |
|---|---|---|---|---|
| Cloud segment margin | 36.2% incl. TPU hardware [F]; core ~37% ex-TPU [D from MS TPU est.] | Azure margin n/d; Agents & Infra 52.8% | — | AWS 38.6% |
| Ads growth / price / volume | Search +12%; CPC +4%, clicks +8% [F] | — | Revenue +26%; price per ad +14%, impressions +10% | Ads ~18% (smoothed) |
| Capex / revenue | 40.3% [D] | 42.7% cash, 49% incl. leases | 54% incl. finance leases | ~38% |
| SBC / revenue | 6.8% [D] | 3.4% | +45% YoY (9M) | n/a |
| Diluted shares YoY | +1.4% [F] | –0.3% | flat now; forward sale + preferred ahead | +0.8% |
| Buybacks | $0 | $4.4B | $0 | $0 |
| FCF | –$9.1B | +$18.6B | –$2.1B (Q3) | negative |
| External funding | $61.9B equity + pref. in 2026; debt face +$78.4B | "additional sources" (debt) | $37.5B equity + pref.; debt +$22B | debt rising; $13B convert (Dec) |

**Findings:**
1. **Peer commentary contradicts "it's just FX and comps" (D1).** Meta's ads grew ~26% with price per ad +14% on a similar ~$63B quarterly base (MS: a 13-point gap). Ad budgets are healthy, so Google's Search slowdown is specific to Google (click volume), not cyclical. This tilts D1 toward structural/share loss and was the main new evidence of the Nov 22 run.
2. **Definitions:** Google Cloud includes Workspace and, from 2026, TPU hardware; AWS is infrastructure only; Microsoft now discloses Azure revenue but not its margin. Google's Cloud margin isn't comparable to AWS without stripping TPU and Workspace; ex-TPU it is roughly at AWS's level [D].
3. **Ratio outliers:** SBC/revenue of 6.8% is twice Microsoft's. Share count is rising only at Alphabet and Meta. Both are explained by the equity raises [F], not an accounting anomaly.
4. **Management-metric conversion (backlog → return):** TTM operating income rose $32.9B (124.1 → 157.0) on TTM capex of $159.8B, ~21% pre-tax and ~17% after tax incremental return [D], before most of the 2026 capex is productive. That's the best of the peers (AMZN ~10% after tax, META ≤10% pre-tax). Backlog includes the Crux AI JV ($16.8B) that Alphabet itself backstops, so it's partly circular.
5. **Bomb checklist** [F 10-Q unless noted]:
   - Receivables +15.7% YTD vs revenue +23.6% (9M): no channel-stuffing signal.
   - **Inventory $2.4B → $13.3B (5.5x)** on TPU systems, vs ~$5B of Q3 TPU sales [MS est.]. **Flag:** management explains it by the 2027 ramp, but it's inventory risk if a customer slows.
   - **Off-balance-sheet:** $802.1B of purchase commitments (mostly through 2031); **$130.5B of leases not yet commenced**; **$48.0B of credit-derivative backstops** on data centers (terms up to 15 years, up from $16.9B); $16.2B of energy-equipment guarantees; **$6.6B guarantee to repurchase TPU hardware** (residual-value exposure).
   - **Related parties:** small (§1.8). Strategic stakes: SpaceX ($83.7B 13F value; $75.2B sale-restricted) and Anthropic (investee and TPU customer — vendor-financing circularity, the same as AMZN and MSFT with their labs).
   - **VIE / holding structures:** none found in the sections read [not verified against the 10-K].
   - **Share count:** rising (+1.4% YoY). **Revenue recognition:** TPU systems are point-in-time hardware inside Cloud, new since Q2 2026.

### 2.6 Model inputs (base) — model2.py
2026E base rebuilt from Q1–Q3 [F] + Q4 [E]:
- Services revenue $385.1B, OI $163.6B.
- Cloud $111.8B, OI $38.9B.
- Central costs (Alphabet-level + Other Bets) –$35.0B.
- **Operating income $167.5B** [D] (MS $170.1B).

| Input | Base | Source / reason |
|---|---|---|
| Q4'26 Search | Q4'25 $63.07B × 1.10 | [F base; E growth] mgmt: lapping + FX; MS implies ~+10% |
| Search growth 2027 / 2028 / after | 9% / 9% / 8% | [E] MS 9.4% / 9%; Morningstar 10% CAGR |
| YouTube ads / Network / Subs | +9.5% / –1% / +10% | [E] Q3 +9% / +1% / +11% [F] |
| Services margin | 42.4% flat | [D] TTM; no expansion above today's level |
| Core Cloud (ex-TPU) growth | 55 / 30 / 22 / 17 / 14 / 12% | [E] core GCP ~71% YoY in Q3 [MS]; backlog ~$154B/yr within 24 months [F/D]; no guidance beyond |
| TPU systems revenue | $11B 2026E → $81B 2027, then +15%, +10%/yr | [E] 2027 single source: MS Exh. 2; Q3 ~$5B [MS] |
| Margins: core Cloud / TPU | 34% → 36% / 30% | [E] Q3 Cloud 36.2% [F]; near-term headwind [F call]; TPU 30% [MS] |
| Central costs growth | +25% 2027, +15% 2028, +12% after | [E] Q3 +71% YoY [F]; D&A +49% [F] |
| Capex | $340B 2027, $360B 2028, then $350–320B | [E] mgmt "significant increase" [F]; media ">$300B"; MS $375B |
| Depreciation roll-forward | 65% servers / 6 yrs, 35% buildings / 25 yrs | [E] mgmt capex mix [F call] |
| Funding | Draw liquid cash to a $100B floor, then 55% debt (5% cost) / 45% equity at $265 | [E] 2026 mix: $61.9B equity + preferred vs $76.3B net debt issuance (85.2 – 8.9) [F] |
| Buybacks | Only from surplus FCF after dividends (50%) | [E] none since 2025 [F] |
| SBC | $31.5B 2026E, +12%/yr; ~35% net share issuance after cash withholding | [F] 9M $23.3B; withholding $16.2B 9M [F] |
| Preferred | Converts May 2029 at max 2.816 shares → +53.5M shares | [F 10-Q Note 11] |
| Tax / interest | 18%; 4% on cash, 5% on debt | [F] 9M ETR 19.0%; new notes 5.55% coupon [F] |

### 2.7 Output (base)
| | 2027 | 2028 | 2029 | 2030 | 2031 |
|---|---|---|---|---|---|
| Revenue $B | 655 | 749 | 839 | 930 | 1,024 |
| Operating margin | 32.2% | 32.1% | 32.3% | 32.1% | 31.9% |
| PP&E D&A $B (% rev) | 51 (7.7%) | 84 (11.2%) | 113 (13.5%) | 137 (14.7%) | 155 (15.2%) |
| FCF after SBC withholding $B | –103 | –68 | –3 | +55 | +109 |
| Debt $B | 141 | 185 | 194 | 194 | 194 |
| Diluted shares B | 12.45 | 12.63 | 12.77 | 12.75 | 12.64 |
| **Core EPS** | **13.95** | 15.42 | 17.05 | 18.84 | 20.90 |

- **2026E core EPS** ~$11.2 [D].
- **Step-up:** 2027 is a step-up year (+24%: TPU ramp and Cloud backlog). Per the step-up rule, growth is quoted from 2028: **~10.6%/yr 2027–31**.
- **Base year:** 2027 isn't depressed; anchored there.
- **Gap to consensus 2027 ($14.89): –6%.** Two inputs explain most of it: central-cost growth (+15% instead of +25% → $14.18) and Cloud margin (36% instead of 34% → $14.16). The rest is financing cost and dilution from the funding schedule.
- **Cross-check:** holding operating margin flat at ~32% while D&A rises from 6% to 15% of revenue requires ~9 points of non-D&A cost leverage. MS assumes even more (EBITDA margin to ~60% incl. the SBC add-back). This is the model's main untested assumption. (The Dec 12 META rebuild shows how fast that bill can swamp earnings when there's no cloud resale revenue to offset it.)

Bear and bull move related drivers together (Search, Cloud growth, margins, TPU, capex, funding):

| Case | 2027 EPS | 2031 EPS | CAGR 27–31 |
|---|---|---|---|
| Bear (Search 4–6%, core Cloud fades to 6%, TPU $55B → $50B, Cloud margin 30% → 26%, Services margin –2.5 pts, central +30%) | 11.76 | 11.70 | –0.1% |
| Base | 13.95 | 20.90 | 10.6% |
| Bull (Search 10–11%, Cloud 60/38/28%, TPU $90B and rising, Cloud margin to 40%, central +20%) | 14.98 | 26.83 | 15.7% |

---

## Phase 3 — Valuation (5 years, Nov 2026 → Nov 2031; exit on TTM EPS at Q3 2031; plus dividends)

### 3.1 Exit multiple
- **Inputs:** 10-year median TTM P/E ~27.5x [carried forward from GuruFocus, Oct 28; not rechecked]; 25x cap; current trailing multiple at the research-date price **24.5x** (25.3x at $273.47) [D]. The lowest is 24.5x.
- **20x decelerating-business cap, applied as written:** Google Services (83% of profit) decelerated two consecutive quarters (16.0% → 14.5% → 10.6%), and Q4 is guided lower. **Base exit = 20x**, the same as the Oct 29 run.
- **Misfit, raised separately (not softening the base):** total company revenue *accelerated* four quarters running (18% → 25%) on Cloud. If the cap is read at company level, the exit is 24.5x. **Framework question:** does "decelerating business" mean the profit-majority segment or the whole company?
- **Conservatism sits in one place: the exit multiple (20x).** Growth inputs are best estimates (the base is –6% vs 2027 consensus for the stated reasons, not as a haircut).
- **Investment stakes (Dec 13):** per the stake rule they're stripped from core EPS and credited at book in the exit value: **+$15.0 a share after tax** (§ refresh). This isn't a second dose of conservatism or a re-rating; it's the separate-asset line the rule asks for.

### 3.2 Results (Nov 22 at $265.29; Dec 13 column at $273.47)
| Case | IRR 20x (Nov 22) | 15% entry 20x | IRR 22x | IRR 24.5x | **IRR 20x at $273.47 (Dec 13)** |
|---|---|---|---|---|---|
| Bear | –2.2% | $118 | –0.4% | 1.8% | –2.8% |
| **Base** | **9.2%** | **$205** ($212 with stakes) | 11.3% | 13.7% | **8.5%** (9.3% with stakes) |
| Bull | 14.6% | $261 | 16.8% | 19.3% | 13.9% |
| Consensus path (14.89 / 18.2, then 12%) | 13.6% | $250 | 15.8% | — | 12.9% |

Dec 13 column [D]: (1 + Nov 22 IRR) × (265.29 / 273.47)^0.2 − 1.

**Video-risk scenario (D6, from the video review):**
- Search 9% → 8% → 6% → 5% → 4% as agents take commercial queries from 2029.
- Services margin –1.5 pts (AI answer compute).
- Cloud air pocket 2028–29 (core growth 20% → 10%; margin 34% → 29%, then 32%).
- TPU –10% in 2028; capex cut to ~$280B in 2029–30.

| 2027 EPS | 2031 EPS | CAGR | IRR 18x / 20x / 22x | 15% entry 20x |
|---|---|---|---|---|
| 13.53 | 16.42 | 5.0% | 2.1% / **4.3%** / 6.2% (20x at $273: ~3.7%) | **$163** |

At $265–273 this is below the 10-year Treasury. Note: the video's own base valuation (13% at 20x) doesn't model these narrative risks; it assumes the rest of Google grows 10% with flat margins.

### 3.3 Required checks
- **Gate screen:**
  - At $265: P/E 19.0x on the 2027 base (≤25x ✔); PEG 19.0 / 10.6 = 1.79 (≤2.0 ✔).
  - **At $273.47: 19.6x; PEG 1.85 ✔** (the PEG would veto above ~$296).
  - At the $205 entry: 14.7x, PEG 1.4 ✔. No veto.
- **Reverse DCF:** at $265, 15% needs EPS to compound **16.2%/yr** from 2027 at 20x (13.7% at 22x; 10.8% at 24.5x); at $273 it's ~16.9% at 20x [D]. The base is 10.6%.
- **Re-rating test** (one tier lower, 18x): base IRR 7.0% → **flag: multiple-compression sensitive** (<10%). Reported only.
- **Stress cases:** (S1) EPS flat at 2027 + 18x: –0.7%; (S2) EPS –15% vs base + 20x: 5.8%; (S3) both: 3.6% (at $265).
- **Spread cross-check:** not usable; real FCF (FCF – SBC) is negative.
- **Entry-price changes (R9):**
  - Since Oct 29 ($208 at 20x forward on FY2032 → $205 at 20x trailing): news none (the 10-Q confirms the slowdown is click volume, already in the base); price/rates none (the entry is price-independent at 20x); **method:** base rebuilt from filings with an explicit funding schedule (+dilution, interest) and a trailing exit basis, net ≈ –$3.
  - **Dec 13:** news none; price/rates none; **method (stake rule applied): +$7 → $212**, pending confirmation.
  - Two method changes in a row: Nov 22 (rebuild) and Dec 13 (stake credit). Under R9 a band is published only once the model is rebuilt from filings. The Nov 22 run was that rebuild, and the Dec 13 change adds a filed balance-sheet item, not a model fix. **$205 remains the operative band until the stake credit is confirmed.**

---

## Phase 3.5 — Position plan (written before any buy)

| Item | Plan |
|---|---|
| Tier / correlation group | Tier 2 / AI-capex megacap |
| Binding cap | **Half Tier 2 = 3–4%** (D6: unresolvable, potentially thesis-breaking) |
| Drawdown tolerance | 3.5% × –50% = –1.75% of the portfolio |
| Tranches (thirds, one per print, P-A) | **T1 ~1.2% at ≤ $205** ($212 if the stake credit is adopted) · T2 ~1.2% at ≤ $205 after ≥1 more print + confirming data · T3 ~1.2% at ≤ $185 after ≥1 more print + confirming data |
| T2 unlocking evidence (named now) | D1: paid clicks ≥ +8% and Search & other ≥ +8% once comps ease (Q1 2027 print) |
| T3 unlocking evidence | D2/D3: 2027 Cloud margin ≥ 32% with backlog still growing, and no new equity program beyond the current ATM |
| Gate Zero | **No capital before the Q4 2026 print (Feb 3, 2027).** Trend A likely fires there; the review must classify the Search slowdown first |
| Expiry | Band and plan expire at the Q4 2026 print |

---

## Phase 4 — Output

**Conclusion: wait. Not in the band.**
- **15% entry price** (base, 20x): **$205** ($212 with stakes at book, pending confirmation).
- **Expected 5-year return:** **8.5%** base at $273.47 (9.3% with stakes); bear –2.8%, bull 13.9%.
- Trim and sell-most reference lines: the base return equals the 8.01% trim line at ~$280 and the 5.01% sell-most line at ~$322.

**The variables that decide it**
1. Search revenue per query (D1): paid clicks and CPC.
2. Whether operating margin holds ~32% while D&A goes from 6% to 15% of revenue (Cloud margin, central AI costs).
3. Exit multiple: whether the 20x decelerating cap applies (a company-level reading → 24.5x → ~$250 entry).

**Why not now**
- **Upside:** to the bull case's 15% price, none ($261 < $273). **Downside:** –25% to the next zone at $205.
- **Expected wait:** at least the Q4 print (Feb 3, 2027) for Gate Zero; realistically Q1–Q2 2027 for D1 evidence.
- **The answer flips to buy at ≤ $205** ($212) with Gate Zero cleared and no contradiction to the premises below. It could also flip if the band is re-derived after Q4 with evidence that raises the base (e.g., Search back ≥ 10% with clicks re-accelerating).

**Thesis premises (falsifiable, for the contradiction tripwire)**
- **P1:** Search & other keeps growing ≥ 8%, because AI answers expand queries and AI Mode ads close most of the monetization gap.
- **P2:** The build earns above its cost of capital: Cloud operating margin stays ≥ 30% while backlog keeps growing.
- **P3:** The build is funded without a permanent equity program: no new ATM after the current $27.6B, and buybacks resume from FCF by 2030.
- **P4:** Gemini stays at the frontier (no measurable loss of model leadership in Gemini app usage or API token growth).

**Reversal data (these become the first tripwires)**
- **Toward buy:** Q1 2027 paid clicks ≥ +8% with Search ≥ +10%; 2027 capex guide ≤ $300B with Cloud margin ≥ 34%.
- **Toward a permanent pass:** paid clicks negative YoY in any quarter (start of the moat-direction rule); Search & other < 8% for two quarters after comps ease; a new equity program beyond the ATM; Cloud margin < 30% for two quarters.

**Checkpoints**
| Date | Event | What passes / flags |
|---|---|---|
| **Feb 3, 2027** | Q4 2026 print + 10-K | Gate Zero; Trend A review if Services decelerates again; 2027 capex and funding; TPU revenue figure; 10-K VIE / commitments re-read; class-action details |
| ~early Feb 2027 | 10-K | Paid clicks and CPC for Q4; inventory vs TPU shipments; stake carrying values (refresh the stake credit) |
| ~late Apr 2027 | Q1 2027 | D1 test once comps ease; T2 evidence |
| 2027–28 | DOJ appeals; ad-tech final judgment and appeal | Re-tag D4 if any structural remedy |
| May 15, 2029 | Preferred mandatory conversion | +~54M shares at prices ≤ $355 |

**D6 erosion-speed monitor (drafted Nov 22; thresholds are drafts to confirm)**
| Layer | Indicator | Source / cadence | Slow erosion (video-risk case) | Fast erosion |
|---|---|---|---|---|
| Google's own numbers | Paid clicks YoY | 10-Q/10-K, quarterly | +3% to +8% | Negative two quarters → moat-direction rule fires |
| | Search & other growth vs Meta ad growth (gap 13 pts in Q3) | Both releases, quarterly | Gap stable | Gap widens two quarters |
| | AI Mode / Spark / Gemini agent for business: ads or fees disclosed inside AI and agent flows | Calls | Ads in AI Mode scaling | No agent monetization disclosed by end-2027 |
| | Network impressions (canary for open-web clicks; –14% Q3) | 10-Q | Decline steady | Decline accelerating |
| Agents taking commercial intent | Meta Muse users, % shopping (>25% of weekly users), average order (>$200), connected services (>30%); EU launch Dec 7 | Meta calls, quarterly | Usage grows but shopping share flat | User count and shopping share both rising |
| | OpenAI / Anthropic / Amazon agent shopping and travel booking volumes | Company announcements | Pilots only | Disclosed GMV or booking volume |
| Merchants / advertisers | Booking, Expedia: traffic mix and marketing-channel commentary (travel is the first agent category) | Their quarterly calls | "Direct + Google" stable | Agent channel cited as material, Google spend cut |
| | Branded-keyword spend cuts by large advertisers | Industry reports | Anecdotal | Repeated, named |
| Cloud air pocket (D2) | Backlog additions per quarter (+$47B in Q3); Cloud margin; GPU rental pricing; any contract cuts | Google, AMZN, MSFT, neocloud releases | Margin ≥ 30% | Backlog falls QoQ or margin < 30% two quarters |

**Speed read at each Google print:** count how many rows sit in the "fast" column. One means note it; two or more in different layers means a contradiction-tripwire review of P1.

**What would change the view (D6):** evidence that agentic commerce routes through Google with ads attached (Spark/Gemini agent shopping volume disclosed, ads inside agent flows), or peers' agent shopping stalling; plus Cloud margin holding ≥ 32% through 2027.

**Ranking rule note:** GOOGL's bear-case return (–2.8%) is among the weakest on the watchlist; at equal tier it ranks below names with a positive bear case.

---

## Action card — GOOGL (watchlist)
| Field | Entry |
|---|---|
| Name / tier / group | GOOGL · Tier 2 · AI-capex megacap |
| Target size / binding cap | 3.5% / half Tier 2 (D6) |
| 15% entry / expiry | **$205** (20x); **$212 if the stake credit is adopted** / Q4 2026 print (Feb 3, 2027) |
| Tranches | T1 ≤ $205 after Gate Zero; T2 ≤ $205 + D1 evidence, ≥1 print later; T3 ≤ $185 + D2/D3 evidence, ≥1 print later |
| Key debates | D1 resolvable (Q1–Q2 2027); D2 partly resolvable (Q4); D3 resolvable (Q4); D4 unresolvable, not thesis-breaking; D5 unresolvable, not thesis-breaking; D6 unresolvable, potentially thesis-breaking |
| Premises | P1–P4 above |
| Tripwires | Search & other < 8% two quarters; Cloud margin < 30% two quarters; ⚡ new equity program; ⚡ paid clicks negative YoY; Trend A on Services; moat metric = paid clicks / CPC |
| Trim / sell-most prices | ~$280 / ~$322 (base, 20x; 10-yr 5.01%) |
| Status (Dec 13) | Watch; Gate Zero to the Q4 print. Look trigger: **below $220** → written re-check (news vs market, D1/D6 monitor, gates). Buying still only ≤ $205 ($212) with the gates cleared |
| Next checkpoint | Q4 2026 print, Feb 3, 2027 |

---

## Not verified / open (settle at the Q4 print unless noted)
1. ~~Whether the $265.1B includes the SpaceX stake~~ **Resolved Dec 13:** yes, $75.2B restricted SpaceX within $90.4B of marketable equity; liquid ≈ $190B [3P from the 10-Q].
2. 2025 10-K notes (VIEs, SBC detail, debt maturity ladder) not re-read.
3. TPU revenue for 2026–27 rests on a single source (MS); the company hasn't disclosed it.
4. The 10-year median P/E (27.5x) is carried forward from Oct 28; not binding at 20x.
5. Peer figures carried forward from earlier write-ups; AMZN and META updated Dec 12.
6. The insider-selling pattern and the say-on-pay non-insider estimate are from secondary sources.
7. The dead-anchor reading (segment vs company) is an open framework question.
8. **Dec 13:**
    - The price is derived (Dec 10 close from the Dec 9 close and the day's move); the Dec 11 close wasn't obtained.
    - The stake figures come from secondary write-ups of the 10-Q and 13F (FourWeekMBA). The 21% tax on stake gains is an assumption.
    - The Waymo value ($60–90B to Alphabet) is an assumption.
    - Consensus wasn't refreshed (Nov 22 figures).
    - The class action, the Crux–Meta deal and the Georgia campus are headlines only.

## Sources (Dec 13 additions)
- Gotrade (Dec 4 and Dec 9 closes), TradingKey (Dec 10 move), Schwab (Dec 4, Dec 11 quotes), Benzinga (Q4 date and estimates)
- FourWeekMBA, "Alphabet's Unlisted Stakes Hit $128.2B" and "$75.2B of Alphabet's SpaceX Stake Faces Sale Restrictions" (from the Q3 2026 10-Q and 13F)
- Finimize headlines (Crux AI–Meta; Georgia campus); Newsfile / Rosen Law Firm (Dec 5)
- AMZN-Phases-1-4-Q3-2026.md and META-Phases-1-4-Nov-2026.md (Dec 12 reruns, this project)

*Not investment advice.*
