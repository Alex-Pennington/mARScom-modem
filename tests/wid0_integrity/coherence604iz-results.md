# 604iz · Agreement across paths preserves both controls but misses two words

December 30 · Sindri · P0 I01 / R03 · preliminary diagnostic.

**Reject selection by normalized sign agreement.** The correct
word won three of five pluralities. Both exact controls had correct
leaders, including 4909157/3 where cut 24 alone would have chosen
a 23-bit error. The same wrong leaders remain on both hard lists.
No message recovery or new delivery failure.

[Plan](shared604iy-results.md#next-check-604iz) ·
[calculation](coherence604iz.py) · [checks](test_coherence604iz.py).
Within each view and transmitted Walsh digit, sum each soft bit
across paths, take the two absolute values and add. Divide by the
sum of absolute observations, using zero if none have magnitude.
Compare exact ratios and use raw on equality. The mask uses no
candidate or reference. Apply it to all 1,536 paths, requiring
a unique plurality present in multiple training states.

## Matched votes

Added and lost count paths newly or formerly returning truth versus
[cut 24](plurality604iq-results.md). The two words on 40126433
share a signal. These are dependent votes, not message counts.

| Seed / word | Compensated digits | Tied digits | Prior truth | Added | Lost | New truth | Leader votes / states | Leader bit errors |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 40126412 / 8 | 22 | 4 | 2 | 0 | 2 | 0 | 175 / 60 | 28 |
| 40126433 / 2 | 9 | 8 | 968 | 154 | 17 | 1,105 | 1,105 / 64 | 0 |
| 40126433 / 5 | 21 | 2 | 75 | 20 | 23 | 72 | 298 / 63 | 20 |
| 4803671 / 6 | 6 | 16 | 1,084 | 53 | 1 | 1,136 | 1,136 / 64 | 0 |
| 4909157 / 3 | 7 | 15 | 337 | 330 | 9 | 658 | 658 / 64 | 0 |

The two selected damaged messages still have incorrect leaders,
even before accounting for the separate 40126433/6 failure.
A shared input to all training fits can yield consistent signs
on a wrong word. The table cannot establish an independent rate.

## Reproduction

The check reused paired observations and cut-24 lists. For a
clean reconstruction use the [604im setup](depth604im-results.md#reproduction)
from this directory.

~~~sh
python3 -B -m unittest test_coherence604iz
OPENBLAS_NUM_THREADS=1 python3 -B coherence604iz.py
~~~

## Next check 604ja

Sindri · P0 I01 / R03. Hold strict view comparisons fixed on
40126412/8 and 40126433/5. Let every tied digit mix freely, even
allowing independent choices per bit and path. Compare the exact
truth ceiling to the forced minimum of the observed wrong leader.
Exclude unique truth plurality if the floor meets or exceeds the
ceiling. Otherwise record the unresolved bound. No receiver change.
