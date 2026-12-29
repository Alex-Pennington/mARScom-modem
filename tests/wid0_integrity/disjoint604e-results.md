# 604e and 604f · No transfer from a common energy cutoff

December 29 · Sindri · P0 I03 / I01 · preliminary.
The [frozen check](marker604d-results.md#frozen-transfer-check-604e)
is inconclusive for benefit. Zero changes across 12 selected traces.
Six exact controls preserved and six wrong payloads still wrong.
No endpoint change. Reject lowering the threshold as a remedy for
this panel. No new receiver, ARM candidate or delivery credit.

[604e](disjoint604e.py) reproduced all 12 normalized export pairs
locally with explicit draw order. Every stock bitstream reconstructed
the exported payload and endpoint. This checks zero-call words on
existing cases, with no fresh noise or acquisition evidence.

| Seed | Stock errors | Eligible word and votes for first / disputed |
|---|---:|---|
| 4809452 | 0 | 0 (4/12) |
| 4809321 | 0 | 4 (5/20) |
| 4802369 | 0 | none |
| 4803458 | 33 | 5 (14/24), 8 (12/23) |
| 4803495 | 23 | 2 (9/22) |
| 4805581 | 21 | 4 (15/22) |
| 4908170 | 0 | 3 (6/14) |
| 4908365 | 0 | none |
| 4901397 | 0 | 1 (9/19) |
| 4903992 | 23 | 0 (15/22), 9 (5/17) |
| 4909490 | 5 | 2 (8/19) |
| 4908819 | 24 | 3 (14/25) |

## Why tuning the cutoff cannot suffice

[604f](bound604f.py) separately checked the effect of substituting
the first word on the two tied maxima and the discovery wrong control.
It uses the same endpoint protection. For a common rule taking every
eligible first word at or above a fraction threshold:

- At or below 13/20 the only eligible change on 4810427 increases
  errors from 7 to 19, changing a wrong payload.
- Above 13/20 through 15/22, the only activated 604e words change
  4805581 from 21 to 25 errors and 4903992 from 23 to 22. Both
  change wrong bytes and neither repairs a payload.
- Above 15/22 no held-out word changes.

This partitions the cutoffs exactly on these observations. It does
not estimate a field rate or rule out other evidence. Keep unanimous
retention out of deployment. Next use a disjoint sample to distinguish
first-pass coverage from scoring failure. For each wrong block count
whether either native pass is exact, then require coverage of every
wrong block before investigating a selector. Exclude these seeds.

## Reproduce

After [604 setup](common604-results.md#reproduce) with the verified
archive and common604 scratch directory, use

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B "$PYTHONPATH/disjoint604e.py" "$PWD/wid0-exports"
python3 -B "$PYTHONPATH/bound604f.py" "$PWD/wid0-exports"
```

Require exact integers and no normalized replay mismatch. The observer
capture was factored into a shared function after the first run.
Only the two tied cases needed another capture for the substitution
test. No traces are distributed.
