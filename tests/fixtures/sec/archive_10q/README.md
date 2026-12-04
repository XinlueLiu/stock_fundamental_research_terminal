Phase 6 archive fixtures.

- `nflx-20260930_htm.xml`: the real XBRL instance of NFLX 10-Q 0001065280-26-000291
  (quarter ended 2026-09-30), trimmed to the facts the KPI reader and the filing tie-out use
  (and their contexts and units). Values are as filed.
- `FilingSummary.xml`: three reports of the real summary (one cover, two statements).
- `index_10q.json`, `index_8k.json`: filing indexes, trimmed.
- The .htm files are placeholders: the tests check that they are downloaded, hashed and
  never fetched again, not their contents.
