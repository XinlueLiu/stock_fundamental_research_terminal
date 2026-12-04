`companyfacts_NFLX_subset.json` is the SEC companyfacts response for Netflix (CIK
0001065280) fetched 2026-12-04, trimmed to the concepts Phase 1 reads (every candidate in
`normalize/concepts.py`). Values are untouched. It lets the golden tests run offline and
stay frozen; refresh it only on purpose, when a new quarter's golden values are added.
