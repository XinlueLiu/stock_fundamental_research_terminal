# 12. Data review log

Lue's company-by-company check, started December 24, 2026 (decisions 309, 310). Each entry says what was
wrong or missing, what the filing says, **why our process let it through**, and the check that would have
caught it. After all 32, this file decides what to change in the framework (Phase 2 rules, 09 and
`terminal check`), so that a new company comes out right without a third-party site.

**How to use it**

- Read this file before starting the next company: look for the same causes there first.
- Write the entry before the company's commit. Keep it short. The filing decides, never Qualtrim.
- The step-by-step checklist is [11](11-company-review.md); this file holds what it missed.
- Name the cause by its letter and rule below; add a letter when a new kind turns up, and give it a rule.

## Steps for each company

One fresh agent per company; it edits, the lead reviews and commits. Nothing else runs in the repo.

1. **Read** this file's rules, run `terminal consistency <T>`, and read the company's company.yaml, kpis.yaml and latest report, and 05's lines on it.
2. **Our side.** List every blank on every tab and view (`terminal gaps`, the site, `null_reason`). Tie the
   latest quarter and year to the printed statements: revenue, operating income, net income to
   holders (over diluted shares it gives EPS), operating cash flow, capital spending, cash, each
   borrowing line, stock pay, dividends, buybacks. Cash and debt must cover the same entities
   (decision 311). Look at "Other costs" over 3%.
3. **Qualtrim's side**, on its signed-in page in the browser tools, only the calls that page makes (04).
   Read by script and write `companies/<T>/crosscheck/qualtrim-<date>.yaml` by script: revenue, net income, EPS,
   EBITDA, free cash flow, stock pay, SG&A, cash, debt, dividends, buybacks and every KPI chart.
   Compare by script; look only at differences over 1%, and name the filing line behind each.
4. **Fix** from official sources (309, 310): a rule or tag, not a typed number, wherever one exists.
   **One-offs:** read every quarter's results text and non-GAAP table for write-downs, gains or losses on sales,
   restructuring and deal costs that are missing from `adjustments.yaml`. Enter the clear ones that fit the
   company's approved policy without asking, and list them in the report. Ask on unclear ones, such as a
   "one-time" cost that returns every year (Lue, December 25, 2026).
5. **KPIs:** keep one only if it tests the story, drives a case or feeds a warning sign (309).
6. **Cases:** does any corrected figure feed the case script or scenarios.yaml? If so, stop and report the
   effect; the lead takes it to Lue. Never change a case on the way.
7. **Checks:** `terminal check <T>`, pytest, node, Ruff, one full `terminal site` at the end, other companies
   unchanged, the changed cards looked at once in the browser.
8. **Write** the entry below, 05, 06. Report under 300 words. List any figure or claim not read directly in
   the named document.

**Disk space.** The database is 2.6 GB, and a full disk stopped SNPS's review for 52 minutes without an error
(December 25). Do not copy it: export the few rows needed for a before and after comparison to a small file.
Check `df -h .` first, and delete your own large temporary files and stop your helper servers at the end.

### The lead's part (Lue, December 25, 2026)

1. Start one fresh agent per company, in the order in [05](05-open-items.md), pointing it to the steps above.
   It reads this log first, so it looks for mistakes already seen.
2. When it reports, read the diff and check at least one changed number against the filing.
3. If a corrected number affects a Bear, Base or Bull case, stop and ask Lue before changing the case.
4. Commit that company on its own, update the progress line in 05, then start the next with a fresh agent.
5. If the review found a new cause, add it below, automate it where possible, and check every finished company
   for it before starting the next (Lue, December 25, 2026).
6. Give Lue a short summary: what was wrong, what changed, whether a case is affected, commits to push.

Lue may compact the lead's chat while an agent runs. To pick up again: this file, the progress line in 05,
`git log` and `git status` (uncommitted files belong to the company in progress).

## After all 32: the test (Lue, December 25, 2026)

1. Turn the causes into framework rules and automatic checks. Started: the rules below (decision 315).
2. Choose a company we do not have. Do its phase research and add it with official sources only, without
   opening Qualtrim. Commit that version, so the result cannot be adjusted afterwards.
3. Only then compare it with Qualtrim, and log every difference here with its cause.
4. Pass: every difference is a definition or Qualtrim's error. If one is ours, fix the framework first,
   then the number, and test again with another company.

## The rules

One list for every company (decision 315). Letters are the causes that the entries below cite. `terminal consistency [T]`
checks what a script can. **Part** means it checks only what the last column says; **read** means it checks nothing. A
clean run is therefore not a finished review: the part and read rules still need the filing.

| Rule | In plain words | Causes, decisions | Seen at | Who checks |
|---|---|---|---|---|
| R1 | Net income on the card is after preferred dividends and outside owners' share, and over diluted shares gives the EPS shown. The share count is the printed one, not net income over EPS | F, P; 316 | BAM, BN, GE, TCEHY | Automatic |
| R2 | The year and its quarters follow one accounting basis, and the fourth quarter equals the company's own release. Check the latest quarter and year in both the filing and the release. Every results filing has its release on disk. A year restated twice is read as it stood beside its own nine months | L, Q, U; 309.4, 312, 320, 323, 322 | TSM, SNPS, BN, META, SPGI | Part: Q4 revenue, net income, EPS and share count where the release is on disk; a quarter that mixes a restated and a first-filed figure, either way round; counts results filings with no release saved |
| R3 | Debt is every borrowing line on the balance sheet. A missing tag is zero only when no such line is printed and the notes name no loan. Loans due within a year may be in the debt note alone: add up its parts | F, G | BAM, TSM, AMZN | Part: printed lines, and loans the debt note tags; for foreign filers, tags only |
| R4 | Cash and debt cover the same entities; the card says what is left out | K; 311 | BN, BAM | Part: lists the lines, a person decides |
| R5 | A cash flow figure is the printed line, whichever tag carries it, and one line through all years. Free cash flow takes off software, also where it is a line of its own; `company.yaml` `software` says where it is | F, O; 310.3, 314, 324 | ROAD, SNPS, MA | Part: 10-K and 10-Q filers, against the printed statement; for the others only that `software` is filled in |
| R6 | After a sale, every line added together leaves the sold business out. A change that did not touch a line does not blank it. Read every 8-K from the sale to the first 10-Q after it: old quarters are often printed there | J, N, U; 313, 322 | SNPS, BN, SPGI | Part: flags the periods; the note must be read |
| R7 | The costs drawn reach the total. "Other costs" over 3% is named on the card. A fourth quarter over 1% off, after three that add up, means the year was read from another figure | A, F; 310.1, 310.5 | GE and 13 others, NFLX | Automatic |
| R8 | Every blank card and every hole in a line is filled from a printed line or a yearly note, or says why it is blank. Before a figure is worked out or called not printed, read the fullest document of that period, not the press release | B, C, D, P; 309.5, 310.2 to 310.4, 316 | GE, ROAD, SNPS, TCEHY | Part: finds the blanks; whether the reason is true needs the filing |
| R9 | Each write-down, sale gain, restructuring, deal cost or settlement is in `adjustments.yaml` or named there as left in. Gains, losses and impairments on stakes in other companies are always taken out | 321 | BAM, SNPS, MSFT | Part: tagged items over 2% of pre-tax income |
| R10 | A KPI keeps one definition: at each release, compare its year-ago figure with ours. Drop only what the change touched. No part is negative or larger than its whole. A fourth quarter never takes a restated year less nine months as first filed. A figure read from a sentence is this quarter's, not the year-ago or the year-to-date one, though the page may split a word. After a change of presentation, look for an 8-K (Item 7.01) that prints old quarters again. A stacked chart shows every part, and its title says what the filing measures | I, J, O, Q, R, S, T, U, V; 319, 320, 323 | BAM, BN, ROAD, MSFT, META, AMZN | Part: sums, restated tags, steps in steady lines, fourth quarters on two bases, parts missing from a stack, and a split filed under the axis's older name. The title is read |
| R11 | A filed figure quoted by a case still equals the current one, or the case says why not | | SNPS, ROAD | Part: the base year's owner EPS |
| R12 | Every filing used describes the same business | H | BAM, ROAD | Part: 6-K figures among 10-Q ones |
| R13 | Every page cited was opened in that review; the report lists what was not | M | TSM | Read |
| R14 | Each nightly step has run for each kind of filer: 10-Q, foreign, not on EDGAR | E | CNSWF, SAFRY, TCEHY | Read |
| R15 | Official sources only; every KPI tests the story, drives a case or feeds a warning sign; guidance is logged against results | 309.1 to 309.3, 309.6, 309.7 | all | Read |

**Accepting a finding.** `accepted_findings` in company.yaml: rule, item, periods (a list or `all`) and a reason with its
filing. It covers those periods only, and one that no longer matches is itself reported. `reviewed: <date>` marks a company
read under every rule; `terminal consistency --gate` fails while such a company has an unexplained finding.
Never accept a finding to make the gate pass.

**Status of the thirteen reviewed companies, December 25, 2026.** ✓ = read in the filing; s = by the script, nothing found;
n = nothing to check.

| Rule | GE | BAM | BN | TSM | SNPS | ROAD | TCEHY | NFLX | MSFT | META | AMZN | SPGI | MA |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| R1, R7, R8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| R2 one basis, Q4 = release | s | s | ✓ | ✓ | ✓ | s | ✓ | ✓ every quarter | ✓ every Q4 | ✓ every quarter from 2016Q4 | ✓ every quarter from 2016Q4 | ✓ every quarter from 2016Q4 | ✓ every quarter |
| R3 debt lines | ✓ | ✓ | ✓ | ✓ | s | s | ✓ | ✓ | ✓ every period | ✓ every note, latest quarter | ✓ every period | ✓ every period | ✓ every note, latest quarter |
| R4 same entities | ✓ | ✓ | ✓ | ✓ | ✓ | s | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| R5 printed cash flow line | ✓ | ✓ | ✓ latest nine months, 2025 | ✓ latest nine months, 2025 | s | ✓ | ✓ every period | ✓ every period | ✓ every period | ✓ from 2016Q4 | ✓ from 2016Q4 | ✓ from 2016Q4 | ✓ every quarter |
| R6 sold business | ✓ | n | ✓ none | ✓ none | ✓ | n | ✓ none | n | n | n | n | ✓ | n |
| R9 one-offs, every quarter's results | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ from 2016Q4 | ✓ from 2016Q4 | ✓ from 2016Q4 | ✓ from 2016Q4 | ✓ from 2016Q1 | ✓ from 2016Q1 |
| R10 KPI definitions | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| R11 case inputs | n | n | n | n | s | ✓ | n | n | ✓ | n | ✓ | n; start on another basis, for Lue | n; start 1.5% low by its own definition, for Lue |
| R12 same business | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| R13 cited pages | ✓ by script, all figures | ✓ | ✓ | ✓ | part | part | ✓ by script, all figures | ✓ by script; 50 older figures by hand | ✓ by script; 28 call figures not reopened | ✓ by script, every typed figure | ✓ by script, every typed figure | ✓ by script, every typed figure | ✓ by script, every typed figure |
| R14 nightly steps | ✓ 10-Q | as GE | as TSM | ✓ foreign | as GE | as GE | as CNSWF | as GE | as GE | as GE | as GE | as GE | as GE |
| R15 KPIs against warning signs | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

R11 is n where fiscal 2026 is not fully filed. R13 at SNPS and ROAD: fourth quarters and some older KPI rows were worked out or
read by script, not opened one by one. R14 ran fetch, archive, build, filings and check on a small copy with no network, for
GE, TSM and CNSWF (not on EDGAR). Not run: downloads, prices and publishing, which the tests cover with fake servers.

## Software in free cash flow, all 32 companies (December 26, 2026; decision 324)

| Where the filings hold it | Companies | Free cash flow |
|---|---|---|
| A line of its own | MA, SNPS (to fiscal 2023), ASML (intangible assets, mostly software) | Changed: now takes it off |
| Inside the property line | AAPL, AMZN, AXON, BAM, CEG, GE, GFL, ISRG, MSFT, V, VMC, WM; SAFRY (three lines added up) | Already took it off |
| No line or amount | AVGO, BN, BRK-B, CNSWF, CP, INTC, MLM, NFLX, QCOM, ROAD, SPGI | Nothing to take off |
| A line that mixes it with something else | CDNS, GOOGL, META, TCEHY, TSM | Not changed; for Lue in 05 |

- **Read:** the investing section of every saved 10-K and 10-Q since 2016 for the companies that file them; for the foreign ones the latest annual report, the latest quarter and an older year where it is on disk.
- **ASML:** 2025 EUR57.6M and 2026Q3 EUR33.9M. In US$: 2025 $12,950M → $12,884M, 2026Q3 $13,103M → $13,064M. The quarters were typed from ASML's statements and add up to its years.
- **SNPS:** $2M to $4M a year up to fiscal 2023 (FY2022 $1,602.3M → $1,599.8M). Nothing since, so 2025 and 2026 are the same.
- **GE** printed software apart from 2019 to April 2023, before our first quarter. **SPGI** keeps its software in other non-current assets and does not say which cash flow line paid for it.
- **Compared before and after by script:** all 32 companies, 5.4 million stored values. Only free cash flow and figures built on it moved, at these three companies.

## GE (December 24, 2026): done

| Item | Before | Now, with source | Cause |
|---|---|---|---|
| Operating income | Blank | $2,427M in 2026Q3: revenue less every printed operating cost (10-Q statement of operations). The rebuild from pre-tax profit is within $2M in all 15 quarters | B |
| EBITDA | Blank | $2,763M in 2026Q3. Starts in 2023Q3: no earlier depreciation is filed without GE Vernova | B |
| SG&A | Missing, unsaid | $1,114M in 2026Q3 (10-Q) | A |
| Stock pay | Blank | $192M, $286M, $325M for 2023-2025 (10-K note). The equity statement's quarterly credit is another measure ($371M in 2025), so it is not used | C |

- **Changed December 25 (R1, cause F):** net income is after preferred dividends. 2023 $9,188M (was $9,482M); quarters $7,363M,
  -$25M, $261M, $1,589M. Owner EPS is unchanged. The first quarter was filed as $7,360M, before a restatement.
- **Added December 26 (cause U): cash and debt of 2024Q1,** blank → $15.0B and $20.2B, net debt $5.2B. The 8-K of June 21, 2024 (0000040545-24-000166) prints March 31, 2024 without GE Vernova, to $0.1B.
  Same lines as the other quarters: its "As Reported" column is the 10-Q's $18,447M, $1,032M and $19,493M. The line includes restricted cash, as in every quarter. It has no other date, so
  2023Q1 to Q3 stay blank. Our note said no filing restates it.
- **Warning signs:** cash as a share of adjusted earnings has a chart (87% in 2026Q3; the sign is 90%). CFM56 retirements
  (sign: 3%) are only spoken on GE's calls, 1.5% to 2% for 2026, so they are read by hand in the transcripts.
- **Our choice, worth knowing:** free cash flow starts from the continuing businesses' cash flow, as GE does.
- **Differences that are Qualtrim's:** 2023Q1 and Q4 revenue still hold GE Vernova; 2025Q3 revenue is $12,221M
  against $12,181M filed; SG&A before 2025Q3 is not the filed line; free cash flow uses total cash flow; EBITDA
  includes other income; 2025 segment figures mix the old and new segments.
- **KPIs:** all four of Qualtrim's were already there. None added.
- **Readings:** `companies/GE/crosscheck/qualtrim-2026-12-24.yaml`.

## BAM (December 25, 2026): done

| Item | Before | Now, with source | Cause |
|---|---|---|---|
| Net income | $2,999M in 2026Q3, before outside owners' share; all 11 quarters wrong | $2,645M, the common stockholders' line that gives EPS of $1.64 (10-Q). Years: $2,168M, $2,485M | F |
| Debt | 0 or blank to 2025Q3; $2,951M and $4,084M in 2026Q1-Q2 from a note | $251M (2024Q4) to $5,987M: the balance sheet's borrowing lines. 2026Q1-Q2: $2,929M, $4,055M | F, G |
| Operating income, EBITDA | Blank | $1,317M and $1,377M in 2026Q3: revenue less every printed cost. The rebuild from pre-tax profit matches in every quarter | B |
| Pay | Not shown, though the largest cost | $513M in 2026Q3 (10-Q), its own part of the costs chart | A |
| Cash, 2024Q2 | $10M, of the old BAM Ltd that held 25% | $1,931M (10-Q cash flow statement); 2024Q1 and Q3 filled too | H |
| Free cash flow, 2024Q2 | Blank: a wrong half-year capex was left out, with nothing in its place | $393M: capex is nine months less Q1 and Q3 | B |
| Fee-bearing capital | $672B to $682B looked like growth | $695B to $682B on one definition, a fall (recast workbook) | I |

- **Changed the same day (decision 311):** debt leaves out what consolidated funds owe, as their cash is already
  out. 2024Q4 $0 (was $251M); 2025 by quarter $235M, $743M, $1,486M, $2,478M; 2026 $2,478M, $3,466M, $4,311M
  (was $5,987M). Net debt $3,654M (was $5,330M), EV/EBITDA 20.2x (20.6x), net debt / operating income 0.9x
  (1.3x), return on capital 26.6% (23.6%).
- **Typed rows audited:** 172 against the documents they cite: 170 confirmed, 2 worked out, 0 wrong.
- **Why net income survived our checks:** the EPS check had its own net income to common, so it passed, and
  05 called the difference from Qualtrim "a definition". A difference may be called that only after the
  filing line behind each figure is named.
- **Owner EPS did not change:** it starts from filed EPS, which was right.
- **Differences that are Qualtrim's:** late-2024 cash, stock pay, dividends and cash flow mix two entities;
  2025Q3-2026Q2 revenue is under the printed totals; debt is corporate borrowings only until 2026Q2; EBITDA
  holds the $2.0B Oaktree gain.
- **KPIs:** Qualtrim's nine were all there. Added: capital by strategy, BN's insurer against everyone else,
  capital deployed, fee revenues by source. Skipped: capital raised by strategy, and carried interest received
  (one quarter only).
- **One-offs entered later the same day (Lue):** Q3 2026's $140M goodwill write-down and $88M gain on Oaktree stakes
  sold to BWS. Owner EPS of the quarter is $0.43 (was $0.40). Tax and outside owners' share are not stated.
- **Readings:** `companies/BAM/crosscheck/qualtrim-2026-12-25.yaml`.

## BN (December 25, 2026): done

| Item | Before | Now, with source | Cause |
|---|---|---|---|
| Net income | $1,305M in 2026Q3, before preferred dividends; all quarters and years | $1,263M, "Net income available to shareholders" (6-K, note 12), which gives EPS of $0.54. 2025: $1,140M, was $1,307M | F |
| Cost of revenue | Years only, a narrower note line ($28,351M in 2025), so gross margin read 62% | "Direct costs": $16,211M in 2026Q3, $56,973M in 2025. Margin 24% in 2025, after wages, overhead and depreciation. Starts in 2020: earlier costs left depreciation out | F |
| SG&A | $5,131M in 2025, beside the costs | Not shown apart: it sits inside direct costs | F |
| Stock pay, FCF ex-SBC | Blank | $29M in 2026Q3, BN's share, from its reconciliation of distributable earnings (DE); years from 2022 | C |
| Dividends | Blank | $160M in 2026Q3, common only (6-K, MD&A) | A |
| Buybacks | Blank for years, each Q4 and 2023Q2 | $1,009M in 2025 (annual report), $36M in 2023Q2 | A |
| DE and its parts | From 2025Q1 | From 2023Q1. The 2026 revision changed no DE line | J |
| Operating income, EBITDA | Blank, no reason | Still blank, with a reason on the card | D |

- **Changed the same day (decision 311):** cash is BN's own, $2,148M in 2026Q3 (was the group's $14,238M), so net
  debt is $13,908M (was $1,818M) and enterprise value $111.0B (was $98.9B). It starts in Dec 2022.
- **Typed rows audited:** 359 against the documents they cite: 343 confirmed, 16 worked out, 0 wrong. The two Q4
  annuity sales start from yearly totals read in the insurer's annual report, not its 20-F (too large to open).
- **Changed later the same day (R2, cause L):** Q4 EPS and shares are the releases'. Working them out from the year and nine months
  gave 2,577M shares for Q4 2024 against 2,384M, because dilution differed. EPS 2023 to 2025: $0.28, $0.167, $0.30 (were
  $0.276, $0.152, $0.296). BN's own debt of 2016, $4,500M, is filled in.
- **Why operating income stays blank:** revenue less costs would give $4,457M in 2026Q3, but outside owners
  hold most of those businesses and the insurer is left out. EV/EBITDA would read about 3.5x and look cheap.
- **Debt was right:** $16,056M is what BN itself owes. Another $266.0B has no claim on BN.
- **New notes under card titles** (`card_notes`) say which figures are the whole group's.
- **The cases did not change:** no input in scenarios.yaml or `scripts/bn_dec2026.py` moved.
- **Differences that are Qualtrim's:** debt is the whole group's; net income is before preferred dividends;
  2025Q4 revenue is $21,184M against $20,156M filed; 2025Q4 cash flow, dividends and buybacks are 0; 2026
  figures are up to 3% under the filings; cash changes definition between quarters.
- **KPIs:** 12 charts (were 5). Added: BAM and direct investments, operating businesses with property, listed
  stakes at market value, the insurer's gains, its assets and annuity sales, carried interest not yet
  received, BN's own cash and credit lines. Skipped: net capital value per share (management's own
  estimate) and revenue by segment (whole businesses).
- **Readings:** `companies/BN/crosscheck/qualtrim-2026-12-25.yaml`.

## TSM (December 25, 2026): done

| Item | Before | Now, with source | Cause |
|---|---|---|---|
| Debt | $24.2B in 2026Q3: bonds and nothing else | $32.4B (NT$1,031.6B): bonds, bank loans and NT$213.2B due within a year (6-K balance sheet). Every period | F, G |
| Net income, Q4 of 2021-2024 | NT$162.0B, 272.3B, 252.0B, 359.8B | NT$166.2B, 295.9B, 238.7B, 374.7B (annual statements less nine months) | L |
| EPS, same quarters | NT$6.25, 10.50, 9.72, 13.88 | NT$6.41, 11.41, 9.21, 14.45, as TSMC released | L, M |
| Net income by year | 20-F basis: 2024 NT$1,158.4B | NT$1,173.3B, EPS NT$45.25. Tax, equity and current liabilities too, 2016-2024 | L |
| Q4 platform and node shares | Rounded to whole percent | Exact, from the revenue note | C |
| Revenue by customer headquarters | Blank in every Q4 | Filled, same note | C |

- **Why it survived:** each year tied to the 20-F and each quarter to the 6-K. Nothing checked that the
  worked-out fourth quarter gave the EPS TSMC had released. A test now does for 2021-2025. The debt note in
  company.yaml listed the borrowing lines, but the rule took the first tag it found.
- **Printed in TSMC's Q4 earnings releases** (net income NT$B, EPS NT$): 2021 166.23, 6.41; 2022 295.90, 11.41;
  2023 238.71, 9.21; 2024 374.68, 14.45; 2025 505.74, 19.50. All equal ours. Releases: [2021](https://investor.tsmc.com/english/encrypt/files/encrypt_file/reports/2022-01/fe51d434f0c82c3451fc0716c3f311ef149e4454/4Q21EarningsRelease.pdf), [2022](https://investor.tsmc.com/english/encrypt/files/encrypt_file/reports/2023-01/1a8d67b6664e51d49cbbbd2b16fcd2ec36b3acab/4Q22EarningsRelease.pdf), [2023](https://investor.tsmc.com/english/encrypt/files/encrypt_file/reports/2024-01/b65d7a92d8dc9da3f66817946d941401fa4b2cda/4Q23EarningsRelease.pdf), [2024](https://investor.tsmc.com/english/encrypt/files/encrypt_file/reports/2025-01/cc4e1dec3474f69109d5455fbf8939c3e3cd5a71/4Q24EarningsRelease.pdf), [2025](https://investor.tsmc.com/english/encrypt/files/encrypt_file/reports/2026-01/3e49621566a3ca53bdf8aee2586929b666c17fd6/4Q25EarningsRelease.pdf).
- **Not read directly:** Q4 share counts, capital spending since January and growth rates are worked out. FY2018's
  filing date is approximate. The Q3 2024 capital budget, "slightly higher than US$30 billion", is typed as 30.
- **Still blank:** quarters before 2021 (no typed reports) and stock pay before 2019 (not tagged).
- **Cases:** no input changed; net cash of $94.0B was built from the full balance sheet. The survival sum used
  the wrong debt: corrected (Lue: yes), $20.3B is left, not $28.5B.
- **Small moves:** EV/EBITDA 15.4x (was 15.3x), return on capital 54.7% (was 58.1%), median daily P/E since
  February 2022 26.2x (was 26.8x).
- **Differences that are Qualtrim's:** one exchange rate for all history; Q4 net income mixes the two bases in
  2021, 2022, 2024 and 2025 (2025Q4 NT$485.5B; TSMC released NT$505.7B); debt is the long-term part only; cash
  adds marketable securities; EBITDA adds other income; free cash flow in 2023Q4 and 2026Q3 matches no
  printed figure; SG&A is in untranslated NT$.
- **KPIs:** 12 charts (were 8). Qualtrim's four were there. Added: revenue growth and gross margin
  against guidance, growth of the capital budget, wafer shipments with revenue per wafer. TSMC guides in
  US$, so those two show percent (decision 260). Skipped:
  monthly revenue (the quarter follows within days) and the largest customers (once a year).
- **Readings:** `companies/TSM/crosscheck/qualtrim-2026-12-25.yaml`, in NT$.

## SNPS (December 25, 2026): done

Synopsys sold Software Integrity in 2024 and restated its income statement without it, but never its cash flow.

| Item | Before | Now, with source | Cause |
|---|---|---|---|
| Cash flow, capex, stock pay, buybacks, 2023Q1-Q2 | Blank | Operating cash flow $114.8M and $702.9M, free cash flow $71.3M and $655.1M (10-Qs, as first filed; the later filings repeat the same half-year) | J |
| Operating and free cash flow, 2016Q1 to 2018Q3 | Blank | $586.6M in FY2016, $634.6M in FY2017. Same line, older tag | F |
| EBITDA | FY2023 $1,520.4M, FY2024 $1,650.8M | $1,468.4M and $1,634.5M: the sold business's depreciation comes off (Note 3) | N |
| EPS 2023Q1; assets and equity 2023Q1-Q3, 2024Q1 | Blank | $1.75; as filed | J |
| Q4 EPS | 2017 -$0.77, 2018 $1.65, 2020 $1.25, 2022 $0.98, 2023 $2.25, 2024 $7.13 | -$0.80, $1.66, $1.26, $0.99, $2.26, $7.14 (Q4 releases) | L |
| Buybacks in quarters with none | Blank, 2026Q2 too | $0; 2026Q2 $262.5M | D |
| China revenue 2023Q1 | $197.8M, with the sold business | $191.5M | I |
| Backlog before 2024Q2 | Joined to the new series | Its own dashed line; October 2023 is $8.1B without the business, $8.6B with it | I |

- **Still blank:** depreciation and EBITDA of 2023Q1-Q2 (the sold business's share is given for the half-year only);
  current assets and liabilities of 2023Q1-Q3 and 2024Q1 (its assets were moved between lines); dividends (none paid).
- **Cases and survival:** no input changed. Later the same day Q4 FY2026's one-offs were entered: restructuring
  $149.3M and deal costs $5.5M, at 18%. FY2026 owner EPS is $11.12 (was $10.46); no case return moved.
- **One-offs before FY2024 (Lue, December 25):** restructuring in every quarter that has it, and all five "Legal matters" items
  of its releases: 2017Q2 -$38.0M, 2017Q4 +$30.4M, 2018Q3 -$26.0M, 2019Q1 +$18.0M, 2021Q3 +$1.5M. Owner EPS FY2016 to FY2023:
  $1.78, 1.08, 3.05, 3.62, 4.46, 4.99, 6.35, 8.24. No case moved.
- **Worth knowing:** Q4 FY2024 depreciation includes a $53.5M write-down, which EBITDA adds back.
- **Differences that are Qualtrim's:** 2023Q1 and Q4 revenue, R&D and SG&A hold the sold business; EPS 2019Q1 is $0.82
  against $1.01 filed; debt leaves out short-term debt; cash adds short-term investments; EBITDA adds interest
  income and gains; 2024Q4 free cash flow uses older capex.
- **KPIs:** 11 charts (were 7). Added: revenue by region, growth without Ansys, quarterly sales against guidance, the
  full-year guide. Extended: the backlog due within 12 months and the part not yet assigned, the "Other" product
  group, both segments' margin. Qualtrim's segment margins, product groups, types and regions match.
  Left out: its "recurring revenue", which is in no filing or release read; use of AI agents, not disclosed.
- **Not read directly:** fourth quarters of KPIs are worked out from the year; product groups from shares filed to 0.1 point.
- **Readings:** `companies/SNPS/crosscheck/qualtrim-2026-12-25.yaml` (replaces December 7).
- **Added later the same day (decision 321): five gains and losses on stakes,** 2017Q1 -$1.3M, 2024Q1 +$55.1M, 2025Q2 -$2.4M, 2025Q3 -$1.2M,
  2026Q4 -$9.7M, at Synopsys's own rates. Owner EPS FY2017 $1.08 → $1.08, FY2024 10.19 → 9.89, FY2025 6.82 → 6.84, FY2026 $11.12 → $11.16 with
  amortization added back. The case now starts from that figure, $11.164 (was $11.123; Lue): no return, 2031 EPS or 15% price moved.
- **Capital spending 2024Q4, $20.7M, is right.** Decision 320's check reported it as two bases. The 10-Q of September 2025 (0000883241-25-000024)
  prints the nine months again, $118.8M, with no building sales, so the whole $16.3M sale was in the fourth quarter. All periods are before building sales.
- **Added later the same day (Lue): the bridge loan for Ansys.** Its cost, spread over interest from 2024Q1 to 2025Q3 ($75.7M in all), is taken out,
  as Synopsys does. Owner EPS FY2024 $10.01 → $10.19, FY2025 $6.60 → $6.82. FY2026 has none, so the base ($11.123 then), the cases and the survival
  sum stay. ROAD's bridge fee was already out; its small losses on repaid debt of FY2017 to 2021 stay in by policy. BAM and GE have none in
  the years shown.

## ROAD (December 25, 2026): done

| Item | Before | Now, with source | Cause |
|---|---|---|---|
| Depreciation and amortization | FY2023 $82.4M, FY2024 $94.8M, FY2025 $144.0M, FY2026 $169.9M; Q4 of 2023 and 2024 blank | $79.1M, $92.9M, $148.3M, $178.3M (cash flow statement); Q4 $21.3M and $25.5M | F |
| EBITDA, same years | $164.3M, $206.0M, $368.8M, $470.9M; the two Q4s blank | $161.0M, $204.2M, $373.1M, $479.3M; Q4 $66.1M and $71.2M | F |
| Stock pay by quarter, FY2024-FY2026 | Without the employee purchase plan in most quarters, so Q4 took the whole year of it | The stock pay note's total, for example 2025Q4 $10.6M. Years unchanged | F |
| Buybacks | Blank | 2024Q3 $5.3M, 2024Q4 $4.7M, FY2018 $2.6M, 2019Q4 $0.6M | F |
| October 2017 to March 2018 | Balance sheet, EPS and stock pay blank | Filled, partly from the IPO prospectus (page F-38) | H |
| Pretax income 2023Q4 | Blank | $41.2M (Q4 release) | L |
| Adjusted EBITDA, Q4 of FY2018-FY2021, FY2025, FY2026 | Mostly blank | Year less nine months, from ROAD's tables; 2026Q4 $154.9M | B |
| Organic and acquired growth | 11 quarters, "no longer disclosed" from FY2026 | 28 quarters: every 10-Q gives it in dollars | C |

- **Why it survived:** ROAD moved the cash flow line to its own tag in FY2023, and the standard tag stayed in use for a
  rounded figure in the property note. Decision 216 then accepted the blank Q4s as "untagged". The growth split was looked
  for in the releases only.
- **Still blank:** intangible amortization by quarter (yearly only); the growth split of Q4 FY2019 and Q4 FY2023, where ROAD's
  nine months ($34.9M and $91.0M acquired) do not match its three quarters ($45.5M and $113.5M); signed contracts for March
  and June 2023; Piotroski (Lone Star, clears with FY2027).
- **Cases and survival:** no input changed. The script's 35.5% private share, debt and loan limits match the 10-K.
- **One-offs (Lue, December 25):** out go the $14.8M settlement gain of 2018Q2, the $3.9M settlement and fees of 2021Q2, and the
  $5.4M gain on facility exchange of 2023Q1. Owner EPS FY2018 $0.86 (was $1.11), FY2021 $0.44 ($0.39), FY2023 $0.85 ($0.93). No case moved.
- **For Lue, two warning signs in Q4 FY2026:** organic growth was 4.8% (worked out; the sign is 5%, the year was 6.9%), and the
  adjusted EBITDA margin was 14.1%, down from 17.1%. ROAD blames wet weather in July and diesel prices.
- **Guidance:** FY2026 adjusted EBITDA of $523.5M missed the August range of $559-569M; the first range was $520-540M.
- **KPIs:** 13 charts (were 6). Added: private and public work, full-year sales and adjusted EBITDA against guidance, debt against
  the lenders' limit, interest, costs ROAD adds back, equipment spending. Extended: backlog, growth, margins. Qualtrim has
  no KPIs for ROAD.
- **ROAD changed adjusted EBITDA in FY2024** (it stopped adding back most fees to its main owner, about $0.4M a quarter):
  FY2023 is on the new basis, earlier years are not. The chart says so (cause I).
- **Private share, Q4 FY2025:** worked out from the three quarters, because the nine months printed (39.0%) do not match them (38.1%).
- **Differences that are Qualtrim's:** EPS 2024Q4 -$0.75 against $0.56 filed; EBITDA 2026Q2 $32.8M against $83.7M; debt without
  the part due within a year; stock pay without the purchase plan; cash 2025Q4 with restricted cash.
- **Not read directly:** every fourth quarter marked "derived" is worked out. Two releases were read at sec.gov, not from the archive.
- **Readings:** `companies/ROAD/crosscheck/qualtrim-2026-12-25.yaml` (December 13 stays).

## TCEHY (December 25, 2026): done

Read: all HKEX results announcements 2022-2026Q3, interim reports 2023-2026, annual reports 2023-2025. RMB; one ADR is one share.

| Item | Before | Now, with source | Cause |
|---|---|---|---|
| Diluted shares | 9,156.8M in 2026Q3, worked back from EPS | 9,125M, EPS note. Every period, 0.3% to 1.4% lower; market cap too | P |
| Capital spending | Amount booked, 81.4B in 2026Q3 | Cash paid, 65.1B (Financial Review). 2024 72.1B (was 76.8B), 2025 88.3B (was 79.2B) | F |
| Free cash flow | -78.8B in 2026Q3, -0.1B in Q2, 2025 223.9B | -62.4B, -6.6B, 214.8B | F |
| Operating cash flow | Rounded to 0.1B by quarter | Exact, cash flow statement: 2026Q3 2,652M (was 2,600M) | P |
| Buybacks by quarter | Blank, "not printed" | All 15 quarters, statement of changes in equity: 2026Q3 6.1B. Years 45.0B, 102.3B, 73.2B (cash: 43.8B, 102.3B, 73.3B) | P |
| R&D | Inside general and administrative, unsaid | Its own line, note on expenses by nature: 32.4B in 2026Q3. G&A without it is 11.7B, as Tencent says | P |
| Depreciation and amortization, 2026 | 18,045M, 18,020M, 19,749M | 18,104M, 18,058M, 19,822M, the three printed lines. EBITDA moves with it | B |
| Balance sheets of 2023 | Blank | Filled, 2023 announcements. Clears Piotroski | P |

- **Why it survived:** the press release was taken for the whole report. A share count worked back from EPS always gives the
  EPS, so that check could not fail; the notes in 05 knew of the difference and left it open.
- **Ties:** every income statement line, balance, stock pay and dividend matched. The non-IFRS table gives each of the 15 entries in
  `adjustments.yaml`; no one-off is missing. One operating profit definition runs from 2023Q1. Tencent changed it in Q4 2023 and
  restated only 2022 and 2023, so the history starts there. Owner EPS moves by 0.3% or less.
- **Cash and debt:** both are Tencent's own. The card says what cash leaves out (RMB294.0B of deposits and liquid holdings) and gives
  Tencent's net debt, RMB13.7B. WeChat Pay money is not on its balance sheet (2025 annual report, note 2.14).
- **Worked out, not printed:** Q4 share counts, cash flow, buybacks and R&D (year less nine months); capital spending by year.
- **KPIs:** 12 charts (were 5), all from 2023. Added: ads and fintech growth, games and social revenue, gross margin by segment,
  profit before and after new AI products, QQ and subscriptions, capital spending booked and paid, R&D, stakes. Subscriptions
  changed definition in 2024 (cause I); 2023 uses Tencent's restated figures. Qualtrim has no KPIs for TCEHY.
- **No chart:** cloud growth (a number only in Q3 2026: 35%) and business services growth (two quarters). Both are read by hand.
- **Two warning signs, approved by Lue the same day:** T1, growth before AI products was 8% in Q3 2026 (the sign is 10%, two quarters
  running). T2, the AI loss was RMB15.2B (the sign is RMB13B, with no way of earning from AI by the 2026 results). Both are drawn on
  Operations and kept as text in thesis.yaml: neither has fully triggered, and the page could only show "fired" (05).
- **Cases, corrected the same day (Lue):** the script started from 9.20B shares; it now starts from 9.15B. 2026 EPS is RMB22.29 (was 22.17) and
  Base 2031 is 29.10 (28.94). At $44.58, Bear returns 2.2% (2.1%), Base 12.1% (12.0%) and Bull 24.1% (23.9%). The history of multiples
  still uses the old counts typed in its script; with the new ones the median is 20.3x (20.4x), 2026 14.7x (14.8x), latest 9.9x, the
  same. The survival sum is not affected.
- **Spending guide:** Tencent's announcements give none. Its own results presentation would not open here, and the call exists
  only as a recording, so the third-party transcript stays the source, as the report says.
- **Differences that are Qualtrim's:** an exchange rate up to 1.4% off since 2025Q3; dividends of 2026Q2 in HK$ read as RMB; debt without the
  part due within a year; cash with deposits; buybacks with staff award shares; R&D of two quarters converted twice; free cash
  flow equal to ours in every first quarter only.
- **Cause P at the six finished companies (checked by the lead):** none. BN and TSM are typed from full interim and annual
  reports, BAM from 10-Qs and 10-Ks; GE, SNPS and ROAD use SEC data. BN's releases are used only for its own earnings
  measure and fourth quarters. No share count is worked back from EPS.
- **Readings:** `companies/TCEHY/crosscheck/qualtrim-2026-12-25.yaml`, in RMB.

## NFLX (December 25, 2026): done

Read: every shareholder letter from Q4 2016 to Q3 2026 and every 10-Q and 10-K from FY2016 on. Netflix was the control case: a simple
business, so a mistake here is more likely ours than Netflix's.

**2023 to 2026Q3: every reported figure was right.** 360 figures equal the shareholder letters; 399 stored filed values and 215 KPI
values were found by script in the document each one cites. Not compared one by one with a printed figure: 357 worked-out values (such as
fourth-quarter cash flow, margins and trailing sums) and 23 worked-out KPI values. The one wrong line is older, 2015 to 2019.

**Root causes** (Lue asked for this table)

| What | Old and new | Kind | Where it went wrong | Why no check caught it | Others at risk | What catches it now |
|---|---|---|---|---|---|---|
| Technology and development, 2015Q4 to 2019Q4 | Q4: 2015 $100.1M → $180.9M, 2016 141.1 → 205.9, 2017 201.6 → 247.1, 2018 328.0 → 331.8, 2019 537.2 → 409.4. Years: 570 → 650.8, 768 → 780.2, 981 → 953.7, 1,218 → 1,221.8, 1,673 → 1,545.1. Q1 to Q3 of 2016 and 2017 fall by $17M to $25M | **Wrong number** (cause F) | Source tag, then the Q4 sum. The 10-Ks to 2019 put `ResearchAndDevelopmentExpense` on a note's R&D figure and Netflix's own tag on the printed line; the 10-Qs use the first for the printed line. Q4 was the note's year less nine months of the line. In the first version since December 4 (db763b0) | R7 is from December 25 and allowed 3%: it saw 2015Q4 (4.6%) and missed the other four years (0.1% to 2.8%). The filing check compared the value with the same tag | Scan of 3,120 worked-out fourth quarters at 33 companies: no other case of a rounded year less exact months. R7 now asks about CDNS, INTC, MLM, MSFT, QCOM and VMC | R7: fourth quarter over 1% off after three that add up. It finds the old NFLX data |
| Owner EPS, four one-offs (first pass; later the same day see below) | 2022Q2 $0.32 → $0.35, 2025Q3 0.59 → 0.707, 2025Q4 0.560 → 0.572, 2026Q1 0.702 → 0.718. FY2022 0.995 → 1.025, FY2025 2.530 → 2.659 | **Missing entries**; filed EPS was right | `adjustments.yaml` held only the $2.8B fee, from December 4 | R9 reads tagged items only; these four are in the text, not tagged | Any company whose one-offs are in the text. No script can list them | Step 4 of the review: read every quarter's results |
| Regions and memberships of 2017-18, content obligations of 2016Q1 to Q3 | Blank → filled | Blanks | KPI source: only tagged figures were read | R8 finds a hole inside a line, not a line that starts late | Any company with older KPIs outside its tags | Read, R8 |
| Forecasts, ads, hours viewed, growth without currency, cash after stock pay | No chart → 10 charts | Missing KPIs | KPIs were chosen before R15 | R15 is read by a person | - | R15 |
| Steps in content obligations | 2016Q4, 2021Q4 | Not an error | The check compared quarters a year apart as if they were neighbours | - | - | R10 now compares neighbours only |

- **Brazil (Lue, December 25: a one-time cost).** "Approximately $619 million" in cost of revenue, 2025Q3 (10-Q note 8 and the letter). About
  20% (some $124M) is for 2025, the rest (some $495M) for 2022 to 2024. All of it leaves 2025Q3. No filing says whether it is
  deductible, so the tax is the quarter's 18% rate [est]: owner EPS $0.707; with no tax benefit $0.733. The trailing year to 2025Q3 goes
  from $2.397 to $2.514 and to 2026Q2 from $2.653 to $2.798; to 2026Q3 the quarter has dropped out ($2.933 to $2.961, loan fees only).
  Later Brazilian tax stays in as a running cost; Netflix gives no amount.
- **Other one-offs entered:** loan fees of the Warner Bros. deal, $60M (2025Q4) and $85M (2026Q1), and the $150M restructuring of 2022Q2, taxed at
  each quarter's rate [est]. The $2.8B fee is confirmed: 2026Q1, other income, in cash that quarter.
- **Decided by Lue the same day.** Fee and loan fees taxed at 23% [est], as in the case script. Taken out, as tax items with no further tax:
  the 2017 Tax Act (2017Q4 cost $79.077M; benefits of $37.6M in 2018Q3 and $33.9M in 2018Q4, the last part of the same correction)
  and the $220M California allowance (2020Q2). Owner EPS: 2017Q4 $0.041 → $0.059, 2018Q3 0.089 → 0.081, 2018Q4 0.030 → 0.022, 2020Q2 0.159 →
  0.207, 2025Q4 0.572 → 0.571, 2026Q1 0.718 → 0.744; FY2017 0.125 → 0.143, FY2018 0.268 → 0.252, FY2020 0.609 → 0.658, FY2025 2.659 → 2.658; the
  trailing year to 2026Q3 2.961 → 2.985.
- **Left in:** $218M of paused productions (2020Q1), a cost of running the business; the 2019Q4 tax regulations and the Warner Bros. legal
  and deal costs, which have no exact amount; the $66.5M foreign tax credit of 2017Q4, which the 10-K lists apart from the Act.
- **Cases and survival: nothing moves.** The base is 2026 owner EPS, $3.13; the script already took out the loan fees, and its 2025 margin
  "without Brazil", 30.9%, equals ours now. The report's history of multiples used the old owner EPS: 2026 median 28.5x (was 30.2x), since 2022
  about 0.5x lower, low still 15.1x. The Bear's 15x rests on that low.
- **For Lue:** free cash flow without the fee takes out all $2.8B
  in 2026Q1 but leaves in the tax paid on it later, so the trailing $8.58B is about $0.5B to $0.6B too low.
- **Warning signs, still text:** cash after stock pay was 73% of net income over twelve months as reported (the sign is 75%). Without the fee it is
  about 64% on our figures and 68% in the report. The 2026 ad forecast fell from about $3B to about $2.7B. Hours viewed grew 2%.
- **Fourth-quarter share counts** are worked out from the year and nine months; the letters' differ by 0.06% at most. The frozen test values use
  ours, so they stay and are named here.
- **KPIs:** 16 charts (were 6). Revenue per member by region was not added: Netflix stopped giving it after 2024.
- **When one-offs are excluded,** the bars passed the total in "Costs and expenses" (2025Q3 by $619M), at every company with a one-off in
  operating income. Fixed the same day (decision 317): Brazil now leaves cost of revenue.
- **Differences that are Qualtrim's:** EBITDA adds content amortization back; cash includes short-term investments; debt leaves out leases or the
  part due within a year; costs of 2016 to 2018 as first filed; memberships repeated after 2024Q4; free cash flow to 2019Q2 less DVD purchases.
- **Read by hand from sec.gov, not in the archive:** 38 figures of 2017-18 (8-K 0001065280-19-000441; the regions tie to the yearly totals) and 12
  of 2016 (10-Q balance sheets, and SEC data for the totals). The 2015 letters were not read.
- **Readings:** `companies/NFLX/crosscheck/qualtrim-2026-12-25.yaml` (December 4 stays).

## MSFT (December 25, 2026): done

Read: every release and every 10-Q and 10-K from FY2017 on. Quarters are fiscal: the year ends June 30, so 2027Q1 is September 2026.

**Root causes.** Two new ones. **Q:** a restated year less nine months nobody restated, so the year's whole change lands in the fourth
quarter. **R:** a release repeats the year-ago quarter in the same words, and the reader took that sentence.

| What | Old and new | Kind | Where it went wrong | Why no check caught it | Others at risk | What catches it now |
|---|---|---|---|---|---|---|
| Debt, 11 quarters | $M: 2017Q2 84,371 → 84,970; Q3 83,409 → 84,008; Q4 85,145 → 86,194. 2018: 84,425 → 85,475; 85,814 → 89,260; 73,710 → 77,157; 72,242 → 76,240. 2024: 45,694 → 71,502; 47,178 → 74,219; 44,907 → 65,442; 44,937 → 51,630 | **Wrong number** (F, G) | Two lines are due within a year, short-term debt and the current part of long-term debt. The build took the first tag it found | R3 is from December 25; before it, nothing added the printed lines | AAPL (every period), AVGO 2021-22, CEG 2023 on, INTC 2018Q4 and 2022Q4 by R3 | R3; `if_printed` adds lines printed only when there is an amount |
| Segment profit, 2023Q4 | $M: Productivity 24,937 → 9,052; Intelligent Cloud 1,053 → 10,526; More Personal Computing −1,736 → 4,676. 2021Q4: Cloud 8,132 → 7,787, Personal 4,528 → 4,873 | **Wrong number** (Q) | The FY2025 10-K restated fiscal 2023 for new segments; the nine months stayed on the old ones | Only the reverse case was blocked (decision 244). R10 saw the one negative part | AAPL products 2018Q4 (services $10.6B, first filed $8.0B), AVGO, AXON, GOOGL 2021Q4, INTC, QCOM, SPGI. None at the eight done companies | R10, new; it finds the old MSFT data |
| OpenAI effect on net income, 2026Q3 | −$583M → −$14M; net income without it $32,361M → $31,792M. 2026Q2 $7,600M → $7,583M | **Wrong number** (R) | Text pattern. −$583M is the year-ago quarter's | `adjustments.yaml` was right, so clean EPS was; nothing compared the two | Scan of the text KPIs of every company: no other | Typed from the non-GAAP table. No automatic check |
| Depreciation and amortization | Blank before FY2025, then two rounded figures added → the printed line, every quarter from FY2016. 2027Q1 $12,100M → $11,744M | Definition, and blanks (B, O) | We looked for depreciation alone, not filed by quarter before FY2025 | R5 and R8 asked | AVGO, GOOGL, ISRG have blanks of the same kind | R5, R8 |
| EBITDA | 2017Q1 to 2024Q4 blank → filled. 2027Q1 $58,015M → $57,659M | Follows the line above | | | | R8 |
| Cash flow lines, fiscal 2016 quarters | Blank → filled | Blanks (J) | The year is built from annual figures because of the new revenue standard, which moved no cash | R5 asked | ISRG (FY2016) is built the same way | R5 |
| One-offs: 12 | Owner EPS: FY2017 $3.25 → $3.28, FY2018 2.11 → 3.89, FY2019 5.07 → 4.76, FY2021 8.05 → 7.97, FY2022 9.64 → 9.21, FY2023 9.69 → 9.82, FY2025 13.64 → 14.12 | **Missing entries**; filed EPS was right | Only the OpenAI marks from FY2026 were entered | Tax items carry no tag that R9 reads | Any company | Step 4 |

- **From fiscal 2023 on:** 357 core figures over 17 quarters were compared with the release or filing by script. All agree, except four
  fourth-quarter share counts (0.04% at most) and five quarters of depreciation Microsoft restated later. Fourth quarters from 2017 too:
  revenue, costs, profit, tax, EPS, cash and debt equal the July releases (2017Q4 the July 2018 one, which restated it); share counts
  differ by 0.09% at most. Not compared one by one: margins, trailing sums, other worked-out values.
- **Depreciation, "and other":** Microsoft does not say what "other" holds. Until FY2024 it held the losses on OpenAI, $1,329M that
  year. From FY2025 the figures are as restated without them; FY2024 stays as first filed, $22,287M, because its quarters were never
  restated. The card says so. 2025Q1 is the restated half-year less the second quarter: $6,716M, first printed as $7,383M.
- **Finance leases, $71.0B at September 30, 2026, are not in debt ($35.5B).** The card now says so. Operating leases are $27.5B.
- **2017Q4 costs:** the $306M is "Impairment, integration, and restructuring", a line of its own. It is named, entered as a one-off,
  and leaves "Other costs" when excluded (`own_line_source`).
- **One-offs entered,** with Microsoft's own after-tax amounts: restructuring (2017Q4 $306M, 2023Q2 $1,171M), the 2017 Tax Act (2018Q2 $13.8B,
  2018Q4, 2019Q2), tax benefits (2019Q4 $2,567M, 2021Q3 $620M, 2022Q1 $3,291M) and the OpenAI marks of FY2025 (net $3,620M).
  Our yearly figures without them match Microsoft's non-GAAP EPS within $0.01.
- **For Lue, not entered:** store closures $450M (2020Q4); Russia $126M and severance $113M (2022Q4); the Irish data fine (2023Q4, no amount);
  Xbox severance and the retirement program (2026Q4, no amounts). No after-tax figure exists for any. Recommended: leave them in, as
  costs of running the business.
- **Added later the same day (Lue, decision 321): gains on stakes,** one row a quarter from 2017Q1, 41 in all, Anthropic's $3.2B inside 2026Q4's
  $2,974M. Owner EPS: FY2017 $3.28 → $3.07, FY2018 3.89 → 3.57, FY2019 4.76 → 4.68, FY2020 5.75 → 5.75, FY2021 7.97 → 7.85, FY2022 9.21 → 9.15,
  FY2023 9.82 → 9.78, FY2024 11.81 → 11.81, FY2025 14.12 → 14.16, FY2026 17.29 → 16.83. The fiscal 2017 quarters have bonds in them
  ($2,583M against $2,651M for stakes alone), as no filing splits them. 2023Q3 is the printed $131M; nine months less six is $146M.
- **The case start is now $17.99** (was $18.51); no return moved by 0.01 points. The figures in the next two points are from before that;
  the median multiple is now 32.0x and the low 21.7x.
- **Case input: both figures are right.** $18.51 = $19.1566 reported over the four quarters to September 2026, less $1.1069 OpenAI, plus $0.4637
  after-tax amortization of bought intangibles. $17.29 = fiscal 2026 without OpenAI and with that amortization still in. On the page's
  definition the case's four quarters give $18.05.
- **No case or survival input moves.** The survival sum uses notes due of $4.4B, cash and depreciation of 2026, all unchanged. The Dec 24
  report's median multiple since 2017, 33.8x, was on reported EPS; without one-offs it is 31.7x, and the low is 21.5x (21.8x). The Bear's
  20x and the ceiling of 25x still hold.
- **Warning signs, on the report's own basis:** none past its line. T4 is one of two: contracts not yet recognized fell from $678B to $677B.
  Copilot seats were not given for 2027Q1. T7: servers are written off over two to six years (10-K), so it holds.
- **KPIs:** 16 charts (were 13). New: Microsoft Cloud revenue from FY2018, depreciation against sales (what the Base case rests on), and the
  older segments apart. Not added: the AI run rate ($13B in January 2025 and $37B in April 2026, two figures), bookings (said on calls only;
  the contracts chart holds them), servers' depreciation (not given), consumer subscribers (no case uses them).
- **Case signals without a chart:** the margin before depreciation on new sales is our sum, not Microsoft's figure (05).
- **Stays blank:** revenue and profit of the fiscal 2016 quarters, never restated for the new revenue standard; depreciation alone before
  FY2025; Azure's dollars before FY2025; capital spending with finance leases before 2025Q3 (only on calls).
- **Differences that are Qualtrim's:** EBITDA adds other income and keeps the first printed depreciation; cash adds short-term investments; debt leaves
  out what is due within a year; 2026Q4 EPS is $4.80 against $4.81 released. Revenue, net income, free cash flow, stock pay, dividends, buybacks,
  R&D, SG&A, contracts and both segments are equal.
- **Not read directly:** 28 figures from the FY24 Q4 and FY25 Q4 to FY26 Q4 earnings calls (Microsoft's site refuses scripts). The six of
  FY25 Q3 and FY27 Q1 were read on the page.
- **Readings:** `companies/MSFT/crosscheck/qualtrim-2026-12-25.yaml` (December 6 stays).

## META (December 25, 2026): done

Read: every release, 10-Q and 10-K from February 2017 on, by script and where a figure differed by eye. Calendar quarters.

**Root causes.** One new one. **S:** a stacked chart drew some of its parts only, because a filer changed the prefix of its own tags.

| What | Old and new | Kind | Where it went wrong | Why no check caught it | Others at risk | What catches it now |
|---|---|---|---|---|---|---|
| Capital spending, 2020Q4 to 2022Q4; free cash flow moves by the same amounts | $M: 2020Q4 4,661 → 4,613. 2021: 4,303, 4,641, 4,346, 5,400 → 4,272, 4,612, 4,314, 5,369. 2022: 5,441, 7,572, 9,375, 8,798 → 5,315, 7,528, 9,355, 8,988 | **Wrong number** (Q) in 2020Q4 and 2022Q4; the rest is one definition | Meta later filed the year net of equipment sold, and not its nine months. The year less those mixed the two | Decision 319 looked at charted KPIs only | R2 finds 26 lines at 14 companies (05) | R2, new |
| Fourth-quarter EPS, 2015 to 2025 | $: 2022 1.753 → 1.76, 2023 5.295 → 5.33, 2024 7.981 → 8.02, 2025 8.887 → 8.88; the others by 0.02 or less | **Wrong number** (L) | Worked out as the year less nine months; now typed from each January release | R2 allowed 1% | Every company without typed fourth quarters | R2, over 1% |
| Fourth-quarter diluted shares | M: 2023 2,647 → 2,630, 2024 2,611 → 2,599, 2025 2,562 → 2,565; the others by 14 or less | **Wrong number** (L) | Four times the year less three times nine months | The same | The same | The same |
| Revenue by region, 2017Q2 to 2020Q4 | US & Canada and Rest of World missing: the bars showed under half of sales → all four | **Wrong chart** (S) | Meta's tags began with `fb:` before the change of name | R10 compared only periods with every part | AMZN, CDNS, GOOGL, ISRG, MLM (05) | R10, new |
| The same chart's title | "by user geography" → "by customer address" | **Wrong label** | The note goes by the advertiser's address | No script reads a title | Any region chart | Read, R10 |
| Operating cash flow, 2015Q4 | $4,548M → $2,827M; the year $10,320M → $8,599M, both as first filed | **Wrong number** (Q) | The 10-K for 2016 restated the year for a new rule on stock pay, never its nine months | As capital spending | AAPL, AMZN, AXON, V | R2, new |
| Restructuring after tax, 2022Q4 | −$3,297M → −$3,274M | Estimate replaced | Meta gives $1.24 a share | | | R13 |
| 21 one-offs | Owner EPS: FY2020 $10.08 → $9.78, FY2021 13.79 → 13.76, FY2022 9.94 → 10.07, FY2023 16.04 → 16.10, FY2024 23.88 → 24.03, FY2025 29.70 → 29.53; four quarters to 2026Q3 30.95 → 31.75 | **Missing entries**; filed EPS was right | Only the large ones were entered | R9 reads tagged items over 2% of pre-tax income | Any company with stakes | Step 4 |

- **What a fourth quarter feeds:** the quarterly and trailing EPS cards, owner EPS per share, the trailing price-to-earnings lines and free cash flow per share.
- **From 2023 on:** 407 figures were compared with the releases by script (1,054 from 2016Q4). Beyond $1M of rounding only fourth-quarter EPS and
  shares differed. Not compared one by one: margins, trailing sums, other worked-out values. Dividends of 2024Q1 and Q2 were matched to Qualtrim only.
- **Restricted cash, $13.1B at September 30, 2026:** Meta's own; $10.8B is in escrow for equipment orders, released 2028 to 2030. The 10-Q names no
  debt against it. The card says so, and that $71.2B of marketable securities is outside cash.
- **Debt, $83.7B, is all of Meta's notes.** There is no commercial paper or bank loan. Outside it: operating leases $31.2B, finance leases $1.2B
  (December 2025, the last figure given), and a maximum loss of $68.4B on two data center ventures. The card says so.
- **Impairments of 2022Q4 to 2023Q4** are office leases inside the "facilities consolidation" restructuring rows. A row of their own would count them twice.
- **Free cash flow:** Meta also takes off finance lease principal: −$2.1B in 2026Q3 against our −$1.2B. The card says so, and Operations draws Meta's.
- **One-offs entered:** the $913M tax benefit of 2020Q3, the end of the 2022 restructuring in 2024 ($389M), and gains, losses and impairments on
  equity stakes in 16 quarters, taxed at 21% [est] as at AMZN and GOOGL (Lue, December 25: an investment gain is a one-time item).
- **Equity stakes, what Meta states:** listed stakes from 2025Q1, and running totals of write-ups and write-downs on unlisted ones, from which each
  quarter is the change. "Gain (loss) on equity investments and other, net" also holds Meta's share of other companies' earnings and "other",
  without amounts, so that rest stays in owner EPS: 2026 so far −$879M in the line, −$2,534M taken out. Not entered: the second half of 2021 and 2024Q3.
- **Legal items, entered later the same day (Lue):** $1.87B of charges in 2023Q2, mostly the Irish data fine, and the $1.55B release of 2024Q4, both in general
  and administrative costs. The 10-Q calls a legal accrual of that quarter not tax-deductible, without an amount, so all $1,870M comes out; the release is taxed at
  the quarter's 11.5%, $1,371M [est]. Owner EPS: 2023Q2 $3.23 → $3.95 ($3.83 with a tax benefit at 16.2%), FY2023 16.10 → 16.82 (16.70); 2024Q4 $8.05 → $7.52
  ($7.46 without tax), FY2024 24.03 → 23.51 (23.44). The Texas settlement of $1.4B (2024): leave in, no amount per quarter is given.
- **Case start, changed later the same day (Lue): $28.74 → $30.70** (FY2026E, $30.697425). It now leaves out Q2's legal and severance charges ($3,025M after tax)
  and the stake losses of nine months ($2,534M before tax, 21% [est]); Q1's tax benefit and Q3's settlement were out already, and Q4 is the same estimate. No return,
  2031 EPS or exit price moved. Growth a year: Bear −16.3% → −17.4%, Base 1.3% → 0.0%, Bull 17.3% → 15.8%. P/E at $722.49: 25.1x → 23.5x. The valuation gate still
  fails on PEG, now because Base EPS no longer grows (−0.03% a year). The mechanical stress rows start
  from it, so they moved (flat EPS at 22x: −2.0% → −0.8% a year at $712.46). The median multiple since February 2016 is 26.2x (26.4x in the report).
- **No survival input moves.** It uses 2026 cash flow, cash and commitments, all unchanged.
- **Warning signs, on the report's own basis:** none past its line. Ads grew 26% at constant rates, against 15%. The 2027 spending guide comes about January 27.
  In the signals table the margin on new sales reads as Bear (35% against 49%). thesis.yaml has no tripwires; proposals are in 05.
- **KPIs:** 18 charts (were 12). New: revenue per daily person, revenue beyond ads, depreciation of servers, promised spending, and spending and cost
  guides against results; ad growth has a line at constant rates. Not added from Qualtrim: ad revenue, impressions and price by user region, which the
  10-Q gives as pictures only and no case uses.
- **Stays blank:** impressions and price in the fourth quarters of 2016 to 2020 (said on calls only), regions in 2016, segments before 2020Q4, leases not started
  before 2024Q4, and AI sales, for which Meta gives no figure.
- **Differences that are Qualtrim's:** cash adds securities; debt leaves out $2.7B due within a year; EBITDA adds other income; free cash flow uses gross
  spending for 2020Q4 to 2023; EPS of 2021Q4 ($3.68) and 2025Q4 ($8.87) against $3.67 and $8.88 released; buybacks of $3,857M in 2024Q4, where the filing has none.
- **Not read directly:** the releases and 10-Qs of 2016Q1 to Q3 (only as year-ago columns), and earnings calls.
- **Readings:** `companies/META/crosscheck/qualtrim-2026-12-25.yaml` (December 11 stays).

## AMZN (December 25, 2026): done

Read: every release, 10-Q and 10-K from February 2017 on, by script and where a figure differed by eye. Calendar quarters.

**Root causes.** One new one. **T:** a split of sales begins a year or two late because the axis, not the line, changed its name in 2018
(`us-gaap:ProductOrServiceAxis` became `srt:`). Every part is missing at once, so the check for a stack without a part (S) sees nothing.

| What | Old and new | Kind | Where it went wrong | Why no check caught it | Others at risk | What catches it now |
|---|---|---|---|---|---|---|
| Debt, every quarter from 2020Q2 on | $M, the largest: 2023Q1 68,184 → 85,984. Year ends: 2025 66,103 → 68,851. 2026: 119,226 → 122,058; 129,219 → 132,549; 173,505 → 180,332 | **Wrong number** (F) | Loans due within a year have several tags, and the build took the first. Commercial paper, the 2023 term loan and the current part of notes were left out | The balance sheet holds them in accrued expenses, so R3 had no printed line to compare | By script: AAPL (44 periods), VMC (11), INTC (7), CEG and GOOGL (5 each) | R3, new: loans tagged in the debt note |
| Diluted shares and EPS, 2022Q4 | 10,222M → 10,308M; $0.0272 → $0.03 | **Wrong number** (L) | The year less nine months; a loss for the year counts no dilution | R2 allowed 1% | Any company with a loss year | Typed from the release |
| Fourth-quarter EPS and shares, 2021 and 2023 to 2025 | $: 2023 1.001 → 1.00, 2024 1.858 → 1.86, 2025 1.951 → 1.95; shares by 3M or less | Rounding (L) | The same | The same | The same | The same |
| Capital spending 2016; free cash flow moves by the same amounts | $M: the year 6,737 → 7,804; quarters 1,179, 1,711, 1,841, 2,006 → 1,413, 1,889, 2,088, 2,414. Free cash flow of the year 10,466 → 9,399 | **Two definitions** (O) | 2016 was after incentives, every later year before them (decision 228) | R5 compared each year with its own page | Any filer that changed the line | `filed_quarters.yaml`, R5 |
| Operating cash flow, 2015Q4 | $8,931M → $8,812M; the year 12,039 → 11,920, both as first filed | **Wrong number** (Q) | The 10-K for 2017 restated the year, never its nine months | None before decision 320 | List in 05 | R2 |
| Depreciation, fourth quarters of 2020 and 2021; EBITDA the same | $M: 7,547 → 7,618; 9,939 → 9,802 | **Wrong number** (Q) | Later 10-Ks changed the years, never their nine months | The same | List in 05 | R2 |
| Net sales by business line | Advertising had no fourth quarter; the lines began in 2017Q3 → every quarter from 2016Q1 adds up to net sales | **Wrong chart** (S, T) | The 10-K and the 10-Qs name advertising differently; the axis was renamed; "Other" had the wrong name | No check knew an axis can be renamed | By script: CDNS and ISRG | R10, new; `axis_aliases` |
| 13 one-offs | Owner EPS: FY2017 $0.285 → $0.205, FY2022 1.03 → 1.15, FY2023 2.83 → 2.82, FY2025 6.06 → 6.55; four quarters to 2026Q3 7.23 → **7.41** | **Missing entries**; filed EPS was right | Only investment gains, energy contracts and the tariff refund were entered | R9 reads tagged items over 2% of pre-tax income | Any company | Step 4 |
| Fulfillment costs | Inside "Other costs" → a line of its own | Definition | No cost line for it existed | R7 only asks for a card note | None: only Amazon prints it | - |

- **From 2023 on:** 350 figures were compared with the releases by script (929 from 2016Q4). What still differs: depreciation of 2022Q1 to Q3, where ours is
  Amazon's later figure, and shares by rounding. Before 2018: cash flow lines Amazon restated, and capital spending before incentives. Not compared one by one: margins, trailing
  sums and other worked-out values. Buybacks are on the release's cash flow page only in some quarters.
- **Known limits:** operating cash flow of 2016 is on its latest basis, 2016Q4 $10,919M against $10,988M re-filed (0.6%). The 2020Q4 business lines are the
  10-K year less nine months: online stores $66,447M against $66,451M released, physical stores 4,026 against 4,022, other sellers 27,340 against 27,327. Together they pass net sales by $13M.
- **Not a mistake:** the step in physical stores is Whole Foods (August 28, 2017); the step in subscriptions comes each holiday quarter.
- **Outside debt, said on the card:** operating leases $100.3B, finance leases $14.5B, financing obligations $9.7B, and $164.9B of leases not started.
- **One-offs entered, 21% tax [est]:** severance, impairments and settlements of $100M or more a quarter where Amazon gives the quarter's amount (2022Q1 to 2025Q4), the 2017 Tax Act
  benefit ($789M) and the 2023Q2 research credit for 2022 ($805M).
- **Left in (Lue, 2026-12-26):** about $1.3B added to insurance reserves (2022Q4) and $920M of extra depreciation on servers retired early (2024Q4). Both are costs of
  running the business. Items without a quarter's amount are listed at the top of `adjustments.yaml`.
- **Case start, changed December 26 (Lue): $7.23 → $7.41** ($7.232644 → $7.409248), the page's four quarters to 2026Q3, now without 2025Q4's severance, impairments and settlements. No return, 2031 EPS or exit
  price moved: Bear $5.98, −15.0% a year at $269.62; Base $15.21, 7.1%; Bull $23.59, 16.9%. Growth a year: Bear −3.7% → −4.2%, Base 16.0% → 15.5%, Bull 26.7% → 26.1%. P/E 37.3x → 36.4x. The
  growth grid and the stress rows start from it, so they moved (flat EPS at 22x: −9.7% → −9.2% a year at $264.38). The valuation gate still fails: PEG 2.28 → 2.31.
- **FTC settlement, corrected December 26 (Lue).** The FTC's press release splits the $2.5B into "a $1 billion civil penalty" and "$1.5 billion in refunds back to consumers". The penalty cannot be deducted, so only the
  refunds are taxed, at 21% [est]: $2,185M after tax (was $1,975M). Owner EPS 2025Q3 $1.52 → $1.54, FY2025 6.55 → 6.57. The four quarters to 2026Q3 and the cost lines do not change.
- **No survival input moves.** It already used debt of $173.1B plus $6.8B from the debt note. Lowest cash $128.7B.
- **Warning signs, on the report's own basis:** none past its line. AWS grew 39%; ads about 18% after moving Prime Day back (11% as reported; the line is 15%); North America's margin over four
  quarters is 8.2% (line 6%); AWS added $3.75B on the quarter, between the alarm ($3B) and the base ($4B). In the signals table, fulfillment and shipping read as Bear: 36.8% of store
  sales in nine months, from 36.4%. thesis.yaml has no tripwires; proposals are in 05.
- **KPIs:** 16 charts (were seven). New: AWS margin before depreciation, fulfillment and shipping, units sold, employees and stock pay, spending against depreciation, Amazon's own free cash flow,
  promised spending, and sales and operating income against the guide. Every Qualtrim KPI is on the page. Not drawn: AI and chip sales (yearly floors on changing definitions)
  and the part of the backlog that is OpenAI's and Anthropic's (not given).
- **Stays blank:** fulfillment and technology by quarter in 2015, advertising before 2020Q3, segment depreciation before 2024, leases not started before 2020Q4.
- **Differences that are Qualtrim's:** cash adds securities; debt is long-term only, and zero for 2019Q1 to 2023Q4; EBITDA adds other income ($102.2B in 2026Q2, ours $47.4B); free cash flow
  of 2016 is after incentives and 2017Q4 is $1.3B too low; technology costs of 2016Q1 and Q2 ($161M, $160M) are not the printed line.
- **Not read directly:** the releases and 10-Qs of 2016Q1 to Q3 (only as year-ago columns), and earnings calls.
- **Readings:** `companies/AMZN/crosscheck/qualtrim-2026-12-25.yaml` (December 11 stays).

## SPGI (December 25, 2026): done

Read: every release, 10-Q and 10-K from February 2017 on, and three 8-Ks that print old quarters again (March 2020, February 2022, July 2026). By script, and by eye
where a figure differed. Calendar quarters.

**Root causes.** One new one. **U:** the filing that holds the figures was never saved or read. S&P's releases carry no exhibit number in their file name, so 21 were never
downloaded; and S&P printed 2025 without Mobility in an 8-K/A, which our tagged data does not hold.

| What | Old and new | Kind | Where it went wrong | Why no check caught it | Others at risk | What catches it now |
|---|---|---|---|---|---|---|
| 2025 and the first half of 2026 still held Mobility, spun off July 1, 2026 | $M, 2025: revenue 15,336 → 13,589; operating income 6,478 → 6,105; EBITDA 7,657 → 6,967. 2026Q2: 4,146 → 3,679; 1,812 → 1,750; 2,119 → 1,979 | **Two bases on one line** (U) | The quarters without it are in the 8-K/A of July 6, 2026, which was never read | R6 flags the quarter of the sale only | GE: see below | Rule R6; `recast_filings` |
| Owner EPS with amortization, same quarters | $: 2025 17.80 → 15.69; 2026Q1 5.01 → 4.46, Q2 5.09 → 4.83; 2026Q3 blank → **4.58** | **Two bases** (U) | The same | The same | The same | `adjustments.yaml`, tied to the 8-K/A |
| Cash flow, 2026Q3 | $M, blank → operating 1,556, capital spending 40, stock pay 41, buybacks 2,600, dividends 281, free cash flow 1,516 | **Blank** (B) | 05 said to wait for 2027; nine months less the half-year gives it | R8 accepted the reason | MLM 2024Q3 | - |
| Operating cash flow, 2016Q4 | $207M → $303M; the year 1,464 → 1,560. Free cash flow 159 → 255 | **Wrong number** (Q) | The line was renamed in 2017: its nine months were first filed later, already restated | R2 looked only for the reverse | By script: AVGO's share count of buybacks, 2022Q4 | R2, extended; `last_filed` |
| Fourth-quarter shares and EPS | 2022Q4: 326.9M → 325.2M, $1.325 → $1.33. Shares of 2017 to 2020 by 0.1M to 0.2M, EPS of 2021 to 2025 by $0.005 or less | **Wrong number** in 2022 (L), the rest rounding | Worked out from the year and nine months; IHS Markit's shares came in March 2022 | R2 allowed 1%, and no release was on disk | Any company that issued shares in the year | Typed from the releases |
| Investment gains | Owner EPS: 2022 11.30 → 11.13, 2023 12.56 → 12.51, 2024 15.65 → 15.56 | **Missing entries** (decision 321) | S&P's own adjusted EPS keeps them, and we followed it | R9 reads items over 2% of pre-tax income | List in 05 | 32 rows, 2018Q1 to 2026Q2 |
| Division profit and revenue charts | Ratings and Indices margins blank in 2025Q4, mixed bases before → adjusted margins from 2020Q1, sales from 2018Q1, each on one basis | **Mixed series** (I, J) | Tags changed meaning in the 10-K for 2024 | Decision 244 blanked one quarter only | - | Typed from releases, checked by script |
| Cash, December 2025 | $1,745M → $1,707M | Same basis as the rest of 2025 | Mobility's $38M | - | - | - |

- **The new checks on the eleven finished companies.** R2 found no wrong figure. Results filings with no release saved: ROAD 8, BAM 6, NFLX 5, AMZN 4, META 4; some hold no
  release at all. One real hit of cause U, fixed December 26 (see GE): **GE printed its balance sheet of March 31, 2024 without GE Vernova** in an 8-K of June 21, 2024 (0000040545-24-000166): cash $15.0B, debt
  $20.2B, in billions only. Our note there said no filing restates it.
- **From 2023 on:** 285 figures were compared with the releases by script (708 from 2016Q4). What still differs is explained: Mobility, from 2025Q1; whole-company cash flow in 2026Q3;
  gains on businesses sold, which S&P prints below its expenses and we hold inside total costs; restricted cash; and $2M of amortization in 2024Q3 and Q4 (the 10-Q and 10-K figure). Not compared one
  by one: margins, trailing sums and other worked-out values. All 650 typed figures were checked against the document each cites: 416 are printed there, 221 are worked out from printed figures
  and 13 are the recast quarters after taking out a $9M or $6M credit (below).
- **Three choices in the 2025 figures.** S&P's recast adds a $9M credit a quarter for services to Mobility that did not exist then; it is taken back out. Its tax was "preliminary": the 10-Q's
  nine months are used, so the year is $1,308M, not $1,338M, and the $30M falls in 2025Q2. Cash flow stays the whole company's until July 1, 2026, because S&P splits it for nine months only.
- **2026Q3 stock pay** can be up to $4M too high; S&P and Mobility give Mobility's part differently.
- **2024 and before keep Mobility.** The 10-K for 2026 will restate 2024. Growth in 2025 is across that break and marked; without Mobility in both years it was 7.9%.
- **One-offs.** The 42 combined rows stay (decisions 100 and 115): S&P's own list, with amortization of bought businesses added back once, after tax. Every sale gain, both early repayments of
  notes ($57M and $279M), severance and legal costs were found inside them, so none has a row of its own. The larger rows now name their main part. Nothing else was missing.
- **Named, not split:** other costs is depreciation and amortization, less sale gains and the profit of OSTTRA, a venture sold in 2025. The amortization inside OSTTRA's profit, about $14M a quarter, is not
  added back.
- **Not a mistake:** depreciation of 2016Q3 and 2020Q3 is $2M off the printed nine months by S&P's own rounding. The 10-Q's $684M for 2026 leaves Mobility out; our $842M held its first half.
- **Debt, said on the card:** notes and $700M of commercial paper, $13,062M. Outside it: operating leases of $521M, and the 27% of the index business that CME can make S&P buy, $5,348M.
  S&P's own free cash flow takes off what it pays outside owners, $269M in nine months; ours does not.
- **KPIs:** 12 charts. New: debt rated for a fee, ETF assets against index fees, sales, growth and margin by division, growth without deals, adjusted EPS against the guide, and CME's
  share. All four of Qualtrim's are covered. Not drawn: Kensho and AI products (S&P gives no figure), average ETF assets (no fourth quarter).
- **Case input, for Lue.** The start of $17.36 is the guide's $17.83 less $0.47 of yearly restructuring and legal costs; the page's owner EPS leaves those costs out, so its match is $17.83 (+2.7%).
  With it, no return moves by more than 0.01 points: Bear −1.8% a year at $461.33, Base 10.7%, Bull 14.2%. 2031 EPS stays $20.06, $29.43 and $34.28. Growth a year would read 2.4% (2.9%), 10.5% (11.1%) and
  14.0% (14.6%), and the P/E 25.9x (26.6x). Recommended: keep it, because the 2031 figures carry the same costs. Nothing was changed.
- **Survival sum, corrected December 26:** $0.4B short before the credit line if CME sells (was $0.3B), $0.9B ahead with it ($1.0B). It now takes 2025's printed depreciation, $0.110B, and stock pay, $0.236B
  (10-K; were $0.12B and $0.24B). Left without a sale is still $5.0B and debt 2.2 times profit before depreciation. Both inputs hold Mobility; without it the shortfall is $0.45B [calc]. Cash, debt and the stake equal the filings.
- **Report wording, corrected December 26:** index sales "grew 2% in 2022" was the growth of asset-linked fees only ($862M from $842M); index sales grew 17% ($1,339M from $1,149M), or 8% with IHS Markit in both
  years ($1,356M from $1,253M). New-debt fees grew 1.3% in 2026Q3 ($677M from $668M), written as 2%; 13% in nine months ($2,135M from $1,885M) was right.
- **Signals, on the report's basis:** Bear: new-debt fees, +1.3% (line 6%). Bull: Indices +19.9% (line 9%), Market Intelligence +6.8% (line 6.5%). The 2027 lines have no data yet. thesis.yaml has no
  tripwires; proposals are in 05.
- **Stays blank:** 2026Q3 stock pay split, billed issuance before 2023Q1, division sales before 2018, growth without deals before 2025Q1: not printed on one basis.
- **Differences that are Qualtrim's:** 2025 and 2026 revenue still hold Mobility; buybacks of 2025Q3 and Q4 are year to date ($1,301M, $5,001M); free cash flow of 2016 is before the restatement and 2026Q3 is $1,528M;
  debt is long-term only; stock pay is 0 in 2026Q2 and Q3; cash of 2025Q4 ($1,801M) is no line of the balance sheet; EBITDA adds other income.
- **Not read directly:** the releases of 2016Q1 to Q3 (only as year-ago columns), the footnotes of the 2022Q2 release (through the 2023Q2 one), and earnings calls.
- **Readings:** `companies/SPGI/crosscheck/qualtrim-2026-12-25.yaml` (December 13 stays).

## MA (December 25, 2026): done

Read: all 43 releases (2016Q1 on), every 10-Q and 10-K from February 2017, and the 8-K of February 14, 2023. By script, and by eye where a figure differed. Calendar year.

**Root causes.** One new one. **V:** the page's markup splits a word, so a text pattern passes over the quarter's sentence and takes the year to date's. The filing says "gro wth of 11%" for the
quarter and "growth of 12%" for nine months; we showed 12%. U came back in another form: the recast quarters were in an 8-K under Item 7.01, which we do not save.

| What | Old and new | Kind | Where it went wrong | Why no check caught it | Others at risk | What catches it now |
|---|---|---|---|---|---|---|
| Growth of cross-border volume | 2023Q4 24% → 18%, 2024Q2 18% → 17%, 2025Q4 15% → 14%, 2026Q3 12% → 11% | **Wrong number** (V) | A split word hid the quarter's sentence | R10 did not reread the text | By script, the 18 others with text figures: none | R10, new part |
| General and administrative, fourth quarters | $M: 2016Q4 1,096 → 983, 2017Q4 1,491 → 1,364; years 3,827 → 3,714, 4,653 → 4,526 | **Two bases** (Q) | The 10-K for 2018 moved $113M and $127M from advertising; the nine months were never filed again | R2 found it on December 25 | 05 | R2; `first_filed` |
| Buybacks, 2024Q4 | $3,389M → $3,470M; the year 10,954 → 11,035 | **Two bases** (Q) | The 10-K for 2025 moved $81M to other financing, for the year only | R2 found it | 05 | The same |
| Operating cash flow, 2016Q4 | $1,094M → $992M; the year 4,637 → 4,535. Free cash flow 1,035 → 933 | **Two bases** (Q) | The year was restated twice, its nine months once | R2 skipped any quarter whose nine months had been restated too | By script, all 32 companies: none | R2, extended; `as_filed_in` |
| Fourth-quarter EPS and shares | EPS by $0.01 or less (2023Q4 2.979 → 2.97); shares by 1M or 2M (2023Q4 937 → 939) | Rounding (L) | Worked out from the year and nine months | Inside R2's 1% | Any company | Typed from the releases |
| Owner EPS | 2022Q1 $2.75 → $2.41, 2023Q2 $2.89 → $3.11, 2019Q1 $1.771 → $1.767; years 2022 10.65 → 10.30, 2023 12.27 → 12.49 | **Missing entries** (decision 321) | We followed Mastercard's adjusted EPS, which keeps these tax items and one gain | R9 reads tagged items; these are in the text only | Any company with a change in its valuation allowance | Three new rows |
| Advertising and marketing | Inside "Other costs" → its own line, all 43 quarters | **Missing line** (B) | Another tag than the default | R7 found it | - | R7 |
| Network and services revenue, fees by kind | Started in 2022 or 2023, no fourth quarters → complete from 2021Q1 | **Blank** (U) | The 8-K of February 14, 2023 was never read | R8 accepted the reason | Any company that changed its presentation | Read (R10) |

- **The new checks on the twelve finished companies:** nothing, and nothing at the 19 still to be read. TSM, SNPS, TCEHY, NFLX and BAM have no text figures to reread. R2's new part and the split-word check find only the figures above.
- **From 2023 on:** 375 figures were compared with the releases by script (1,054 from 2016), and 268 KPI figures with their tables. What differs is explained in the table. Not compared one by one: margins, trailing
  sums and other worked-out values. All typed figures were checked by script against the document each cites: 111 KPI figures, 20 fourth-quarter figures and the one-offs are printed there; 91 are worked
  out from printed figures. The 2019Q1 gain's tax ($1M) is an estimate.
- **One-offs.** For 40 of 43 quarters owner EPS is Mastercard's adjusted EPS (net income within $1M). It differs in 2019Q1, 2022Q1 and 2023Q2, on purpose. Litigation, restructuring, Venezuela and the
  2021 tax matter now sit in their cost line. No combined rows, no double count. The $115M tax charge of 2023Q3 stays in owner EPS (Lue, 2026-12-26): the same new rule brought credits of unknown size that quarter.
- **Left in, no amount given:** tax benefits in 2019Q3, 2021Q2, 2021Q3 and 2022Q3; small investment write-downs in 2016Q3 and 2017Q1 and a gain in 2017Q3; $12M of gains in 2018, given for the year only.
- **Stays blank: amortization of bought intangibles.** It is filed for years only, with software in it ($760M in 2025). So owner EPS with amortization is blank too.
- **Break at 2018Q1:** about $30M a quarter moves from marketing to general and administrative. 2016 and 2017 cannot be restated by quarter; the card says so.
- **Cash and debt, said on the card:** cash $10,147M leaves out customer deposits of $2,231M, restricted cash of $564M, investments of $317M and stakes of $1,671M. Debt of $23,938M is all notes. Outside it: settlement
  obligations of $2,151M (assets $1,593M), $262M for lawsuits and operating leases of $833M (December 2025).
- **Free cash flow and software.** Since December 26, 2026 it takes off capitalized software (Lue, decision 324): 2025 $17,159M → $16,433M, 2026Q3 $4,865M → $4,759M. Every period from 2016 has the amount, so the line has
  no break. The case and the survival sum already took it off. Buybacks over four quarters are now 100.1% of free cash flow (96.1% before), just past the quality gate of 100%.
- **KPIs:** 13 charts. New: growth without currency, card spending, fees by kind and their growth, payments to banks as a share of fees, adjusted margin, cards. The chart of free cash flow with and without software is gone (decision 324). Rebates: 2020Q1 (+24%) and 2022Q4 (+14%) are
  filled. Every line of the Dec 24 report's signals has a chart. Not drawn: guidance (given on calls only), purchase transactions (the same story as switched ones), volume by five regions. Volume, cards and growth start in 2016Q4.
- **Russia** left in March 2022 and stays in the year-ago figures until 2023Q1, so growth reads low; the charts give the figures without it. A European rule does the same to volume growth until 2017Q2.
- **Case input, for Lue.** The start of $19.85 is adjusted EPS of $20.14 plus $0.31 of amortization less $0.60 of yearly legal and layoff costs. The page takes neither step, so its match is $20.14 (+1.5%). The 2031 figures carry
  the same steps (costs of 3% of profit in Bear and Base, 2% in Bull). On the page's basis throughout, Bear would return 1.9% a year (1.4%), Base 9.0% (8.5%), Bull 11.3% (11.0%); 2031 EPS $34.61 ($33.88), $39.01 ($38.14), $43.23
  ($42.68); growth a year 11.4% (11.3%), 14.1% (14.0%), 16.5% (16.5%); P/E 32.5x (33.0x). Recommended: keep it. No corrected figure feeds the case or the survival sum.
- **Report facts:** the sales, fee, rebate and cost tables in `scripts/ma_dec2026.py` equal the filings for 2016 to 2026, as do the 81% and 101% of cash to profit, the legal costs of 2.9%, the notes due and the settlement exposure. None was wrong. The price against owner EPS since 2017 (median 36.7x, low 26.2x, high 61.9x) still holds after the owner EPS changes: 36.6x, 26.2x, 62.0x.
  Not rechecked: figures before 2016, government grants, and statements from calls.
- **Signals, on the report's basis:** Bull: sales, +13% (line 12.5%). None is past a Bear line. Nearest: payments to banks, 52.7% of fees in nine months, up 2.1 points (Bear over 2.2 in a year). thesis.yaml has no warning signs; proposals are in 05.
- **Differences that are Qualtrim's:** free cash flow takes software off until 2022Q4 and in 2026Q3, not between; debt leaves out notes due within a year; cash includes investments; EBITDA includes other income; 2020Q2 buybacks of $10M (the 10-Q has none);
  SG&A up to 5% below the printed lines; 2016 stock pay is net of tax benefits; eight growth rates of 2018 and 2019 are 1 or 2 points off.
- **Not read directly:** earnings calls.
- **Readings:** `companies/MA/crosscheck/qualtrim-2026-12-25.yaml` (December 12 stays).
