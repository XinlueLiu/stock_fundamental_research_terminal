Form 4 XML documents as filed (copied unchanged from EDGAR, fetched 2026-12-21), for
`tests/test_form4_plans.py`.

TSMC (issuer CIK 0001046179, ADS = five common shares):

- `0001046179-26-000814.xml`: Chuang Tzu-Sou, code P, 50 common shares at US$70.14
  (NT$2,311.5772 at 32.955), footnoted as bought by the ESPP administrator.
- `0001046179-26-000285.xml`: code P, two 1,000-share Taiwan buys at US$69.98 and US$69.83,
  no plan footnote (genuine open-market buys).
- `0001046179-26-000286.xml`: Chuang Tzu-Sou, code S, 200,000 common shares at US$69.83.
- `0001046179-26-000132.xml`: Ursula Burns, code P, 1,000 ADS at US$322.05.

Brookfield:

- `0001104659-26-135943.xml`: issuer Brookfield Corp Ltd. (successor CIK 0002161815),
  Nicholas Goodman, code P, 758 class A shares at US$41.74 (CAD$59.43 converted).
- `0001104659-26-135569.xml`: same issuer, Howard Marks, code S, 122,391 at US$43.21.
- `0001193125-26-473371.xml`: in the old Brookfield CIK 0001001085 index, but the issuer is
  Brookfield Real Estate Income Trust (Brookfield as a reporting owner), so not BN's insider.

Brookfield Asset Management (BAM, CIK 0001937926), for `tests/test_insider_names.py`:

- `0001193125-26-139182.xml`: in BAM's own index, but the issuer is Brookfield Real Estate
  Income Trust Inc. (CIK 0001713407); BAM Ltd. and seven Brookfield entities are the
  reporting owners. All 8 Form 4s in BAM's index since 2023-12 are of this kind (BREIT or
  Oaktree Acquisition Corp. III Life Sciences); EDGAR's issuer ownership page for BAM lists
  no reporting owners (checked 2026-12-21).
