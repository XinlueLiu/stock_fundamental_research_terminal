# Microsoft | December 22, 2026 | What must the AI build earn?

**Scope:** Research proposal, seven days after the [December 15 driver model](MSFT-Forecast-Proposal-Dec15-2026.md).
Focused Phase 2 rebuild and Phase 3 comparison, not a new full business review.
The previous valuation was visible before this work. No change to the terminal.
Amounts are US$ billions except per-share figures and where marked.
`[filed]` issuer filing; `[cf]` prior work carried once, not independently refreshed;
`[est]` conditional assumption; `[calc]` arithmetic or simulation, not guidance.

## What changed

**Base [calc]: $28.41 calendar 2031 owner EPS, 7.14% annual return at
the December 21 close, versus 9.98% under the prior terminal assumptions.**
At the old exit multiple the new result is 7.89%. The difference is mostly
the margin assumption, not an extra replacement bill. The comparison
remains well below 15%, and the separate growth gate fails.

The old model already charged depreciation. Its much bigger bet was that the
next dollar of sales would earn **71.3 cents before depreciation, amortization,
interest and tax** [calc]: (492.53 − 240.06) / (747.2 − 392.9), FY27–32.
That is a group-wide incremental margin, not an observed Azure margin.
Holding the FY27 EBITDA margin flat instead removes about **$36B** of FY32
EBITDA [calc, December 15 convention]. Two observations of higher margins
alongside a higher Azure mix cannot establish that Azure caused the improvement.
Fixed software costs can scale well, but electricity, third-party capacity,
support and inference costs are not fixed. The revised Base gives Microsoft
credit for preserving its already improved margin, not another five years of
automatic expansion.

## One AI environment, two ways to earn money

| Shared condition [est] | Microsoft | Meta |
|---|---|---|
| Bear: useful AI gets cheaper but customers capture the savings; revenue disappoints and orders adjust late | Price pressure, weaker software upgrades, unabsorbed capacity and delayed spending cuts | Less incremental ad yield, then cuts; earlier orders still need funding |
| Base: use spreads, competition passes through some savings and demand gradually matures | More Azure consumption and paid software, without assuming rising cash margin | Better targeting supports sales, but incremental ad returns fade |
| Bull: customers demonstrate durable productivity gains and expand paid usage | Strong utilization and some operating leverage support more infrastructure | Strong conversion gains finance continued expansion |

These are shared economic conditions, not identical revenue elasticities or
assigned probabilities. Meta monetizes an improvement in an ad auction.
Microsoft can bill for compute before an end customer earns a return on it.
That timing helps near-term revenue but transfers some risk to contract
renewal, collections and the financing of large customers. A paid invoice,
a booked contract and a sustainable customer business are three different tests.

**What would change the assessment?** Over the next four quarters compare
Azure growth with cash collections, revenue from OpenAI with its receivable,
and cloud gross margin with the dollars of incremental operating profit.
Look for paid Copilot revenue net of seat displacement and bundled discounts,
not adoption counts alone. Separate recurring software economics from the
capital needed for inference. A persistent decline in cash profit per dollar
commissioned despite rising sales is stronger contrary evidence than one
quarter of falling gross margin. These are research questions, not new rules.

## Phase 2 | Rebuild

**Earnings basis [calc].** September 2026 trailing GAAP diluted EPS 19.156612
less signed after-tax OpenAI effects 1.106915 = 18.049697, plus acquired
intangible amortization after tax 0.463748 = **18.513445**. SBC remains
expensed. The FY26 Q4 Anthropic gain is still in the starting period, not
extrapolated as recurring investment income. The earlier estimated excess
other income of about $0.51/share [cf] is not an issuer adjustment. Taking it
out would increase growth from the lower starting point, not change exit cash.

### Demand, spending and margin [est]

Retain the [December 15 inputs, §§2–3](MSFT-Forecast-Proposal-Dec15-2026.md)
as the control, including its FY27 quarterly bridge, tax, financing, software,
share and dividend schedules. No new macro data are inferred from the date.
For FY28 through FY32 the demand and investment assumptions are:

| Case | Azure demand growth, % | Agents & Infra ex Azure growth, % | Investment incl. finance leases | Short share / new book life |
|---|---|---|---|---|
| Bear | 22/15/12/10/9 | 7/6/5/5/4 | 205/180/165/160/160 | 75% / 5y |
| Base | 32/25/20/17/15 | 10/9.5/9/8.5/8 | 235/245/250/255/260 | 70% / 6y |
| Bull | 40/32/25/21/18 | 12/11.5/11/10/10 | 265/285/300/310/320 | 65% / 6y |

Azure includes traditional cloud workloads. The remaining segment includes
more than Copilot. Without separate costs and billings, splitting either
into assumed AI dollars would give false precision. The software downside
uses the Bear path for the whole residual segment. The customer stress removes
one quarter's OpenAI revenue annualized from Azure demand from FY28 onward;
it is a scale test, not a claim all those billings were Azure, a default forecast
or a simultaneous write-off of the receivable.

From FY28, Bear loses the prior model's one percentage point for price
pressure against the FY26 EBITDA margin, with no mix uplift. Base holds
FY27's group margin. Only Bull earns the previous Base slope: FY26 margin
plus 0.337 × change in Azure revenue share from FY26, capped at 68%.
This is a test of operating leverage, not a claim about a segment margin.
The cash model retains the costs of financing buybacks and the cash floor;
borrowing to defend distributions is a warning, not proof they are affordable.

**Why flat is defensible but not safe.** On the October 28 call [management],
Microsoft said Azure's own margin improved, yet the shift to Azure reduced
Microsoft Cloud gross margin to 66%, with roughly 65% guided for Q2. Those
are not EBITDA margins. They demonstrate why mix and efficiency must be
separated. Foundry revenue more than tripled; releasing unused CPU capacity
and better GPU efficiency helped, as did unexpectedly favorable token pricing.
The first two can recur without more purchases; the last can reverse.
Paid M365 commercial seats grew 5%, but management declined to update the
Copilot count. That is evidence of distribution, not standalone Copilot profit.
Commercial remaining obligations grew 73% to $677B, but only about 30% were
expected as revenue within a year and bookings fell 12% against a difficult
comparison. Neither number is a five-year Azure growth rate.

**The useful-life change was for buildings, not GPUs.** On July 29 [management],
Microsoft extended datacenters and office buildings from 15 to 25 years
starting FY27. It expected little FY27 profit benefit and more future
datacenter leases to be classified as operating rather than finance leases.
Operating rent consumes cash and reduces EBITDA; a lower reported capex
number need not mean a lower economic cost. No separate rent is added on
top of the group margin. Holding lease mix fixed isolates the accounting
effect but may misstate the actual mix and timing of cash costs.

Use 25 years on the long-lived portion of FY27+ purchases only, beginning
six quarters after purchase [est]. Keep historical vintages on the prior
schedule because the remaining eligible basis is unknown. Not every long
asset is a building; this is a sensitivity to new construction, **not** a
reconstruction of Microsoft's transition accounting. Compare with 15 years
on the same purchases. The incremental book benefit per full service year
is eligible cost × (1/15 − 1/25), not an improvement in compute output.

### Can the budget both renew and expand the fleet?

Use gross active short-equipment spending as a proxy for capacity, **not**
a count of GPUs. Begin with FY21 purchases. Apply the earlier 60% short
share to history, 75% to FY27 and the case mix thereafter. A purchase enters
service one quarter later. The central 22 quarters of service match the
[Meta illustration](META-Phases-1-4-Dec22-2026-r2.md) for comparison;
they are not a Microsoft retirement disclosure. Book depreciation continues
on its own schedule. Quarterly active cost = prior active cost + commissioned
− retired. At unchanged replacement cost, renewals are the lesser of annual
commissions and retirements. A negative net addition means contraction.
**Never add all retirements to a budget already paying for renewal.**

Modeled Azure sales are the lesser of demand and FY27 Azure sales ×
average active cost relative to FY27 × compounded change in net revenue
capacity per dollar. The central net change is zero: better hardware can
be offset by cheaper service, lower utilization or capacity reserved for
internal products. A one-year gap does not destroy future demand by formula.
This tests whether sales fit a spending path, not whether all equipment is
Azure's, available power is adequate, or customers will pay. The ceiling
cannot identify physical utilization. A lower yield can also reflect an
allocation shift to Copilot; a higher yield need not imply higher margin.

**Base [calc]:** FY27–32 average active cost grows from $256.2B to $921.6B
while Azure demand grows from $147.6B to $393.3B. The FY32 target needs
about 74% of FY27 revenue per active dollar, or a decline no worse than
5.8% compounded annually at the endpoint. This is headroom in a proxy,
not evidence of spare powered racks. In FY32, $96.7B of $181.1B commissioned
replaces aging equipment at equal cost. The most important renewal test
comes **after** the exit.

| Modeled retirements at original cost [calc] | FY33 | FY34 | FY35 | FY32 short purchase run rate |
|---|---:|---:|---:|---:|
| Bear | 154.7 | 149.1 | 132.2 | 120.0 |
| Base | 164.1 | 166.2 | 172.4 | 182.0 |
| Bull | 172.8 | 175.5 | 187.7 | 208.0 |

The last column is a comparator, not a post-exit forecast. Base could
replace the retiring fleet at that run rate but has little room for
continued expansion at unchanged cost. Bear could retire idle capacity
rather than replace it. At 20% lower cost for equivalent work [est, Meta
sensitivity], FY33 Bear still needs about $123.8B for full renewal versus
$120B; Base needs $131.3B versus $182B. Reuse, cheaper inference and lower
customer prices must not all be counted as separate benefits from one chip
improvement.

### How earnings become cash

The retained quarterly model [cf, December 15 §§2–4] uses cash PP&E plus
new finance-lease assets for investment. CFO minus **cash** PP&E is FCF.
Deduct SBC once from FCF for the cash cross-check and show lease principal
separately. In the cash roll use actual modeled repurchases against FCF,
not repurchases against FCF **less SBC**. Do not deduct lease additions and
principal twice. For FY28 onward the owner earnings minus FCF less SBC gap
is cash PP&E minus depreciation, less deferred tax, less the signed working
capital contribution and less the tax effect of amortization. Deferred tax
benefits during accelerated spending are not perpetual.

The old financing convention stays fixed for attribution. September 2026's
quarterly dividend rate starts at $0.98; the corporate cash budget allows
annual raises of 5/8/10% in Bear/Base/Bull. Net share changes of 0/−0.3/−0.5%
are paid for with modeled buybacks, not free EPS growth. The model assumes
16% of future investment is financed through leases, beginning lease
liabilities amortize by 1/13 annually, and a $40B cash plus short-investment
floor is funded with incremental debt. Interest uses opening balances and
assumed capitalization, not the actual terms of a future financing. Existing
debt maturities, November notes, other investing, employee share issuance
and the remaining OpenAI contribution follow the linked model. Debt face
and finance leases are separate; operating leases are not in that debt sum.

This is a funding test, not a measurement of AI-only return. Dividing the
change in annual operating profit after tax by cumulative gross investment
counts renewals and unfinished buildings in the denominator, while the
numerator includes Office and other businesses. It is not a project IRR,
an AWS payback estimate or a like-for-like comparison with Meta's return
on commissioned capital.

### Annual results [calc]

| Fiscal year ending June | FY27 | FY28 | FY29 | FY30 | FY31 | FY32 |
|---|---:|---:|---:|---:|---:|---:|
| Bear owner EPS | 18.89 | 16.97 | 16.27 | 15.86 | 16.02 | 17.76 |
| Base owner EPS | 20.02 | 21.56 | 23.23 | 24.89 | 27.02 | 29.80 |
| Bull owner EPS | 20.77 | 24.29 | 28.63 | 33.07 | 38.19 | 44.26 |
| Base Azure | 147.6 | 194.8 | 243.6 | 292.3 | 342.0 | 393.3 |
| Base total sales | 392.9 | 460.3 | 530.1 | 600.7 | 672.9 | 747.2 |
| Base depreciation | 53.0 | 79.7 | 106.1 | 133.8 | 159.4 | 181.8 |
| Base operating margin | 46.9% | 43.4% | 40.8% | 38.7% | 37.3% | 36.7% |
| Base FCF less SBC | 42.2 | 57.9 | 84.5 | 115.6 | 148.3 | 182.9 |
| Base lease principal | 5.1 | 7.1 | 9.5 | 11.8 | 13.9 | 16.0 |
| Base cash less debt and finance leases | −84.2 | −118.1 | −130.2 | −115.4 | −72.3 | 0.2 |

Base holds EBITDA margin at 61.2% after replacing the earlier modeled
Q1 depreciation of $10.8B with the filed $11.1B. The higher depreciation
load still reduces operating margin by roughly ten points. FY32 versus
FY27 incremental operating profit at constant case tax, divided by FY28–32
investment, is −$8.0B/$870B in Bear, $72.1B/$1,245B in Base and
$168.6B/$1,480B in Bull (−0.9%, 5.8%, 11.4%). All three fund the modeled
distributions without borrowing beyond the scheduled notes. Bear generates
more ending cash than Base because it spends less, pays smaller distributions
and lets the equipment budget fall below subsequent renewal needs.

### Evidence that would distinguish the cases

* **Sales versus collection.** The quarter ended September 30 had $10.0B
  of OpenAI revenue including revenue sharing and a $7.2B receivable,
  up from $6.0B at June 30 [filed, Q1 OpenAI disclosure]. These are a flow and a balance;
  neither identifies cash received or the profitability of the customer.
  Compare future receivable growth with billings before treating backlog
  as cash. The stress is intentionally separate from Bear.
* **Supply commitments.** Uncommenced leases of $364.6B start in FY27–34
  [filed, Q1 leases]. They are not a current cash bill, a schedule of
  servers or an amount to stack on the **June 30** $194.1B purchase and $34.6B
  construction commitments [filed, FY26 10-K contractual obligations].
  The latter two categories are distinct; $169.0B and $29.8B respectively
  were due in FY27. They need not all be capitalized. Uncertain budget
  mapping, commencement and termination terms explain why weak demand with continued high spending gets
  its own stress. The model does not prove the reduced Bear budget is feasible.
* **Spending definitions.** Q1 cash PP&E $39.367B plus finance-lease assets
  $5.192B gives $44.559B [filed, Q1 cash flows and leases]. The call's
  $45.2B including $7.4B of leases is a different measure; adding $7.4B to
  cash purchases does not reproduce it. No plug. PP&E in payables fell
  from $26.7B to $26.5B in Q1 [filed, Note 6], so the FY26 buildup
  cannot simply be projected forward. Equipment in payables and
  cash used to facilitate component purchases complicate the timing of
  commissioning and reported cash conversion. Sustained cash outlays outside
  PP&E would weaken the apparent earnings recovery.

**Peer check [cf, December 15 quarterly audit].** September-quarter sales
increases were $10.781B for recast Azure, $12.978B for
[AWS](https://www.sec.gov/Archives/edgar/data/1018724/000101872426000040/amzn-20260930.htm)
and $15.552B for [Google Cloud](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000084/goog-20260930.htm).
Growth across all three supports the demand premise. Google includes
Workspace and TPU sales, and Azure is only part of Microsoft's broader
segment. No infrastructure share or Azure profitability follows from
these lines. No peer margin or payback is imported.

## Phase 3 | Separate operating results from valuation

**Record [market]:** December 21, 2026 close $458.76 × 7.426194552B
outstanding shares = $3,406.84B. December 18 DGS10 4.98%. The local
December 18 close of $452.15 is a separate comparison, not a replacement
for December 21. Trailing adjusted P/E 25.42×, owner P/E 24.78×, owner
yield 4.04% [calc]. The forecast budgets repurchases at the prior research
multiple to isolate operating changes; the closing quote does not reprice
those hypothetical purchases.

**22× fixed [est].** The as-filed history has only 2,359 usable daily
points from August 2, 2017 through December 18, 2026, with changing
OpenAI adjustments. Use the short-history convention, below both 25×
and the current owner multiple. No second consecutive slowdown [cf,
December 15 §6.1]: revenue growth 16.7/18.3/17.7/18.8% and comparable
owner EPS growth 21.4/19.1/20.4/16.4%. The 20× deceleration cap therefore
does not apply. Recheck at FY27 Q2 results, when this comparison expires.
The 22.8× column isolates the original terminal assumption; 25× is an
uncapped diagnostic only. No probabilities.

CY2031 approximates the average of June FY31 and FY32 owner EPS.
Five year-end dividends of $3.92 plus 22× CY2031 EPS in year five,
no separate stake or retained-cash value. IRR discounts these cash flows
to the observed quote; the 15% line discounts them at 15%. Neither the exit
nor the operating model changes at that line. The flat dividend understates
the modeled corporate distributions if raises occur. Conversely, the
multiple capitalizes interest on accumulated cash; adding all that cash
again would double count some value. Identical multiples can flatter
outcomes funded with more debt.

| Case [calc] | CY31 EPS | 20× IRR | 22× IRR | 22.8× IRR | 25× IRR | 15% line at 22× |
|---|---:|---:|---:|---:|---:|---:|
| Bear | $16.89 | −4.97% | −3.20% | −2.53% | −0.76% | $197.86 |
| Base | $28.41 | 5.16% | 7.14% | 7.89% | 9.86% | $323.88 |
| Bull | $41.22 | 13.13% | 15.27% | 16.08% | 18.21% | $464.05 |

At 22× the 15% hurdle requires $40.74 of CY31 EPS, or 17.1% annual
growth from the trailing base. That is nearly Bull. The 20× test puts
Base below 10% and even Bull below 15%. The Treasury + 3 points and
Treasury lines are $441.43 and $507.16. Neither defines the 15% hurdle.
Mechanical five-year annualized price-only stresses: flat EPS at 20×
$370.27 (−4.2%); EPS down 15% at 22× $346.20 (−5.5%); both $314.73
(−7.3%). The script prints the growth × multiple grid including dividends.

| Base gate [calc] | Owner growth | P/E and PEG at $458.76 | P/E and PEG at $323.88 |
|---|---:|---|---|
| TTM → CY31 (terminal) | 8.94% | 24.78× / 2.77 fail | 17.49× / 1.96 pass |
| FY27 → FY31 (first forecast year) | 7.79% | 22.92× / 2.94 fail | 16.18× / 2.08 fail |

Both fail today. The clean forecast-year check **still fails at the 15%
line**; do not equate that line with a pass. The thresholds are 25× P/E
and 2.0 PEG with growth capped at 20%.

### What matters most [calc, 22×]

| Change from Base unless noted | CY31 EPS | Annual return |
|---|---:|---:|
| Restore previous margin expansion, keep longer building life | $32.03 | 9.69% |
| Flat annual investment at FY27's $208.6B | $30.88 | 8.90% |
| Equipment book life five years | $26.09 | 5.37% |
| Non-Azure Agents & Infra at Bear growth | $25.78 | 5.12% |
| $40B less Azure demand each year starting FY28 | $25.47 | 4.87% |
| Revenue capacity per active dollar falls 10% yearly | $24.70 | 4.24% |
| Bear demand and margin, Bull spending, Bear equipment mix | $8.29 | −15.58% |

The disciplined-spending test still serves the sales path with at least
15% proxy headroom through FY32. It is **not** free upside: the model
cannot show that locations, power, timing or contracts permit those cuts.
Changing service alone to 20 or 24 quarters does not bind the sales ceiling.
Raising net yield by 10% annually cannot create demand; lowering it by 10%
can constrain sales. Those symmetric tests are illustrations, not estimates.
The last row is a separate commitment stress, not a fourth case: modeled
cash hits its $40B floor and FY32 debt reaches $233.7B before leases.
That is the material risk if the Bear budget cannot adjust.

### Attribution [calc]

| One change at a time | CY31 EPS | Exit | Five-year IRR at $458.76 | PV at 15% |
|---|---:|---:|---:|---:|
| December 15 terminal inputs | $31.33 | 22.8× | 9.98% | $368.29 |
| Common exit only | $31.33 | 22× | 9.21% | $355.82 |
| Flat FY27 margin, Q1 actual depreciation, old building life | $27.71 | 22× | 6.61% | $316.18 |
| New construction proxy | $28.41 | 22× | 7.14% | $323.88 |

The earlier terminal return of 10.31% used the December 18 close. The
move in price explains about 0.32 percentage points of return, **zero**
of the change in the 15% line. Rates do not enter that line. The exit
assumption reduces it by $12.46, operating and Q1 modeling changes by
$39.64, and the newly verified accounting treatment adds $7.70 using
the proxy. These are changes from the terminal's flat-dividend comparison,
not from the earlier report's growing-dividend illustration.

Base decomposition: 8.94% owner growth, −2.56 points of multiple effect,
plus 0.76 points from dividends. Against Meta's installed-mix Base (−0.20%
at $722.49, $32.04 exit EPS, $2.10 annual dividend, no stakes) at the
same close date and 22×, the main difference is still earnings. Microsoft
can grow its non-Azure businesses while selling infrastructure directly.
The modeled FY32 cash plus investments of $282.8B are almost entirely
matched by $48.9B debt and $233.7B finance leases. Cash accumulation
alone is not evidence of a windfall. FY32 owner earnings of $218.3B
compare with $182.9B FCF less SBC, or $166.9B after lease principal.
The gap narrows but does not vanish. The building extension improves
reported earnings without generating an equivalent cash benefit.

**Cash cross-check [calc].** TTM operating cash $195.878B less cash PP&E
$135.921B = $59.957B FCF; less $12.556B SBC = $47.401B. That is 1.39%
of market cap, **3.59 percentage points below** Treasury versus a historical
median spread of +0.06 points over the same 2,359 as-filed dates. At the
Base 15% line the spread is still about −3.01 points. This is not a
normalized maintenance year. SBC consumes 20.9% of FCF (fails 15% test)
and FCF is below net income. M365 seat growth argues against pure price
growth on falling seats, but paid AI volumes and standalone returns are
not established. The cash test gives no reason to override the earnings gate.

## Framework questions and limitations

* The 15% threshold and PEG veto are separate. Using a trailing September
  base for a December horizon matches the terminal comparison, not exactly
  five elapsed years of operating earnings. Check FY27–31 as well. The
  unusual starting gains and straight-line calendar blend make a difference
  to the gate at the threshold.
* This is a comparative model, not a new underwriting of every old
  driver. The earlier quarterly demand path is a hypothesis. If price per
  unit falls faster than cheaper computation can offset it, Azure sales
  may fall short even with plenty of physical supply. Conversely, efficient
  scheduling could support more sales without another building.
* Do not infer terminal growth from FY32 alone. Much of the installed
  equipment is still young in the exit year. A valuation that depends on
  continued high growth after renewals deserves particular scrutiny.

## The three stories, and how to tell which one is happening

Added December 23, 2026. All four hyperscaler reports (Microsoft, Alphabet, Amazon, Meta)
share one question: **do customers earn enough from AI to keep paying for the computing?**

* **Bear:** AI is useful but gets cheap. Customers keep the savings and the companies are
  left with data centers they overbuilt.
* **Base:** AI becomes a normal, good business. Competition takes part of the profit and
  growth slows with size.
* **Bull:** AI does real work across the economy. Computing stays scarce, prices hold and
  data centers stay full.

| Microsoft | Story [est] |
|---|---|
| Bear | Few companies pay for Copilot widely, and agents reduce the Office seats they need. OpenAI cuts back or moves work elsewhere. Office and Windows still earn well, so profit stalls rather than collapses. |
| Base | Azure keeps winning because companies already run on Microsoft. Copilot is a decent add-on, not a second Office. Data center costs absorb much of the profit growth. |
| Bull | Companies pay for agents the way they pay for staff. Microsoft sells the computing, the software and the security around them. |

**Current numbers:** [shared cases, December 23](Hyperscalers-Shared-Cases-Dec23-2026.md), which put these stories on one set of
rules for all four companies. They replace the case results above. Copilot and agents
have no separate line; they are part of growth outside Azure.

| Signal | Latest | Bear | Base | Bull |
|---|---|---|---|---|
| Azure growth, FY28 | 48% in FY27 Q1 [calc, filed] | Below 27% | 27–36% | Above 36% |
| Margin before depreciation on new sales, last 12 months | 75%, against a 59% average [calc] | Below 59% | 59–76% | 76% or more |
| Microsoft 365 commercial cloud growth, constant currency, and seats † | 18% and 5% [cf] | Below 14%, or seats below 3% | Between | 19% or more, and seats 5% or more |
| OpenAI † | $7.2B owed on $10.0B of quarterly sales [filed] | Owes over $10B, or sales fall | Pays as it grows | Raises its money, and the balance stops growing |
| Copilot | 30 million paid seats in June [stated]; no newer count | No count, and Microsoft 365 slows | Add-on lifts sales per seat | Counts return and agent sales are disclosed |

**How to read it.** Growth lines are the midpoints between the FY28 case paths.
Margin lines run from today's average to the two-year margin on new sales. Lines marked † are the
existing tripwires. Score every row at each earnings report and add a line to the log. A
case becomes more likely when most rows point the same way two quarters running; one
quarter is noise. High spending alone points to no case. Lines can move only before the
data they judge arrives.

| Reading | Bear | Base | Bull | Lean |
|---|---|---|---|---|
| Dec 23, 2026 (FY27 Q1 data) | None | Microsoft 365, OpenAI, Copilot, new-sales margin (1 point below the Bull line) | Azure | **Base, tilting to Bull** |

## Not verified

The mix and age of the actual fleet, unused power, useful work per chip,
asset resale, renewal discounts, external GPU rental costs and future lease
classification are unknown here. Cash capex is not an accrual purchasing
schedule. Future capitalized interest, other investing, customer financing
and the ability to cut orders are assumptions, not promises. No independent
Copilot gross margin, Azure AI-only margin, customer solvency forecast or
OpenAI stake valuation. No new consensus, estimate-revision, news or full
peer audit; no fresh EV/EBITDA calculation. SEC submissions checked on
December 22 showed no new filing after December 15. Filing and transcript
checks were targeted extractions, not line-by-line reviews. The old forecasts
and financing estimates remain visible in the December 15 source; refresh
them against the next filing rather than carrying them again.

## Sources and reproduction

* Microsoft [FY26 10-K, June 30](https://www.sec.gov/Archives/edgar/data/789019/000119312526323660/msft-20260630.htm),
  [September 2 segment recast](https://www.sec.gov/Archives/edgar/data/789019/000119312526380280/msft-ex99_1.htm),
  [FY27 Q1 10-Q, October 28](https://www.sec.gov/Archives/edgar/data/789019/000119312526436133/msft-20260930.htm)
  (cash flows, equipment, leases, commitments, OpenAI and segments),
  [October 28 release](https://www.sec.gov/Archives/edgar/data/789019/000119312526436122/msft-ex99_1.htm),
  [November 4 notes](https://www.sec.gov/Archives/edgar/data/789019/000119312526447173/)
  [cf] and [SEC submissions](https://data.sec.gov/submissions/CIK0000789019.json).
* Microsoft calls: [July 29, FY26 Q4](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/TranscriptFY26Q4.docx)
  (useful lives, lease classification, capacity flexibility);
  [October 28, FY27 Q1](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/TranscriptQandAFY27Q1.docx)
  (cloud margins, efficiency, Copilot, backlog and spending); retrieved December 22.
* [Quarterly earnings bridge and filing references](../../../docs/project/research-audit/MSFT.md);
  [December 15 model](MSFT_forecast_Dec15_2026.py) and the linked proposal.
  Local Tiingo closes and terminal quarters matched by filing date, December 18 cutoff;
  December 21 [MSFT](https://zentrinsic.pages.dev/data/MSFT.js) and
  [META](https://zentrinsic.pages.dev/data/META.js) terminal snapshots and
  [FRED DGS10](https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10)
  retrieved December 22 (rolling URLs; observations fixed above).
* Run `uv run python scripts/msft_dec2026.py` from the repository root for
  the annual operating, financing, retirement and valuation schedules.
