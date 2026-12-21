# NFLX (Netflix) — Phased Research (Phases 1–4 + 3.5 + action card), full rerun Dec 14, 2026

**Date:** Dec 14, 2026. 55 days after the Q3 print (Oct 20). Next print: **Q4 2026 + 2027 guide, Jan 19, 2027** [3P: Benzinga calendar; consensus Q4 EPS $0.67, revenue $13.4B].
**Supersedes:** the Nov 10 version of this file and its Nov 22 action card (Phase 5 below replaces both; the standalone `NFLX-Action-Card-Nov22-2026.md` is now stale and was not edited, per the brief's one-file rule).
**Labels:** whose number — [mgmt] company · [cons] consensus/sell-side · [mine] · [3P] press/aggregator. What kind — [filed] read from a named filing or letter · [derived] calculated, inputs shown · [est] assumption · [cf] carried from an earlier project file, not re-read.
**Price of record:** **$61.89** (Dec 11 close, +3.17% on the reported World Cup rights) [3P: Yahoo Finance, MarketBeat]. 52-week low ~$57 (early Dec) [3P]. Market cap **$254.1B** [3P Yahoo] → ~4,106M shares [derived].
**10-year Treasury:** **4.88%** (Dec 11 close) [3P: InsiderFinance]; later than the brief's 5.01%. **Trim line 7.88%; sell-most line 4.88%.**
**Read this run:** `NFLX-FCF-ex-SBC-Quarterly-Data.md` (SEC XBRL as-filed 10-Q/10-K values through Q3 2026, built Dec 4 — the primary-source data for cash and shares); the Q1 2026 shareholder letter table (IR); UBS Global Media conference coverage (Dec 7: Investing.com, Barrett Media, 24/7 Wall St, Variety via ad-hoc-news); Dec 11 coverage (World Cup rights, Piper Sandler downgrade); Disney Q4 FY26 (8-K Ex. 99.1 via press); Alphabet YouTube figures carried from `GOOGL-Video-Valuations-Updated-Nov22-2026.md`; `NFLX-Management-Score-Nov15-2026.md`.
**Not read:** the Q3 2026 10-Q text (tax note, SBC note, legal note — fetch tool was unavailable for the rest of this run). So the WBD-fee tax rate is **re-estimated at the 21% statutory rate** rather than carried a second time (R6), with the range shown. Q3 letter figures (regional growth, Q4 guide, ad cut) are **second carries**; each is corroborated below where possible.
**Model:** `nf.py` (Dec 14 session).

---

## Bottom line

- **Tier 2; premise-2 contradiction review open since Nov 22. Wait, even though the price is inside the band.** At $61.89 the base case returns **18.4% at a 20x exit and 15.9% at 18x**. The **15% entry is ~$71.5 (20x) / ~$64.3 (18x)**, essentially unchanged from Nov 10 ($71 / $64). The valuation says "cheap"; the open contradiction review says "wait for the Q1 2027 engagement report."
- **R9 split ($71 → $71.5):** new info −$0.1 (clean FY26 EPS $3.07 → $3.06; the fee tax was re-estimated at 21%, not carried); price/rates +$0.6 (buybacks modelled from $61.89, not $64); no method correction.
- **What's new since Nov 22:** at UBS (Dec 7), Sarandos said H1 viewing rose ~2% while revenue rose 13%. He argued revenue can grow "without growing engagement," and defended the ad shortfall ("80% growth is not too bad") [3P transcript coverage]. On Dec 11 Netflix reportedly won US rights to the 2030/2034 World Cups (cost undisclosed; an earlier report said ~$2B) [3P]. Piper Sandler downgraded the stock the same day [3P]. Peer Disney's streaming operating income doubled to $824M [3P of filed].
- **Premise 2 (engagement) is not contradicted further, and not resolved.** Management's own words confirm usage is roughly flat, so the review stays open until the Q1 2027 engagement report.

## What changed since Nov 10 / Nov 22

| Item | Nov 10 / Nov 22 | Now | Cause |
|---|---|---|---|
| Price | $63.95 / $56.73 | **$61.89** | price |
| 10-yr; trim / sell lines | 4.88% / 5.05% | **4.88%; 7.88% / 4.88%** | rates |
| Clean FY26 owner EPS | $3.07 (fee taxed 19% [cf]) | **$3.06** (21% statutory [est]; range $3.04–3.08 for 19–25%) | R6: the carried 19% was not re-read, so it's replaced by the statutory rate |
| FY26 avg diluted shares | ~4,228M | **4,229M** (Q1–Q3 4,298.4 / 4,261.3 / 4,195.1 [filed XBRL] + Q4 ~4,160 [est]) | filed data |
| FY31 base owner EPS | $7.13 | **$7.19** | buybacks at a lower starting price |
| 15% entry (20x / 18x) | $71 / $64 | **$71.5 / $64.3** | see R9 split |
| Base IRR (20x / 18x) | 17.4% / 14.9% at $63.95 | **18.4% / 15.9%** at $61.89 | mostly price |
| TTM real FCF/share ex-fee | — | **$1.89** (Q3'26), down from $2.09 (Q4'25) [filed XBRL, derived] | new data file |
| Status | Contradiction review open | **Contradiction review open** | no new engagement data |

---

## 0. What has been established (May → Dec 2026), short form
Tier 2 since May. The business delivered every quarter (operating income +18% → +37%); the stock went from ~45x to ~20x clean trailing earnings. The open question since June is still the one that matters: **does falling usage per member eventually cap pricing power?** The contradiction review (opened Nov 22) stays open because that question can't be classified before the Q1 2027 engagement report. (Full history table: Nov 10 version, superseded.)

---

## Phase 1 — Business (price already seen; rerun)

### 1.1 Key-debate register (bear source first)
**Bear sources:** Bloomberg (Oct 25) on internal "qualified play days" below two years ago [3P, cf]; Apptopia US non-openers +16.6% in Q3 [3P, cf]; Wells Fargo Underweight ($57 target) [3P, cf]; Piper Sandler downgrade (Dec 11) [3P]; Needham "two years to fix the slate" [3P, cf].

| # | Debate | Tag | Evidence that settles it, and when | Thesis-breaking? |
|---|---|---|---|---|
| D1 | **Does attention lost to YouTube / AI short video reach cancellations and cap pricing power?** H1 viewing +2% vs revenue +13% [mgmt, UBS]; Netflix ~8–10% of global TV viewing [mgmt, UBS]; YouTube ads TTM $43.5B vs Netflix ads ~$2.7B [filed GOOGL / mgmt cf] | Resolvable | Q1 2027 annual engagement report (total hours); churn after the next price rise | **Yes, if lost** — contradiction review open |
| D2 | **Do ads become the second engine?** 2026 cut $3.0B → $2.7B, still +80% [mgmt, cf; reconfirmed at UBS] | Resolvable | Jan 19 2027 ad guide (≥ ~$3.8B passes T3); March 2027 rollout in 12 more countries | No |
| D3 | **Does margin keep expanding, or do content, sports and AI absorb it?** New: World Cup 2030/2034 US rights [3P]; live is ~5% of content spend but ~1% of viewing [mgmt, UBS] | Resolvable | Jan 19 2027 margin guide (≥ 33.5%) | No |
| D4 | **Is international slowing structurally?** FX-neutral Q3: EMEA 9%, LATAM 12%, APAC 15%, all decelerating five quarters [mgmt, cf second carry]. Sarandos (UBS): "double-digit growth across every region" [3P] — inconsistent with EMEA 9% unless he meant reported or a different period | Resolvable | Q4 regional FX-neutral growth (Jan 19) | No |

### 1.2 Why it is priced here [mine]
The market isn't doubting 2026 profit; it's declining to pay for duration. Usage per member is falling, and the company admits engagement and revenue have decoupled. Pricing (about half of growth) is therefore drawing on goodwill that doesn't refill, ads (the replacement) missed their own forecast, international is decelerating, and live sports is a costly answer (5% of spend for 1% of hours). Disclosure is shrinking (no member counts; engagement report annual) just as the weak metric matters most. The stock is −34% YTD [3P].

### 1.3 Business and mix
- ~94–95% subscription, ~5% ads ($2.7B of ~$51.1B FY26) [mgmt, cf; derived]; small live/licensing. No customer concentration.
- Q3 2026 regional revenue (UCAN $5,628M 44%; EMEA $4,107M 32%; LATAM $1,603M 12%; APAC $1,537M 12%) [mgmt, filed letter, second carry].
- **Ratio vs absolute:** revenue per viewing hour rose ~11% in H1 (1.13 ÷ 1.02 − 1) [derived from mgmt UBS figures]. Netflix is repricing the hour, not adding hours.
- **Price-gouging screen: flag, not reject.** Membership still growing and churn improved [mgmt, cf]; price per hour rising ~11%/yr on flat usage. It becomes a reject if management cites weaker retention after a price change.

### 1.4 Moat and direction
| Source | Direction | Evidence |
|---|---|---|
| Content scale economics | Stable | FY26 margin guide 31.5% vs 29.5% [mgmt, cf] |
| **Pricing power (moat metric: churn after price rises)** | **Intact** | "Consistent with prior adjustments"; churn improved YoY [mgmt, cf]; Antenna ~2% [3P, cf] |
| **Share of attention (leading metric: total and per-member hours)** | **Weakening** | H1 hours +2% (total) [mgmt]; per-member falling [3P, cf] |
| Local content | Strengthening | India, Japan (Q1 member growth leader) [mgmt] |
| Switching costs | Weak (always) | Monthly, no lock-in |

Moat rule: the named moat metric (churn after price rises) has not worsened → passes. The leading metric is weakening, which is why the contradiction review is open.

### 1.5 Tier
Tier 2, retained. Passes pricing power and (mostly) capital allocation. Fails Tier 1 on strengthening switching costs and 10-year visibility. **Weakest leg: switching costs / share of attention.**

### 1.6 Management score (carried from Nov 15; proxy read in full then)
Say-do 4 · capital allocation 3 · incentives 3 · skin in the game 2 · candor 3 · governance 3 · tenure 4 → **simple 3.14, weighted 3.10.** Updates since: the UBS remarks are candid about engagement and ads (supports candor 3, not higher: the engagement report still goes annual). The World Cup bid is a capital-allocation decision to score at the Q4 print once the cost is disclosed. **Execution dependence: medium-high.** What would raise it: an insider purchase; FCF-per-share metrics in pay; buybacks ≤ FCF; a per-member engagement figure.

### 1.7 Structural impairment (10 years)
1. Free creator video keeps taking hours until premium scripted is used less, then cancelled.
2. A price rise that visibly raises churn.
3. AI video collapses the scarcity of produced content (cuts both ways).
4. Sports-rights inflation makes live a permanent margin drag.

### 1.8 Classification and liquidity
- **GICS:** Communication Services / Entertainment. **Correlation:** standalone (partial overlap with META in attention and brand ads).
- **Liquidity:** 57–60M shares on Dec 11 × $61.89 ≈ **$3.6B** [derived from 3P volume]. Passes.

---

## Phase 2 — Earnings reconstruction

### 2.1 Bridge and tie-outs
Netflix reports GAAP only; SBC is expensed; no acquired-intangible amortization. **Owner EPS = GAAP EPS with one-offs removed.**

| Item | $M | Provenance |
|---|---|---|
| Q1 net income | 5,283 | [filed: Q1 letter] |
| 9M net income | 12,348 | [cf: Q3 letter, second carry] |
| Q4 net income (guide) | 2,787 | [mgmt, Q3 letter, second carry]; corroborated by consensus Q4 EPS $0.67 × ~4,160M ≈ $2.79B [3P Benzinga, derived] |
| FY26 net income | 15,135 | [derived] |
| − WBD fee after tax ($2,800M × (1 − 21%)) | −2,212 | fee [filed: Q1 letter, "interest and other income"]; tax [est, statutory] |
| Q4 layoff cost | not added back | R3: amount is a second-carry mgmt figure; left in (−$0.03 effect, conservative) |
| **Clean net income** | **12,923** | [derived] |
| Avg diluted shares | 4,229M | [filed XBRL Q1–Q3 + est Q4] |
| **Clean FY26 owner EPS** | **$3.06** | range $3.04–3.08 (fee tax 19–25%) |

**Cash tie-out (R7) from the XBRL data file [filed]:** 9M 2026 OCF $10,196M − capex $694M = FCF $9,503M; − SBC $405M = $9,097M; ex-fee $6,297M. TTM ex-fee FCF ex-SBC per share: **$1.89** (Q3'26) vs $2.09 (Q4'25) [derived]. **Owner-earnings vs cash:** TTM ex-fee real FCF/share $1.89 vs clean TTM EPS ~$3.0 → **~63% conversion**. That's a >10% gap, investigated: cash content spend runs ahead of amortization (~1.1x [mgmt, cf]), cash taxes rose, capex is up ($279M in Q3 vs $165M). The cause is investment timing, not accounting — but it's the weakest number in the file.

### 2.2 Base year
FY26 clean is **not depressed** (record margin). It anchors. Reported FY26 EPS will be ~$3.58 (including the fee); don't anchor on it.

### 2.3 Forecast (base) [mine; est unless labelled]
Revenue growth 11.0 / 10.0 / 9.0 / 8.5 / 8.0%; operating margin 33.5% (FY27) → +100 bp a year → 37.5%; net income = 80% of OI; FCF = 80% of NI; **100% of FCF to buybacks, no new debt**, at a price rising 15%/yr from $61.89; +8M SBC shares a year.

| Year | Revenue | Op margin | **Owner EPS** |
|---|---|---|---|
| 2026 clean | $51.1B | 31.8% | **3.06** |
| 2027E | $56.7B | 33.5% | **3.76** |
| 2028E | $62.4B | 34.5% | **4.46** |
| 2029E | $68.0B | 35.5% | **5.25** |
| 2030E | $73.8B | 36.5% | **6.16** |
| 2031E | $79.7B | 37.5% | **7.19** |

Owner-EPS CAGR 2026–31 **18.7%**; 2027–31 17.6%. About a third of it is the buyback.

### 2.4 Consensus and revisions [cons via 3P]
- FY27 EPS ~$3.85 (WallStreetZen, Nov [cf]); MarketScreener net income FY26 $13.5B / FY27 $16.4B / FY28 $19.2B [3P, undated] ≈ FY27 EPS ~$4.0 [derived at ~4.1B shares]. Mine $3.76 is ~2–6% below.
- Average target **$87.97** [3P Benzinga, Dec 7], down from ~$92–94 before the October print and ~$84–85 on Nov 10 (sources differ).
- **Revision direction:** drifting, not chopped. Piper Sandler downgraded on Dec 11. No cut chain in EPS yet; one more revenue trim at the January guide would make one.

### 2.5 Financing and dilution
- Diluted shares 4,340M (Q3'25) → 4,195M (Q3'26): **−3.3%** [filed XBRL].
- Q3 buybacks $4.80B for 63.9M shares (~$75 avg) [mgmt, cf] = 166% of Q3 FCF [derived from filed FCF $2,884M].
- Gross debt ~$15.3B, cash ~$8.2B, net debt ~$7.1B ≈ 0.44x OI [cf, second carry — **not verified**]. Josh Brown (CNBC, Dec 11): debt ~$17–18B, flat since 2021 [3P].
- SBC: 9M $405M vs $234M (+73%) [filed XBRL; cause unexplained].
- New: World Cup 2030/2034 US rights (cost undisclosed) [3P]; DivX settlement (amount undisclosed) [3P Benzinga].

### 2.6 Correlated scenarios
| Case | Rev growth | 2031 margin | FCF/NI | Buyback price drift | FY31 EPS | CAGR |
|---|---|---|---|---|---|---|
| Bear | 10% → 5% | 34% | 78% | +6%/yr | 5.96 | 14.3% |
| **Base** | 11% → 8% | 37.5% | 80% | +15%/yr | **7.19** | 18.7% |
| Bull | 12% → 10% | 40% | 85% | +20%/yr | 8.42 | 22.5% |
| Margin-flat (Nov 19 proposal, not adopted) | as base | 33.5% flat | 80% | +15% | 6.34 | 15.7% |
| Structural stress | 6% → 3% | 31.5% | 78% | flat | 4.76 | 9.2% |

### 2.7 Peer forensic check (Disney streaming; YouTube in Alphabet)
| | Netflix | Disney DTC (Disney+, Hulu) | YouTube (Alphabet) |
|---|---|---|---|
| Latest quarter revenue growth | ~+11–12% (Q3 2026) [cf] | SVOD +19% (≈ +10% ex the 53rd week, which added ~9 pts) [3P of filed] | Ads TTM $43.5B [filed, via GOOGL file] |
| Operating margin | ~31.5% FY26 guide [mgmt, cf] | 11.5% FY26; Q4 OI $824M vs $402M [3P of filed] | Not disclosed |
| Engagement | Hours +2% H1 [mgmt] | "Engagement grew" (no number) [mgmt] | — |
| Ads scale | ~$2.7B | not split out | $43.5B TTM |

1. **Definitions:** Disney's SVOD excludes ESPN and benefited from the 53rd week; its growth isn't comparable without that adjustment. Netflix's "engagement" is total hours (annual report), Disney gives no hours.
2. **Ratio outlier:** Netflix's margin (~31%) is ~3x Disney's (11.5%). Explained by scale and no linear-TV allocation; not anomalous.
3. **Peer commentary:** Disney's streaming profit doubling and a unified app mean **a stronger, more profitable competitor for the same subscription dollar**; Disney guides FY27 operating income +8% and ~$9B of buybacks [3P]. YouTube's ad scale (~16x Netflix's) is the attention benchmark that D1 is about.
4. **Management metric → per-share:** "primary internal quality metric at an all-time high" (Q1 letter [mgmt]) vs Bloomberg's play days down. Not convertible to per-share value; no credit given.
5. **Bomb checklist:** content obligations ~$25B [cf, not verified]; receivables vs revenue not read; share count falling → fine; SBC +73% unexplained → **flag**; legal (DivX settlement; state privacy suits seen only on low-quality sites) → **not verified**; buybacks above FCF two quarters → **flag**.

---

## Phase 3 — Valuation at $61.89

### 3.1 Where it trades
20.2x clean FY26; 16.5x FY27 (mine). Real FCF yield (TTM ex-fee, ex-SBC, filed data) $1.89 ÷ $61.89 = **3.05%** → **spread −1.8 pts** vs 4.88%; on the FY26 ex-fee FCF build ($9.7–10.2B) −1.1 to −1.3 pts. Historical average ~−1.8 [cf, three points]. So it's at or slightly above its own history: **at the entry line, below the add line.**

### 3.2 Exit multiple
Lowest of: 10-yr median (> 25x [cf]), 25x, current 20.2x (D1) — and the **dead-anchor 20x cap applies** (revenue growth 17.6 → 16.2 → 13.4 → 11.8% reported; Q4 guide 11.5% [cf]). **Exit = 20x; 18x is one step lower.** Conservatism sits in the hurdle and the exit rule; growth is a best estimate near consensus.

### 3.3 IRR band (5 years, no dividend)
| Case | FY31 EPS | 16x | 18x | **20x** | 22x | 25x | 15% entry (18x / 20x) |
|---|---|---|---|---|---|---|---|
| Bull | 8.42 | 16.8% | 19.6% | 22.2% | 24.5% | 27.7% | $75.4 / $83.7 |
| **Base** | **7.19** | 13.2% | 15.9% | **18.4%** | 20.6% | 23.8% | **$64.3 / $71.5** |
| Bear | 5.96 | 9.0% | 11.6% | 14.0% | 16.2% | 19.2% | $53.3 / $59.2 |
| Margin-flat | 6.34 | 10.4% | 13.0% | 15.4% | 17.7% | 20.7% | $56.8 / $63.1 |
| Structural stress | 4.76 | 4.2% | 6.7% | 9.0% | 11.1% | 14.0% | $42.6 / $47.3 |

- **Weighted (25/50/25 bear/base/bull):** FY31 $7.19 → **18.4% (20x) / 15.9% (18x)**.
- **Decomposition (base, 20x):** owner-EPS growth 18.7% − multiple 20.2x → 20x (~−0.2%/yr) ≈ 18.4%.

### 3.4 Reverse DCF
| Required return | 18x | 20x | 22x |
|---|---|---|---|
| 15% | 17.7% | 15.3% | 13.1% |
| 10% | 12.6% | 10.3% | 8.2% |
| ~5% (Treasury) | 7.4% | 5.1% | 3.2% |

At a market-type 10% and 20x, the price implies ~10% EPS growth — roughly the structural-stress-to-bear range. The gap to my base is the margin path.

### 3.5 Re-rating and stress
- **18x:** base 15.9%, bear 11.6%, structural 6.7% → **multiple-compression sensitive only in the stress case.**
- **Stress:** EPS flat at $3.06, 18x → $55 → **−2.3%/yr**. FY31 −20% at 20x → $115 → 13.2%. Both at 18x → $104 → 10.8%.

### 3.6 Gate and quality (R4)
| Check | At $61.89 | At $64.3 (18x entry) |
|---|---|---|
| Owner P/E FY27 (≤ 25x) | 16.5x pass | 17.1x pass |
| PEG (≤ 2.0; growth 17.6%) | 0.94 pass | 0.97 pass |
| SBC < 15% of FCF | pass (~5–6%) | — |
| **FCF ≥ net income** | **fail** (~0.63x TTM real; ~0.75x on the FY26 build) | — |
| Balance sheet | pass (~0.4x) | — |

### 3.7 Trim and sell-most lines (D2)
Base 18.4% / 15.9% — far above the 7.88% trim line. **Trim line at ~$89 (18x) to ~$98 (20x); sell-most at ~$102 (18x) to ~$113 (20x)** [derived].

**Methods:** the IRR band and the gate say add; the cash checks say "fair"; the open contradiction review says wait. The disagreement is the same variable as before — cash conversion and the margin path.

---

## Phase 3.5 — Position plan
Size limits and tranche zones are in the Phase 5 card (below).

---

## Phase 4 — Output

### 4.1 Decision summary
| Item | Answer |
|---|---|
| Tier | 2 (weakest leg: share of attention / switching costs) |
| Owner EPS | FY26 $3.06 → FY27 $3.76 → FY31 $7.19 (18.7%) |
| Exit | 20x (dead-anchor); 18x one step lower |
| 15% entry | **$71.5 (20x) / $64.3 (18x)** — expires Jan 19 |
| Expected return at $61.89 | **18.4% / 15.9%**; bear 11.6–14.0%; structural 6.7–9.0% |
| Trim / sell-most | ~$89–98 / ~$102–113 |
| Action | **No buy until the Q1 2027 engagement report closes the contradiction review** |

### 4.2 Drivers
1. Margin path (33.5% → 37.5% vs flat): ~3 pts of IRR.
2. Revenue holding ≥ 8%: international and ads.
3. Cash conversion and buyback price: ~1/3 of EPS growth on FCF running ~63–75% of earnings.

### 4.3 Wrong each way
- **Too bullish if:** hours flat or down in the engagement report; the next price rise lifts churn; World Cup and other sports rights absorb the margin → 8–12% EPS growth at 16–18x → ~4–9%.
- **Too bearish if:** the January guide shows ≥ 11% FX-neutral growth, margin ≥ 33.5%, ads ≥ ~$4B; cash conversion recovers toward 90% → 20%+.

### 4.4 Why not now
Price is inside the band, but the premise-2 contradiction review stays open until the engagement evidence arrives. Expected wait: Jan 19 (three tripwires) and the Q1 2027 engagement report (the decisive one).

### 4.5 Reversal data
- **Constructive:** Jan 19 guide — FX-neutral ≥ 11%, margin ≥ 33.5%, ads ≥ ~$3.8–4B; Q1 2027 engagement report total hours up YoY.
- **Toward exit:** Q4 actual and Q1 guide both < 10% FX-neutral; margin guide < 33%; retention damage after a price change; hours flat or down.

### 4.6 Tripwire scorecard (R8; latest readings, no print since Oct 20)
| Tripwire | Threshold | Latest | Source | Status |
|---|---|---|---|---|
| **Contradiction: premise 2** | Credible fact against engagement logic | Bloomberg / Apptopia (Oct); UBS Dec 7: mgmt says hours +2% H1, revenue decoupled from engagement | [3P] | **Open; cause unclassified** |
| **Trend A (revenue)** | 3 decelerations ≥ 5 pts | 17.6 → 16.2 → 13.4 → 11.8%; Q4 guide 11.5% | [cf] | **Pattern met; formal reading Jan 19** |
| Trend B (disclosure) | Metric dropped | Member counts (2025); engagement report annual from 2027 | [mgmt] | Flag |
| 1. FX-neutral growth | < ~10%, 2 qtrs | Q3 11%; Q4 guide 11% | [cf] | ✅ (~1 pt headroom; EMEA 9%) |
| 2. ⚡ Engagement report | Total hours flat/down | H1 +2% [mgmt UBS] | — | Pending Q1 2027 |
| 3. 2027 ad guide | < ~40% growth (~$3.8B) | 2026 $2.7B (+80%) | [mgmt] | Pending Jan 19 |
| 4. Margin | 2027 guide < 33% | FY26 31.5% | [cf] | ✅ pending Jan 19 |
| ⚡ Retention after price rise | Mgmt cites weaker retention | Churn improved | [cf] | ✅ |
| Moat (churn after price rises) | Worse 2 periods | Improved | [cf] | ✅ |
| Watch: buybacks > 120% FCF with net debt rising | — | Q3 166% | [derived] | ⚠️ |
| Watch: real FCF / clean EPS < 0.75x | — | ~0.63x TTM | [derived, filed] | ⚠️ **below** |
| Watch (new): sports-rights cost | Undisclosed | World Cup 2030/34 won [3P] | — | Score at Jan 19 |

**Thesis premises:** (1) pricing power holds without higher churn; (2) total hours stay flat or rise and lost attention doesn't become cancellations; (3) ads reach ~$4B+ in 2027; (4) margin +~100 bp a year — content, sports and AI don't absorb it; (5) FCF funds buybacks without net new debt.

### 4.7 Checkpoints
| Date | Event | What to read |
|---|---|---|
| Dec 25 | NFL Christmas games | Execution only |
| **Jan 19, 2027** | **Q4 + 2027 guide; 10-K soon after** | Tripwires 1, 3, 4; Trend A formal; World Cup cost; FCF guide; 10-K tax, SBC and legal notes; **band expires** |
| Mar 2027 | Ad tier in 12 more countries | On time? |
| Q1 2027 | Annual engagement report | Tripwire 2 — decides the contradiction review |
| ~Apr 2027 | Q1 print | **Contradiction-review deadline** (two cycles) |

### 4.8 Open questions
1. **Margin-flat decision case** (Nov 19 proposal): at $61.89 it gives 15.4% at 20x — still above 15%. Adopting it wouldn't change today's answer, but would lower the band to ~$63.
2. **World Cup rights:** pre-register how much sports spend (as a share of content) breaks premise 4.

## Framework questions (R1)
- **F1 — Open contradiction review inside the band.** The rules produce "cheapest band reading in a year, but wait." That's as designed (evidence over price). Should an open review override a band reading this far inside the zone?
- **F2 — Cash conversion as a gate.** FCF ≥ net income fails (~0.63–0.75x) but has no consequence beyond a flag. Should a sustained conversion < 0.75x cap the exit at 18x?

## Not verified
| Item | Status | Settles when |
|---|---|---|
| Price $61.89; market cap $254.1B | [3P] Dec 11 | Any decision |
| 10-yr 4.88% | [3P] Dec 11 | Any decision |
| WBD fee tax (21%) | [est] statutory; 10-Q tax note not read | 10-K (late Jan) |
| 9M NI 12,348; Q4 guide 2,787; regional growth; ad cut; FY26 revenue/margin guide | Q3 letter, **second carry** (Q4 NI corroborated by consensus Q4 EPS) | Jan 19 |
| Net debt (~$7.1B), content obligations (~$25B) | Second carry | 10-K |
| UBS remarks | Press/transcript coverage, not Netflix's replay | — |
| World Cup rights and cost | Press reports; no Netflix confirmation seen | Netflix statement / Jan 19 |
| Disney figures | Press of the 8-K | Disney 10-K |
| SBC +73% cause; DivX settlement; state privacy suits | Not checked | 10-K notes |
| Consensus FY27 (~$3.85–4.0) | Aggregators, undated or Nov | Post-Jan 19 |

## Sources
- Netflix Q1 2026 shareholder letter (s22.q4cdn.com/959853165/files/doc_financials/2026/q1/FINAL-Q1-26-Shareholder-Letter.pdf)
- `NFLX-FCF-ex-SBC-Quarterly-Data.md` (SEC XBRL, as filed, CIK 0001065280)
- UBS conference coverage, Dec 7–9: Investing.com, Barrett Media, 24/7 Wall St, Yahoo Finance, ad-hoc-news
- Dec 11: Yahoo Finance / Motley Fool (close $61.89, World Cup rights), Nacionale (Piper Sandler downgrade), MarketBeat, 24/7 Wall St (Josh Brown)
- Benzinga (Q4 date and estimates, consensus target); MarketScreener (consensus net income)
- Disney Q4 FY26: Finviz, Advanced Television, TheWrap, TheDesk (from the 8-K Ex. 99.1)
- Project: GOOGL-Video-Valuations-Updated-Nov22-2026 (YouTube TTM ads), NFLX-Management-Score-Nov15-2026, framework docs
- 10-year: InsiderFinance (Dec 11)

*Not investment advice.*

---

## Phase 5 — Action card (refreshed Dec 14, 2026; replaces the Nov 22 card)

| Field | Entry |
|---|---|
| Name, tier, group | NFLX · Tier 2 · standalone (partial META overlap) |
| Status | **Contradiction review open since Nov 22, 2026** (premise 2) |
| Size limits | Tier 2 6–8% |
| 15% entry (expires Jan 19) | $64.3 (18x) / $71.5 (20x) |
| Expected return at $61.89 | 15.9–18.4% base; 11.6–14.0% bear |
| Trim line (7.88%) / sell-most (4.88%) | ~$89–98 / ~$102–113 |
| Moat metric | Churn after price rises: intact |
| Leading metric | Total / per-member hours: weakening (H1 +2% total) |
| Review deadline | Q1 2027 print (~Apr 2027): close the review or Layer 4 decision |
| Next checkpoint | Jan 19 print |

**How the contradiction review ends (written before the data):**
| Direction | Evidence | Result |
|---|---|---|
| Restore | Jan guide ≥ 11% FX-neutral, margin ≥ 33.5%, ads ≥ ~$3.8–4B **and** engagement report total hours up YoY, no retention damage | Review closes; tranches below apply |
| Exit review | Hours flat or down; retention damage; Trend A review finds a structural cause; tripwires 2 and 3 both fail | Layer 4 decision |
| Neither by the Q1 2027 print | Two-cycle limit | Layer 4 decision |

**Tranches after the review closes (one per print, P-A; re-derived at each print):**
| Tranche | Zone | Unlocking evidence | Earliest |
|---|---|---|---|
| 1 → ~5% | ≤ re-derived 15% entry (today $64–71) | The restore evidence | The print that closes the review |
| 2 → ~6% | ≤ bear-case 15% zone (today ~$53–59) | Written re-check + one new confirming point | One print later |
| 3 → 7–8% | Inside the band | Two quarters of FX-neutral growth ≥ 11% | One print later |

*Not investment advice.*
