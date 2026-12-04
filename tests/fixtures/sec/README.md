`companyfacts_NFLX_subset.json` is the SEC companyfacts response for Netflix (CIK
0001065280) fetched 2026-12-04, trimmed to the concepts Phase 1 reads (every candidate in
`normalize/concepts.py`). Values are untouched. It lets the golden tests run offline and
stay frozen; refresh it only on purpose, when a new quarter's golden values are added.

The fixture also carries the Assets, AssetsCurrent and LiabilitiesCurrent concepts (added
for the Phase 5 Piotroski F-score), copied unchanged from the same response.

Added 2026-12-04 (owner EPS after SBC, effective tax rate), copied unchanged from the same
response (checked: every concept already in the fixture is identical to the cached copy):
IncomeTaxExpenseBenefit, the two pre-tax income concepts
(IncomeLossFromContinuingOperationsBeforeIncomeTaxes...NoncontrollingInterest and
...MinorityInterestAndIncomeLossFromEquityMethodInvestments), and
EffectiveIncomeTaxRateContinuingOperations (for the tax-rate tie-out check).

Phase 5 fixtures (fetched 2026-12-04, values untouched):

- `submissions/CIK0001065280.json`: the EDGAR submissions document trimmed to nine filings
  (three Form 4s, five 8-Ks, the FY2025 10-K).
- `archives/1065280/<accession>/<doc>.xml`: the three Form 4 XML documents as filed: a
  director option award (2026-12-01), a co-CEO sale (2026-11-09) and a pre-split sale under
  a 10b5-1 plan (2025-11-04, $1,088.22 a share on the old basis).
- `archives/1065280/0001065280-26-000034/nflx-20251231.htm`: an excerpt of the FY2025 10-K
  primary document holding the headcount sentence ("approximately 16,000 full-time
  employees"); the full document is 2 MB.
