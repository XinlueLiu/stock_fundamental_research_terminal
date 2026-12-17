# ASML | Phase 2 earnings reconciliation | 2026-12-16

**TTM through September 27: €35.00 diluted US GAAP EPS; €33.67 excluding the equity gain at assumed zero tax.** Q3 remains the latest earnings release (October 14, 63 days ago). No newer results in the refreshed [SEC index](https://data.sec.gov/submissions/CIK0000937966.json). Q3 cash flow benefited from a large swing in operating balances.

## Filed results and derived cash flow

€ millions except diluted EPS; shares in millions. TTM sums the four quarters, including per-share figures. FCF below follows ASML: operating cash flow (CFO) less purchases of PP&E **and** intangibles.

| 6-K statements | Sales | Operating income | Net income | Shares | EPS | SBC | CFO | PP&E | Intangibles | FCF |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [Q4 2025](https://www.sec.gov/Archives/edgar/data/937966/000162828026003701/financialstatementsusgaa.htm) | 9,718.1 | 3,431.1 | 2,839.6 | 387.0 | 7.34 | 55.6 | 11,410.3 | 447.9 | 22.5 | 10,939.9 |
| [Q1 2026](https://www.sec.gov/Archives/edgar/data/937966/000162828026025147/financialstatementsusgaa.htm) | 8,766.9 | 3,157.8 | 2,756.7 | 385.7 | 7.15 | 31.1 | −2,185.6 | 402.4 | 19.9 | −2,607.9 |
| [Q2 2026](https://www.sec.gov/Archives/edgar/data/937966/000162828026048235/financialstatementsusgaa.htm) | 9,326.5 | 3,456.1 | 2,917.6 | 384.9 | 7.58 | 58.5 | 1,703.0 | 299.4 | 86.6 | 1,317.0 |
| [Q3 2026](https://www.sec.gov/Archives/edgar/data/937966/000162828026065813/financial_statementsxusx.htm) | 11,662.0 | 5,172.8 | 4,960.4 | 383.5 | 12.93 | 73.2 | 11,797.6 | 413.3 | 33.9 | 11,350.4 |
| **TTM** | **39,473.5** | **15,217.8** | **13,474.3** | — | **35.00** | **218.4** | **22,725.3** | **1,563.0** | **162.9** | **20,999.4** |

Cross-check: [FY2025 20-F](https://www.sec.gov/Archives/edgar/data/937966/000162828026011378/asml-20251231.htm) sales 32,667.3, net income 9,609.4, diluted EPS €24.71 and CFO 12,658.5. FY less prior 9M plus current 9M ties TTM sales, income and CFO. Filed 9M 2026 EPS €27.64 differs from the quarterly sum €27.66 because each period uses its own weighted shares and rounding.

## Earnings bridge

Q3: 5,172.8 operating income + 509.7 equity gain + 68.2 interest and other − 925.0 tax + 134.7 equity-method profit = 4,960.4. Divide by 383.5 for €12.93 diluted (€12.95 basic). Retain equity-method profit. The separate −508.8 CFO adjustment is not the earnings gain.

The terminal's `owner_eps` removes 509.7 / 383.5 = €1.3291 from reported EPS at assumed zero tax: **€11.60 Q3 / €33.67 TTM**. The 6-K does not identify the entire gain as Mistral or disclose its specific tax. At the displayed 16.1% effective rate, the exclusion is 427.6383 / 383.5 = €1.1151, giving **€11.81 / €33.88** (sensitivity). Both start from reported €12.93 / €35.00. Dividing adjusted net income by displayed shares instead gives Q3 €11.61 / €11.82, a cent higher from rounding.

GAAP already expenses stock compensation. `owner_eps_sbc` deducts it again (€11.44 / €33.20); use the single-charge bridge above. No separate adjusted EPS reconciliation found. `owner_eps_full` is blank: FY2025 total intangible amortization of 123.5 (20-F Note 12) does not establish quarterly acquired-only amortization.

## Why cash exceeded earnings

Q3 6-K pp. 5, 8–9: net income 4,960.4 − 171.8 net reconciliation items + **7,009.0 changes in assets and liabilities** = 11,797.6 CFO. Noncurrent contract liabilities rose 3,570.3 → 9,300.6 (+5,730.3), consistent with customer advances (20-F Note 2). This balance change does not measure cash prepayments: current contract liabilities are aggregated, and reclassification can move balances. Receivables rose 2,000.2 and inventories 167.8, both offsets, while total current liabilities rose 2,749.7. The filing does not isolate cash advances from other working-capital flows.

Q3 less the H1 outflow gives 7,009.0 − 6,772.7 = 236.3, a 0.1 rounding difference from filed 9M **236.2**. The three quarterly figures tie: −5,158.1 − 1,614.7 + 7,009.0 = 236.2. **Do not extrapolate Q3 conversion.**

Q3 FCF from statement lines is 11,797.6 − 413.3 − 33.9 = **11,350.4**, which rounds to 11,350. The [Q3 presentation, p. 16](https://www.sec.gov/Archives/edgar/data/937966/000162828026065813/a2026_10x14xpresentation.htm) shows **11,351**, consistent with its whole-million inputs (11,798 − 447). The 0.6 difference cannot be resolved further without unrounded figures.

TTM PP&E ties both ways: 447.9 + 402.4 + 299.4 + 413.3 = 1,563.0 = 1,573.6 − 1,125.7 + 1,115.1 (FY less prior 9M plus current 9M). The engine deducts only PP&E: 11,384.3 Q3 / 21,162.3 TTM, higher than the statement-based FCF by 33.9 / 162.9. ASML-basis TTM FCF less SBC is 20,781.0; CFO adds SBC back.

Cash: 6,671.9 + 11,797.6 − 4,686.5 investing − 5,755.9 financing + 3.8 FX = 8,030.9. Add 4,704.2 short-term investments for 12,735.1 liquidity. Less 1,963.0 noncurrent debt gives **10,772.1 before current debt**. The engine defaults current debt to zero. Q3 aggregates current liabilities; 20-F Note 16 lists €750m principal due May 2027. Exact Q3 total debt and net cash remain unverified.

## Local verification

EUR facts matched the quarterly inputs. The database stores USD, one New York registry share per ordinary share. The engine divides quarterly flows and EPS by the mean of daily reciprocal [DEXUSEU](https://fred.stlouisfed.org/series/DEXUSEU) rates (Q3 equivalent $1.150969/€); balances use the last available rate (September 25: $1.1400/€). Summing translated quarters gives $40.6169 diluted / $39.0872 gain-adjusted TTM EPS.

`uv run terminal` results: `filings ASML` 593 indexed; `fetch ASML --refresh` 11,381 facts seen, zero new; `build ASML` 15 quarters, 2,592 values; `check ASML` 111 passed, zero failed, 12 incomplete FY2023–25 sums (depreciation, intangible amortization, buyback shares, dividends). `verify ASML` one pass, **zero quarterly comparisons** in the indexed archive. The statement checks above used the linked SEC originals directly.
