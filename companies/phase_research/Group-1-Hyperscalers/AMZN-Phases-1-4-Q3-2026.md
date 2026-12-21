# AMZN — Phased Research (Phases 1–4 + 3.5), refreshed Dec 12, 2026

**Date:** Dec 12, 2026, 44 days after the Q3 2026 print (Oct 29). The next print is Q4 2026, expected Feb 3–4, 2027 [3P: Chartmill, Benzinga].
**Supersedes:** the Oct 29 version of this file **and** the numbers in `AMZN-Valuation-Audit-Q3-2026.md`. That audit stays in the project for its history, but its band ($225 / $198) expired under this run.
**Labels:** whose number: [mgmt] company · [cons] consensus or sell-side · [mine] estimate or judgment · [news]/[3P] press or aggregator. What kind: [filed] read from a named filing · [derived] calculated, inputs shown · [est] assumption.
**Price of record:** **$249.72**, the Dec 10 close [derived: prior close $257.55 × (1 − 3.04%), 3P: MarketBeat, TradingKey]. I did not get the Dec 11 close. 52-week range $196.00–$287.20 [3P]. Diluted shares 10,929M (Q3) [filed]; market cap ≈ $2.73T [derived].
**10-year Treasury:** 5.01% (Dec 8 close) [3P: InsiderFinance; Advisor Perspectives had 5.01% on Dec 4]. **Trim line = 8.01%. Sell-most line = 5.01%.**
**Read this run:** the Q3 2026 10-Q, notes 1–7 plus segment D&A and MD&A (via stocktitan's mirror of the SEC filing, read in three parts); the Q3 release; the Dec 1–4 8-K and press release on the convertible notes; re:Invent coverage; Form 4 list (Nov–Dec); 2026 proxy (summaries only); peer figures from the MSFT Dec 6 and GOOGL Nov 22 files.
**Not read:** the full 2026 proxy (only aggregator summaries; so management areas 3, 4 and 6 are provisional); the Q3 call transcript from the company (the call facts below are carried from the Oct 29 run); peers' 10-Qs (MSFT and GOOGL figures carried from their project files).
---

## Bottom line

- **No buy at this price.** At $249.72 the base case returns **11.6%** a year over 5 years at a 25x exit. That is below the 15% hurdle but above the 8.01% trim line. The **15% entry is now $215** (it was $225). The 25x/22x entry zone is **≤ $215 to start, ≤ $189 to build**. It expires at the Q4 print.
- **The entry fell $10 for three reasons. None is a business change.** (1) Tax rate 21% → 23%, the rate on the only clean 2026 quarter [derived from the filed 10-Q]: −$6. (2) A small gap from rebuilding the model from the 10-Q (D&A vintages): −$3. (3) AWS pre-depreciation margin 59% → 58.5%, from the 10-Q segment D&A: −$1. The return fell mostly because the **price rose 9.6%** since Oct 29 ($227.80 → $249.72).
- **The gate vetoes a buy today anyway.** FY27 owner P/E is 28.1x. That passes PEG (1.55) but fails the 25x gate, because owner-EPS growth (18.2%) is below the 20% that the working interpretation needs for 25–30x.
- **Multiple-compression sensitive:** at a 22x exit the base return drops to 8.8%.
- **What's new since Oct 29:**
  - The 10-Q shows OpenAI (+$100B over 8 years) and Anthropic (+>$100B over 10 years) inside the $578B backlog.
  - Amazon now carries about $290B of those two labs' securities.
  - Amazon issued a $13B convertible on Dec 1, after telling bond underwriters in July it was done borrowing for 2026 [3P].
  - The 10-Q also shows an ~$80B supplier-financing facility starting in 2027, and a new FTC suit over the ad auction.
  - OpenAI committed to 2 GW of Trainium from 2027, and AWS's chip business passed a $25B run rate [mgmt via 3P].

## What changed since Oct 29

| Item | Oct 29 (audit) | Now | Cause |
|---|---|---|---|
| Price | $227.80 | $249.72 | price |
| 10-yr Treasury | ~5.0% (not stated) | 5.01% | rates |
| Tax rate | 21% | 23% | estimate correction: Q3 is the only 2026 quarter without large investment marks, and its rate was 6,180 / 26,869 = 23.0% [derived, filed] |
| AWS pre-D&A margin | 59% (MS + release) | 58.5% | new info: Q3 AWS OI 17,773 + AWS D&A 9,230 − derivative gain 91 = 26,912 ÷ 45,984 [filed 10-Q, derived] |
| Q3 energy derivative | unknown | +$91M gain, inside AWS | new info [filed] |
| Model rebuild | `amzn_model_v2.py` | rebuilt from the 10-Q (`model.py`) | method: with the audit's own inputs the rebuild gives $222, not $225 |
| Base FY31 owner EPS | $18.08 | $17.31 | the three items above |
| 15% entry (25x) | $225 | **$215** | −$6 tax, −$3 rebuild, −$1 AWS margin |
| Base IRR at the price of record | 14.7% (at $227.80) | **11.6%** (at $249.72) | mostly price; it would be 13.7% at $227.80 |

**R9 note:** this is the second method correction in a row on AMZN. The Oct 29 audit fixed depreciation; this run changes tax and rebuilds the model. Under R9 no band could be published until the model was rebuilt from the filings. This run is that rebuild: segment D&A, tax, debt and commitments were all read from the Q3 10-Q. So the band is published; the tax choice stays open (Framework question F1).

---

## Phase 1 — Business (no price)

### 1.1 Key-debate register (bear sources first)
**Bear sources:**
- Rebound Capital deep dive: GPU economic life of 2–3 years, not 5–6, and the question of whether the labs can pay [3P].
- 24/7 Wall St and Fortune: hyperscaler debt, weaker order books on Amazon's July bonds [3P].
- WSJ (Dec 3): OpenAI is trailing its internal revenue targets [3P, carried from the MSFT Dec 6 file].
- Rothschild Redburn downgrade to neutral, $250 target [3P, undated in the source].

| # | Debate | Tag | Evidence that settles it, and when | Thesis-breaking? |
|---|---|---|---|---|
| D1 | **Does capex turn into AWS growth at ~37%+ margin through 2028?** Q3: AWS +39%, OI margin 38.6% [filed]. Capex is 9M $172.2B and FY26 ~$220B, with 2027 "meaningful increase" [filed MD&A]. | Resolvable | Q4 print (Feb 3–4, 2027): the 2027 capex number vs AWS growth and backlog. Q1–Q2 2027: whether AWS is >40% as guided. | No. It moves returns from ~14% to ~5% (base vs AWS-slows) |
| D2 | **AI-lab counterparties.** Backlog now includes OpenAI +$100B over 8 years and Anthropic +>$100B over 10 years [filed]. Amazon holds Anthropic notes at $146.2B fair value plus preferred at $92.5B, and OpenAI preferred at $50.0B [filed]. That is ~$289B, about 11% of market cap. OpenAI is reported trailing its revenue targets with its round stalled [3P]. | Unresolvable within ~4 quarters. Partial reads: OpenAI round close or IPO filing; Anthropic funding; backlog direction each quarter | — | **Not thesis-breaking as I read the Nov 21 rule:** retail, ads and the non-lab AWS book survive a lab failure. Returns fall to ~2% (stress row). **Framework question F2 below** |
| D3 | **Agentic shopping routes demand around Amazon's ad auction.** Ads Q3 +12% reported; Q2+Q3 smoothed ~18% [carried, derived from filed]. Q4 guided "high teens" [mgmt]. A new FTC suit (Aug 2026) targets reserve prices in sponsored-ad auctions [filed]. | Resolvable | Q4 ads growth vs high teens; first FTC rulings | No. About 1 pt of IRR (ads-slower row) |
| D4 | **Debt-funded build.** Long-term debt is $173.1B (YE25 $65.6B) [filed]. Add $13B of converts (Dec 4) [filed 8-K], an ~$80B supplier-financing facility (Q1 2027–Q3 2028) [filed], and $164.9B of leases not yet commenced [filed]. | Resolvable | 2027 capex guide; FCF turning positive (model: FY29) | No. It works through D1 |

### 1.2 Why it is priced here [mine; price already seen, since this is a refresh]
The market isn't worried about Q3. It's worried about **2027 capex funded with debt, and who is on the other side of the backlog**. Amazon is now the biggest borrower among the hyperscalers. Its largest new commitments come from two labs it also funds and owns, and one of them (OpenAI) is reported to be missing its targets. FCF is negative through 2028 in every reasonable path. On top of that sit a broad AI-stock sell-off in December and a 10-year above 5%.

### 1.3 Business and profit mix (Q3 2026) [filed]
| Segment | Revenue | YoY | Op income | Margin | Share of OI | D&A |
|---|---|---|---|---|---|---|
| North America | $112.9B | +6% | $8.7B | 7.7% | 31% | $4.6B |
| International | $43.1B | +5% (+8% ex-FX) | $1.6B | 3.7% | 6% | $1.3B |
| AWS | $46.0B | +39% | $17.8B | 38.6% | 63% | $9.2B |
| Total | $201.9B | +12% | $28.1B | 13.9% | | $15.1B |

- Ads (~$80B run rate) is most of retail's profit, and retail ex-ads is roughly break-even [mine, carried].
- The 10-Q says AWS growth was "partly offset by pricing changes tied to long-term contracts" [filed MD&A]. The big multi-year deals come at lower unit prices. Watch the AWS margin against this.
- Custom silicon (Trainium, Graviton, Nitro) passed a $25B run rate in Q2 and grew >100% in Q3 [mgmt via 3P]. 80% of Bedrock tokens run on Trainium [mgmt via 3P]. OpenAI committed to 2 GW of Trainium from 2027 [mgmt via 3P].

### 1.4 Moat and direction
- **Sources:** AWS scale, supply chain and custom silicon; Prime and the logistics network; the third-party marketplace; the ad auction attached to purchase intent.
- **Moat metric (named): AWS share of big-3 incremental cloud revenue.** It went 35.1% → 33.1%, Q3-25 to Q3-26 [derived, carried from the MSFT Dec 6 file; peers not rechecked]. Google Cloud took share (24.4% → 39.5%, growing +103% [3P]), while AWS growth accelerated.
- **Direction: stable to slightly worse vs Google, better in absolute terms.** One comparison point only, so the moat-direction rule (two periods) isn't triggered.

### 1.5 Tier
| Leg | Reading |
|---|---|
| Pricing power | Yes: Prime, 3P fees, AWS reserved capacity. One caution: long-term deals are priced lower [filed MD&A] |
| Network effects / switching costs | Strengthening: backlog $578B, 6.1-year weighted life [filed] |
| 10+ yr visibility | Yes for retail, ads and AWS as a category. The AI-lab share is the weak spot |
| Capital allocation | **Weakest.** The historical record is excellent (AWS, logistics). The current bet is unproven, debt-funded and circular (investee-customers) |

**Tier 1, retained**, with capital allocation named as the weakest leg. Note: the management score below puts capital allocation at 3 of 5. Tier 1 requires proven capital allocation, so this sits uneasily. I keep the tier the same and raise it as framework question F3, rather than changing it myself (R1).

### 1.6 Management score (M1–M6)
| Area | Score | Reason and evidence |
|---|---|---|
| Say-do | 4 | Q3 OI $28.1B beat the $22.5–26.5B guide [filed]. AWS reacceleration as promised (39%). Against: capex raised $200B → $220B in-year [mgmt]; told underwriters in July no more 2026 borrowing, then sold $13B of converts on Dec 1 [3P + filed 8-K] |
| Capital allocation | 3 | Strong history. Today: ~$304B/yr capex run rate funded with debt; ~$289B in investee-customers' securities, with gains mostly marks (Anthropic +$62.9B upward adjustment in 9M [filed]); no buybacks. Incremental pre-tax return on TTM capex ~13% (§2.6) |
| Incentives | 4 (provisional) | Long-dated, time-vested RSUs; CEO salary $365K; no annual bonus or revenue/EBITDA metrics [3P summaries of the filed proxy]. Tied to the share price, but no per-share or ROIC metric. Proxy not read in full |
| Skin in the game | 3 (provisional) | Jassy holds ~$242M of unvested RSUs [3P on proxy]. Routine 10b5-1 sales on Nov 24 by Jassy, Garman, Olsavsky, Herrington and Zapolsky [filed Form 4 list]. No buying. Bezos's stake not rechecked |
| Candor under stress | 3.5 | Discloses backlog, chip run rate and derivative marks. Doesn't give the AI-lab share of backlog. The debt guidance was contradicted within five months |
| Governance | 4 (provisional) | Single share class; lead independent director; annual say-on-pay [3P on proxy] |
| Tenure and depth | 4.5 | Jassy at Amazon since 1997 and CEO since 2021; Garman a long-time AWS leader; deep bench |

- **Average of the fully scored areas** (1, 2, 5, 7): **3.75**. With the provisional areas included: 3.71.
- **Execution-weighted** (capital allocation, incentives and governance doubled): **3.70**.
- **Execution dependence: high.** The return depends on 2027–28 capex decisions not yet made, and on lab counterparties.
- **What would raise the score:** a 2027 capex number tied to backlog conversion; disclosure of the AI-lab share of backlog; FCF turning positive on schedule.

### 1.7 Structural impairment in 10 years
1. AI labs can't fund their commitments and compute commoditizes, stranding capacity (D2).
2. GPUs/accelerators turn out to have a 2–3 year economic life, so depreciation runs ahead of revenue [3P bear].
3. Agentic shopping moves purchase intent off Amazon's storefront and auction (D3).
4. FTC remedies on the ad auction or fees.

### 1.8 Classification, liquidity
- **GICS:** Consumer Discretionary / Broadline Retail. **Correlation group:** AI-capex megacaps (with META and MSFT).
- **Liquidity:** ~46M shares a day × ~$250 ≈ $11.6B a day [3P volume, derived]. Passes.
- Trainium4 targets were raised to 10x FP4 compute and 5x memory bandwidth vs Trainium3, for H2 2027 [mgmt via 3P].

### 1.9 Questions for the next session
1. Q4 10-K (Feb): the AI-lab share of backlog; supplier-financing draws; server useful life.
2. Read the full proxy (Apr 2027) to settle areas 3, 4 and 6.
3. Does the 2027 capex guide come with a backlog step-up, or without one?

---

## Phase 2 — Earnings reconstruction

### 2.1 Tie-outs and bridge (Q3 2026) [filed unless noted]
- **Q3 owner EPS:** OI 28,076 + interest income 1,187 − interest expense 1,691 = 27,572 clean pre-tax. Other income (−703) is excluded as non-operating marks. × (1 − 23%) ÷ 10,929M = **$1.94** [derived]. At 21% it would be $1.99.
- **Tax:** Q3 provision 6,180 on pre-tax 26,869 = 23.0% [derived]. The 9M provision of $33.9B includes $15.2B of discrete expense, mainly from Anthropic adjustments [filed]. Q3 is the only clean read. FY25 was 19.6% [carried].
- **SBC:** Q3 $5,406M; 9M $15,476M [filed]. It is already expensed in OI, so there is no add-back and no double count.
- **D&A:** segment D&A Q3 $15,142M; 9M $41,845M; AWS 9M $24,583M [filed]. Model FY26 PP&E D&A is $59.9B vs 9M actual plus a Q4 estimate of ~$58B [derived]. That's ~3% high, a conservative error.
- **Capex:** purchases of property and equipment were Q3 $77,259M and 9M $175,670M. Proceeds and incentives: 9M $3,482M. Net 9M = $172.2B [filed]. For the ~$220B guide, Q4 ≈ $48B [derived].
- **Cash:** cash and equivalents $55.8B + marketable securities $58.4B = $114.2B [filed]. Long-term debt is $173.1B carrying, $180.9B face [filed]. **Net debt ≈ $59–67B** [derived]. The $13B convert came after quarter-end.
- **FY26 clean OI:** 9M 79,389 − derivative gains (Q1 50, Q2 551, Q3 91) − Q2 tariff refund 640 + Q4 guide midpoint 31,000 = **$109.0B** [derived; Q1/Q2 one-offs carried from the Oct Phase 2, not rechecked].

### 2.2 Base year
FY26 is the base, and it is not depressed. If anything it is flattered: ~$160B of growth capex is spent but not yet depreciated. FY27 is the first forecast year. Growth is quoted FY27→31.

### 2.3 Forecast (base) [derived from `model.py`; inputs [est] unless labelled]
- **AWS growth:** 36 / 36 / 25 / 20 / 17%. That is 90% of management's ">40% in 2027 and 2028", per the multi-year-target rule.
- **Ads growth:** 17 / 15 / 13 / 12 / 11%.
- **Retail growth:** 9 → 7%.
- **Capex:** $304 / 304 / 290 / 275 / 260B. FY27 is set at the Q3 run rate (75.9 × 4).
- **Margins:** AWS pre-D&A 58.5%; ads 50%; retail is the calibrated residual (6.4% FY26, +0.4 pt a year).
- **Tax** 23%. **Net interest:** −$2B, plus 5% on new borrowing while FCF is negative.
- **Shares:** +0.8% a year, plus 0.3% for Globalstar in FY27.

| | FY26 | FY27 | FY28 | FY29 | FY30 | FY31 |
|---|---|---|---|---|---|---|
| Revenue ($B) | 828 | 956 | 1,109 | 1,259 | 1,410 | 1,563 |
| PP&E D&A | 59.9 | 88.1 | 122.1 | 156.2 | 181.0 | 199.0 |
| Operating income | 109.0 | 129.5 | 158.3 | 184.6 | 221.0 | 265.8 |
| Op margin | 13.2% | 13.6% | 14.3% | 14.7% | 15.7% | 17.0% |
| **Owner EPS** | **7.61** | **8.87** | **10.46** | **12.03** | **14.41** | **17.31** |
| FCF (approx.) | −55 | −96 | −42 | +26 | +95 | +164 |
| Diluted shares (B) | 10.95 | 11.07 | 11.16 | 11.25 | 11.34 | 11.43 |

- **Owner-EPS CAGR:** FY27→31 **18.2%**; FY26→31 17.9%.
- FY26 FCF of −$55B is ~$13B worse than the reported TTM (−$42.4B). My OCF proxy (after-tax OI + D&A + SBC) misses working capital and the non-PP&E D&A that funds content [derived]. FCF here is a direction check, not an input to EPS.

### 2.4 Consensus and revisions
- **FY27 EPS:** $10.47 (52 analysts, late Sep) [3P: 24/7 Wall St]; $10.58 (Oct/Nov) [3P: CoinCentral]. That's GAAP-style: it includes tax at the street's ~19–21% and some investment income.
- **FY26:** $13.08 (66 analysts, Nov 15) [3P: Chartmill]. It includes Anthropic marks, so it's not comparable.
- **Q4 2026 EPS:** $2.41–2.45 [3P].
- **Revision direction:** FY27 roughly flat to slightly up ($10.43 pre-print → $10.47 → $10.58). Not a cut chain.
- **Gap to mine:** my FY27 $8.87 is ~16% below consensus. About 5 points is tax (23% vs ~19%). The rest is depreciation from the $304B capex run rate, which the street mostly has near $280B, and no investment income.

### 2.5 Financing and dilution [filed unless noted]
- **Senior notes $162.5B.** Floating pieces: $2.8B USD notes, €1.8B, $0.75B, and a $17.5B term loan (SOFR + 0.625–0.875%, due Sep 2029). Commercial paper: $30B program, $0 drawn.
- **New revolvers:** $5B (364-day) and $15B (to Oct 2031), replacing $20B.
- **Dec 4:** $13.0B 0.75% convertible notes due 2030. Conversion ≈ $341 (30% premium over $262.48), with capped calls costing $1.385B [filed 8-K]. Dilution at the base FY31 value (~$433) is under 0.1% after the capped call [derived]. Not modelled.
- **Supplier-financing loan facility:** up to ~$80B, Q1 2027–Q3 2028. Not drawn yet.
- **Commitments:** property and equipment $159.6B; leases not yet commenced $164.9B; unconditional purchases $94.8B; standby letters of credit $21.6B.
- **Customer financing:** Anthropic facility up to $20B, with $15B undrawn.
- **Globalstar:** $90 cash or 0.3210 AMZN shares per share, cash capped at 40%. Closes in 2027.
- **Shares:** +0.8% a year; no buybacks.
- **Hedged vs floating:** ~$22B floating of ~$181B face (≈12%) [derived]. At +100bp, interest rises ≈ $0.2B; immaterial.

### 2.6 Peer forensic check (MSFT, GOOGL) — peer figures carried from their project files, not rechecked
| Q3 2026 | AMZN | GOOGL | MSFT (Q1 FY27) |
|---|---|---|---|
| Cloud growth | AWS +39% [filed] | Google Cloud +103% [3P] | Azure +48% [filed, MSFT file] |
| Cloud margin | AWS 38.6% (infra only) | 36.2% incl. TPU hardware and Workspace | Azure n/d; Agents & Infra 52.8% |
| Share of big-3 incremental cloud revenue | 33.1% (35.1% a year ago) | 39.5% | 27.4% |
| Diluted shares YoY | +0.8% | +1.4% | −0.3% |
| FCF (TTM) | −$42.4B | negative (Q3) | +$18.6B (Q1) |

1. **Definitions:** AWS is infrastructure only. Google Cloud includes Workspace and TPU hardware. Microsoft gives Azure revenue but not its margin. So AWS's margin is the cleanest of the three, and it isn't flattered.
2. **Ratio outlier:** none needing an anomaly check.
3. **Peer commentary:** Google's +103% on its own chips and models is the competitive fact against AWS. Microsoft's OpenAI exposure (≈11% of revenue) and OpenAI's reported stall hit the same counterparty that committed $100B to AWS.
4. **Management metric → return:** backlog becomes income slowly. TTM OI rose ~$28B (≈$76B → ≈$104B) on TTM capex of ≈$211B. That's **≈13% pre-tax, ≈10% after tax incremental** [derived; 2025 quarterly OI from the public record, not rechecked], below Alphabet's ≈17% after tax. Most 2026 capex isn't productive yet, so this understates the run-rate return, but it is the measured number today.
5. **Bomb checklist:**
   - Investee-customer circularity: Amazon funds OpenAI and Anthropic, and both sign multi-year AWS commitments → **flag**.
   - Off-balance-sheet: leases not commenced $164.9B and the supplier-financing facility → **flag**.
   - Revenue recognition: long-term contracts priced lower → **watch**.
   - Share count trend: fine.
   - Receivables vs revenue: not read this run.

---

## Phase 3 — Valuation

### 3.1 Where it trades
- **Owner P/E:** FY26 32.8x; **FY27 28.1x** [derived].
- **GAAP P/E** (TTM, incl. marks): ~20x [3P].
- **FCF yield:** negative, so the spread cross-check is not applicable.

### 3.2 Exit multiple
The 10-year median owner multiple is well above 25x (every year 2021–25 was above 25x on GAAP [carried, Argus/CFRA]). The current owner multiple at the research date is 32.8x on FY26. **Exit = 25x.** The dead-anchor cap isn't triggered:
- AWS accelerated four quarters running.
- Consolidated Q3 deceleration is the Prime Day shift [filed].
- Ads (Q3 +12%) is one line, not a ≥20%-of-profit segment decelerating three quarters running.

**Where conservatism sits: in growth only** (the 90% AWS haircut). The 25x is a rule.

### 3.3 IRR band at $249.72 (5 years, no dividend, exit on FY31 owner EPS)
| Case (correlated drivers) | FY31 EPS | 20x | 22x | **25x** | 15% entry (25x) |
|---|---|---|---|---|---|
| MS path (AWS 47/42/27/21/18; capex $355–365B) | 19.49 | 9.3% | 11.4% | 14.3% | $242 |
| AWS leverage (+1 pt margin a year) | 19.26 | 9.0% | 11.1% | 14.0% | $239 |
| Capex at street (~$280B) | 17.86 | 7.4% | 9.5% | 12.3% | $222 |
| **Base** | **17.31** | 6.8% | 8.8% | **11.6%** | **$215** |
| Base, tax 21% | 17.78 | 7.3% | 9.4% | 12.2% | $221 |
| Ads slower | 16.65 | 5.9% | 8.0% | 10.8% | $207 |
| AWS slows from 2028 | 12.98 | 0.8% | 2.7% | 5.4% | $161 |
| AI-lab stress | 11.03 | −2.4% | −0.6% | 2.0% | $137 |

- **Weighted 25/50/25** (AWS-slows / base / MS path): **10.7% at 25x** (entry $208); 7.9% at 22x (entry $183).
- **Decomposition (base):** owner-EPS growth 17.9% a year (FY26→31); multiple 32.8x → 25x is −5.3% a year; no dividend. Net 11.6%.

### 3.4 Sensitivity (FY27 base $8.87 × owner CAGR FY27→31)
| Exit \ CAGR | 10% | 14% | 18% | 22% |
|---|---|---|---|---|
| 20x | 0.8% / $129 | 3.7% / $149 | 6.6% / $171 | 9.5% / $195 |
| 22x | 2.7% / $142 | 5.7% / $164 | 8.7% / $188 | 11.6% / $215 |
| 25x | 5.4% / $161 | 8.4% / $186 | 11.5% / $214 | 14.5% / $244 |

(IRR at $249.72 / 15% entry price.)

### 3.5 Reverse DCF, re-rating, stress
- **Reverse DCF:** 15% at 25x needs FY31 owner EPS of $20.09, a **21.4% CAGR** from FY26. The base is 17.9%. The price assumes something close to the MS path.
- **Re-rating test:** 25x → 22x takes the base from 11.6% to 8.8%. **Multiple-compression sensitive** (below ~10%).
- **Stress cases:**

| Case | Year-5 value | 5-yr return |
|---|---|---|
| EPS flat at FY27, 22x | $195 | −4.8% |
| FY31 EPS −20%, 25x | $346 | 6.8% |
| Both (FY31 −20%, 22x) | $305 | 4.1% |

### 3.6 Gate, cross-checks, quality (rules checked at today's price and at the entry price, R4)
| Check | At $249.72 | At $215 entry |
|---|---|---|
| Owner P/E FY27 (gate ≤25x; 25–30x only if growth ≥20%) | 28.1x, growth 18.2% → **fail (veto)** | 24.2x → pass |
| PEG (≤2.0) | 1.55 pass | 1.33 pass |
| 30x absolute cap | pass on FY27; FY26 32.8x fails | pass |
| Spread | n/a (FCF negative) | n/a |
| SBC < 15% of FCF | n/a (FCF negative) | — |
| FCF ≥ net income | fail through FY28 | — |
| Organic growth | pass | — |
| Price-gouging screen | pass | — |
| Balance sheet ≤2–3x net debt/EBITDA | ~0.3x [derived: ~$63B ÷ ~$170B EBITDA] | — |

**Methods agree:** both the IRR band and the gate say wait.

### 3.7 Trim and sell-most lines
- Base expected return of 11.6% is above the trim line (8.01%).
- The trim line is reached at **~$294**; the sell-most line at **~$339** [derived: 25 × 17.31 ÷ 1.0801⁵ and ÷ 1.0501⁵].

---

## Phase 3.5 — Position plan

| Cap | Level |
|---|---|
| Tier 1 | 10–12% |
| Unresolvable debate D2 | Treated as not thesis-breaking → no half-tier cap (F2) |

| Tranche | Size | Price zone | Unlocking evidence (pre-registered) | Earliest |
|---|---|---|---|---|
| A1 | ~1% | ≤ $215 | Q4 print: AWS ≥36% growth **and** a 2027 capex guide accompanied by backlog ≥$650B | Q4 print (Feb 3–4, 2027) + 48h |
| A2 | ~1% | ≤ $189 | Q1 2027: AWS ≥40% (management's guide) with AWS margin ≥36%; no adverse AI-lab funding event | Q1 2027 print |

- The plan lapses at the Q4 print unless reconfirmed.
- A lower price alone never unlocks a tranche.

---

## Phase 4 — Output

### 4.1 Decision summary
| Item | Answer |
|---|---|
| Tier | 1 (weakest leg: capital allocation) |
| Owner EPS | FY26 $7.61 → FY27 $8.87 → FY31 $17.31 (CAGR FY27→31 18.2%) |
| Exit multiple | 25x |
| 15% entry | **$215** (22x: $189); weighted $208 |
| Expected return at $249.72 | **11.6% base**; 10.7% weighted; 2–5% in the downside cases |
| Trim / sell-most lines | 8.01% (~$294) / 5.01% (~$339) |
| Verdict | **No buy** (above the entry; gate veto) |

### 4.2 What drives the answer
1. **AWS growth in 2028–29.** Base vs AWS-slows is ~6 points of IRR.
2. **Exit multiple.** 25x vs 22x is ~3 points.
3. **Tax rate.** 21% vs 23% is ~0.6 points, or $6 of entry.
4. **AI-lab health** is the tail: ~10 points.

### 4.3 Wrong each way
- **Too cautious if:** AWS prints >40% in 2027 with margin ≥38%; backlog keeps rising ~$80B a quarter with the lab share falling; Q4 ads land at high teens; 2027 capex comes in under ~$300B.
- **Too constructive if:** AWS incremental revenue per quarter stalls while capex rises (Q3 +$3.75B QoQ); OpenAI fails to close a round or cuts commitments; the supplier-financing facility is drawn heavily; FCF is still negative in 2029.

### 4.4 Why not now
- **Upside to the base value:** 11.6% a year.
- **Downside to the start of the zone:** −14% (to $215).
- **Expected wait:** at least to the Q4 print.
- **The answer flips to buy at:** ≤ $215 with the A1 evidence.

### 4.5 Reversal data
- **Toward buy:** Q4 2026 shows AWS ≥40% and the 2027 capex guide comes with a backlog step-up to ≥$650B.
- **Toward a lower value:** the 2027 capex guide is >$320B with backlog growth under 20% YoY, or OpenAI cuts its AWS commitment.

### 4.6 Tripwire scorecard (Layer 4: two quarters unless ⚡). Readings are Q3 2026; no new print since
| # | Tripwire | Threshold | Latest | Status |
|---|---|---|---|---|
| A1 | AWS growth | <25% for 2 quarters while capex rises (migration doc: <20%) | 39% | ✅ |
| A2 | AWS op margin ex-derivatives | <30%, 2 quarters | 38.5% [derived, filed] | ✅ |
| A3 | ⚡ Backlog | Declines QoQ, or an AI-lab commitment is cut | $496B → $578B | ✅ |
| A4 | ⚡ AI-lab funding | Down round, pulled IPO, or impairment | OpenAI reported behind targets, round stalled [3P]; no down round or impairment | ⚠️ watch |
| A5 | ⚡ Capital allocation | New AI-lab equity >$25B, or 2027 capex >$260B with backlog growth <20% | Capex run rate ~$304B; backlog >100% YoY; Anthropic facility $15B undrawn | ✅ (closest) |
| A6 | Ads growth (Prime Day-adjusted) | <15%, 2 quarters | Q3 smoothed ~18%; Q4 guide high teens | ⚠️ Q4 decides |
| A7 | NA TTM op margin | <6.0%, 2 quarters | ~8% [carried] | ✅ |
| A8 | ⚡ FTC | Structural or ads/fee remedy | Two matters: the 2023 antitrust case (trial date carried as Mar 29, 2027, not rechecked) and the new Aug 2026 ad-auction suit (no trial date) [filed] | — |
| M5 | Dilution | >1.5% a year | +0.8% | ✅ |
| M6 | AWS incremental revenue QoQ | ≥$4B base, <$3B alarm | +$3.75B | ⚠️ between |
| T-A | Trend A (≥20% profit segment decelerates 3 quarters, ≥5 pts) | — | AWS accelerating; NA affected by the Prime Day shift | ✅ |
| T-B | Trend B (disclosure cut) | — | Backlog and chip run rate still given | ✅ |
| Moat | AWS share of big-3 incremental cloud revenue | Worse 2 periods → no buying | 35.1% → 33.1% (1 period) | ⚠️ |

**Thesis premises (contradiction tripwire):**
1. Capacity sells out as fast as it is installed, so capex converts into AWS revenue within ~12–18 months.
2. AWS keeps ≥35% operating margin while long-term deals are priced lower.
3. The AI labs pay their commitments in full.
4. Ads grow mid-teens or better because buyers still start product searches on Amazon.

### 4.7 Checkpoints
| When | Event | What passes / flags |
|---|---|---|
| Rolling | OpenAI round close or IPO filing; Anthropic funding | A4 |
| **Feb 3–4, 2027** | **Q4 2026 + 2027 capex guide; 10-K** | AWS ≥36%; ads high teens (A6 second read); capex vs backlog (A5); AI-lab share of backlog; **band expires** |
| Mar 29, 2027 (carried) | FTC antitrust trial | A8 |
| Apr 2027 | Proxy | Settle areas 3, 4, 6 |
| ~Late Apr 2027 | Q1 2027 | First test of AWS ">40% in 2027" |

### 4.8 Open framework questions
1. **F1 — tax rate:** 23% (the only clean 2026 quarter) or 21% (MS and the FY25-based view). It moves the entry $215 ↔ $221.
2. **F2 — D2 tagging:** is an AI-lab failure thesis-breaking (half-tier cap, ~5–6%) or return-lowering only (no cap, my reading)?
3. **F3 — Tier 1 with a capital-allocation score of 3:** keep Tier 1 (my default) or move to Tier 2 (cap 6–8%)?

---

## Framework questions (rules applied as written above; R1)
- **F1:** what is the tax convention when only one quarter of the year is free of discrete items?
- **F2:** does the Nov 21 half-tier cap cover a counterparty failure that strands part of a segment's capacity but leaves the company intact?
- **F3:** should a capital-allocation score of ≤3 bar Tier 1 automatically, or only feed the tier call?

## Not verified / still derived
| Item | Status | Settles when |
|---|---|---|
| Price $249.72 | Derived from Dec 9 close × Dec 10 move [3P]; Dec 11 close not obtained | Recheck at any decision |
| 10-yr 5.01% | [3P], Dec 8 | Recheck at decision |
| 10-Q figures | Read through stocktitan's mirror of the SEC filing, in extracted parts, not line by line | Read the 10-K at sec.gov in Feb |
| Q1/Q2 one-offs ($50M, $551M, $640M) | Carried from the Oct Phase 2: **second carry** — they move FY26 OI by ~1% | 10-K |
| 2025 quarterly OI for the incremental return | Public record, not rechecked | 10-K |
| Call statements (AWS >40% in 2027–28, "meaningfully more" capex) | Carried from the Oct 29 run; the 10-Q MD&A confirms "meaningful increase" | Q4 call |
| Proxy areas 3, 4, 6 | Provisional, from aggregator summaries | Full proxy read |
| Peer figures (Google Cloud +103%, share of incremental, Azure) | Carried from the MSFT and GOOGL files | Peers' next prints |
| AI-lab backlog share | Not disclosed in the 10-Q extract | 10-K |
| July "no more 2026 borrowing" statement | [3P] (The Next Web, Barchart) | — |
| re:Invent facts (Trainium run rate, OpenAI 2 GW, Trainium4 targets) | Company blog via press [3P] | Q4 call |
| Model D&A | ~3% above FY26 actual run rate (conservative) | 10-K |

## Sources
- Amazon Q3 2026 10-Q (filed Oct 29, 2026), via stocktitan.net's mirror of the SEC filing
- Amazon Q3 2026 earnings release (ir.aboutamazon.com; SEC 8-K Ex. 99.1)
- Amazon 8-K, Dec 4, 2026, and Ex. 99.2 (convertible notes pricing), sec.gov; Amazon press release, Dec 1, 2026
- Amazon 2026 proxy statement (DEF 14A, filed Apr 9, 2026), aggregator summaries (Boardroom Alpha, TechSpot)
- Form 4 filings Nov 24 – Dec 3, 2026 (stocktitan list)
- re:Invent 2026 coverage: aboutamazon.com, Constellation Research, FourWeekMBA, ITdaily, inside.com.tw
- Price: MarketBeat / The Cerbat Gem (Dec 10), Gotrade (Dec 8), TradingKey; 10-year: InsiderFinance (Dec 8), Advisor Perspectives (Dec 4)
- Consensus: Chartmill, Benzinga, 24/7 Wall St, CoinCentral
- Bear sources: Rebound Capital, Fortune (Jul 8), The Next Web, Barchart, TIKR (Dec 3)
- Peers: MSFT-Phases-1-4-Dec6-2026.md and GOOGL-Phases-1-4-Nov22-2026.md (this project)
- Model: `model.py` (Dec 12, 2026; rebuilt three-pool model with depreciation vintages)

*Not investment advice.*
