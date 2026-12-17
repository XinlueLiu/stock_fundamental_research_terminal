# GOOGL | Q3 2026 and TTM earnings audit | 2026-12-16

**TTM ended 2026-09-30: clean owner EPS $10.82.** The terminal's 21% method yields **$10.823111** (filed/derived diluted EPS less 0.79 × pre-tax equity mark per share); the same bridge from net income available to common gives $10.8202-$10.8206. Release after-tax equity disclosures imply about 22% and $10.94 on the same periods.

## Primary filings

| Period | Statements | Earnings release |
|---|---|---|
| Q4 2025 | [10-K](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm) | [Ex. 99.1](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000012/googexhibit991q42025.htm) |
| Q1 2026 | [10-Q](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000048/goog-20260331.htm) | [Ex. 99.1](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000043/googexhibit991q12026.htm) |
| Q2 2026 | [10-Q](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000071/goog-20260630.htm) | [Ex. 99.1](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000066/googexhibit991q22026.htm) |
| Q3 2026 | [10-Q](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000084/goog-20260930.htm) | [Ex. 99.1](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000080/googexhibit991q32026.htm) |

USD millions except EPS and shares. Net income is all-holder net income; net income available to common deducts preferred dividends. Equity gains/losses are pre-tax `us-gaap:EquitySecuritiesFvNiGainLoss`.

| Quarter | Revenue | Operating income | Net income | Pref. div. | Net income to common | Equity gain (loss) | Diluted EPS | Diluted shares (M) | Owner EPS (21%) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Q4 2025 | 113,829 | 35,934 | 34,455 | 0 | 34,455 | 2,302 | 2.82 | 12,228 (terminal 12,230) | 2.6686 |
| Q1 2026 | 109,896 | 39,696 | 62,578 | 0 | 62,578 | 36,915 | 5.11 | 12,238 | 2.7270 |
| Q2 2026 | 119,796 | 40,770 | 112,193 | 86 | 112,107 | 99,031 | 9.11 | 12,309 | 2.7541 |
| Q3 2026 | 127,577 | 40,576 | 26,468 | 298 | 26,170 | (8,664) | 2.12 | 12,368 | 2.6734 |
| **TTM** | **471,098** | **156,976** | **235,694** | **384** | **235,310** | **129,584** | | | **10.823111** |

Q4 2025 lines are FY less 9M 2025 (release Q4 revenue $113,828M; diluted EPS $2.82 and shares 12,228M); Q1-Q3 2026 are filed. Owner EPS uses the terminal's derived Q4 diluted EPS $2.8173 on 12,230M shares; at the release's $2.82/12,228M it would be $2.6713. The 19M mandatory convertible preferred shares convert in May 2029 into 42.8M-53.75M common shares at the filed conversion rates.

## Release equity-impact definitions vs current method

Each release footnote defines the "net effect" of the gain/loss on equity securities as the effect on the provision for income tax, net income and diluted net income per share; amounts below are as printed (rounded to $0.1B / $0.01 EPS). The current terminal method instead applies 21% tax to the pre-tax filing line and removes the resulting 79% after-tax amount from net income and diluted EPS.

| Quarter | Pre-tax gain (loss) | Release effect on tax provision / net income / diluted EPS | Current method after-tax gain (21%) |
|---|---:|---|---:|
| Q4 2025 | 2,302 | +$483M / +$1.8B / +$0.15 | 1,818.6 |
| Q1 2026 | 36,915 | +$8.2B / +$28.7B / +$2.35 | 29,162.9 |
| Q2 2026 | 99,031 | +$21.9B / +$77.1B / +$6.26 | 78,234.5 |
| Q3 2026 | (8,664) | -$1.9B / -$6.7B / -$0.55 | (6,844.6) |
| TTM | 129,584 | | 102,371.4 |

The release amounts imply 21.0% Q4, 22.2% Q1, 22.1% Q2 and 21.9% Q3. Starting from common net income, subtracting the signed pre-tax mark and adding the signed release tax effect, then dividing by each quarter's terminal diluted shares gives $2.669, $2.767, $2.841 and $2.663, TTM **about $10.94** versus **$10.82** at 21%. This is a sensitivity, not a filing restatement.

## Preferred dividends and net-income scope

Q2 2026 preferred dividends are $86M, Q3 $298M and 9M $384M; 9M 2025 were zero. Net income available to common is $112,107M Q2, $26,170M Q3 and $200,855M 9M 2026. The terminal's `owner_eps` starts from diluted EPS and uses the common earnings basis; its `owner_net_income` is total all-holder net income less the after-tax equity mark and does not deduct preferred dividends, a $384M TTM scope difference flagged here rather than treated as an identified calculation error.

## Amortization, SBC and owner EPS basis

- **Amortization:** Q1 $178M, Q2 $367M, Q3 $375M; 9M 2026 $920M (Q3 2025 $129M; 9M 2025 $375M). Q3 2026 definite-lived intangibles net $8.55B; expected amortization is $374M for the rest of 2026, $1,310M 2027, $1,148M 2028, $1,100M 2029, $1,056M 2030 and $3,562M thereafter. Q4 2025 amortization is not disclosed in the 2025 10-K/release or tagged in companyfacts, so `intangible_amortization` and `owner_eps_full` are blank for Q4 2025 and no TTM amount is inferred. `owner_eps` keeps amortization deducted.
- **SBC:** GAAP operating income already expenses SBC: $23,338M 9M 2026 and $30,409M TTM ($7,071M Q4 2025, $6,751M Q1, $7,957M Q2, $8,630M Q3). `owner_eps` removes only the equity marks, so SBC is counted once; `owner_eps_sbc` is a separate metric (TTM about $8.77).

## Cash, debt, FCF and buybacks at 2026-09-30

- **Cash and securities:** cash and equivalents $56,334M; marketable securities $208,764M (marketable equity $90,384M, including $75,200M restricted SpaceX shares; government bonds $68,629M; corporate debt $27,054M; mortgage/asset-backed $22,697M); total $265,098M. Cash plus debt securities is $174,714M; cash plus marketable securities excluding restricted SpaceX is $189,898M. Non-marketable securities are $135,230M: measurement-alternative carrying value $128,169M (initial cost $48,595M; cumulative upward $88,784M; downward $9,210M) plus equity-method/other $7,061M; primarily one private company. This aggregate is carrying value, not verified market equity.
- **Debt:** long-term debt carrying $125,102M (face value $127,485M; fair value about $114,900M); current portion $1,016M; commercial paper $0; total $126,118M. The terminal's cash metric is cash only, so its `net_cash` of -$69,784M is narrower than cash plus marketable securities less debt ($138,980M). 9M 2026 debt proceeds were $85,222M and repayments $8,879M.
- **FCF:** TTM operating cash flow $179,551M less capex $159,804M = **$19,747M**; less gross SBC $30,409M = **-$10,662M**. Q4 2025 FCF $24,551M; Q1 $10,116M; Q2 -$5,855M; Q3 -$9,065M (Q3 after SBC -$17,695M). The cash-flow statement separately shows $17,424M net stock-award payments for 9M 2026 (Q3 $5,368M).
- **Buybacks and issuance:** Q1-Q3 2026 repurchases are $0; Q4 2025 were $5,899M. The April 2025 $70.0B authorization had $69.5B remaining. 9M 2026 common-stock proceeds were $42,870M and preferred proceeds $19,063M ($61,933M total). Q3 ATM sales were 12M Class A for $4.3B and 24M Class C for $8.1B net, with $27.6B remaining under the $40.0B program.

## Scenario inputs and limits

`companies/GOOGL/scenarios.yaml` uses TTM base owner EPS **$10.82** with 20x exits and no separate stake value entered. Scope limits: Q4 2025 amortization is unavailable in the reviewed filings; the 10-Q does not identify the private company or provide a market-value bridge for non-marketable securities; release equity-mark effects are rounded; no market or valuation analysis is included.
