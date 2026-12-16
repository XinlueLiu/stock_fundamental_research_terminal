# MSFT | FY27 Q1 evidence pilot | 2026-12-15

**TTM ended 2026-09-30:** corrected full owner EPS is **$18.51**, down from
$18.59 before the two OpenAI corrections. The report's **$17.06 remains unreconciled**.

## EPS bridge (decisions 100 and 103)

Sum quarterly diluted EPS, retaining the GAAP tax charge. The terminal uses
reported EPS for Q2, Q3 and Q1 and derives FY26 Q4 as $35,766M / 7,441M shares.
Remove signed after-tax OpenAI gains/losses using each quarter's diluted shares,
then add intangible amortization net of that quarter's GAAP effective tax.

| Corrected TTM bridge | USD/share |
|---|---:|
| GAAP diluted | 19.156612 |
| Remove net OpenAI gains | −1.106915 |
| Clean EPS (`owner_eps`) | 18.049697 |
| After-tax intangible amortization | +0.463748 |
| Full owner EPS (`owner_eps_full`) | 18.513445 |

The legacy scenario used the old inputs and deducted stock-based compensation
(SBC) a second time despite GAAP already expensing it: $18.587593 − $1.354429
= $17.233164. The **$17.23** base and **$36.08** calendar-2031 forecast remain
pending a joint restatement with Lue.

## Cached primary evidence

OpenAI effects on net income in USD millions (gain positive). Links point to
the SEC statements and the corresponding 8-K Exhibit 99.1 reconciliations.

| Quarter | Release date | Statements | Release / current | Legacy |
|---|---|---|---:|---:|
| FY26 Q2 | 2026-01-28 | [10-Q](https://www.sec.gov/Archives/edgar/data/789019/000119312526027207/msft-20251231.htm) | [+7,583](https://www.sec.gov/Archives/edgar/data/789019/000119312526027198/msft-ex99_1.htm) | +7,600 |
| FY26 Q3 | 2026-04-29 | [10-Q](https://www.sec.gov/Archives/edgar/data/789019/000119312526191507/msft-20260331.htm) | [−14](https://www.sec.gov/Archives/edgar/data/789019/000119312526191457/msft-ex99_1.htm) | −583 |
| FY26 Q4 | 2026-07-29 | [10-K](https://www.sec.gov/Archives/edgar/data/789019/000119312526323660/msft-20260630.htm) | [+480](https://www.sec.gov/Archives/edgar/data/789019/000119312526323632/msft-ex99_1.htm) | +480 |
| FY27 Q1 | 2026-10-28 | [10-Q](https://www.sec.gov/Archives/edgar/data/789019/000119312526436133/msft-20260930.htm) | [+207](https://www.sec.gov/Archives/edgar/data/789019/000119312526436122/msft-ex99_1.htm) | +207 |

Legacy Q2 used a rounded gain. The $583M loss belongs to **FY25 Q3**, the comparative
period. Correcting only those two inputs changes EPS by
`17/7,460 − 569/7,445 = −$0.07415`, giving $18.05 clean and $18.51 full.

FY26 including Q1 (FY27 Q1 release, comparative column) reconciles exactly:
−3,086 + 7,583 − 14 + 480 = **+$4,963M**, matching the FY26 Q4 release's
annual reconciliation (8-K 0001193125-26-323632, Ex. 99.1). FY26 reported
net income of $133,749M less that gain gives $128,786M clean.

## FY27 Q1 cash flow and commitments

- **Cash FCF:** $58.000B operating cash flow less $39.367B cash PP&E additions
  = $18.633B. Less $3.134B gross SBC = **$15.499B**. TTM FCF of $59.957B less
  **$12.556B TTM SBC** = $47.401B. Operating cash flow adds SBC back.
- **Leases:** The lease note shows $5.192B of right-of-use assets obtained for
  finance lease obligations. These noncash additions are outside cash capex.
- **Repurchases:** $4.379B cash outflow versus $2.925B for 6M program shares.
  The program table excludes about $1.5B of employee tax withholding.
- **Remaining performance obligations:** $677B commercial (+73% YoY) is part
  of $683B total at September 30.

## October 28, 2026 management disclosures

On the [FY27 Q1 earnings call](https://www.microsoft.com/en-us/investor/events/fy-2027/earnings-fy-2027-q1),
the CFO reported **$45.2B capex including $7.4B of finance leases**, counted
at full principal on commencement. Adding $7.4B to cash PP&E gives $46.767B,
not $45.2B. The call and lease note do not provide an exact reconciliation.

Commercial bookings fell 12% YoY reported and 11% in constant currency. The
call discussed large Copilot deployments without a new aggregate seat count.

Microsoft's [FY27 Q1 investor metrics](https://www.microsoft.com/en-us/investor/earnings/fy-2027-q1/metrics)
show recast Azure revenue growth of **40%, 39%, 40%, 42%** YoY for FY26 Q1–Q4
and **48%** for FY27 Q1. Use this series consistently: the older Azure and
other cloud services measure grew 43% in FY26 Q4, versus 42% recast.

## Cloud revenue comparison

Three months ended September 30, USD millions. Each row links to the September 2026
10-Q and uses its comparative period.

| Reported line | 2025 | 2026 | Increase |
|---|---:|---:|---:|
| [Azure, recast (Note 16)](https://www.sec.gov/Archives/edgar/data/789019/000119312526436133/msft-20260930.htm) | 22,384 | 33,165 | 10,781 |
| [AWS net sales](https://www.sec.gov/Archives/edgar/data/1018724/000101872426000040/amzn-20260930.htm) | 33,006 | 45,984 | 12,978 |
| [Google Cloud revenue](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000084/goog-20260930.htm) | 15,157 | 30,709 | 15,552 |

Azure accounted for **10,781 / 39,311 = 27.4%** of the combined increase in these
three lines. This is **not infrastructure market share**. The reporting scopes differ:
Google Cloud includes Workspace subscriptions and TPU system sales alongside
consumption services.

## Not verified and next checks

Obtain the report's quarterly bridge for $17.06; check periods, share counts,
taxes and SBC without inferring a missing adjustment. Check for a cash-to-capex bridge covering
payment timing and the scope of lease additions before attributing the gap.
