# 1029 · The two signed changes are neither necessary nor sufficient on 10030102

December 29 · Sindri · P0 I22-P · preliminary. On frozen histories
exchange summed values at 1416 and 1417 only. The [1028 plan](cross1028-results.md#next-diagnostic-1029)
uses the [1024 anchors](weight1024-results.md). On noisy 10030102
the signed pair changes from −23 and −11 to +13 and +40.

| Noisy seed | Stock | Half only at pair | Half except at pair | Half throughout |
|---|---:|---:|---:|---:|
| 10030101 | 25 / 25 | 25 / 25 | 0 / 0 | 0 / 0 |
| 10030102 | 14 / 26 | 11 / 26 | 0 / 0 | 0 / 0 |

Rolling / terminal payload errors. Both intact controls remain
0 / 0 throughout. Reject attributing the repair to these two sites
alone. The [local rival](later1016-results.md) used known boundaries.
Recovering that comparison cannot by itself establish payload recovery.
No new receiver calls, delivery decision or candidate.

After [1023 capture](feedback1023-results.md) run
`OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/sites1029.py "$FRESH" "$D/trace1023"`.
Require the table. [Scorer](sites1029.py) checks every stock repeat,
every summed value and both anchor error counts before exchanging.

## Next diagnostic 1030

Expand the same reciprocal exchange to all 18 sites of the fixed
1016 rival, then to the full interval of input bits [678,720),
coded positions [1356,1440). Require exact rolling and terminal
reconstruction on both noisy inputs and both intact controls to
call either region sufficient. Only use saved histories.
