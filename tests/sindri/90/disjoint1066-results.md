# 1066 · Projection support loses the correct path on a disjoint signal

December 29 · Sindri · P0 I22 Playback · Preliminary
[frozen test](stable1065-results.md#next-check-1066).

The [check](disjoint1066.py) intersects the four deletion sets before
reading the reference payload. Neither signal was used in 1065. Both
have prior studies. These are saved native noise observations.

| Seed | Stock errors | Half-feedback errors | Surviving words |
|---|---:|---:|---|
| 9680101 | 29 | 0 | None |
| 9680102 | 0 | 0 | One exact |

One empty, one unique exact, zero ambiguous and zero incorrect sets.
Reject coverage. The conditional intact extension did not trigger.
This is a lost opportunity in an offline list test, with no new
delivery or EOM decision.

On 9680101 the six pair errors in lexicographic order are 23, 15,
8, 14, 15, 0. Triple errors are 6, 0, 0, 0. Every exact projection
uses column 3. After excluding it, the [legal path bound](join1058.py)
on the remaining three pairs and triple gives 22 legal words, at
least five errors and 17 missing transitions at zero-based positions
649–655 and 661–670. Switching these donors cannot restore truth.

After [1033](specificity1033-results.md) and [1023](feedback1023-results.md)
use saved observations and require the exact counts.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/disjoint1066.py "$D/obs1033" "$FRESH" "$D/trace1023"
~~~

## Next check 1067

On saved 9680101 and 9680102 traces, keep column 3 at stock and
vary feedback weight on the other three together to 0.25 and 0.75.
Reproduce weights 1 and 0.5 before comparison. Measure the bound
after each addition and jointly. Require zero minimum errors on
9680101 and unchanged exact reachability on 9680102. Check whether
any new direct word survives all four exclusions before considering
a selector. No additional receiver runs.
