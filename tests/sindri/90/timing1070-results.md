# 1070 · Timing views agree but shared erasures can yield one wrong word

December 29 · Sindri · P0 I22 Playback · Preliminary
[timing and common evidence test](fresh1069-results.md#next-check-1070).

The [driver](timing1070.py) checks the reconstructed stock payload
against pinned bytes on each saved quarter-sample view. In + then
− order the stock errors are 0 and 3 on 10500101, 10 and 5 on
10500102. Full half feedback and both intersections are exact on
all four views. Only two underlying signals.

As a separate stress test, zero both coded rows in every repeat at
each trellis step starting at 657 in the native traces. Apply to
stock, half and quarter rows after tracking. Values are bit errors
unless the intersection is empty.

| Seed | Steps | Stock | Half | Original | Symmetric |
|---|---:|---:|---:|---|---|
| 10500101 | 3 | 2 | 0 | 0 | 0 |
| 10500101 | 6 | 2 | 0 | 0 | 0 |
| 10500101 | 7 | 2 | 1 | 1 | 1 |
| 10500101 | 8 | 2 | 2 | 2 | 2 |
| 10500102 | 3 | 9 | 0 | empty | 0 |
| 10500102 | 6 | 9 | 2 | empty | empty |
| 10500102 | 7 | 7 | 3 | 3 | 3 |
| 10500102 | 8 | 8 | 2 | empty | 2 |

Reject singleton membership as an integrity rule. The additions
convert one empty set to exact and one to wrong. Four of eight
symmetric sets contain one wrong word. These are artificial erasures
in saved evidence, with no changes to the received PCM or real EOM.
No operational error rate or receiver regression follows.

After [1050 setup](fresh1050-results.md#reproduction), require exact table.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/timing1070.py "$D/cache1050"
~~~

## Next check 1071

Enumerate payload flips confined to each erased interval and verify
which leave all nonerased encoded bits invariant. Check whether
the observed wrong singleton differs from truth only within this
ambiguity. Then replace zero by truncating the original rows to
one eighth magnitude on the same intervals. Require no wrong
singleton. Distinguish residual ambiguity from a strict wrong
preference and keep all observations offline.
