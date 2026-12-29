# 1021 · Leave-one-out phase fails the whole-payload check

December 29 · Sindri · P0 I22-P · preliminary Playback 150S.
Reject the [1020 rotation](phase1020-results.md#next-check-1021).
Its local margin improvement fails to transfer to rolling payloads.

| Input | Native rolling / terminal errors | Rotated rolling / terminal errors | Changed sums of 4,680 |
|---|---|---|---:|
| 10030101 intact | 0 / 0 | 0 / 0 | 307 |
| 10030101 noise | 25 / 25 | 34 / 37 | 466 |
| 10030102 intact | 0 / 0 | 0 / 0 | 307 |
| 10030102 noise | 14 / 26 | 29 / 24 | 472 |

Noisy rolling errors increased 39→63. Terminal errors increased
51→61 despite two fewer on 10030102. No exact payload gained.
[Observer](whole1021.py) checks original output and all native repeat
and summed integers. The rotation uses the other symbols of each
pattern only. Every 97th value also checks a direct sum. No new
EOM test or delivery decision. Two seeds in one synthetic family.

From [1003 setup](fresh1003-results.md#reproduction) use
`OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/whole1021.py "$D" "$FRESH"`.
Require the integer table and reject verdict. Next compare the
direction of known-symbol phase error on either side of the affected
data patterns with the projections at 1416 and 1417. Require agreement
on intact controls before any new estimator. Keep native phase.
