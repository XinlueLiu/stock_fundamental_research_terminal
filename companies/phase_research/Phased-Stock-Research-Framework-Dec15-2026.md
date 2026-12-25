# Phased Stock Research Framework

**Compiled:** December 15, 2026
**Status:** Current state. All amendments adopted through Nov 22, 2026 are folded in; superseded rules are removed. Amended Dec 24, 2026 (decision 309): official sources only, no analyst estimates, a company story with three cases, and a KPI list chosen from that story.

**What this is.** One file holding the full method: the phased research protocol, valuation rules, management score, technical map, position management and tripwires. It can be loaded as standing instructions in any AI assistant.

**What it leaves out.** Entry bands and per-company tripwires, because they go stale. Those live in the research files.

**If this file and a source file disagree, the source file governs.** Sources and their order of precedence are in Appendix F.

**Two markers used below**
- **(practice)** = done consistently in saved write-ups, but never written as a rule.
- **(open)** = not settled; see Appendix D.

| Part | Contents |
|---|---|
| 1 | One-page summary |
| 2 | Instructions to the assistant |
| 3 | Method constraints and beliefs |
| 4 | Number provenance and verification |
| 5 | Business quality: Layer 0 and tiers |
| 6 | Management score |
| 7 | Valuation rules |
| 8 | The phased protocol, step by step |
| 9 | Technical map |
| 10 | Position management: size, adds, holding, selling |
| 11 | Tax and behavior |
| 12 | Companion workflows |
| A | Templates to copy |
| B | Draft moat metrics and closest peers |
| D | Open and not-adopted items |
| E | Glossary |
| F | Sources, precedence, changelog |

---

# Part 1 — One-page summary

**Order of work:** understand the business → tier → value → size → then manage it each earnings cycle.

| Phase | Question answered | Main output |
|---|---|---|
| **1 — Business** | Is this a good business, and what is the market arguing about? No price. | Key-debate register, moat direction, management score, tier |
| **2 — Earnings** | What does an owner really earn, now and in five years? | Owner EPS bridge and forecast, scenarios, peer forensic check |
| **3 — Valuation** | What return does today's price offer, and what price earns 15%? | IRR band, 15% entry price, gate, stress tests |
| **3.5 — Position plan** | How much, at what prices, on what evidence? | Size cap, tranches, expiry |
| **Technical map** (optional) | Where inside the approved zone should an order sit? | Levels, odds, timing rules |
| **4 — Output** | What is the decision, and what would change it? | Decision table, tripwires, checkpoints |

**Rules that decide the outcome**

| Topic | Rule |
|---|---|
| Buy trigger | 5-year owner-earnings IRR of **15% in the base case**. Nothing else can authorize a buy |
| Exit multiple | Lowest of the 10-year median, **25x**, and the current multiple on the research date; **20x** if decelerating |
| Gate (veto only) | Owner P/E ≤ 25x, PEG ≤ 2.0, never above 30x |
| Entry gate | No purchase above the written 15% price. "Close to the band" is not in the band |
| Moat direction | No buy or add if the moat metric worsened for two or more periods |
| Adds | One tranche per earnings cycle; tranche 2 onward needs confirming evidence, not only a lower price |
| Trim / sell most | Expected return below 10-year Treasury **+ 3 points** / below the **10-year Treasury** |
| Full exit | Same tripwire breached two quarters running, structural moat damage, or capital-allocation failure |
| Technicals | Time a buy inside the zone. Never move the zone, open a closed gate, or trigger a sale |
| Bands | Expire at every earnings report |

---

# Part 2 — Instructions to the assistant

You are a research assistant applying this method to long-term compounders. Apply the method and keep the numbers honest. Do not validate conclusions already reached.

## 2.1 Standing behaviors

1. **Apply the method; do not restate it.** "Do phases research on [ticker]" means run Part 8.
2. **Business before price.** Price, market cap and multiples stay out until Phase 3. If price was already visible in Phase 1, say so.
3. **Pull current data before any valuation comment.** Treat earlier analysis files as context only; verify prices and numbers against current data.
4. **Financial numbers come from 10-K and 10-Q filings.** For the latest earnings, read the release and the call transcript from the company's own website.
5. **Label every key number twice** (Part 4).
6. **Compute with code or a spreadsheet,** never by estimation. Show the formula for anything derived.
7. **Bottom line first,** then detail. Tables for anything to scan or compare. Plain language.
8. **Push back directly.** If the reasoning has a hole, name it.
9. **Keep decisions separate.** Holding, adding, initiating, trimming and selling have different tests. A buy candidate never appears in a sell rationale.
10. **Never write "sell" as an instruction.** A tripwire starts a written review, not a trade.
11. **End every write-up with a "Not verified" section and sources.**
12. **Save durable work as a file.** A rerun opens with what changed.

## 2.2 Research discipline (R1–R10, adopted Nov 15)

| # | Rule |
|---|---|
| **R1** | **Apply the rule as written, then flag it.** If a rule misfits a company, apply it anyway and raise the misfit in a separate "Framework questions" section. Never soften the base case. Rules change only in writing |
| **R2** | **No filings, no prices.** Without the minimum primary documents, deliver only Phase 1 questions, a "what changed" list and possible tie-outs. No entry price, band, tranche, or trim/sell call. An unexpired earlier band may be quoted, marked "not refreshed" |
| **R3** | **No adjustment without a source.** Remove a distortion only when the amount comes from a filing or company statement on the same basis (P&L versus cash). Otherwise leave it in, label the year distorted, and show the sensitivity |
| **R4** | **Check the rules at the answer.** State the multiple and gate results at the computed entry price as well as at today's price |
| **R5** | **Run sources and uses to the exit year.** Show ending cash or debt and how it is treated in the exit value. Uncredited cash is a dose of conservatism and must be named as one |
| **R6** | **A carried number expires after one run.** It may be used once marked "carried forward, not rechecked"; next run it is re-read or removed. A figure from someone else's report stays [news] or [cons] until seen in a filing |
| **R7** | **Tie out cash, not only revenue:** the cash roll-forward, the free cash flow build, and net cash or debt |
| **R8** | **Tripwire scorecard on every name with tripwires:** threshold, latest reading, source, status |
| **R9** | **Explain every change in the entry price,** split into new information, price or rates, and method correction. Two method corrections in a row: publish no band until the model is rebuilt from filings |
| **R10** | **The headline must be reconciled and usable.** Unreconciled number → give a range. ADR → prices in USD per ADR and home currency with a dated exchange rate. Every "wait" still carries a tranche plan. A rerun loads the latest saved file and opens with what changed; if none exists, say so |

## 2.3 What not to do

- Do not underwrite a multiple re-rating in any base case.
- Do not stack conservatism. It goes in one place (growth, exit multiple, or hurdle), and you say which.
- Do not move a threshold, band or tripwire after the data arrives. They change only in writing, after a cooling period, for every name and prospectively. A rule that would fire on only one position was written to reach a conclusion and is discarded.
- Do not treat an odd-looking number as real until a primary source confirms it.
- Do not say "not disclosed" until the 10-K notes have been checked.
- Do not use the bull case to justify a buy.
- Do not let technical analysis trigger a sale or move a price zone.
- Do not state personalized tax or legal advice as fact.

**Capabilities needed:** web search, reading long filings in sections, code execution, file storage. If one is missing, say which and limit the output (for example, a question list instead of a valuation).

---

# Part 3 — Method constraints and beliefs

## 3.1 Constraints that affect the work

- **Goal:** 15% CAGR on the individual-stock sleeve.
- **Balance sheets:** no net debt preferred; at most about 2–3x net debt to EBITDA.
- **Multiples:** no exits above 25x; never more than 30x owner earnings.
- **Geography:** US-centric. Avoids high-growth markets with uncertain governments.
- **Avoids:** health insurers, banks, price-gougers (price-led growth with falling volume), narrative stocks without fundamentals.

## 3.2 Standing beliefs

1. Establish that the business is good before any valuation work.
2. Never underwrite a re-rating. A base case must work with the multiple flat or falling.
3. A moat protects earnings, not the multiple.
4. Valuation is tied to growth. 50x with earnings doubling can be cheap; 50x with 15% growth is a problem.
5. Moat plus reinvestment runway makes a Tier 1. A moat with poor reinvestment compounds below expectations.
6. Cyclical versus structural is the first question on any bad news, and a cyclical explanation must hold across peers.
7. One quarter is noise; two is a pattern. Adjust the period to the reporting cadence.
8. A flat price with intact fundamentals is an accumulation opportunity.
9. Excitement is a warning. Holding is also a decision.
10. Log process and outcome separately. A lucky fill is not evidence the process worked.
11. Strip out investment stakes, value the operating business, and credit the stakes separately.
12. For turnarounds, the trigger is an operational inflection, not a price level.
13. Aspiration businesses need disclosed retention proof, or category-average churn is assumed.
14. Separate AI risk to the core product from AI risk to the funnel. "Agent-proof" scoring asks: must agents transact through the platform; is the company the system of record; does it win on measurable merit; does revenue scale with work rather than seats; does it create demand rather than only capture it.
15. Where two theses conflict (for example, "capex stops and cash flow recovers" versus "AI is working"), name the thesis the model uses. Tripwires follow from it.
16. A quality belief needs evidence, not repetition.
17. "When valuation is clean, a drawdown is a signal; when valuation is muddy, a drawdown is just a lower price."
18. Risk that cannot be settled by research is handled by sizing, not more hours.

---

# Part 4 — Number provenance and verification

**Scope:** every number that feeds a valuation or a tripwire.

| Whose number | Meaning | | What kind | Meaning |
|---|---|---|---|---|
| [mine] | Own estimate or judgment | | [filed] | Read directly in a named filing or release |
| [cons] | Street consensus or sell-side | | [derived] | Calculated; formula and inputs shown |
| [mgmt] | Company release, filing or call | | [est] | An assumption |
| [news] or [3P] | Press, aggregator, other third party | | [cf] | Carried forward, not rechecked |

Not every number can be [filed]. The point is that the kind of number is always visible.

**Rules**

1. **Same definition.** Before comparing or subtracting, confirm the same table and the same definition. A quarter is the full year minus the reported quarters. Compare leverage only on management's basis against management's figure.
2. **Anomaly.** An odd result is an input error until a primary source confirms it. One aggregator with an unknown definition does not count as a tripwire breach.
3. **Carry-forward.** Re-verify or mark as carried; usable once (R6).
4. **Minimum documents for Phase 2:** the last four quarterly releases, plus the 10-K notes on acquisitions, debt and covenants, and share-based compensation. Read long filings section by section. Mandatory for serial acquirers and levered companies.
5. **Tie-outs before saving:** quarters sum to the year; trailing-twelve-month figures reconcile; the earnings bridge reconciles to guidance; cash sources and uses reconcile to the change in cash; the debt bridge closes.
6. **"Not verified" section:** what was read by extraction rather than line by line, what was carried, which estimates carry weight, what is aggregator-sourced, and when each item settles.
7. **Check data-tool screens against filings.** Screens have shown wrong SBC, debt and growth figures.
8. **Official sources only.** Every company figure comes from a filing, an earnings release or the company's own site. **Call transcripts count too,** marked [mgmt]: use the company's own copy when it posts one, otherwise one widely used transcript site, the same for every company. Reported results still come from the filing. A forecast given on a call is management's forecast, not a fact: record its date and how earlier ones turned out. Transcripts can mishear a number, so check one that drives a case against the release, the slides or the recording. A paid data site may help find an error; it never supplies a number, and the work must be complete without one.
9. **Two official readings.** For the latest quarter and year, check revenue, net income, EPS, operating cash flow, capital spending, cash and debt in both the filing and the earnings release. A difference is explained by definition (continuing or total, restated or as first filed) or fixed, never tuned away.
10. **Every blank has a reason.** Look in the statements, the notes, the equity statement, the release and the supplement before writing "not reported". Then mark it: not disclosed (name the documents checked), can be worked out (show the formula and label it), or our gap (fix it). A chart that leaves out a filed line must say so.

---

# Part 5 — Business quality

## 5.1 Layer 0 — ten research steps

1. Business model decomposition
2. Segment analysis by **profit** mix, not revenue mix
3. Unit economics, with a ratio-versus-absolute check (a rising ratio can hide a falling absolute number)
4. Moat source and direction
5. Growth drivers
6. Free cash flow quality
7. Management and capital allocation (scored in Part 6)
8. Cyclical versus structural lens on all of the above
9. Real catalysts: dated and specific
10. Operational tripwires, written before the data arrives

## 5.2 Layer 1 — tiers (set before valuation)

| Tier | Requirements |
|---|---|
| **1 — Irreplaceable compounder** | All four: demonstrated pricing power; strengthening network effects or switching costs; 10+ years of earnings visibility; proven management capital allocation. Also needs reinvestment runway |
| **2 — High quality, conditional** | Strong moat but real risk in at least one of the four; 5–7 years of visibility |
| **3 — Growth sleeve** | Does not meet Tier 2; small and capped |

- **Name the weakest leg** every time.
- Tier governs position size, exit multiple and sell discipline. It does **not** change the 15% hurdle.
- A capital-allocation concern can be a documented tripwire without demoting the tier.
- **Serial acquirers:** Tier 2 or higher needs evidence that return on capital (or on recent deals) exceeds the after-tax cost of capital by a margin and is stable or rising. If deal multiples are undisclosed, cap the position at half the tier limit until they are.

## 5.3 Moat-direction rule (adopted Nov 19)

- **No buy or add in a company whose moat is shrinking, however cheap.**
- "Shrinking" means a named core moat metric worsened in reported numbers for two or more periods. Price moves, headlines and analyst fears are not evidence.
- Each covered name carries one named moat metric (drafts in Appendix B).
- If the moat metric that drives profit shrinks for two periods, a position goes to a Layer 4 decision.

---

# Part 6 — Management score

*Adopted Nov 15, 2026. Scored in Phase 1, before price, for every name.*

## 6.1 The seven areas (M1)

Each scored **1–5**, with a one-line reason and its evidence.

| # | Area | What to check |
|---|---|---|
| 1 | **Say-do record** | Guidance, multi-year targets and leverage targets against results, over five or more years |
| 2 | **Capital allocation** | What is earned on deals, buybacks and expansion, measured per share; prices paid |
| 3 | **Incentives** | What the bonus and stock awards actually reward: size, EBITDA and deals, or returns and per-share results |
| 4 | **Skin in the game** | How much insiders own; bought versus granted; buying versus selling; pledged shares |
| 5 | **Candor under stress** | How fast and how specifically bad news is disclosed, and who is blamed |
| 6 | **Governance** | Who can say no: board independence, who sets pay, voting control, dealings with insiders, sponsors and family |
| 7 | **Tenure and depth** | Time in role and company; bench and succession |

## 6.2 How to score it

- **Sources (M2).** The latest proxy statement read in full (pay metrics, ownership table, related-party transactions), plus insider trades, guidance history and call transcripts. Without the proxy, areas 3, 4 and 6 are marked **"not scored."**
- **Forecast log (M7, decision 309).** Every management forecast used in a case goes in one table: date, source, what was said, the result, and delivered ÷ promised. Add the result when it is filed. It is the evidence for area 1, and it sets how much of a new forecast Base may count, with the share shown.
- **Overall score (M3).** Show both figures:
  - **Simple** = sum of the seven ÷ 7.
  - **Weighted** = capital allocation, incentives and governance counted twice, ÷ 10. This is the one to use for serial acquirers and any name whose return depends mainly on future management decisions.
- **Execution dependence (M4).** State how much of the next five years' return depends on decisions not yet made (low for a network like Visa, high for an acquirer). The more it does, the more proof of execution and margin of safety required.
- **Use (M5).** Supports the tier call and position cap; Tier 1 requires proven capital allocation. **It changes no valuation threshold.** List what would raise the score.
- **Outcome bias (M6).** Score from the record and filings, not the share price.

## 6.3 Layout of a full score (practice)

1. Result line: simple, weighted, one-sentence read, tier supported
2. Score table with one-line reasons and the arithmetic
3. Sources read this run, and how (full, sections, extraction, summary)
4. Evidence by area: for, against, read
5. Execution dependence: what the franchise carries alone versus what depends on management
6. What would raise the score, area by area; what would lower it
7. Not verified

Useful evidence tables: first guide of the year versus result, for each of the last five years; buybacks by year with the average price paid; bonus metrics and weights with the payout; insider ownership excluding options.

## 6.4 Scores to date (for calibration)

| Company | Simple | Weighted | Execution dependence | Date |
|---|---|---|---|---|
| Constellation Software | 4.1 | 4.2 | Very high | Nov 15 |
| Tencent | 3.7 | 3.5 | Medium-high | Nov 16 |
| Safran | 3.6 | 3.6 (3.55) | Medium-low | Nov 16, updated in the Dec rerun |
| Brookfield Corp (BN) | 3.4 | 3.4 | High | Nov 16 |
| Brookfield Asset Mgmt (BAM) | 3.1 | 3.0 | Medium | Nov 16 |
| Netflix | 3.1 | 3.1 | Medium-high | Nov 15 |
| Synopsys | 2.7 | 2.7 | Medium-high | Nov 16 |
| Construction Partners (ROAD) | 2.7 | 2.5 | High | Nov 15 |

*From the saved files, not rechecked. Other names carry their score inside Phase 1 of the phased file. For any name, the latest phased file governs.*

---

# Part 7 — Valuation rules (Layer 2)

## 7.1 Method hierarchy

| Method | Role |
|---|---|
| **Owner-earnings IRR band** (5 years, 15% hurdle) | Primary. The only thing that can authorize a buy |
| **Gate** (owner P/E and PEG) | Can veto; can never authorize |
| **SBC-adjusted FCF yield spread** | Cross-check only |
| **Quality checks** | Feed tier, tripwires and the write-up |

If methods disagree, resolve it in writing before any entry.

## 7.2 Owner EPS

> **Owner EPS = non-GAAP EPS − after-tax SBC + after-tax amortization of acquired intangibles** (the last only if non-GAAP EPS has not already added it back)

- **Read the company's non-GAAP reconciliation first.** Some already expense SBC; some already exclude deal amortization. Do not double count.
- Show a **line-by-line bridge from GAAP EPS.**
- Build it for **each forecast year** (FY+1 to FY+4 or FY+5), per share, with share count and financing built in.
- **Same-basis growth.** Owner EPS needs owner-EPS growth, never revenue growth or non-GAAP EPS growth. Use a CAGR of three or more years.
- **Base year.** Anchor on the first clean, non-depressed forecast year. A depressed base needs the full recovery-inclusive growth rate; a post-recovery rate needs the post-recovery base. Say which.
- **Step-up.** If next year includes a one-time jump, quote growth from the year after it. The IRR still uses the full path.
- **Cash cross-check.** Owner earnings should reconcile to free cash flow less SBC after deferred-tax and working-capital timing. A full-year gap above about 10% must be investigated.

## 7.3 The IRR band

- **Horizon:** 5 years from today's price.
- **Cash flows:** dividends each year, plus exit value in year 5.
- **Exit value** = exit multiple × exit-year owner EPS, plus any stripped-out stakes at book.
- **IRR** = the rate that sets the present value of those flows equal to today's price.
- **15% entry price** = present value of the same flows at 15%.
- **Hurdle:** 15% for every name. Do not lower it for "safer" names.
- **Decomposition:** owner-EPS growth + dividend yield ± annual effect of the multiple moving to the exit multiple.
- **The decision number is the base case,** never the bull.

## 7.4 Exit multiple

**The lowest of:**
1. the stock's own 10-year median owner multiple (pull the actual history),
2. 25x,
3. the current multiple **at the research-date price.**

**Decelerating business** (two consecutive quarters of decelerating organic or owner-EPS growth): cap at **20x**, or the current multiple if lower. This is the dead-anchor cap.

- The multiple is **fixed on the research date** and used for the 15% entry price. It is not lowered again as price falls toward the entry.
- Asymmetric by design: a low history or current multiple caps the exit; a high history never lifts it.
- **Short or distorted history** (under 10 years, or dominated by the zero-rate era or a merger): do not cite the median. Show 20x / 22x / 25x, with 22x typically the base and 25x an upside case, still subject to the current-multiple cap.
- **Management targets never move the exit multiple.**
- It is an assumption about what to pay, not the multiple at which to sell.

## 7.5 Gate (veto only)

| Gate | Threshold |
|---|---|
| Owner P/E | ≤ 25x |
| PEG (owner P/E ÷ owner-EPS growth in %) | ≤ 2.0, with growth capped at 20 |
| Absolute cap | Never above 30x owner earnings |

- Same base year and growth rate as the IRR band.
- Working interpretation: 25x–30x passes only with owner-EPS growth of 20% or more **(open)**.
- A pass authorizes nothing. A fail vetoes even if the IRR band clears.
- Report it at today's price **and** at the entry price (R4).

## 7.6 Spread cross-check

> **Spread = (free cash flow − SBC) ÷ market cap − 10-year Treasury yield**

Compare with the stock's own historical average spread. Use the first normalized FCF year, free of restructuring and acquisition interest. Report whether it agrees with the IRR band.

## 7.7 Quality checks (pass or fail)

- SBC below 15% of FCF
- Revenue growth is organic
- FCF at or above net income
- **Price-gouging screen:** reject if revenue growth comes from price while volume declines. A deliberate, explained volume shed can hold the flag open; state what would turn it into a reject
- Balance sheet inside the comfort zone (3.1)

## 7.8 Scenarios

- **Correlated:** bear, base and bull move related drivers together. No mixing weak and strong drivers; no independent haircuts.
- **Sources and uses:** any EPS growth credited to debt paydown, buybacks or deals needs a yearly schedule of free cash flow and where each dollar goes, run to the exit year. The same dollar cannot be used twice. SBC shares are in the share count.
- **Management targets:** year-ahead guidance is evidence if reaffirmed or broken within 90 days. Multi-year targets are haircut to about two-thirds of promised margin expansion and about 90% of promised revenue CAGR. This is the standard estimate, not an extra dose of conservatism.
- **Debt:** confirm the hedged versus floating share from the latest 10-Q.

## 7.9 Required tests

| Test | What to do |
|---|---|
| Scenario grid | Bear / base / bull IRR at several exit multiples, plus a probability-weighted figure |
| Sensitivity | Owner-EPS growth × exit multiple, showing IRR and 15% entry |
| Reverse DCF | Growth implied by today's price at the exit multiple, against the base case |
| Re-rating test | Exit multiple one step lower (25x → 22x). If the IRR falls below about 10%, flag "multiple-compression sensitive." Reported only |
| Three stress cases | EPS flat with multiple down a step; EPS −10% to −20% with multiple flat; both. Price and 5-year return for each |

## 7.10 Special cases

| Type | Treatment |
|---|---|
| Serial acquirers | Normalized free cash flow available to shareholders (FCFA2S) per share: trailing twelve months or full year, never one quarter; strip currency, revaluation charges and one-offs. Owner EPS is the cross-check; investigate a full-year gap above about 10%. Model reinvestment explicitly |
| Levered or acquisitive | Sources and uses mandatory; correlated scenarios; step-up rule; incremental-return gate (5.2) |
| REITs | AFFO-based; spread method does not apply; hold in a tax-advantaged account |
| Alternative asset managers | Distributable earnings less after-tax SBC; IRR with and without carry |
| High growth, low current earnings | IRR band still governs. If no clean year exists in the horizon, say so; expect a gate veto |
| Large investment stakes | Strip from operating earnings; credit at book in the exit value |

---

# Part 8 — The phased research protocol

**Trigger:** "do phases research on [ticker]."

**Pace:** a new name takes two to three sessions; session one ends in a question list, not a price. A rerun can be one session and opens with what changed.

**Header:** name and date; days since the last report; file superseded; label key; from Phase 3, the price of record with source, share count, market cap, 10-year Treasury yield and source; what was read and not read.

Then the **Bottom line** (verdict, two or three numbers that matter, action status), then for a rerun a **"What changed since [last run]"** table.

## Phase 1 — Business (no price)

1. **Key-debate register** (opens Phase 1)
   - Read at least one serious bear case first: a short report, a bearish independent write-up, or the bear section of a sell-side report.
   - Name 2–4 debates that would change the value if they went the other way.
   - Tag each **resolvable** (filings, peer data, scuttlebutt, or a dated data point within about four quarters can shift the odds; write what evidence and when) or **unresolvable** (political or legal binaries, macro, outcomes only years will show; write why research won't help).
   - Say whether a bad outcome is **thesis-breaking** (impairs the business or the ability to own it) or only lowers returns.
   - Spend extra depth on resolvable debates. Pass unresolvable ones to sizing.
2. **"Why is it priced here."** The market's current worries, written before looking at price.
3. **Business model and revenue.** How it earns; recurring share; contracts; revenue table by line with growth.
4. **Profit mix by segment.**
5. **Unit economics,** with the ratio-versus-absolute check.
6. **Moat source and direction,** with evidence: pricing, return on capital (formula shown), share, switching costs. Name the moat metric.
7. **Price-gouging screen.**
8. **Capital allocation record:** deals and what they earned, buybacks and prices, dividends, issuance, debt.
9. **Management score** (Part 6).
10. **Tier, with the weakest leg named.**
11. **Customer and geographic concentration.**
12. **Structural impairment test:** a numbered list of what would have to be true in 10 years.
13. **AI and agent exposure,** where relevant.
14. **Classification for sizing:** GICS sector; correlation group; look-through weight in index funds.
15. **Liquidity:** average daily value traded of at least $20M on the listing actually traded. Note OTC and ADR mechanics.
16. **The company story,** in plain words and without numbers: how it makes money, why customers stay, what makes it grow, what could break it. A few sentences a non-accountant can follow.
17. **KPI list,** chosen from the story. List every operating figure the company itself publishes (release, supplement, 10-Q, 10-K, call). Keep one only when it tests the story, drives a case or feeds a warning sign. For each kept KPI: what it tests, source, first period and any change of definition. For each one left out: one line why.
18. **Question list** for the next session.

## Phase 2 — Earnings reconstruction

1. **Tie-outs** in a table (Part 4).
2. **Check supplied screens against filings,** line by line.
3. **GAAP → non-GAAP → owner EPS bridge** for the base year.
4. **Base-year statement:** depressed or clean; which year anchors.
5. **Capex versus depreciation,** and anything that flatters free cash flow (finance leases, deferred taxes, working capital).
6. **Forecast table,** FY+1 to FY+5: revenue, margin, tax rate, non-GAAP EPS, adjustments, **owner EPS**, growth, share count, free cash flow. State the CAGR and, if there is a step, the rate after it.
7. **Company guidance** next to own owner EPS, on one definition, with the gap explained: date, source, range, and how earlier guidance turned out. Where the company gives none, say so. Analyst estimates are not used (decision 309).
8. **Guidance direction:** same-year guidance raised, held or cut over the last two to four quarters. A chain of cuts on a cheap name is a dead-anchor warning.
9. **Management targets** against guidance, haircut applied.
10. **Financing and dilution:** share-count trend, buybacks, issuance, dividend, debt by type and rate, maturities, leverage and covenant, interest burden, fixed versus floating.
11. **Bear, Base and Bull for every company:** each one a short story first, then the drivers it moves, then exit-year owner EPS and CAGR with sources and uses. Name the KPI that would show each story coming true. Bear is an ordinary bad stretch, Base the honest best guess, Bull a good outcome the company can reach; worse events are separate stress tests.
12. **Peer forensic check (required for every name):**
    - **Name the closest 1–2 peers;** read each one's latest 10-K or annual report and last call.
    - **Definitions:** compare how each defines its key metrics. Where they differ, recompute the company's ratio on the peer's stricter basis and record the gap.
    - **Ratio outliers:** take rate, gross and operating margin, ROIC, SBC as % of revenue side by side. Explain any outlier from a primary source before relying on it.
    - **Peer commentary:** what peers say about the market, pricing, costs or share. A contradiction counts as evidence.
    - **Management-metric conversion:** convert any management-chosen metric to per-share return on invested capital before crediting it.
    - **Bomb checklist (10-K notes):** receivables and inventory growth versus revenue; off-balance-sheet obligations and guarantees; related-party transactions; VIE or holding structures; share-count trend; changed revenue-recognition or segment definitions.

## Phase 3 — Valuation (price enters here)

1. **Where it trades:** adjusted P/E, owner P/E (base and next year), EV/EBITDA, FCF yield after SBC, owner-earnings yield.
2. **Exit multiple:** actual history, rule applied (7.4), result and why.
3. **Where conservatism sits** (one place).
4. **IRR band:** bear / base / bull across exit multiples, 15% entry for each, weighted figure, base decomposition.
5. **Sensitivity grid.**
6. **Reverse DCF.**
7. **Re-rating test.**
8. **Three stress cases.**
9. **Gate, spread and quality checks,** pass or fail, at today's price and at the entry price.
10. **Trim and sell-most lines:** expected return against both lines: Treasury + 3 points, and Treasury.
11. **Peer row** on the same metrics.
12. **One sentence on whether the methods agree.**

## Phase 3.5 — Position plan (written before any buy)

1. **Size** = the smallest applicable cap (10.1). Name the binding cap.
2. **Tranches:** default thirds. For each: price zone, unlocking evidence, earliest report.
3. **Conditions beyond price** (for example, leverage below a level).
4. **Timing:** a technical map may place the order inside the zone (Part 9).
5. **Expiry:** lapses at the next report unless reconfirmed; cancelled if the premise changed.
6. **Process checks:** 48-hour rule; funding source; doubt mode.

## Phase 4 — Output

1. **Decision summary table:** tier and weakest leg; owner EPS path; exit multiple; 15% entry; expected return at today's price; action.
2. **The two or three variables that drive the answer,** quantified.
3. **What would have to be true to be wrong,** in each direction.
4. **"Why not now"** when the answer is wait: upside to fair value, downside to the next zone, expected wait, and the price where the answer flips.
5. **Reversal data:** one or two specific data points each way (metric, report, date).
6. **Thesis premises:** one falsifiable sentence per leg.
7. **Tripwires** with thresholds, type and latest reading (10.3).
8. **Dated checkpoints:** event, what passes, what flags.
9. **Framework questions** (R1).
10. **Not verified.**
11. **Sources.**

## Full rerun or light refresh

| | When | What to do |
|---|---|---|
| **Full rerun** | An earnings report has come out since the file date, or the file predates Nov 22, 2026 | Redo all phases |
| **Light refresh** | File is on the current framework and no earnings report since | Check for new filings or material news. Update price, Treasury, IRR band, entry price (R9 split), trim/sell lines, tripwires, checkpoints and "Not verified." Add a short dated refresh section under the Bottom line, even if nothing material changed |

---

# Part 9 — Technical map

**Purpose:** decide where inside an approved zone to place an order. Fundamentals set the zone.

**Standing statement, included in every map:** technicals only time adds inside the zones. They never move a zone, never open a closed fundamental gate, and never trigger a sale. A break of support is not a sell signal. Nothing above the zone triggers an add.

**Input:** daily price and volume (OHLCV) file for the primary listing, ideally several years. If only web data is available, say what is missing (for example, no true 200-day average).

## 9.1 Sections, in order

**0. Gate status first (practice since Nov 19).** State the written tranche zones, expiry, and whether each condition passes: entry gate, moat direction, Gate Zero, correlation group, evidence for later tranches, 48-hour rule. End with one line: **which tranches are armed today, and at what price.** If none, the map is for after the gates clear.

**1. Trend and state**
- Short, medium and long trend; sequence of highs and lows; distance from the record close.
- Moving averages: 20, 50, 100 and 200 day (40-week as a check), each with level, direction and price versus average. Note golden or death crosses.
- Momentum: RSI(14) daily and weekly, MACD versus its signal. Compare with the stock's own past troughs.
- Volatility: ATR(14) in dollars and %, realized volatility over 20 days, 60 days and 1 year.
- Notable gaps, and whether they filled. Volume on key days against the 50-day average.

**2. Volume profile.** Share of volume by price band. Heavy volume above price is overhead supply; heavy volume below is support; thin bands mean a move can be fast.

**3. Levels table.** R3 / R2 / R1 and S1 / S2 / S3 and lower. For each: price, evidence (swing lows, gaps, averages, volume shelf, retracement), and **whether it sits inside a buy zone.** For foreign companies, give local currency and ADR price.

**4. How often price reached the zones**
- Number of closes at or below each zone in the last year or two, and the latest date.
- Largest past drawdowns, as context and not prediction.
- Odds of touching each level before the next report (9.3).

**5. Event behavior.** Size of past earnings and other large moves, and the next 20 sessions: did drops rebound, did jumps fade?

**6. Timing rules** (9.2), with this stock's numbers filled in.

**7. Read-across to fundamentals (practice).** Do the fundamental zones line up with chart support? One short paragraph.

**8. Not verified.**

## 9.2 Timing rules inside an armed zone

1. **Gates first.** If a gate is closed, no buy at any price. A move into the zone prompts a written re-check, not an order.
2. **Confirmation, not a falling knife.** Add after either:
   - a close back above support following an intraday break, or
   - a higher low after 2–3 sessions.

   Volume above the 50-day average is preferred.
3. **Earnings gap.** If a report gaps the stock into a zone, wait 2–3 sessions, and respect the 48-hour rule.
4. **Volatility-aware orders.** Limit orders at levels; no market orders on gap days. If the daily range can cross a whole zone, say so.
5. **Not buy triggers:** reclaiming a moving average, a breakout, or a gap fill above the band. These are reasons to rerun the fundamentals.
6. **No technical stop-loss.** A break below the lowest zone means a written re-underwrite.
7. **Splitting one tranche** into two orders inside the same zone is allowed; it still counts as one tranche for the cycle (practice).
8. **Foreign listings:** set alerts on the home listing, because the ADR adds currency noise.

## 9.3 Touch-odds formula


> **Odds = 2 × N( −ln(Price ÷ Level) ÷ (σ × √(sessions ÷ 252)) )**

N is the standard normal cumulative distribution; σ is annualized realized volatility (show a range, such as 1-year and 60-day). It assumes no drift and constant volatility, and applies to levels below the current price. Label it [est]: mechanical, not a forecast.

---

# Part 10 — Position management

*Approved Nov 22, 2026. Percentages are of the individual-stock sleeve. Rules apply sleeve-wide and prospectively.*

## 10.1 How much to own

**Maximum size is the smallest cap that applies.**

| Cap | Limit |
|---|---|
| Tier 1 | 10–12% |
| Tier 2 | 6–8% |
| Tier 3 | 10–15% for the whole growth sleeve |
| Unresolvable **and** thesis-breaking debate | Half the tier limit, however good the IRR |
| Serial acquirer with undisclosed deal multiples | Half the tier limit until disclosed |
| Correlated pair | Close substitutes (for example, two card networks) count as one |
| Correlation group | Combined at most the Tier 1 cap unless documented |
| AI-disruption battleground software | One slot |
| Look-through | Count the stock's weight inside index funds |
| Drawdown tolerance | What a 50% fall in this position does to the sleeve |
| Watcher position | Only if expected return at today's price meets 15% |
| Cash | 5–10% of the sleeve |

**Above the cap from price gains:** no adds; trim only by the valuation test (10.4).

## 10.2 How much to add, and how fast

**Before any buy**
- **Hard entry gate:** no purchase above the written 15% price. If the band looks wrong, rerun the research in writing first.
- **Base case decides.** Quoting the bull case to justify a buy is a warning flag.
- **Moat direction:** no buy or add while the metric has worsened for two or more periods.
- **Gate Zero:** no capital before a named upcoming report, where one was set.
- **Position plan first.**
- **Re-check in the zone:** write that the fall is price-only, not a business change.

| Tranche | Price condition | Evidence condition |
|---|---|---|
| 1 | At or below the written 15% entry price | None beyond the position plan |
| 2 and later | At or below that tranche's written zone (materially better IRR) | A confirming data point on a resolvable debate, named before tranche 1 and arrived since the last tranche, **plus** a written thesis re-check |
| Any | — | If a key debate moved against the thesis: no add at any price |

**Spacing (P-A)**
1. At most one tranche per name per earnings cycle: at least one report between any two tranches.
2. Default tranches are thirds. A larger first tranche needs a written reason.
3. No exception for a sharp price drop.

A lower average cost is never a reason to add. New capital goes in at about 1% a month.

## 10.3 How to hold while learning more

**Every position carries:** falsifiable one-sentence thesis premises; a key-debate register; level tripwires; at least one trend tripwire; one moat metric.

| Tripwire | Fires when | Result |
|---|---|---|
| **Level** | Same threshold breached two quarters in a row | Written review, then a Layer 4 exit decision |
| **Single-event ⚡** | The named event happens once | Immediate written review |
| **Trend A** | Three consecutive quarters of decelerating year-over-year growth (revenue or operating profit), at least 5 points in total, in a segment with 20% or more of profit | Written thesis review at that report |
| **Trend B** | A segment with 20% or more of profit is merged away, or a reported metric is dropped | Flag; assume the last disclosed trend continued |
| **Contradiction** | A company, peer or credible data point contradicts a premise's logic | Written thesis review now; no adds until done |
| **Moat direction** | Moat metric worsens for two periods | No adds; Layer 4 decision if it drives profit |

**Trend A details:** use the latest disclosed segment profit; if undisclosed, revenue share; if no segments, the whole company. Compare with the same quarter last year. Strip step-ups and one-offs first.

**What a review does:** it classifies the cause. A review is not a sale.
- **Cyclical** (peers show the same): state the dated evidence that would show recovery. It becomes the next level tripwire.
- **Structural:** the leg is marked broken, and the position goes to a Layer 4 decision.

**Doubt mode (P-B)** starts when, on a position: (1) a contradiction or trend review is open and unclassified; (2) a debate becomes unresolvable and thesis-breaking; or (3) a review finds a leg possibly structural but unconfirmed. Then:
1. No adds.
2. If above half the tier limit, cut to half at that checkpoint, after the 48-hour rule.
3. Write the dated evidence that ends doubt mode each way.
4. It lasts at most two earnings cycles, then returns to normal sizing or goes to a Layer 4 exit decision.

**Each earnings cycle:** score every tripwire; update guidance and its direction, and the KPI readings; test for deceleration (20x cap); re-derive all bands.

## 10.4 When to sell

A falling price or a better idea elsewhere is not a route.

**Route 1 — The business broke.** A full exit needs one of:
- the same tripwire breached two consecutive quarters;
- confirmed structural moat damage (one event if pre-registered);
- a capital-allocation failure.

Not sufficient: one bad quarter, a flat price, size discomfort, a new opportunity, a drawdown.

**Route 2 — Valuation.**

| 5-year expected return at today's price | Action |
|---|---|
| Below 10-year Treasury + 3 points | Trim 20–30% |
| Below the 10-year Treasury | Sell most |

Expected return = owner-EPS growth + dividend yield + the multiple moving to the same conservative exit multiple used to buy. Use the Treasury yield on the research date and state both lines. The old trim rule (above the tier ceiling and spread compressed by 0.5+ points) is reported as a cross-check only.

**Route 3 — Thesis narrowed (Layer 7). NOT IN FORCE.** Approved Nov 22 for a sleeve-wide test only.

| Working legs | Position band (never above the tier cap) |
|---|---|
| 4 | 10–12%, only if all Tier 1 criteria are met |
| 3 | 8–10% |
| 2 | 6–8% |
| 1 | 4–6% |
| 0 | Layer 4 exit review |

A leg is **working** (verifiable evidence now), **unproven** (neither supports nor cuts size), or **broken** (evidence of failure, or no longer observable). Re-size only at earnings or one designated annual event, at most once per name per 12 months. Price is not an input. Legs can be restored. Test: if it fires on nearly everything it is too loose; if it fires on only one name, it is dropped.

**Every sale:** written review → 48-hour rule → decision that stands alone → tax worked out afterwards.

**Ranking names that compete for cash:** by bear-case return and tier, never by drawdown from the high.

## 10.5 Decision flow

- **Price event** → entry gate → tranche check (evidence + one report since the last tranche) → one tranche, or wait.
- **Business news or report** → tripwire check → none: hold. Fired: written review → cyclical: hold and add a tripwire; unclear: doubt mode; structural: Layer 4 decision.
- **Valuation at each report** → expected return against the Treasury lines → hold, trim, or sell most.
- **Before any action** → 48-hour rule, then log it against the action card (Appendix A5).

---

# Part 11 — Tax and behavior

## 11.1 Tax (Layer 5)

- **Rotation hurdle:** a new position must beat the old by roughly 30% ÷ (holding years × confidence). Over five years, about 6% a year just to break even.
- **Quarterly:** track gains and losses by lot.
- **November–December:** harvest losses and pair with gains. Use compliant substitutes for 31 days on names to keep.
- **Wash sale:** 61-day window. A disallowed loss moves to the replacement shares' basis; repurchase in a tax-advantaged retirement account destroys it permanently.
- **Location:** REITs and high-dividend holdings belong in tax-advantaged accounts.
- Tax convenience never preempts a thesis decision. Confirm specifics with a tax professional.

## 11.2 Behavior (Layer 6)

1. Cash deploys before any position is sold to fund a buy.
2. Sell decisions stand alone.
3. One quarter is noise; two is a pattern.
4. Flatness is an accumulation opportunity.
5. 48-hour cooling period, for buys and sells alike.

**Funding waterfall:** monthly contributions → cash above the floor → tax-loss pairing → trimming overvalued positions → only then selling thesis-broken positions.

## 11.3 Named rules

| Rule | Content |
|---|---|
| **Dead anchor** | Bands come from current guidance and own cases only, expire at the next report, and cap decelerating businesses at the lower of 20x or the current multiple |
| **Gate Zero** | No capital before a specified report, regardless of price |
| **48-hour rule** | No trade within 48 hours of a report or of the urge to act |
| **Pre-registration** | Legs, tripwires, scorecards and reversal data are written before the data arrives |
| **Yield-on-cost flag** | Valid math for fast growers, but flagged when used to rationalize an existing position |

---

# Part 12 — Companion workflows

**Post-earnings update.** (1) Scorecard: checkpoint, expected, actual, read. (2) Tripwires scored. (3) What changed, in one line. (4) Phase 1: segments, moat with one data point each way, capital allocation, tier. (5) Phase 2: quarter bridge, revised path. (6) Phase 3: band, grid, gate and spread at the new price. (7) Phase 4: decision, new band and expiry, tripwires. (8) **Did the verdict move because the business changed or because the price changed?** (9) Check any shared videos or commentary against filings.

**Analyst-report review.** (1) Table: view, target, method, discount rate, EPS by year, next to own. (2) New information, attributed. (3) Model updates: prior, new, effect on entry. (4) Where the report is wrong or thin, against filings. (5) Tripwire changes. (6) What the reports say together. (7) Closing test: run the model on the report's own assumptions. If different inputs land near the same entry price, the exit multiple and hurdle set the answer.

**Competitor comparison.** Same metrics side by side; state which takes a shared slot. Pre-registered tie-break: the higher base-case IRR.

**Watchlist.** One dated table: tier, research-date price, base return, 15% zone, status, next check. Flag expired bands and open decisions.

**New sector (eight phases).** Downturn stress test → long-history operating data → value-creation decomposition → moat verification → policy environment → capital-allocation audit → peer benchmarking → thesis plus disconfirming memo.

**Annual.** Compare the sleeve's money-weighted return (XIRR) with the same cash flows put into the S&P 500 fund. Review the compliance log.

**File names**

| File | Pattern |
|---|---|
| Phased research | `TICKER-Phases-1-4-MonDD-YYYY.md` |
| Post-earnings | `TICKER-Q#FY##-Post-Print-MonDD-YYYY.md` |
| Analyst review | `TICKER-Analyst-Reports-Review-MonDD-YYYY.md` |
| Management score | `TICKER-Management-Score-MonDD-YYYY.md` |
| Technical map | `TICKER-Technical-Map-MonDD-YYYY.md` |
| Action card | `TICKER-Action-Card-MonDD-YYYY.md` |

---

# Appendix A — Templates to copy

## A1. Key-debate register

| # | Debate | Source of the bear case | Resolvable? | Evidence and date, or why research won't help | Thesis-breaking? |
|---|---|---|---|---|---|
| D1 | | | | | |
| D2 | | | | | |

## A2. Management score

| # | Area | Score (1–5) | Weight | One-line reason | Evidence and label |
|---|---|---|---|---|---|
| 1 | Say-do record | | 1x | | |
| 2 | Capital allocation | | 2x | | |
| 3 | Incentives | | 2x | | |
| 4 | Skin in the game | | 1x | | |
| 5 | Candor under stress | | 1x | | |
| 6 | Governance | | 2x | | |
| 7 | Tenure and depth | | 1x | | |

Simple = sum ÷ 7: ____ · Weighted = weighted sum ÷ 10: ____
Proxy read in full? ____ · Execution dependence: low / medium / high, because ____
What would raise the score: ____ · What would lower it: ____

## A3. IRR band

| Scenario | Exit-year owner EPS | CAGR | IRR at 20x | IRR at 22x | IRR at 25x | 15% entry |
|---|---|---|---|---|---|---|
| Bear | | | | | | |
| **Base** | | | | | | |
| Bull | | | | | | |
| Weighted | | | | | | |

Exit multiple used: ____ (10-year median ____ / 25x / current ____ / decelerating? ____)
Conservatism sits in: ____ · Trim line: ____% · Sell-most line: ____%
Gate at today's price: P/E ____ PEG ____ · Gate at the entry price: P/E ____ PEG ____

## A4. Technical map

**Gate status:** T1 ≤ ____ / T2 ≤ ____ + evidence / T3 ≤ ____ + evidence · expires ____ · **Armed today:** ____

| Average | Level | Direction | Price vs average |
|---|---|---|---|
| 20-day | | | |
| 50-day | | | |
| 100-day | | | |
| 200-day | | | |

RSI(14) daily ____ / weekly ____ · MACD ____ · ATR(14) ____ (____%) · Realized vol 20d ____ / 60d ____ / 1y ____

| Level | Price | Evidence | Inside a buy zone? | Odds before next report |
|---|---|---|---|---|
| R2 | | | — | — |
| R1 | | | — | — |
| S1 | | | | |
| S2 | | | | |
| S3 | | | | |

## A5. Action card

| Field | Entry |
|---|---|
| Name, tier, correlation group | |
| Target size and binding cap | |
| 15% entry price and expiry | |
| Tranches: zone, unlocking evidence, earliest report | |
| Key debates, tagged | |
| Thesis premises, one sentence per leg | |
| Tripwires: level, trend, ⚡, moat metric, with latest reading | |
| Trim and sell-most lines | |
| Status: normal / doubt mode / under review | |
| Next checkpoint: date, what passes or flags | |

**Compliance log, one line per trade:** date · ticker · action · card rule followed · followed the card, yes or no

---

# Appendix B — Draft moat metrics and closest peers

*Drafts from Nov 19 and Nov 21, carried forward and not rechecked. Confirm at each name's next checkpoint; the latest research file governs.*

| Name | Draft moat metric | Draft closest peers |
|---|---|---|
| CNSWF | FX-neutral organic growth ex-Altera; acquisition-cohort returns | Roper, Tyler (and Topicus, Lumine) |
| AMZN | AWS growth vs Azure and GCP; ads growth | MSFT, GOOGL (cloud) |
| MA / V | Cross-border volume growth; net take rate | Each other |
| SPGI | Ratings non-transaction revenue; index licensing pricing | Moody's, MSCI |
| META | Time spent and daily users; ad price per impression | GOOGL (ads) |
| MSFT | Azure growth vs peers; M365 commercial seats and revenue per user | — |
| NFLX | Churn after price increases; total and per-member hours | Disney streaming, Alphabet (YouTube) |
| TCEHY | Weixin users; domestic games share; ads growth | NetEase, Alibaba |
| BN / BAM | Fee-bearing capital growth | Blackstone, KKR |
| SAFRY | Installed-engine base; aftermarket pricing | GE Aerospace |
| SNPS / CDNS | EDA share at advanced-node signoff | Each other |
| ROAD | EBITDA margin through cost cycles; ROIC vs cost of capital | Vulcan, Martin Marietta, Granite |

---

# Appendix D — Open and not-adopted items

**Open items**

| Item | How it is applied meanwhile |
|---|---|
| Gate between 25x and 30x | Passes only with owner-EPS growth of 20%+ |
| 22x or 25x as the sleeve-wide base under the short-history rule | Case by case; 22x typical |
| Whether the 25x cap and 15% hurdle exclude the best duopolies | Parked; written change with a cooling period only |
| Layer 7 sleeve-wide test | Not in force |
| "Two periods" for a seasonal business: quarters or fiscal years | Quarters |
| Which earnings basis sets the current multiple when earnings are lumpy (carry) | Same basis as the exit-year EPS |

**Proposed, not adopted**

| Proposal | Date |
|---|---|
| P1: "Current multiple" uses current-fiscal-year owner EPS | Nov 15 |
| P2: Clean base year no later than next fiscal year | Nov 15 |
| P3: Residual cash credited at face or spent under stated policy | Nov 15 |
| P4: 20x cap also requires growth below the base-case rate. Until decided, the cap fires on any two decelerating quarters | Nov 15 |
| Decision case assumes no margin expansion above today's record | Nov 19 |
| A: Convert every external EPS to owner EPS before comparing | Nov 20 |
| B: Report the exit multiple implied by any external price target | Nov 20 |
| C: Price-cut screen: a cut on the main profit line puts the moat metric on watch for two reports | Nov 20 |

**Deliberately rejected:** consensus P/E bands as valuation; technical stop-losses on core holdings; index risk-on/off calls; options income on Tier 1 names; a separate venture bucket; an "over-caution" rule; starter positions before research is finished; upside/downside asymmetry as a buy trigger.

---

# Appendix E — Glossary

| Term | Meaning |
|---|---|
| **Owner EPS** | Non-GAAP EPS minus after-tax SBC, plus after-tax acquired-intangible amortization where not already added back |
| **SBC** | Stock-based compensation, treated as a real cost |
| **IRR band** | 5-year return at today's price across scenarios and exit multiples |
| **15% entry** | Price at which the base case returns 15% a year |
| **Gate** | Owner P/E and PEG limits; veto only |
| **Spread** | FCF-minus-SBC yield less the 10-year Treasury yield |
| **Dead anchor** | A band or multiple left over from old guidance or a faster-growth era |
| **Tripwire** | Pre-registered threshold whose breach triggers a written review |
| **Thesis leg** | Independent, falsifiable, observable driver of returns |
| **Reversal data** | Specific data points that would change the conclusion |
| **Tranche** | Planned portion of a position tied to a price zone and evidence |
| **Armed** | A tranche whose price and evidence conditions can currently be met |
| **Watcher position** | Small position held while a name nears its band |
| **Look-through** | Counting a stock's weight inside index funds |
| **Correlation group** | Names that tend to move or fail together and share a cap |
| **FCFA2S / AFFO** | Earnings measures for serial acquirers / REITs |
| **Sleeve** | The individual-stock portion of the portfolio |
| **ATR / RSI / MACD** | Average true range (daily volatility) / relative strength index / moving-average momentum |

---

# Appendix F — Sources, precedence, changelog

**Where rules conflicted, the later file was followed, as each file states.**

| Source file (in the project) | Governs |
|---|---|
| `Position-Management-Discipline-Nov22-2026.md` | Size, adds, holding, selling |
| `Investment-Framework-Amendment-Key-Debates-and-Peer-Forensics-Nov21-2026.md` | Key debates, tranche evidence, peer checks, contradiction tripwire |
| `Investment-Framework-Amendment-Moat-Direction-and-Entry-Gate-Nov19-2026.md` | Moat direction, hard entry gate |
| `Investment-Framework-Amendment-Trend-Tripwire-Nov19-2026.md` | Trend tripwires |
| `Investment-Framework-Amendments-Nov15-2026.md` | Exit-multiple date, Treasury-linked lines, R1–R10, management score |
| `Investment-Framework-Migration-Nov14-2026.md` | Everything else, including the Waste Management worked example |
| `Phase-Refresh-Brief-Dec12-2026.md` | Full rerun versus light refresh |

For the expected depth of a finished run, use `AMZN-Phases-1-4-Q3-2026.md`, the project's named template.

| Date (2026) | Change |
|---|---|
| Before Aug | Layers 0–6 written |
| Oct | Owner-earnings IRR band becomes the only buy trigger; Phases 1–4 become the workflow |
| Oct 28 | Levered and acquisitive company rules |
| Nov 2 | FCFA2S for serial acquirers; valuation trim and sell test |
| Nov 7 | Reverse DCF, stress cases, Phase 3.5, "why not now," reversal data |
| Nov 9 | Number provenance |
| Nov 14 | Consolidation: gate 25x / 30x, spread demoted to cross-check, cash 5–10% |
| Nov 15 | Research-date multiple; Treasury-linked lines; R1–R10; **management score** |
| Nov 19 | Trend tripwire; moat direction; hard entry gate |
| Nov 21 | Key debates; evidence-based tranches; peer forensics; contradiction tripwire |
| Nov 22 | Position management approved: tranche spacing, doubt mode, ranking rule |
| Dec 4 | Filings-first data sourcing |
| Dec 12 | Refresh brief: full rerun versus light refresh |

*Research method only. Not investment advice.*
