# 1098 · Distinct release paths share the same last wrong step

December 30 · Sindri · P0 I22 Playback · Preliminary [prefix comparison](early1097-results.md#next-check-1098).
With repeat 0 omitted on 9680101, all three site removals give
the same last wrong step 694 for both 649 and 660. Both are
correct from 695 onward. The two releases use different winning
paths. On their shared prefix, the winners at 683 and 694 differ
at 682 and 683. Both agree on the earlier wrong positions.
A later reversal cannot revise what was already released.

| Site removed | 9680101 release gaps 649 / 660 | Last wrong both | 9680102 gaps 649 / 660 |
|---|---|---:|---|
| None | −126 / −124 | 2339 | 726 / 962 |
| 1306 | −28 / −26 | 694 | 666 / 962 |
| 1339 | −42 / −40 | 694 | 726 / 834 |
| 1349 | −22 / −20 | 694 | 726 / 836 |

[Observer](transitions1098.py) checks wrong minus correct forced
costs and independently sums winner costs at both releases.
All 9680102 prefixes are exact at both releases, and neither
target bit is wrong thereafter. No live delay recommendation.
After [1033 setup](specificity1033-results.md), require exact
values and changed sets.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/transitions1098.py "$D/obs1033"
~~~

## Next check 1099

Using the same saved metrics, determine whether the winner at 695
is fully correct through 694 or merely repairs the two released
positions. Compare the winner and forced gap at 694 and 695 for
both bits. Report every collateral change through the prior
release and compare unchanged omission 0 and 9680102 controls.
No new inputs or delay change.
