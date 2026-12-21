# GOOGL — Phased Research, Phases 1–3 (Nov 22, 2026; light refresh Dec 16, 2026)

Light refresh of the Nov 22, 2026 report (refreshed Dec 13 with no new print) under the framework as amended through Dec 15, 2026. Scope is **Phases 1–3 only**. It supplements `GOOGL-Phases-1-4-Nov22-2026.md`.

- **Phases run:** 1 (business, restated), 2 (earnings, verified against filings), 3 (valuation). Phase 3.5 and Phase 4 are out of scope and not written.
- **Days since last report:** 3 days since the Dec 13 refresh; 24 days since the Nov 22 full run.
- **Prior file:** `companies/phase_research/Group-1-Hyperscalers/GOOGL-Phases-1-4-Nov22-2026.md` (read through EOF, including its Dec 13 refresh). Price was already visible in that file and in every step of this refresh; Phase 1 below is a restatement, not a price-blind rewrite.
- **Price of record:** **$266.00**, Tiingo close **2026-12-16** [D: terminal DB read 2026-12-16]. Recent closes: 12-16 $266.00, 12-15 $262.57, 12-14 $266.59, 12-11 $268.85, 12-10 $271.98, 12-09 $282.54. Both inputs are dated on/after Dec 15 (price Dec 16, Treasury Dec 15), so no staleness flag applies.
- **10-year Treasury (DGS10):** **4.84%**, FRED, **2026-12-15** [D: DB]. Trim line 7.84%; sell-most line 4.84% (informational prices in §3.5).
- **Shares / market cap:** 12,294M shares outstanding Oct 21, 2026 (5,888M Class A + 827M Class B + 5,579M Class C) [F 10-Q cover]; 12,368M diluted weighted Q3 2026 [F 10-Q]. Market cap **$3,270B** basic / **$3,290B** diluted at $266.00 [D].
- **Label key:** [F] filed (read from the named primary document) · [D] derived (formula shown) · [E] estimate. Owner tags inherited from prior file (mgmt / cons / mine).
- **Read this refresh:** SEC Q3 2026 10-Q (`0001652044-26-000084`, filed 2026-10-29, period 2026-09-30, primary document `goog-20260930.htm`) [F, read]; SEC EDGAR submissions index for GOOGL (CIK 0001652044, fetched 2026-12-17T03:59Z) [F]; `docs/project/research-audit/GOOGL-earnings.md` (2026-12-16) and `01-03.md` [project audit]; terminal DB prices, DGS10 and quarters [read-only]; `companies/GOOGL/scenarios.yaml` (as_of 2026-12-11) and `estimates.yaml` (empty) [read].
- **Not read:** the Alphabet IR news page returned a Cloudflare challenge and could not be read; the Dec 13–16 news scan therefore rests on EDGAR submissions (no 8-K/10-Q after Oct 29; only Form 4s and one Form 144 on Dec 1, not read in detail) plus the prior file's sources. Releases themselves were not re-downloaded; the audit's release extracts are used and marked.

---

## Bottom line (Dec 16)

**Wait.** The band is unchanged from Nov 22/Dec 13: **$205** 15% entry on the base at a fixed 20x exit, **$212–213** if the stake credit at book is adopted. At **$266.00** the base returns **9.20%** a year under the report's convention (Q3-2031 trailing endpoint + flat $0.88 dividend); **9.46%** with the endpoint at fiscal-year 2031 and no dividend, **9.74%** with fiscal 2031 + dividends. The band and this refresh expire at the **Q4 2026 print (Feb 3, 2027)**.

- **No new print since Nov 22; nothing material in filings Dec 13–16.** The Q3 10-Q was re-read and confirms the numbers in the Dec 16 earnings audit.
- **Base 2031 owner EPS $20.90 unchanged**, 20x exit unchanged (lowest of 27.5x 10-year median carried, 25x, research-date 24.6x trailing, and the 20x decelerating cap; preserve the lower 20x).
- **Gate passes at $266 on both bases:** 2027-base P/E 19.1x / PEG 1.79; TTM-basis P/E 24.6x / PEG 1.75 [D]. Passing the gate does not alter the wait: the price is above the 15% entry and the base return is below the 10-year Treasury plus a margin.
- **The audit's two flagged gaps are quantified, not re-tuned:** Fiscal-2031 vs Sept-2031-trailing endpoint = **+$10.30 exit (+2.5%), +0.54 pt IRR, +$5.12 entry**; adding dividends (flat $0.88) = **+0.28 pt IRR, +$2.95 entry** on the fiscal endpoint. Both are shown below and the operative band keeps the Nov 22 convention.

---

## What changed since Dec 13

| Item | Dec 13 refresh | Dec 16 refresh | Cause |
|---|---|---|---|
| Print since | None; next Q4 2026 on Feb 3, 2027 (EPS $3.22, revenue $138.8B) [3P Benzinga, carried] | **None.** Same next date [carried, not re-verified] | — |
| Price of record | $273.47 (derived Dec 10) | **$266.00** (Tiingo close Dec 16) [D] | price −2.73% |
| 10-year Treasury | 5.01% (Dec 7–8, 3P) | **4.84%** (Dec 15, FRED) [D] | rates |
| Base IRR at price (20x, report convention) | 8.5% | **9.20%** [D] | price only |
| 15% entry (20x) | $205 ($212 with stakes at book) | **$205 ($213.1 precise; $212 at the rounded band) — unchanged** | price-independent at fixed 20x; stake credit is a pending method item, not re-applied |
| Exit multiple | 20x | **20x unchanged** | decelerating cap below 24.6x current trailing; lower assumption preserved |
| Gate (same-basis) | 2027 base: 19.6x / PEG 1.85 | **2027 base: 19.1x / PEG 1.79; TTM: 24.6x / PEG 1.75** | price |
| New filings | — | Q3 10-Q re-read (filed 2026-10-29); EDGAR Dec 1–16: Form 4s (incl. dividend-equivalent units from the Dec 14 dividend), one Form 144 Dec 1 [F index] | no change |
| Operating indicators | Paid clicks +8%, CPC +4%, backlog $560.8B | **unchanged** (Q3 10-Q re-verified) | — |

**Filing verification (this session, [F]):**
- Revenues 9M $357,269M = 109,896 + 119,796 + 127,577 ✔; operating income $121,042M = 39,696 + 40,770 + 40,576 ✔; SBC $23,338M = 6,751 + 7,957 + 8,630 ✔; capex $131,953M = 35,674 + 44,924 + 51,355 ✔; OCF $127,149M = 45,790 + 39,069 + 42,290 ✔ (all $M, from Q1–Q3 2026 filings/DB quarters).
- Balance sheet at 2026-09-30: cash and equivalents $56,334M; marketable securities $208,764M; total $265,098M; long-term debt $125,102M + current portion $1,016M = $126,118M; total stockholders' equity $677,549M (assets $1,003,312M − liabilities $325,763M). Note this is total equity including preferred; not used as an input.
- MD&A: total contractual commitments $802.1B (supply agreements, energy, content through 2032/2054, majority paid through 2031); future cash commitments $924.4B material purchase commitments ($213.4B due within 12 months), $130.5B leases not yet commenced (commencing 2026–2031, terms 1–26 yrs), $21.9B investment funding commitments; contingent commitments $75.7B data-center backstop support ($48.0B executed credit derivatives with third-party data-center providers; $27.7B future backstops, $10.0B with Crux AI, a related-party equity-method JV), $22.8B financial guarantees; other guarantees $16.2B energy-equipment support (through Jan 2049) and $6.6B TPU repurchase guarantee. March 2026 completed Wiz ($29.5B) and Intersect ($5.9B) acquisitions.
- Preferred: 19M mandatory convertible preferred shares (Series A and B), dividends $86M Q2 / $298M Q3 / $384M 9M on the income statement; conversion rates 2.2520–2.8160 Class A and 2.2740–2.8420 Class C, mandatory conversion on/about May 15, 2029; audit states the total converts into 42.8M–53.75M common shares; capped calls with $532.67 (A) / $527.79 (C) caps [F 10-Q]. MD&A also shows $234M cash preferred dividends paid in Q3 (timing difference vs the income-statement charge).
- Equity marks: Q4'25 $2,302M; Q1'26 $36,915M; Q2'26 $99,031M; Q3'26 −$8,664M pre-tax [F/Prior]. Q3 cash-flow stock-award withholding $5,368M; 9M $17,424M.

---

## R9 — entry-price attribution

| Change | News | Price / rates | Method | Net entry (base, 20x) |
|---|---|---|---|---|
| Nov 22 ($208 → $205) | none | none | trailing exit basis and funding rebuild [prior] | $205 |
| Dec 13 ($205 → $205; $212 with stake credit pending) | none | none | stake credit at book (pending confirmation) | $205 (pending $212) |
| **Dec 16 ($205 → $205)** | **none** | **none** (entry is price- and rate-independent at a fixed 20x exit) | **none** | **$205 unchanged** |

No R9 method change this refresh. The FY2031-terminal and dividend variants below are basis differences already present in the Nov 22 model, shown as sensitivities, not corrections to the band.

---

## Phase 1 — Business (restated; price was already visible)

No new business information since Nov 22. Debates and tier are carried unchanged from the Nov 22 file:

- **Debates:** D1 AI answers/agents monetizing below blue links — resolvable, thesis-breaking if structural (paid clicks +8% Q3, CPC +4%; Search & other +12.0% Q3) · D2 $300B+/yr build earns its cost of capital — partly resolvable (Cloud +102.6% YoY, Cloud margin 36.2% incl. TPU; backlog $560.8B Cloud / $567.7B total) · D3 build funded by equity/debt not cash flow — resolvable (Q3 FCF −$9.1B; $61.9B equity + preferred raised 2026; $0 buybacks Q1–Q3) · D4 antitrust/securities litigation — unresolvable, not thesis-breaking (behavioral remedies only in the 10-Q legal note; securities class action reported Dec 5, headline only) · D5 frontier-model position after departures — unresolvable, not thesis-breaking · D6 agents bypass Search for commercial intent — unresolvable, potentially thesis-breaking.
- **Moat metric (moat-direction rule):** named metric paid clicks YoY and CPC. Q3 2026 paid clicks **+8%** (+11% 9M), CPC **+4%** (+4% 9M) [F 10-Q]. Clicks are still growing, so the moat is **not shrinking** by the rule's definition; two quarters of negative click growth would mark it shrinking. Second metric Cloud backlog: $560.8B Cloud / $567.7B total, up $46.9B / $48.2B QoQ, "just over 55%" recognized within 24 months, including $16.8B with related-party Crux AI [F 10-Q]. Watch: Google Network impressions −14% Q3 [F].
- **Segment trend:** Search & other +12.0% Q3 (16.8% → 12.0% Q2→Q3); Services +10.6% (14.5% → 10.6% Q2→Q3); Cloud +102.6%; total revenue +24.7% [F DB quarters/prior]. Services decelerated two consecutive quarters; a third at Q4 would fire the Trend A review at the print (carried; Phase 4 action not written here).
- **Tier: Tier 2** unchanged (10-year visibility fails while D1 is open; capital allocation weakest).
- **Management score:** unchanged 3.0 (2.8 double-weighted), from the Nov 22 run; the 10-Q adds no governance metric change.

---

## Phase 2 — Earnings (verified against filings)

### 2.1 Owner EPS and equity-mark tax sensitivity
Same method as the terminal: owner EPS = GAAP diluted EPS less after-tax equity-security gains/losses, 21% tax [F/D].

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
- **Preferred and dilution:** 19M mandatory convertible preferred (Series A/B) converts on/about May 15, 2029 into between 42.8M and 53.75M common shares (audit figure); capped calls cap dilution at $532.67/$527.79. Diluted shares Q3 2026 12,368M vs basic outstanding 12,294M (Oct 21). Equity issuance 9M: common proceeds $42,870M, preferred $19,063M; Q3 ATM 12M Class A ($4.3B) + 24M Class C ($8.1B), $27.6B remaining of the $40.0B program [F/audit]. Q1–Q3 2026 buybacks $0 [F].

### 2.2 Cash, debt, FCF, backlog (2026-09-30, $M)
- Cash + marketable securities $265,098M ($56,334M + $208,764M) [F]. Marketable equity $90,384M including $75,200M sale-restricted SpaceX; cash + debt securities $174,714M; cash + securities excluding restricted SpaceX $189,898M. Non-marketable securities carrying $135,230M (measurement-alternative $128,169M: cost $48,595M, cumulative upward $88,784M, downward $9,210M; equity-method and other $7,061M), primarily one private company; carrying value, not verified market value [F/audit].
- Debt: carrying $125,102M (face $127,485M; fair value ~$114,900M) + current $1,016M = $126,118M [F/audit]. Net cash (cash + securities − debt) **+$138,980M** [D: 265,098 − 126,118]; the terminal's cash-only `net_cash` is −$69,784M (scope difference, not used here).
- FCF TTM: OCF $179,551M − capex $159,804M = **$19,747M**; less gross SBC $30,409M = **−$10,662M** [D from audit]. Q3 FCF −$9,065M (−$17,695M after SBC).
- Backlog and indicators: as §Phase 1. Related-party exposure is disclosed: $16.8B of Cloud backlog with Crux AI and $10.0B future backstop commitment to Crux AI; $48.0B executed credit-derivative backstops.

### 2.3 Consensus snapshot (carried, Nov 22; not refreshed)
2026 avg EPS $19.54 (47 analysts); 2027 avg EPS $14.89 (51); revenue $499.7B / $636.4B [F Yahoo via Nov 22 file]. Q4 2026 consensus EPS $3.22, revenue $138.8B [3P Benzinga, carried]. `companies/GOOGL/estimates.yaml` is empty; no new snapshot available.

### 2.4 Scenario inputs (unchanged, `companies/GOOGL/scenarios.yaml`, as_of 2026-12-11)
Exit multiples 18 / 20 / 22 / 24.5x; base_year 2026; TTM base owner EPS $10.82; 2031 owner EPS endpoints: bear **$11.70**, base **$20.90**, bull **$26.83**, consensus path **$25.57**, video-risk **$16.42**; 2027 base $13.95; 2030 base $18.84; 2027 growth path base CAGR 10.64% (2027–2031). No input was changed or invented; the stake value is not in scenarios.yaml and is treated separately in §3.6.

---

## Phase 3 — Valuation (5 years from Nov 2026; price of record $266.00)

### 3.1 Exit multiple
Cap = lowest of 10-year median TTM P/E ~27.5x (carried, not rechecked), 25x, research-date owner P/E **24.6x** (TTM $10.823 at $266.00), and the **20x decelerating-business cap** (Services, 83% of profit, decelerated two quarters: 16.0% → 14.5% → 10.6%). Lowest is **20x**; kept. If the deceleration clause is read at company level (total revenue still accelerating), the exit would be 24.5x; that is a framework question, not a base change.

### 3.2 Endpoint basis and dividends — quantified difference
- **Report convention (Nov 22, kept):** exit on Q3-2031 trailing EPS = 18.84 + 0.75 × (20.90 − 18.84) = **$20.385** [D]; exit value 20x = **$407.70**; dividends flat **$0.88/yr** (4 × $0.22 Q3 2026 common dividend) [F/D].
- **Fiscal-year 2031 endpoint:** **$20.90**; exit value **$418.00** [D]. Difference = +$10.30 (+2.53%) exit value.
- **Effect at $266.00 (5-year IRR):**

| Variant | 2031 EPS | Exit value 20x | Dividends | IRR at $266.00 | 15% entry |
|---|---:|---:|---|---:|---:|
| Report convention | 20.385 | 407.70 | flat $0.88 | **9.20%** | **$205.65** |
| Fiscal 2031, no dividend | 20.90 | 418.00 | none | 9.46% | $207.82 |
| Fiscal 2031, flat dividend | 20.90 | 418.00 | $0.88/yr | **9.74%** | $210.77 |
| Fiscal 2031, growing dividend (8% payout on base path) | 20.90 | 418.00 | $0.99→$1.67/yr | 9.86% | $212.04 |
| Sep-2031 trailing, no dividend | 20.385 | 407.70 | none | 8.92% | $202.70 |

- **Decomposition at $266.00:** endpoint (trailing → fiscal, flat dividend) **+0.54 pt IRR / +$5.12 entry**; dividends (none → flat $0.88, fiscal endpoint) **+0.28 pt IRR / +$2.95 entry**; growing vs flat dividend **+0.13 pt / +$1.28** [D]. Equivalent entry at the same 20x: fiscal endpoint + dividends = $210.77; + stakes = §3.6. The operative band stays at the Nov 22 convention **$205**; the fiscal-plus-dividend variant is the filing-consistent upper end shown for decision.
- Formula: IRR solves 266 = exit_value/(1+r)^5 + Σ d_y/(1+r)^y; entry15 = exit_value/1.15^5 + Σ d_y/1.15^y.

### 3.3 Scenario table (endpoints unchanged; exits at 20x)
| Case | 2031 owner EPS | Exit value | IRR at $266, no div | IRR at $266, flat $0.88 div | 15% entry (no div / flat div) |
|---|---:|---:|---:|---:|---:|
| Bear | 11.70 | $234.00 | −2.53% | −2.18% | $116.34 / $119.29 |
| **Base** | **20.90** | **$418.00** | **9.46%** | **9.74%** | **$207.82 / $210.77** |
| Bull | 26.83 | $536.60 | 15.07% | 15.32% | $266.79 / $269.73 |
| Consensus path | 25.57 | $511.40 | 13.97% | 14.23% | $254.26 / $257.21 |
| Video-risk | 16.42 | $328.40 | 4.30% | 4.61% | $163.27 / $166.22 |

- Report-convention (trailing Q3-31 endpoint + flat dividend) base IRR at **$266.00 = 9.20%**, entry **$205.65**; at the Dec 13 price $273.47 it was 8.59%; at the Nov 22 price $265.29 it was 9.26% [D].
- Exit-multiple sensitivity (base, report convention, flat dividend): 18x IRR 6.94% (entry $185.38); 20x 9.20% ($205.65); 22x 11.28% ($225.92); 24.5x 13.69% ($251.26) [D].
- The video-risk scenario at 4.30% is below the 10-year Treasury (4.84%) — recorded only.

### 3.4 Gate screen — same basis at both prices
Owner P/E = price / same owner EPS; PEG = P/E / growth (2027-base growth 10.64% from $13.95 to $20.90 over 4 yrs; TTM-base growth 14.07% from $10.823 to $20.90 over 5 yrs; both below the 20 cap) [D].

| Basis | Price | P/E | PEG | Gate |
|---|---:|---:|---:|---|
| 2027 base ($13.95) | $266.00 | 19.07x | 1.79 | Pass (≤25x, ≤2.0) |
| 2027 base | $205.65 (entry) | 14.74x | 1.39 | Pass |
| TTM Sep-26 ($10.823) | $266.00 | 24.58x | 1.75 | Pass (narrow on P/E) |
| TTM Sep-26 | $205.65 (entry) | 19.00x | 1.35 | Pass |

- Veto thresholds at these bases: 2027 base — P/E 25x above **$348.75**, PEG 2.0 above **$296.72**, 30x above $418.50; TTM — P/E 25x above **$270.58**, PEG 2.0 above **$304.49**, 30x above $324.69 [D]. At $266 the gate passes on both bases; the P/E veto on TTM is only $4.58 above the price.
- **Reverse DCF** (report convention, flat dividend): to earn 15% at $266 the exit value must be ~$529.1 (EPS $26.45 at 20x), requiring ~17.4%/yr owner-EPS growth from the 2027 base over four years (19.6%/yr from TTM over five years); at 22x 14.6%/yr; at 24.5x 11.5%/yr [D].
- **Re-rating (18x):** 6.94% (report convention, flat dividend) at $266 [D].
- **Stress cases** (report convention, flat dividend, at $266): S1 EPS flat at 2027 $13.95 and 18x → exit $251.1, IRR −0.81%; S2 base exit EPS −15% at 20x → $346.5, 5.73%; S3 both → $311.9, 3.55% [D].

### 3.5 Informational lines at the 4.84% Treasury (base, report convention, flat dividend)
- Trim line (10-yr + 3% = 7.84%): **$283.07**.
- Sell-most line (10-yr + 0% = 4.84%): **$325.72**.
These are price outputs, not bands; the 15% entry at $205.65 is unchanged.

### 3.6 Separate stake sensitivity (not in the operative band)
- **Rule basis:** equity stakes are stripped from core EPS (done: equity marks excluded) and credited separately at book in the exit value.
- **Book inputs at 2026-09-30:** marketable equity $90,384M (including $75,200M sale-restricted SpaceX) + non-marketable securities carrying $135,230M (measurement-alternative $128,169M with cost $48,595M and cumulative upward marks $88,784M; primarily one private company) = **$225.6B gross** [F]. The prior file's $218.9B gross used the 13F SpaceX value ($83.7B) instead of marketable equity; either way the gross is book/carrying, not a market value of the private stakes.
- **Prior convention (kept for continuity):** gross $218.9B, assumed 21% tax on gains ≈ $35.6B → net **$183.0B**; over ~12.2B shares = **$15.0/share**; PV at 15% over 5 years = **$7.46**; report-convention entry **$205.65 + $7.46 = $213.11**; IRR at $266 rises 9.20% → **9.98%** (at $273.47: 8.59% → 9.37%). FY2031 + flat dividend entry with stakes: $210.77 + $7.46 = **$218.23**.
- **Filed-gross variant:** $225.6B gross less 21% tax on the disclosed non-marketable gains only ($88.784 − $9.210 = $79.6B; SpaceX cost basis not disclosed) = tax $16.7B → net **$208.9B** over 12.368B diluted shares = **$16.8/share**; PV $8.34 → report-convention entry **$213.99**, FY2031 + flat dividend **$219.1**. Range across assumptions: **+$7.5 to +$8.3 entry**.
- **Caveats (do not double count):** (1) stakes are already excluded from core owner EPS, so crediting them adds asset value once, not earnings again; (2) Waymo is consolidated in Other Bets and is not a separate stake (its losses sit in core; no Waymo value added); (3) the 21% tax on gains is an assumption and SpaceX's cost basis is undisclosed; restricted SpaceX shares ($75.2B) are not freely saleable; (4) non-marketable carrying value includes unrealized upward marks ($88.8B) not a market bridge; (5) Crux AI backing and related-party backlog are liabilities/contracts, not netted against the stake credit; (6) **this sensitivity is not adopted** into the $205 band: the operative band stays $205 and the $212–213 figure is pending confirmation.

---

## Expiry
This refresh, the $205 band (and the $213 stake-credit variant), the 20x exit and the gate reading expire at the **Q4 2026 earnings print on Feb 3, 2027** (and the 10-K filing). Before then, only a new material filing or a price crossing the band would warrant another refresh; none was found as of Dec 16, 2026.

---

## Not verified / open
1. Q4 2025 amortization and the 2025 10-K notes (VIE detail, SBC detail, debt maturity ladder) not re-read; carried from Nov 22.
2. Alphabet IR news page could not be read (Cloudflare); Dec 13–16 news relies on the EDGAR submissions index and the prior file. The Form 144 of Dec 1 and the Dec 1–16 Form 4 details were not read.
3. Consensus (2026/2027) and the Q4 2026 consensus estimates are carried from Nov 22/prior notes; `estimates.yaml` is empty. Q4 print date Feb 3, 2027 is carried from a secondary source.
4. The 10-year median P/E (27.5x) is carried from the prior file and not rechecked.
5. Preferred conversion share range (42.8M–53.75M) is from the audit; individual Series A/B share counts ($/$ conversion) were not recomputed beyond the filed rates.
6. Revenue backlog "just over 55% recognized within 24 months" and segment growth figures are from the 10-Q/DB as shown; Q3 segment operating income and full segment table are carried from the prior file (not re-exported this session).
7. The stake-credit tax rate (21%), prior gross ($218.9B), share count (~12.2B), and the treatment of restricted SpaceX value are assumptions; non-marketable securities have no market-value bridge.
8. The securities class action (reported Dec 5), the Crux AI–Meta deal headline, the Georgia campus headline, and the "Gemini agent for businesses" rollout remain headlines only; not researched further.
9. Historical prices before Dec 9 were not re-pulled; the DB price series used starts Dec 9, 2026.

## Sources
- SEC EDGAR: Alphabet Q3 2026 Form 10-Q, accession `0001652044-26-000084`, filed 2026-10-29 (`goog-20260930.htm`), and CIK 0001652044 submissions index (fetched 2026-12-17T03:59Z).
- Project audit: `docs/project/research-audit/GOOGL-earnings.md` (2026-12-16), `docs/project/research-audit/01-03.md`.
- Terminal DB read-only: `prices` GOOGL close $266.00 (2026-12-16, Tiingo); `treasury` DGS10 4.84% (2026-12-15, FRED); `quarters` Q4 2025–Q3 2026.
- Prior report: `companies/phase_research/Group-1-Hyperscalers/GOOGL-Phases-1-4-Nov22-2026.md` (Nov 22 body + Dec 13 refresh).
- Carried secondary sources from the prior file: Benzinga (Q4 date/estimates), Yahoo Finance (consensus), FourWeekMBA (stake write-ups), Schwab/Newsfile (Dec 5 class action), Finimize headlines.

*Research only.*
