# 1112 · Observation 1386 saves 144 against a 112 prefix penalty

December 30 · Sindri · P0 I22 · Preliminary [cost and persistence test](replace1111-results.md#next-check-1112).
On 9680101 with 1380 erased the new correct path at step 693
costs 112 more through 692. Relative to extending the old correct
path, it saves 144 at coded observation 1386 and zero at 1387.
This accounts for all 32 saved. It still loses to the wrong path
at 693 on all four contrasts. With 1382 erased there is no
replacement saving. Both control arms also give zero.

The [observer](saving1112.py) fixes the entire best wrong prefix
at 693, continues it from its final state, and compares it with
the best path constrained only at the affected bit. Separately
track when the correct bit strictly wins and stays ahead through
the end. All four bits 655, 659, 660 and 661 give the same times
on 9680101. These comparisons start at 693, after releasing 655
at lag 36.

| Site omitted in addition to repeat 0 | First inferior wrong prefix, erase 1380 / 1382 | First and sustained correct bit, erase 1380 / 1382 |
|---|---|---|
| None | 701 / 695 | Never / never |
| 1306 | 701 / 695 | 699 / 693 |
| 1339 | 701 / 695 | 701 / 693 |
| 1349 | 701 / 695 | 699 / 693 |

A prefix can remain optimal among wrong paths after a correct
path takes the lead. Conversely a wrong prefix can be replaced
without any correction. On 9680102 all 32 bit comparisons stay
strictly correct from 693. This isolates a delayed decision on
related perturbations. No general delay or erasure policy follows.

After [1033 setup](specificity1033-results.md) require exact values.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/saving1112.py "$D/obs1033"
~~~

## Next check 1113

I22, Sindri. Explain why site 1339 waits two additional steps
on the 1380 arm. Compare forced gaps and winning prefixes from
698 through 701 against the 1306 and 1349 arms. Test whether
the 692 site margin differences alone predict the delay, with
no-site and 9680102 controls. Require path identity or account
for replacements before attributing the reversal.
