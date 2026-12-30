# 604an · Doubling list width would recover none of the missing words

December 30 · Sindri · P0 I01 / R04 · Preliminary [coverage test](agree604am-results.md#next-check-604an).
**Reject width 48.** Even the nearest missing word ranks 188th
in its own start state. The native width is 24. A wider list alone
cannot fix a scoring failure when the word is already represented.

| Synthetic seed at −3 dB | Block | Stock rank | Flat rank |
|---|---:|---:|---:|
| 29126412 | 3 | 203 | 188 |
| 29126415 | 0 | 3 | 2 |
| 29126415 | 4 | 304 | 800 |
| 29126416 | 2 | 1 | 1 |
| 29126417 | 0 | 13,506 | 5,184 |

The [observer](rank604an.py) saves coherent scores before recovery
restores the original evidence. [520](missing520.py) deinterleaves
at increment 11, counts closed paths strictly ahead by joining
two halves at matching states and checks for ambiguous ranks.
All ranks agree with native membership and within-list positions.
At +8 dB all five counterpart words rank first on both arms.
Waveforms and normalized outputs match the uninstrumented comparison.
Local replay only. No delivery change.

Use [604ad setup](shared604ad-results.md) with NumPy 2.3.5 in a fresh
external directory. Require exact table and all assertions.

~~~sh
D=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 python3 -B tests/wid0_integrity/rank604an.py "$D"
(cd tests/wid0_integrity && python3 -B -m unittest test_rank604an)
~~~

## Next check 604ao

Separate bad training labels from weak observations on these same
five words. Reconstruct the coherent scores offline from the recorded
correlations, finger masks and first decisions. Require native score
and rank parity before replacing only the neighboring training labels
with known truth in the analysis. Do all missing words enter width
24 on both arms while the two represented words and high controls
remain present? Reject that explanation as sufficient on any failure.
No reference data in the receiver. No candidate from oracle results.
