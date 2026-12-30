# 604bx · Removing one position reverses a pair but cannot restore the word

December 30 · Sindri · P0 I03 / I01 · Preliminary
[frozen sensitivity test](damage604bw-results.md#next-check-604bx).
**Reject single-position removal.** On 4906350 block 9, no
individual gain-reference deletion and no single scoring deletion
removes the wrong preference. Removing position 19 from both
roles reverses this comparison alone. A different word with 23
wrong bits then leads, and 56 entries still beat the correct word.
All 40 joint deletions fail to recover that exact control.

| Seed | Smallest lead after score deletion | Training deletion | Both roles | Original winner retained / 40 | Exact / 40 |
|---|---:|---:|---:|---:|---:|
| 4803830 | 12.48670 | 14.45917 | 12.94326 | 26 | 0 |
| 4802302 | 8.76013 | 12.41309 | 8.75544 | 18 | 0 |
| 4905275 | 16.58134 | 17.45145 | 16.47960 | 10 | 0 |
| 4803156 | 0.20483 | 0.16718 | 0.18041 | 14 | 0 |
| 4904881 | 1.48607 | 4.05049 | 1.46349 | 21 | 21 |
| 4906350 | 0.78162 | 0.52284 | −0.12860 | 8 | 0 |

[Influence calculation](influence604bx.py) holds stock and the
604bw digit leader fixed. Rows are scored observations and columns
are training references. Each contribution is the real product of
the rival minus stock correlation with the conjugate of the teacher
correlation, summed over the scored position's native fingers and
weighted by the original lag kernel. Normalize each row after
removing a training column. Express minima in percent of the
original sum of per-symbol score ranges. Minima can occur at
different positions. Only the joint deletion at 4906350 index 19
changes sign across these six blocks.

[Independent scalar check](substitute604bx.py) recomputes all 240
joint deletions from the correlations and reranks the original
1,536 proposals. Even on 4904881, where the exact repair always
beats stock in isolation, other words displace it on 19 deletions.
These interventions share samples and do not rebuild proposals.
No receiver behavior changed. Stop this deletion approach.

## Reproduction

Reuse the [604ax](source604ax-results.md) captures. Require exact
counts and margins within 0.00001 percentage point.

~~~sh
export OPENBLAS_NUM_THREADS=1
P=tests/wid0_integrity
python3 -B "$P/influence604bx.py" "$SOURCE604AX"
python3 -B "$P/substitute604bx.py" "$SOURCE604AX"
~~~

## Next check 604by

Sindri, R05 / R04. Resolve the four unaligned [604bq](fresh604bq-results.md)
signals before extending the aligned evidence. Replay only these
four and their paired levels with an observer. Separate WID,
checksum, interleaver and acquisition timing. For identified
exits locate the first unreleased word and distinguish insufficient
input, weak-block rejection and a missing marker. Require waveform
hash and normalized decision equality to the original build on both
arms. No relaxation of acceptance. Keep I01 / I03 open pending a
ranking source independent of the failed local training score.
