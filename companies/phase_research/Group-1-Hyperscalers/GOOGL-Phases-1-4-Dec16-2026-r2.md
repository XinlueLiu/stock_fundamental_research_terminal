# Alphabet (GOOGL) — Dec 16, 2026 · light refresh, Phases 1–3 · revision 2

**The five-year base return falls short of 15% even with separate book credit.** At $266, the September trailing model gives 9.20% and a 15% PV of $205.65 (**$206** nearest dollar) before stakes. With matched book credit the framework case gives 10.10% and $214.25. Both pass the separate valuation gate. All figures expire at the next earnings release. The fixed 20x is conditional on the incomplete history check below.

**What changed.** Same-day correction to `GOOGL-Phases-1-4-Dec16-2026.md`; 3 days since the Dec 13 update in `GOOGL-Phases-1-4-Nov22-2026.md`, 24 since that full report. No intervening earnings release identified through Dec 16. The draft missed two financing filings and the FTC proposal; its trailing gate mixed endpoints. The Dec 13 reference price of $273.47 fell to $266, moving comparable standalone IRR from 8.59% to 9.20%. DGS10 moved from the prior report’s 5.01% to 4.84%.

**Threshold bridge [D].** Relative to the prior displayed $205: $0 modeled news impact (financing use and FTC accounting unresolved), $0 price/rates at fixed exit, +$0.65 display/model precision to standalone PV; the old whole-dollar figure does not round correctly from this model. Separate method effect +$8.60 for matched book credit. Versus the draft’s exact standalone PV there is no change. The prior tentative $15/share credit is replaced, not added: difference $+1.14 in PV. No second consecutive standalone model correction after the unchanged Dec 13 refresh.

[F] filing via cited audit or cached filing; [D] calculation; [E] assumption; [M] market data. Price already visible. Reviewed both Dec 16 project audits, selected cached Q3 filing text, local DB, scenario inputs and prior model sections; this is a correction, not a fresh full underwriting.

## 1 · Business

- **Search monetization / AI substitution:** flag two successive slowdowns in Search & other YoY growth, 19.1% → 16.8% → 12.0% (Q1–Q3, above the <8% two-quarter threshold). Paid clicks 13% → 13% → 8% slowed once, never negative; CPC 5% → 3% → 4% recovered. Neither moat indicator deteriorated twice. Services growth 16.0% → 14.5% → 10.6% warrants review if it slows again. [F/D business audit; scenarios]
- **Cloud returns:** growth 102.6%, margin 36.2% vs 30% floor, above it all three quarters. TPU sales and separately reported shared AI costs limit inference. Cloud backlog $560.8B of $567.7B total; just over 55% of total expected within 24 months. Total includes $16.8B related-party Crux AI. Contracts originally one year or less enter from Q1 2026: break vs 2025. [F business audit]
- **Funding:** Q3 FCF negative, no 9M buybacks; $27.6B remaining ATM capacity at September. A new equity program beyond it is a review trigger, not established by the debt filings. October Waymo $5B secured loan agreement due 2032 lacks Alphabet guarantee. Nov 5 Item 8.01 8-K `0001193125-26-449835`: €6B senior notes closed, seven series due 2028–45. Nov 24 Item 8.01 8-K `0001193125-26-475973`: C$6B closed, four series due 2029–66. Only the second falls after Nov 22. Neither belongs in September debt; do not assume proceeds are incremental free cash. [F business audit]
- **Regulation:** Dec 16 FTC proposed $1B children’s privacy settlement would require a Search option without Gemini chat for under-13 users. Court approval, accrual and product impact unresolved. Recheck next filing; no modeled charge or add-back. [FTC via business audit]
- Tier 2 remains the local classification (company.yaml); Search durability and funding remain open. Management score blank: no new rubric assessment.

## 2 · Earnings

### 2.1 Owner EPS and equity-mark tax sensitivity
Same method as the terminal: owner EPS = GAAP diluted EPS less after-tax equity-security gains/losses, 21% tax [E].

| Quarter | GAAP diluted EPS [F] | Equity gain (loss), pre-tax $M [F] | Owner EPS 21% [D] |
|---|---:|---:|---:|
| Q4 2025 (derived) | 2.8173 | 2,302 | 2.6686 |
| Q1 2026 | 5.11 | 36,915 | 2.7270 |
| Q2 2026 | 9.11 | 99,031 | 2.7541 |
| Q3 2026 | 2.12 | (8,664) | 2.6734 |
| **TTM to Sep-2026** | | | **10.823111** |

- Audit cross-checks: starting from common net income and using the release's own tax effects gives TTM **≈ $10.94** on an implied ~21.9% effective tax on marks (Q1 22.2%, Q2 22.1%, Q3 21.9%, Q4 21.0%); the same bridge from net income available to common at 21% gives $10.8202–$10.8206. This is a method/scope sensitivity, **not a restatement**; the $10.823 TTM is kept.
- Preferred dividends ($384M TTM) are excluded from the terminal's `owner_eps` common basis; the terminal's all-holder `owner_net_income` does not deduct them, a $384M scope difference flagged by the audit, not an arithmetic error.
- Amortization of definite-lived intangibles: Q1 $178M, Q2 $367M, Q3 $375M; 9M $920M (Q3 2025 $129M; 9M 2025 $375M); Q4 2025 not disclosed/tagged (blank, not inferred). Immaterial to owner EPS; kept deducted.
- **Preferred and dilution:** 19M mandatory convertible preferred (Series A/B) converts on/about May 15, 2029 into between 42.8M and 53.75M common shares (audit figure); capped call cap prices are $532.67/$527.79. Diluted shares Q3 2026 12,368M vs basic outstanding 12,294M (Oct 21). Equity issuance 9M: common proceeds $42,870M, preferred $19,063M; Q3 ATM 12M Class A ($4.3B) + 24M Class C ($8.1B), $27.6B remaining of the $40.0B program [F/audit]. Q1–Q3 2026 buybacks $0 [F].

### 2.2 Cash, debt, FCF, backlog (2026-09-30, $M)
- Cash + marketable securities $265,098M ($56,334M + $208,764M) [F]. Marketable equity $90,384M including $75,200M sale-restricted SpaceX; cash + debt securities $174,714M; cash + securities excluding restricted SpaceX $189,898M. Non-marketable securities carrying $135,230M (measurement-alternative $128,169M: cost $48,595M, cumulative upward $88,784M, downward $9,210M; equity-method and other $7,061M), primarily one private company; carrying value, not verified market value [F/audit].
- Debt: carrying $125,102M (face $127,485M; fair value ~$114,900M) + current $1,016M = $126,118M [F/audit]. Broad balance-sheet difference (cash + marketable securities − debt; not deployable cash) **+$138,980M** [D: 265,098 − 126,118]; the terminal's cash-only `net_cash` is −$69,784M (scope difference, not used here).
- FCF TTM: OCF $179,551M − capex $159,804M = **$19,747M**; less gross SBC $30,409M = **−$10,662M** [D from audit]. Q3 FCF −$9,065M (−$17,695M after SBC).
- Backlog and indicators: as §1. Related-party exposure is disclosed: $16.8B of Cloud backlog with Crux AI and $10.0B future backstop commitment to Crux AI; $48.0B executed credit-derivative backstops.

Cash plus debt securities less debt = $48,596M [D], before liquidity needs. Q4 2025 diluted EPS in the table is derived on 12,230M shares vs release $2.82 on 12,228M. No updated consensus snapshot; prior analyst numbers omitted.

**Forecast and funding [E].** Nov 22 §2.7 model re-read, FY27–31 EPS 13.95 / 15.42 / 17.05 / 18.84 / 20.90. After-withholding FCF ($B) −103 / −68 / −3 / +55 / +109, diluted shares (B) 12.45 / 12.63 / 12.77 / 12.75 / 12.64. Flat common dividends approximate $11B annually, leaving gaps of ~$114B / $79B / $14B then surpluses ~$44B / $98B before buybacks and preferred service. Model draws to a $100B floor then assumes 55% debt / 45% equity, half surplus for buybacks. Debt path $141B / $185B / $194B / $194B / $194B needs reconciliation to November funding at FY results. No separate credit for residual cash. Forecast held fixed for comparison, not a newly balanced financing plan.

## 3 · Five-year valuation

[M] Tiingo Dec 16 close $266; FRED DGS10 Dec 15 4.84%. Oct 21 cover 12,294M shares → $3,270.20B equity value [D]; Q3 diluted average 12,368M is not outstanding shares. Fixed 20x Services slowdown cap (decision 107) below 25x and observed 24.58x. Local historical check: 2,481 daily closes Feb 3 2017–Dec 16 2026 divided by trailing four clean quarterly owner EPS available by filing date, pre-Jul 18 2022 closes divided by 20; median 30.53x [D]. Missing early quarters prevent full decade verification; no stale median used. No reset at hypothetical prices.

**Convention.** Q3 10-Q declares $0.22 common payable Dec 14. Four times that rate held flat for five year-end payments is an assumption [E], not guidance. September 2031 trailing EPS = 18.84 + 0.75 × (20.90 − 18.84) = 20.385 [E]; FY31 = 20.90. Both use five annual periods, not exact calendar-day discounting. PV(r) = (multiple × EPS + stake)/(1+r)^5 + Σ dividends/(1+r)^t for t=1…5. Solve PV = 266 for IRR. [D]

**Book credit.** Q3 securities note explicitly excludes equity-method results from the stripped gain/loss line; Note 7 reports them separately. Exclude $7,061M equity-method/other, not demonstrably stripped. Matched gross proxy = $90,384M marketable equity + $128,169M measurement-alternative equity = $218,553M. Divide by forecast FY31 diluted 12,640M as exit proxy for both cases → $17.2906/share held flat at exit. Restricted SpaceX $75.2B already included once. No incremental Waymo, 13F overlay, cash or second securities credit. Gross carrying value is neither realizable proceeds nor tax-adjusted; basis, dividend income overlap and dilution remain uncertain. Standalone comparison excludes all credit. [F/D/E]

| Basis / scenario | EPS | Multiple | Exit incl. any credit | IRR | 15% PV |
|---|---:|---:|---:|---:|---:|
| Sep standalone | 20.385 | 20x | $407.70 | 9.20% | $205.65 |
| Sep book | 20.385 | 20x | $424.99 | 10.10% | $214.25 |
| FY standalone | 20.9 | 20x | $418.00 | 9.74% | $210.77 |
| FY book | 20.9 | 20x | $435.29 | 10.63% | $219.37 |
| Sep no dividends | 20.385 | 20x | $407.70 | 8.92% | $202.70 |
| FY no dividends | 20.9 | 20x | $418.00 | 9.46% | $207.82 |
| FY bear | 11.7 | 20x | $234.00 | -2.18% | $119.29 |
| FY bull | 26.83 | 20x | $536.60 | 15.32% | $269.73 |
| FY video risk | 16.42 | 20x | $328.40 | 4.61% | $166.22 |
| Sep lower rating | 20.385 | 18x | $366.93 | 6.94% | $185.38 |
| Sep upside | 20.385 | 22x | $448.47 | 11.28% | $225.92 |
| Sep upside | 20.385 | 24.5x | $499.43 | 13.69% | $251.26 |
| Sep flat TTM | 10.8231 | 18x | $194.82 | -5.66% | $99.81 |
| Sep EPS −15% | 17.3272 | 20x | $346.54 | 5.73% | $175.24 |
| Sep EPS −15% | 17.3272 | 18x | $311.89 | 3.55% | $158.01 |

Only book rows include stakes; all but no-dividend rows assume $0.88. Fiscal scenarios isolate EPS at common 20x. Higher multiples are sensitivities only.

### Gate, independent of return [D]

P/E = price / initial owner EPS. PEG = P/E divided by percentage CAGR capped at 20. Pass requires ≤25x and ≤2.0; absolute ceiling 30x. Use full prices even with book credit.

| Endpoint / initial EPS | CAGR | Price basis | Price | P/E | PEG | Gate |
|---|---:|---|---:|---:|---:|---|
| Sep26–Sep31 / 10.823111 | 13.50% | observed | $266.00 | 24.58x | 1.82 | Pass |
| Sep26–Sep31 / 10.823111 | 13.50% | standalone PV | $205.65 | 19.00x | 1.41 | Pass |
| Sep26–Sep31 / 10.823111 | 13.50% | book PV | $214.25 | 19.80x | 1.47 | Pass |
| FY27–FY31 / 13.95 | 10.64% | observed | $266.00 | 19.07x | 1.79 | Pass |
| FY27–FY31 / 13.95 | 10.64% | standalone PV | $210.77 | 15.11x | 1.42 | Pass |
| FY27–FY31 / 13.95 | 10.64% | book PV | $219.37 | 15.73x | 1.48 | Pass |

Fiscal growth has four intervals; discounting still has five. September standalone spread over Treasury 4.36 points; book spread 5.26 points. Reverse check: $266 at 15% requires $529.09 total exit after allowing for dividends, or September EPS $26.45 standalone (19.57% growth) vs $25.59 with book credit at 20x.

## Not verified

IR news coverage incomplete. Next earnings date unconfirmed. Recheck FTC status, November debt uses, ATM activity, backlog mix, forecast funding and stake valuation at next earnings. Full historical median, fresh consensus, current management scoring and private stake tax bases unavailable. Filing and release review by extraction, not line by line.

## Sources

- `docs/project/research-audit/GOOGL.md` (Dec 16): linked Q1–Q3 filings, SEC submissions, both November 8-Ks and [FTC announcement](https://www.ftc.gov/news-events/news/press-releases/2026/12/ftc-will-require-google-pay-record-1-billion-settle-charges-it-violated-childrens-privacy-law).
- `docs/project/research-audit/GOOGL-earnings.md` (Dec 16), linked releases and filings; cached `0001652044-26-000084/goog-20260930.htm` securities, other income and dividend disclosures.
- `data/terminal.db` prices, periods, quarters, text_kpis and treasury; `companies/GOOGL/scenarios.yaml`, `company.yaml`; prior private files identified above.
