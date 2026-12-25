# Phase research progress

Started 2026-12-15 on `v0.6`. MSFT, GOOGL, AMZN and META use the
December 24 [shared cases](../../companies/phase_research/Group-1-Hyperscalers/Hyperscalers-Shared-Cases-Dec24-2026.md)
(decisions 284, 287 and 300). Their own reports hold the stories, signals and reading logs (283).
TCEHY uses the same rules in its
[December 24 report](../../companies/phase_research/Group-7-China-and-Attention/TCEHY-Phases-1-4-Dec24-2026.md)
(decisions 285, 286 and 300). TSM follows the four's spending in its
[December 23 report](../../companies/phase_research/Group-6-Semis-and-EDA/TSM-Phases-1-4-Dec23-2026.md)
(decision 289), and so does AVGO in its
[December 23 report](../../companies/phase_research/Group-6-Semis-and-EDA/AVGO-Phases-1-4-Dec23-2026.md)
(decision 290). ASML, SNPS, CDNS, QCOM and INTC have December 23 reports in the same folder, and
decision 291 sets the exit multiples of all seven. On December 24 all seven got new reports whose
Bears share one ordinary chip downturn (decision 299; the December 23 Base and Bull are unchanged):
[TSM](../../companies/phase_research/Group-6-Semis-and-EDA/TSM-Phases-1-4-Dec24-2026.md),
[AVGO](../../companies/phase_research/Group-6-Semis-and-EDA/AVGO-Phases-1-4-Dec24-2026.md),
[ASML](../../companies/phase_research/Group-6-Semis-and-EDA/ASML-Phases-1-4-Dec24-2026.md),
[SNPS](../../companies/phase_research/Group-6-Semis-and-EDA/SNPS-Phases-1-4-Dec24-2026.md),
[CDNS](../../companies/phase_research/Group-6-Semis-and-EDA/CDNS-Phases-1-4-Dec24-2026.md),
[QCOM](../../companies/phase_research/Group-6-Semis-and-EDA/QCOM-Phases-1-4-Dec24-2026.md) and
[INTC](../../companies/phase_research/Group-6-Semis-and-EDA/INTC-Phases-1-4-Dec24-2026.md).
MA, V and SPGI (Group 2), NFLX (Group 7) and CNSWF, AAPL, ISRG and AXON (Group 8) have December 24
reports too: new Bears for MA, V, CNSWF, ISRG and AXON (decision 301), SPGI's on the new spending
path (300), and a survival answer for all eight. Base and Bull are from decisions 292 and 293.
[MLM](../../companies/phase_research/Group-4-Physical-Infrastructure/MLM-Phases-1-4-Dec24-2026.md),
[VMC](../../companies/phase_research/Group-4-Physical-Infrastructure/VMC-Phases-1-4-Dec24-2026.md),
[ROAD](../../companies/phase_research/Group-4-Physical-Infrastructure/ROAD-Phases-1-4-Dec24-2026.md),
[WM](../../companies/phase_research/Group-4-Physical-Infrastructure/WM-Phases-1-4-Dec24-2026.md)
and [GFL](../../companies/phase_research/Group-4-Physical-Infrastructure/GFL-Phases-1-4-Dec24-2026.md)
have December 24 reports with ordinary-recession Bears (decision 298).
[BAM](../../companies/phase_research/Group-3-Brookfield/BAM-Phases-1-4-Dec24-2026.md),
[BN](../../companies/phase_research/Group-3-Brookfield/BN-Phases-1-4-Dec24-2026.md),
and [CEG](../../companies/phase_research/Group-8-Standalones/CEG-Phases-1-4-Dec24-2026.md)
have December 24 reports with new Bears and survival answers (decision 302). Their Base and Bull are
still the December 13 and 14 research; CEG has no Bull.
[BRK-B](../../companies/phase_research/Group-8-Standalones/BRKB-Phases-1-4-Dec24-2026-r2.md) has a second
December 24 report with three new cases, valued in two parts (decision 306).
[GE](../../companies/phase_research/Group-5-Aerospace-Aftermarket/GE-Phases-1-4-Dec24-2026.md) and
[SAFRY](../../companies/phase_research/Group-5-Aerospace-Aftermarket/SAFRY-Phases-1-4-Dec24-2026-r2.md)
have December 24 reports with one shared set of three cases (decision 304).
[CP](../../companies/phase_research/Group-4-Physical-Infrastructure/CPKC-Phases-1-4-Dec24-2026.md)
has a December 24 report with its first cases (decision 305). All 32 companies now have a Bear built under
decisions 295 and 296.
ASML completed a private light refresh (Phases 1–3) on December 16.
The local `phase-research` skill reads the December 15
framework. Reports are committed without personal position data (2026-12-20); the
unredacted originals stay in the git-ignored `portfolio/phase_research_originals/`. This register tracks work on the terminal, **not**
whether a company has passed an investment screen.

## Coverage

An audit compares the full report (including refreshes and superseded sections) with the
terminal. It does not verify the research against filings. Split a row when tickers reach
different stages. Record source periods and dates in each audit before marking verification
complete. A dash means pending; N/A means no terminal company.

| Group and audit | Companies | Audit | Primary verification | Site | QA |
|---|---|---|---|---|---|
| [1 · Hyperscalers](research-audit/01-03.md) | MSFT (pilot) | Read | [FY27 Q1, TTM bridge and cloud comparison](research-audit/MSFT.md) | Six tabs; business review on Company and Framework | Pilot approved for further development |
| [1 · Hyperscalers](research-audit/01-03.md) | GOOGL | Read | [Business audit](research-audit/GOOGL.md); [Q3 2026 and TTM earnings](research-audit/GOOGL-earnings.md) | Six tabs; Search, cloud peers, cash and EPS bridges, scenario basis | Nine tabs in both themes, screenshots, console and privacy checked; 703 tests passed, Ruff clean |
| [1 · Hyperscalers](research-audit/01-03.md) | AMZN | Read | — | — | — |
| [1 · Hyperscalers](research-audit/01-03.md) | META | Read | [Dec 22 FY26E–31 rebuild, Phases 1–3](../../companies/phase_research/Group-1-Hyperscalers/META-Phases-1-4-Dec22-2026.md): FY25 K, through Q3 2026 plus October–December funding and releases | Terminal uses the shared cases (decision 284) | Offline model and report tie-outs, see 04 |
| [2 · Payments and benchmarks](research-audit/01-03.md) | MA, SPGI, V | Read | — | — | — |
| [3 · Brookfield](research-audit/01-03.md) | BAM, BN | Read | — | — | — |
| [4 · Infrastructure](research-audit/04-05.md) | GFL, WM, MLM, VMC, ROAD | Read | See the Dec 24 reports above for sources and estimates | Dec 24 cases on Home and Scenarios | Model and report table tie-outs |
| [4 · Infrastructure](research-audit/04-05.md) | CP (files named CPKC) | Read | See the Dec 24 report above | Added Dec 24; cases on Home and Scenarios | Model and report table tie-outs |
| [5 · Aerospace](research-audit/04-05.md) | SAFRY | Read | See the Dec 24 r2 report above | Dec 24 cases on Home and Scenarios | Model and report table tie-outs |
| [5 · Aerospace](research-audit/04-05.md) | GE | Read | See the Dec 24 report above | Added Dec 24; cases on Home and Scenarios | Model and report table tie-outs |
| [6 · Semiconductors and EDA](research-audit/06.md) | ASML | Read | [Q3 2026 business](research-audit/ASML.md); [TTM earnings](research-audit/ASML-earnings.md) checked directly against 6-Ks and 20-F; zero quarterly archive comparisons. Forecasts frozen. | Six tabs; Dec 17 renderer fixes distinguish USD cash and EPS from EUR charts, September TTM from FY2026 | Nine tabs in both themes, screenshots and console checked; favicon 404 only. 706 Python and 6 Node tests passed; Ruff clean. |
| [6 · Semiconductors and EDA](research-audit/06.md) | AVGO, CDNS, INTC, QCOM, SNPS, TSM | Read | — | — | — |
| [7 · China and attention](research-audit/07-08.md) | NFLX, TCEHY | Read | — | — | — |
| [8 · Standalones](research-audit/07-08.md) | AAPL, AXON, BRK-B (report: BRKB), CEG, CNSWF, ISRG | Read | — | — | — |

All 32 reports were read through the end and compared locally. The tables record differences,
not approved changes. Preserve explicit exceptions (e.g. SAFRY's multiple, CDNS's tax basis
and SNPS's excluded guide-miss case). Recheck suspected duplicate stock-pay deductions in
both reports and model inputs before changing either.

META [Dec 22 r2](../../companies/phase_research/Group-1-Hyperscalers/META-Phases-1-4-Dec22-2026-r2.md)
refines Phases 1–3 scenarios only. The shared cases above replaced its endpoints; its
engine, 22× and $2.10 dividend stay. Base misses 15% and fails the growth gate. Check whether useful work per dollar, idle capacity and actual asset
retirements support the modeled refresh budgets; company-wide returns do not
identify AI returns. Verify FY27 guidance and consensus after Q4, commissioning and
replacement costs, cloud versus owned capacity, settlement cash, share issuance and
standalone product contribution. Complete proxy and peer checks. The Dec 21 close
is for the 22× no-stakes comparison only; framework examples remain
frozen at Dec 18 (close) and Dec 17 (Treasury). Neither is a live update.

See the [work log](06-worklog.md) for the checks on the December 24 chip publication.

## Before rollout

1. Distinguish the original analysis, last full rerun, light refresh, latest earnings and
   market-data dates. An earnings release expires the prior band. A daily quote does not
   renew it. Recheck the source documents before publishing a replacement.
2. Reconcile the reported, adjusted and owner EPS bases with cash and diluted shares.
   Record every adjustment's source, period, units and tax treatment. Resolve definitions
   before comparing results. Keep reported facts, calculations and assumptions separate.
3. Test the forecast against yearly sources and uses. Apply the research-date exit cap
   without resetting it on each close. Compare the gate at the quote and at entry using
   the same earnings basis as the forecast. Flag open rules rather than choosing silently.
4. For each page, identify evidence that tests the business case: a named operating metric,
   a peer comparison on like definitions and the next disclosure that could change the view.
   Do not import personal notes. Keep the decision layer deferred and SNPS/CDNS numbers-only.
5. The Dec 17 full build and separate `--no-private` export passed for 29 companies.
   Position data was absent and the corrected ASML review matched the local build.
   Review the ASML pilot with Lue before resuming MSFT or applying it to other groups.
   Do not onboard research-only names or release without approval.
