# META — Phased Research (Phases 1–4 + 3.5), refreshed Dec 12, 2026

**Date:** Dec 12, 2026, 52 days after the Q3 2026 print (Oct 21). The next print is Q4 2026, expected Jan 27, 2027 [3P: Benzinga]. That print brings the first 2027 capex and expense guide.
**Supersedes:** the Nov 2 version of this file. The Nov 2 band ($585 at 22x, scenario A) expired; it was also built on a 2027 capex assumption ($185B) that the street has since left behind.
**Labels:** whose: [mgmt] · [cons] · [mine] · [3P]. What kind: [filed] read from a named filing · [derived] calculated · [est] assumption.
**Price of record:** **$651.17**, the Dec 9 close [3P: Gotrade, Massive data]. Dec 10 opened up ~3% [3P: TradingKey]; I didn't get the Dec 10–11 closes.
- 52-week range ~$520–$780 [3P].
- Diluted shares 2,573M (Q3) [filed]; market cap ≈ $1.68T [derived].
- All per-share figures are **pre-Class C dividend**. If the one-for-one Class C dividend is paid, every per-share number halves; nothing else changes.

**10-year Treasury:** 5.01% (Dec 7–8) [3P]. **Trim line 8.01%; sell-most line 5.01%.**
**Read this run:** the Q3 2026 10-Q (statements; notes on legal, debt, leases and commitments; segment results; MD&A outlook), via stocktitan's mirror of the SEC filing, in three parts. Also the Nov 23 8-K on the Class C litigation, the list of Form 4s (Nov–Dec), and Q3 call coverage.
**Not read:** the 2026 proxy (management areas 3, 4 and 6 are provisional); the forward-sale and mandatory-convertible terms (carried from Nov 2, not rechecked); the Q3 call transcript from the company; GOOGL's and AMZN's filings (peer figures carried from their project files).
**Model:** `model2.py` / `run4.py` (Dec 12). Rebuilt with depreciation vintages calibrated to the filed D&A, and a sources-and-uses schedule where FCF deficits are debt-funded at 4.5%.

---

## Bottom line

- **At $651 the base case doesn't come close to 15%.** The 5-year expected return is about **−0.4% at the 20x exit** that the rules require (1.5% at 22x).
- **The 15% entry is now ~$320 at 20x ($351 at 22x).** It was $585.
- **Even the street's own path** (revenue +23% in 2027, margins recovering) returns 7.6% at 20x. That's under the 8.01% trim line.
- **The Layer 4 valuation route therefore reads *below the sell-most line* on the base case and *below the trim line* on every scenario.** The one exception is the street path at a 22x+ exit, which the rules don't allow.
- **Why it changed:**
  - The street's 2027 capex moved to **~$210–250B** [3P: TD Cowen $249B; Wells Fargo $250B], against the $185B in the old scenario A.
  - Revenue growth has now decelerated four quarters running (+33% → +28% → +26% → Q4 guide midpoint +24% [derived from filed/mgmt]). That fires the **20x dead-anchor cap** as written.
  - A $25B New Mexico penalty landed after quarter-end [filed].
- **What decides it:** the **Jan 27 2027 capex and expense guide** and whether Meta puts a number on any revenue line beyond ads.
- **A valuation signal starts a written review under the framework; it isn't a trade.** The result hangs on one unpublished number, the Jan 27 guide, six weeks away.

## What changed since Nov 2

| Item | Nov 2 | Now | Cause |
|---|---|---|---|
| Price | $606.73 | $651.17 | price |
| 10-yr | ~5.10% | 5.01% | rates |
| 2027 capex in the base | $185B (scenario A) | **$230B**, rising to $260B | **new info:** the street moved to $210–250B after the call [3P] |
| Exit multiple | 22x base | **20x** (dead-anchor cap) | **new info:** the Q4 guide midpoint (+24%) makes four decelerating quarters [derived]; applied as written |
| Legal | AG charge only | + New Mexico $25B penalty (Oct 21, appeal); AG total up to $18.59B, $5.3B contingent [filed] | new info |
| Class C | effective Jan 19, 2027 | **On hold:** Meta agreed not to issue any Class C while the Delaware litigation is pending; trial Apr 19, 2027; the ATM program waits for the dividend [filed 8-K Nov 23] | new info |
| Model | `meta_model.py` | rebuilt (depreciation vintages fit to filed D&A; deficits debt-funded) | **method:** the old scenario A's inputs give FY31 $49.2 in the new model vs $54.0 in the old one |
| 15% entry | $585 (A, 22x) | **$320** (base, 20x) | method −$39 (old A inputs at 22x: $585 → $546); new info (capex, 20x cap, legal) −$226 |

R9: one method correction (the rebuild). The rest is new information. No band rule is blocked.

---

## Phase 1 — Business (no price)

### 1.1 Key-debate register
**Bear sources:**
- TD Cowen and Wells Fargo raised 2027 capex estimates to ~$250B [3P].
- MarketBeat: Q3 FCF of −$2.1B makes Meta the latest hyperscaler with negative FCF [3P].
- Governance critique of the Class C structure [3P: CryptoBriefing].
- Wedbush: Muse monetization limited near term [3P].

| # | Debate | Tag | Settles when | Thesis-breaking? |
|---|---|---|---|---|
| D1 | **Does 2027–28 capex (~$230–250B, plus $356B of leases not yet commenced) earn its cost?** Q3 capex incl. finance leases was $34.9B on $64.6B revenue, 54% [filed, derived]. FoA OI ex the AG charge was +8% on revenue +26% [derived, filed] | Near term resolvable (Jan 27 guide; 2027 prints). Long-run payback unresolvable | Jan 27, 2027 | No under the Nov 21 rule (it lowers returns, doesn't impair the business). It decides the valuation |
| D2 | **Muse: new revenue line, or a cannibal of feed impressions?** 10M+ setups in ~40 days; >¼ of users shop; average purchase >$200 [mgmt via 3P]. EU launch Dec 7 [3P]. Enterprise platform being built [mgmt]. No revenue disclosed | Resolvable (2–4 prints) | Q4/Q1 disclosures | No |
| D3 | **Legal and regulatory drain.** New Mexico $25B penalty plus 15% post-judgment interest, under appeal; multistate AG settlement up to $18.59B ($12.7B over 10 years, $5.3B contingent); legal accruals $19.9B at Sep 30 (vs $7.3B at YE25) [filed]. An EU court ruling went against Meta on Dec 9 [3P] | Partly resolvable (appeals) | Appeals; EU | Not as cash. Youth-usage remedies that cut engagement would be |
| D4 | **Funding and governance.** No buybacks in 9M 2026 (vs $26.2B) [filed]; long-term debt $80.9B [filed]; $25B forward sale and ~$12.5B mandatory convertible preferred [carried, Nov 2]; Class C litigation, trial Apr 19, 2027 [filed] | Resolvable | Apr 2027 trial; Jan 27 funding plan | Capital-allocation tripwire (Layer 4 route), not a moat break |

### 1.2 Why it's priced here [mine; price seen, refresh]
The ad engine is fine. Q3 ads were +26%, with price per ad +14% and impressions +10% [filed]. The market is pricing the **bill**:
- capex running at ~half of revenue;
- the first negative-FCF quarter;
- debt and equity funding;
- ~$40B+ of legal payments;
- a non-voting share class created to fund it, now held up in court.

Muse is the hoped-for answer, but it has no revenue line yet.

### 1.3 Business and profit mix [filed]
| Q3 2026 | Revenue | Op income | Note |
|---|---|---|---|
| Family of Apps | $64.16B | $17.12B ($27.0B ex the $9.89B AG charge, 42.1% margin) | AG charge in G&A |
| Reality Labs | $0.44B | −$4.13B | 2026 RL loss guide ~$18–19B [filed MD&A] |
| Total | $64.60B | $12.99B | |

Ads are $63.06B, 98% of revenue. 9M SBC is $21.05B (+45%) while headcount is 66,775 (−15%) [filed]. Q3 depreciation was $6.81B, of which servers and network were $5.34B [filed].

### 1.4 Moat and direction
- **Source:** 3.64B daily active people, the ranking and ads system, and now the Muse agent sitting on that graph.
- **Moat metric (named):** price per ad × impressions, i.e. ad revenue growth in constant currency. Q3: price +14%, impressions +10% [filed].
- **Direction:** **strengthening on the ad side.** It passes the price-gouging screen, since volume and price both grow.
- **Peer check:** Google Search grew +12% with CPC +4% and clicks +8% [carried, GOOGL file]. Meta is taking share of ad budgets.

### 1.5 Tier
**Tier 2, retained.**
- **Pricing power:** yes.
- **Network effects:** strengthening.
- **Visibility:** 5–7 years.
- **Capital allocation:** the weakest leg, failing on evidence. No buybacks; equity issuance; a non-voting class; capex at ~50% of revenue; cumulative RL losses; legal bills.

The weak leg is kept as a documented tripwire, per the SNPS/Ansys precedent, not a demotion. The rules say Tier 2 is still right, because the moat itself is intact.

### 1.6 Management score
| Area | Score | Evidence |
|---|---|---|
| Say-do | 3 | Q4 revenue guide above consensus; ad delivery strong. Against: capex guide raised repeatedly ($135–145B for 2026); full-year expense guide raised by $10B for legal [3P/filed] |
| Capital allocation | 2.5 | $0 buybacks; long-term debt $58.7B → $80.9B; $37.5B of equity and preferred; RL ~$18–19B a year; legal ~$40B+ [filed/carried] |
| Incentives | 3 (provisional) | Time-vested RSUs; SBC +45% with headcount −15%. Proxy not read |
| Skin in the game | 5 (provisional) | Zuckerberg's large economic stake (not rechecked). Routine 10b5-1 sales by Olivan, Li's trust and Bosworth (Nov–Dec) [filed Form 4 list] |
| Candor under stress | 3 | Charges and legal disclosed promptly; Class C issuance halted only under litigation |
| Governance | 1 (provisional) | Controlling shareholder; non-voting Class C created via a "Founder Alignment Agreement"; shareholder suit going to trial [filed 8-K] |
| Tenure and depth | 4.5 | Founder-CEO since 2004; CFO since 2022 |

- **Average 3.14. Execution-weighted 2.85.**
- **Execution dependence: very high.** The 2027–31 return depends almost entirely on capex and funding decisions not yet made.
- **What would raise the score:** a 2027 capex guide tied to a quantified non-ad revenue line; resuming buybacks; dropping the Class C funding plan.

### 1.7 Structural impairment in 10 years
1. Capex never earns its cost, so the company becomes a utility-like spender.
2. Agents (including other companies' agents) intermediate attention and ads.
3. Youth regulation or remedies cut engagement.
4. Equity becomes the standing funding source, diluting non-voting holders.

### 1.8 Classification and fit
- **GICS:** Communication Services / Interactive Media. **Correlation group:** AI-capex megacaps.
- **Liquidity:** ~15M shares a day × $650 ≈ $9.8B [3P/derived]. Passes.
- **Thesis choice:** "AI is working" vs "build stops", open since the Nov 2 file. With capex at ~50% of revenue, only "AI is working, with revenue beyond ads" supports today's price.

---

## Phase 2 — Earnings reconstruction

### 2.1 Bridge and tie-outs
| 2026 owner EPS | $/share | Source |
|---|---|---|
| 9M GAAP EPS | 20.44 | [filed] |
| − Q1 discrete tax benefit ($8.03B, CAMT relief) | −3.13 | [filed; carried per-share] |
| + Q2 legal and severance | +1.18 | [carried, Nov 2] |
| + Q3 AG charge ($9.89B) | +3.57 | [filed; per share from company-adjusted $7.40 vs $3.83] |
| + Q4 (consensus) | +8.28 | [cons: Benzinga] |
| **Owner EPS 2026** | **≈ 30.34** | [derived] |

- **SBC:** already expensed in GAAP; no add-back. Amortization of acquired intangibles is immaterial, so owner EPS ≈ clean GAAP EPS.
- **TTM owner EPS** (Q4'25 8.88 + Q1 7.31 + Q2 6.18 + Q3 7.40) ≈ $29.77 [3P quarterly adjusted, derived]. The current multiple is **21.9x**.
- **Clean 2026 OI ≈ $92.6B** [derived]: 9M $54.6B + AG $11.9B + severance ~$1.6B + Q4 ~$24.5B [est from Q4 consensus].
- **Cash and debt (Sep 30):** cash $11.2B + marketable securities $71.2B = $82.4B; long-term debt $80.9B carrying, $84.0B face [filed]. Roughly flat net. 9M FCF ≈ $13.8B; Q3 ≈ −$2.1B [derived/3P].
- **Tax:** Q4 guide 15–17% [filed MD&A]. Model 16%.

### 2.2 Base year
2026 is distorted by one-offs (tax benefit, legal) but isn't depressed. 2027 is the first clean forecast year; the CAGR is FY27→31.

### 2.3 Scenarios (correlated: capex, revenue, cost leverage and funding move together; deficits funded with debt at 4.5%) [mine]
| Case | Revenue growth 27–31 | Cash costs (ex-D&A) | Capex 27–31 ($B) | FY27 | FY28 | **FY31 owner EPS** | Op margin FY31 | Net cash FY31 |
|---|---|---|---|---|---|---|---|---|
| Bull: street path | 23/20/17/15/13% | 52% → 46% | 240–300 | 34.02 | 35.95 | **46.44** | 29.0% | −$479B |
| Plateau: capex capped ~$200B | 20/15/12/10/9% | 52.5% → 50% | 210, then 200 | 32.75 | 32.45 | **36.55** | 26.7% | −$236B |
| **Base** (≈ consensus capex) | 21/17/14/12/11% | 53% → 51% | 230/245/255/260/260 | **32.39** | 31.70 | **31.46** | 23.5% | −$456B |
| Bear: compounding | 19/14/11/9/8% | 54% → 55% | 250–350 | 30.29 | 25.38 | **5.14** | 10.7% | −$876B |

- **Base detail:**
  - Revenue $310B → $514B.
  - D&A $43B (FY27) → $131B (FY31, 25% of revenue).
  - Operating income $103B → $121B; owner EPS flat at ~$31–32.
  - Shares: 2.66B (forward sale) → 2.74B.
  - Legal cash of ~$38B is paid in 2027–28.
- **Calibration:** depreciation is fit to filed D&A (FY24 ~15.5, FY25 ~18.6, FY26 ~26.9 vs model 15.4 / 18.7 / 26.9). Fit: servers 45% of capex over 5.5 years; buildings over 25 years [est].
- **Street-friendlier D&A** (servers 35–40%, 6-year life, 30-year buildings): base FY31 rises to $36–38, and base IRR at 20x to 2.4–3.3%. The verdict doesn't change.
- **Consensus:** FY27 ≈ $32.1 [derived from quarterly consensus Q1–Q3 2027 $7.54 / $7.62 / $7.91 + Q4 ~$9, 3P Benzinga]; Wells Fargo FY27 $32.62, FY28 $39.83 [3P].
- **Gap:** my base FY27 ($32.4) matches. FY28 is ~20% below Wells, because I charge depreciation on the full capex path and interest on debt-funded deficits.
- **Revision direction:** FY27 raised after the print (Wells $31.18 → $32.62) [3P]. 2027 capex estimates raised harder. Earnings estimates are rising slower than spend.
- **Financing:**
  - $84.0B of notes. Maturities: 2027 $2.75B, 2028 $1.5B, 2029 $1.0B, 2030 $5.0B, after that $73.75B [filed].
  - Leases not yet commenced: **$355.7B**. Non-cancelable commitments $454.5B, of which $121.4B is due in 2027 [filed].
  - Residual value guarantees on two 20%-owned data-center JVs, no liability recorded [filed].
  - Forward sale settles by Nov 19, 2027; mandatory convertible preferred converts ~Aug 2029 [carried].
  - Dividend $0.525 a quarter [filed].

### 2.4 Peer forensic check (GOOGL ads; AMZN), peer figures carried from their Dec 12 / Nov 22 files
| Q3 2026 | META | GOOGL | AMZN |
|---|---|---|---|
| Ad growth | +26% (price/ad +14%, impressions +10%) | Search +12% (CPC +4%, clicks +8%) | ~18% smoothed |
| Capex / revenue | **54%** (incl. finance leases) | 40% | ~38% (Q3 cash capex ÷ revenue) |
| Diluted shares YoY | ~0% now; forward sale + preferred ahead | +1.4% | +0.8% |
| Buybacks | $0 | $0 | $0 |
| Leases not commenced | $355.7B | n/a here | $164.9B |

1. **Definitions:** Meta's capex includes finance-lease principal; Amazon's is net of incentives. Comparable enough.
2. **Ratio outlier:** Meta's capex intensity is the highest of the three, with the least non-ad revenue to show for it (no cloud resale). That's the core of D1.
3. **Peer commentary:** Google's search slowdown is Google-specific; Meta is winning budgets. That supports the moat, not the capex.
4. **Management metric → return:** "Muse setups" and "AI-driven ad gains" have no per-share return attached. Incremental: TTM clean OI rose roughly +$11B (FoA ex-charges +8% YoY in Q3) on TTM capex of ≈$110B+, so **incremental pre-tax return ≈ 10% or less** [derived, rough].
5. **Bomb checklist:** off-balance-sheet RVGs on JVs (**flag**); $356B of uncommenced leases (**flag**); controlled-company related-party structure (Founder Alignment Agreement) (**flag**); share count (forward sale, preferred, Class C) (**watch**).

---

## Phase 3 — Valuation

### 3.1 Exit multiple
- **10-year median owner P/E:** ~24.5x [carried, Nov 2; approximate, zero-rate era included].
- **Current multiple at the research date:** 21.9x TTM.
- **Decelerating:** reported revenue growth fell 33 → 28 → 26 → ~24% (Q4 guide midpoint) [derived]. That fires the **dead-anchor cap.**
- **Exit = 20x.** 22x and 25x are shown for reference only.
- **Framework question F1:** constant-currency growth was flatter than reported (Nov 2 note). Proposal P4 (the level test) isn't adopted, so the cap fires as written.
- **Conservatism sits in the exit multiple only.** Growth is near consensus for 2027.

### 3.2 IRR band at $651.17 (5 years; dividend $2.10 a year)
| Case | FY31 EPS | 18x | **20x** | 22x | 25x | 15% entry (20x) |
|---|---|---|---|---|---|---|
| Bull (street path) | 46.44 | 5.4% | 7.6% | 9.7% | 12.5% | $469 |
| Plateau | 36.55 | 0.5% | 2.6% | 4.6% | 7.3% | $370 |
| **Base** | **31.46** | −2.4% | **−0.4%** | 1.5% | 4.1% | **$320** |
| Bear | 5.14 | ≈ −30% | ≈ −30% | ≈ −29% | ≈ −27% | $58 |

- **Weighted 25/50/25** (bull / base / plateau): **2.4% at 20x** (entry $370); 4.3% at 22x (entry $406). Including the bear tail instead of the plateau: −5.8%.
- **Decomposition (base):** owner-EPS growth ≈ 0.7% a year (FY26 30.34 → FY31 31.46); dividend 0.3%; multiple 21.5x → 20x ≈ −1.4% a year. ≈ −0.4%.

### 3.3 Sensitivity (FY27 base $32.39 × owner CAGR FY27→31; IRR / 15% entry)
| Exit \ CAGR | 0% | 5% | 10% | 15% |
|---|---|---|---|---|
| 18x | −1.8% / $296 | 2.0% / $359 | 5.9% / $431 | 9.7% / $514 |
| 20x | 0.2% / $329 | 4.2% / $398 | 8.1% / $478 | 12.0% / $570 |
| 22x | 2.1% / $361 | 6.2% / $437 | 10.2% / $525 | 14.1% / $626 |

### 3.4 Reverse DCF, re-rating, stress
- **Reverse DCF:** 15% at 20x needs FY31 owner EPS of **$64.78**, an 18.9% CAGR from FY27. That's more than the street path ($46).
- **Re-rating test:** 22x → 20x costs ~2 points. Every case is "multiple-compression sensitive".
- **Stress cases:**

| Case | Year-5 value | 5-yr return |
|---|---|---|
| EPS flat at FY27, 18x | $583 | −1.8% |
| Base FY31 −20%, 20x | $503 | −4.7% |
| Both (18x) | $453 | −6.6% |

### 3.5 Gate and checks (today / at the $320 entry)
| Check | At $651 | At $320 |
|---|---|---|
| Owner P/E FY27 (≤25x) | 20.1x pass | 9.9x pass |
| PEG (≤2.0) | n/a: owner-EPS growth ≈ 0 → **fail** | — |
| 30x cap | pass | pass |
| Spread (real FCF yield − 10-yr) | real FCF negative 2026–31 in the base → **fail** | — |
| FCF ≥ net income | fail | — |
| Price-gouging | pass | — |
| Balance sheet | flat net today; net debt ~$456B by FY31 in the base → **fail** comfort zone (≤2–3x) by ~FY29 | — |

**Methods agree:** IRR, gate and spread all say the price is far above value on the base case.

### 3.6 Trim and sell-most lines
- Base expected return of −0.4% is **below the sell-most line (5.01%)**. On the base path the trim line (8.01%) is reached at **~$436** and the sell-most line at **~$502**.

---

## Phase 3.5 — Position plan
| Item | Reading |
|---|---|
| Tier 2 cap | 6–8% |
| Buys | **None.** Price is above every entry; the gate fails on PEG |
| Valuation route (Layer 4, D2) | Base below sell-most; all scenarios below the trim line at 20x |
| Entry zone | ≤ $320 (base, 20x), and only with evidence: a 2027 capex guide ≤ $210B, **or** a quantified Muse/enterprise revenue line |

---

## Phase 4 — Output

### 4.1 Decision summary
| Item | Answer |
|---|---|
| Tier | 2 (weakest leg: capital allocation) |
| Owner EPS | FY26 $30.34 → FY27 $32.39 → FY31 $31.46 (base) |
| Exit multiple | 20x (dead-anchor cap, as written) |
| 15% entry | **$320** (22x: $351); weighted $370 |
| Expected return at $651 | **−0.4% base**; 2.4% weighted; 7.6% on the street path |
| Trim / sell-most | 8.01% (base price ~$436) / 5.01% (~$502) |
| Signal | **Valuation route fires** (base below sell-most) |

### 4.2 What drives the answer
1. **2027–31 capex intensity.** Plateau vs base is ~3 points of IRR; base vs bear is everything.
2. **Revenue beyond ads.** Bull vs base is ~8 points.
3. **Exit multiple.** 20x vs 22x is ~2 points.
4. **Depreciation method.** Street-style lives add ~3 points to the base and don't change the verdict.

### 4.3 Wrong each way
- **Too pessimistic if:**
  - the Jan 27 guide holds 2027 capex ≤ ~$210B;
  - Muse or the enterprise platform gets a revenue number in 2027;
  - cash costs fall toward 46%;
  - non-ad revenue lifts growth to the low 20s for three years.

  Then the bull path is ~8–10%, plus upside to the exit multiple.
- **Too optimistic if:** 2027 capex is ≥ $250B with "further growth" language; equity funding resumes after the trial; the New Mexico appeal fails and the youth cases produce engagement remedies.

### 4.4 Reversal data
- **Toward buy:** 2027 capex guide ≤ $210B **and** 2027 expense growth below revenue growth.
- **Toward a permanent pass:** capex guide ≥ $250B with no quantified non-ad revenue.

### 4.5 Tripwire scorecard (Q3 readings; ⚡ single event)
| # | Tripwire | Latest | Status |
|---|---|---|---|
| T1 | Ad revenue growth <15% cc for 2 quarters while capex rises | +26% | ✅ |
| T2 | Equity issuance >$25B in any 12 months beyond what's announced | None beyond the $25B forward + ~$12.5B preferred; Class C issuance halted by litigation [filed] | ✅ |
| T3 | 2027 capex guide >$210B with no revenue line beyond ads quantified | Guide due Jan 27; street ~$210–250B [3P] | ⚠️ **likely to fire Jan 27** |
| Trend A | ≥20%-of-profit segment decelerating 3 quarters, ≥5 pts | Revenue growth 33 → 28 → 26%; FoA profit ex-charges +8% | ⚠️ fires on revenue at the Q4 print if ~24% lands (9 pts cumulative). Thesis review due Jan 27 |
| Trend B | Disclosure cut | None | ✅ |
| Moat | Ad price × volume | +14% / +10% | ✅ |
| Valuation | Expected return vs trim/sell-most | −0.4% (base) | 🔴 **below sell-most** |

**Thesis premises:**
1. Ad growth stays ≥15% in constant currency because Meta's ranking keeps winning budgets.
2. Capex converts into revenue, either ads or a quantified new line, fast enough that owner EPS grows ≥10% a year.
3. Funding stays mostly internal, without recurring equity.

### 4.6 Checkpoints
| When | Event | What passes / flags |
|---|---|---|
| Dec 14 / 22 | Ex-dividend / payment | — |
| **Jan 27, 2027** | **Q4 + 2027 capex/expense guide** | T3; Trend A; A/B switch; band expires |
| By Jun 30, 2027 | Class C dividend deadline waiver ends [filed] | Funding route |
| Apr 19, 2027 | Class C trial | D4 |
| Late Apr 2027 | Q1 2027 | Muse revenue; FoA margin |
| Nov 19, 2027 | Forward sale settles | Dilution |

### 4.7 Open research question
1. **Thesis choice** (open since Nov 2): "AI is working, with non-ad revenue" vs "the build stops and FCF recovers". Only the first supports any price near today's.

## Framework questions (R1)
- **F1:** should the dead-anchor cap use constant-currency growth when FX distorts reported growth? (P4 is still not adopted.)
- **F2:** should the sources-and-uses rule fund deficits with debt at 4.5% (used here), or let the company's stated mix (equity/Class C) decide? Equity funding lowers interest but adds ~1.6% dilution per $25B. The result is similar.

## Not verified / still derived
| Item | Status |
|---|---|
| Price $651.17 | Dec 9 close [3P]; Dec 10–11 not obtained |
| 10-Q figures | Read via stocktitan's mirror in extracted parts |
| Q1 tax per share (−3.13) and Q2 legal/severance (+1.18) | Carried from Nov 2 (**second carry**; ~1% of FY26 EPS). Re-read in the 10-K |
| Forward sale ($25B, settles by Nov 19, 2027) and preferred (~$12.5B, 6.50%, ~Aug 2029) | Carried, not rechecked |
| 10-year median multiple 24.5x | Carried; approximate. Doesn't bind (20x cap) |
| 2027 capex consensus $210–250B | Two brokers via press [3P] |
| Q4 OI ~$24.5B | Derived from Q4 EPS consensus |
| Proxy areas | Provisional |
| D&A split | Model fit (servers 45%), not disclosed |
| Peer figures | Carried from the GOOGL and AMZN files |
| New Mexico accrual amount | "Accrued an amount", not stated [filed] |

## Sources
- Meta Q3 2026 10-Q (filed Oct 21, 2026), via stocktitan.net's mirror of the SEC filing
- Meta 8-K, Nov 23, 2026 (Class C litigation); Form 4 list Nov 19 – Dec 9, 2026 (stocktitan)
- Q3 coverage: InvestingLive, MarketBeat, Briefs, CryptoBriefing, Webull/Benzinga, Wells Fargo via Blockspace
- Price: Gotrade (Dec 7 and Dec 9 closes), TradingKey (Dec 10), 247wallst; consensus: Benzinga
- Peers: AMZN-Phases-1-4-Q3-2026.md (Dec 12), GOOGL-Phases-1-4-Nov22-2026.md (this project)
- Model: `model2.py`, `run4.py` (Dec 12, 2026)

*Not investment advice.*
