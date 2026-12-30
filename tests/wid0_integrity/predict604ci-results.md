# 604ci · Adjacent prediction separates two failure mechanisms

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject adjacent prediction for delivery.** On 30126424 it leaves
11 wrong bits on the frozen block 8 list. On 29126417 the original
score could already distinguish the correct word had it been proposed.
The [paired requirement](blend604ch-results.md#next-check-604ci) fails.
Keep both cases open. There was no new receiver build for delivery.

## Independent fit and evaluation samples

[Prediction diagnostic](predict604ci.py) estimates the two complex
path gains on each 20 ms interval. For the next interval, subtract
the squared prediction residual from received energy, retaining
negative values. Sum over the 25 transitions and normalize by total
energy of the evaluated intervals. Reverse direction separately.
Average the two scores at each offset before maximizing over timing.
Training and evaluation samples within each transition are disjoint.
Transitions overlap, and both directions reuse the same observations.
A separate direct complex least-squares test checks the formula.

| 30126424 block | Forward rank / errors | Reverse rank / errors | Mean rank / errors | Mean truth margin |
|---|---:|---:|---:|---:|
| 3 | 1 / 0 | 1 / 0 | 1 / 0 | +0.020029469 |
| 4 | 1 / 0 | 1 / 0 | 1 / 0 | +0.027583530 |
| 8 | 7 / 29 | 18 / 11 | 10 / 11 | −0.005032826 |

Both arms match. Rank refers to the transmitted word, errors to
the selected 40-bit word. On block 8 forward selects offset 0
and reverse and mean select +1. A different wrong winner cannot
satisfy the exact requirement.

## Missing word on 29126417 block 0

Each arm visits 8,095 distinct words. After the native winner is
fixed, instrument one extra evaluation of the missing transmitted
word. Keep that evaluation outside the ordering and all delivery
decisions. The receiver still emits the original 21 errors at EOM
208. On this frozen set the extra word ranks **first** for every
score tested. Margins below compare its score with the strongest
actually visited word. Errors exclude the diagnostic insertion.

| Score | Arm 0 errors / margin | Arm 1 errors / margin |
|---|---:|---:|
| Native | 21 / +0.001518301 | 21 / +0.001518301 |
| Overlapping pairs | 26 / +0.009467238 | 26 / +0.009467238 |
| Predict forward | 20 / +0.010092961 | 20 / +0.010092961 |
| Predict reverse | 20 / +0.007965500 | 14 / +0.006141475 |
| Predict mean | 20 / +0.009828188 | 14 / +0.008280064 |

The arms share 8,094 words with identical fit statistics. Restricting
to these words yields 20 errors in both directions and their mean.
The sole additional word in arm 1 has 14 errors and wins reverse
and mean. The unique arm 0 word has 18 errors and ranks 275th by
mean prediction. This distinction is invisible in native totals.
It does not imply that adding the transmitted word to the initial
list would guarantee delivery after new expansions.

## Can two proposals supply all the bits?

[Coverage diagnostic](reach604ci.py) checks all 780 unordered pairs
of boundaries on the 40-bit circle. At each split, minimize errors
on each complementary arc independently over the visited words.
Their sum is the exact best possible error count for that split,
including an oracle choice of both sources and boundaries. Small
brute-force tests enumerate all source pairs independently.

**Two errors remain** even with access to every proposal. In each
arm 25 boundary pairs attain this minimum. To get within two errors
requires at least the first 741 / 740 distinct native-scored words
in arms 0 / 1, or 232 / 233 under mean prediction. These are
post-search prefixes with descending word as the tie breaker. They
are not native parent counts. This excludes an exact recovery by
one circular splice alone. It does not identify the missing bits
without reference labels.

## Reproduce

Use [604ce prerequisites](interval604ce-results.md#reproduce).
Reuse 604cf scratch if available and skip the first two Python
commands in that case. Keep traces outside Git. Require the counts
above and score margins within 1e−8.

~~~sh
P=tests/wid0_integrity
D=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1
python3 -B "$P/kit604ab.py" "$D/baseline"
python3 -B "$P/pooling604cf.py" "$D"
python3 -B "$P/predict604ci.py" "$D"
python3 -B "$P/reach604ci.py" "$D"
(cd "$P" && python3 -B -m unittest test_predict604ci)
~~~

## Next check 604cj

Sindri, I01 / R03. Use the saved 604ci word sets for 29126417
block 0. Determine the minimum number of contiguous circular runs
needed to cover truth exactly, with source words restricted to the
first 8, 24, 64 and all distinct visits under native and mean
prediction scores. Test full coverage and minimum errors for three
runs, with exhaustive small-word checks. Record whether any position
has unanimous wrong bits. Require exact coverage within three runs
from the first 24 in both arms before considering a bounded
receiver-side proposal rule. Otherwise isolate the limiting bits
or boundaries and test alternate proposal sources. Never select
boundaries or words using transmitted bits for delivery.
