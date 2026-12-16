# MSFT | Cloud growth: Azure vs AWS vs Google Cloud | 2026-12-15

The Operations chart `cloud_peers` (companies/MSFT/kpis.yaml, decision 237) draws each
cloud's revenue growth against the same quarter a year earlier, as reported, on
Microsoft's fiscal quarters. It compares **growth, not market share**: the three lines
differ in scope, and Google Cloud includes Workspace subscriptions and TPU system sales.

## Verified quarter: three months ended September 30, USD millions

| Line | 2025 | 2026 | Growth | Filing (XBRL member) |
|---|---:|---:|---:|---|
| Azure, recast | 22,384 | 33,165 | 48.2% | [MSFT 10-Q 0001193125-26-436133](https://www.sec.gov/Archives/edgar/data/789019/000119312526436133/msft-20260930.htm), Note 16 (`msft:AzureMember`) |
| AWS net sales | 33,006 | 45,984 | 39.3% | [AMZN 10-Q 0001018724-26-000040](https://www.sec.gov/Archives/edgar/data/1018724/000101872426000040/amzn-20260930.htm), segment note (`amzn:AmazonWebServicesSegmentMember`) |
| Google Cloud revenue | 15,157 | 30,709 | 102.6% | [GOOGL 10-Q 0001652044-26-000084](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000084/goog-20260930.htm), segment note (`goog:GoogleCloudMember`) |

Each value was read from the instance document in the local SEC archive
(`RevenueFromContractWithCustomerExcludingAssessedTax`, that member only) and is the
same figure the terminal holds for AMZN `kpi:aws_revenue`, GOOGL `kpi:cloud_revenue` and
MSFT `kpi:azure_revenue`. `tests/test_msft_cloud_peers.py` re-reads the archive when it is
present.

## Azure: the recast series only

| Fiscal quarter | Quarter ended | Recast revenue | A year earlier | Computed | Microsoft states |
|---|---|---:|---:|---:|---:|
| FY26 Q1 | Sep 30, 2025 | 22,384 | 16,021 | 39.7% | 40% |
| FY26 Q2 | Dec 31, 2025 | 24,129 | 17,337 | 39.2% | 39% |
| FY26 Q3 | Mar 31, 2026 | 26,008 | 18,540 | 40.3% | 40% |
| FY26 Q4 | Jun 30, 2026 | 29,417 | 20,712 | 42.0% | 42% |
| FY27 Q1 | Sep 30, 2026 | 33,165 | 22,384 | 48.2% | 48% |

- FY25-FY26 dollars: the recast 8-K 0001193125-26-380280 (Sept 2, 2026), Ex. 99.1,
  already in `companies/MSFT/manual_kpis.yaml`. FY27 Q1: the 10-Q above; its comparative
  column (22,384) equals the 8-K's FY26 Q1.
- Stated rates: the same 8-K and the
  [FY27 Q1 investor metrics](https://www.microsoft.com/en-us/investor/earnings/fy-2027-q1/metrics)
  (40%, 39%, 40%, 42%, 48% as reported). The chart computes growth from the dollars,
  so its points carry one decimal; each rounds to Microsoft's stated rate.
- The recast dollars start in FY25 Q1, so growth starts in FY26 Q1. The older "Azure and
  other cloud services" measure (43% in FY26 Q4, against 42% recast) is not joined to it.

## Alignment

Amazon and Alphabet report calendar quarters; Microsoft's fiscal year ends June 30. Each
peer quarter is placed on the Microsoft quarter ending in the same month (AWS's September
2026 quarter on FY27 Q1). Peer growth is computed in the peer's own quarters, so its basis
breaks apply. In the current build AWS growth runs back to FY2017 Q3 and Google Cloud's to
FY2021 Q3 (the series the GOOGL tab uses); the chart opens on the last two years.

## Not covered

- Constant-currency growth: all three lines are as reported, including Azure, so the
  method is the same for each.
- Infrastructure market share, or any split of Google Cloud between platform, Workspace
  and TPU sales: not filed.
