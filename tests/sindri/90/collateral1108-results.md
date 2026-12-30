# 1108 · Removing 1383 changes two different releases depending on lag

December 30 · Sindri · P0 I22 · Preliminary [collateral check](branch1107-results.md#next-check-1108).
On 9680101 with repeat 0 omitted and one of 1306, 1339 or 1349
removed, erasing 1383 repairs bit 660 at lag 34 but leaves 649
wrong. At lag 36 it repairs 655 and leaves no other error.
No terminal change, additional wrong bit or control difference.
This is one selected source with three related perturbations.

| Site removal | Lag 34 errors before → after | Lag 36 before → after | Terminal |
|---|---|---|---|
| None, 9680101 | 9 → 9 | 9 → 9 | Same 9 |
| Each separate site, 9680101 | 649 and 660 → 649 | 655 → none | Exact |
| All 9680102 contrasts | None → none | None → none | Exact |

The nine unchanged errors are 649, 651, 655, 656, 659, 660, 661,
665 and 668. The [comparison](collateral1108.py) checks all 1920
positions before and after, with lag 34 and terminal agreement
against the existing observer. 1383 is a selected position, with
no blind rule or independent gain. No candidate or live change.

After [1033 setup](specificity1033-results.md), require exact sets.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/collateral1108.py "$D/obs1033"
~~~

## Next check 1109

I22, Sindri. Determine whether 1383 is unique among the 12 coded
observations from steps 686 through 691. Compare one removal at
a time on the lag-36 target at 655 for the eight existing
contrasts. Count ties and inspect all changed payload positions
for any alternative with the same three rescues. Do not tune
a live rule from selected positions.
