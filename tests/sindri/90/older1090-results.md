# 1090 · Equal rolling error counts hide different terminal paths

December 30 · Sindri · P0 I22 Playback · Preliminary [history check](other1089-results.md#next-check-1090).
**Reject a common late correction as the explanation for both failures.**
On 9680101 the [observer](older1090.py) reconstructs all 1,920
released and terminal bits for each half-feedback deletion from
saved metrics. Indices are zero-based.

| Omitted repeat | Rolling errors | Terminal errors | Switches correcting at least two released errors |
|---|---|---|---|
| 0 | 649, 651, 655, 656, 659, 660, 661, 665, 668 | Same nine | None |
| 1 | 647, 651, 652, 655, 657, 658, 661, 665, 666 | 662, 663, 664 | 691 and 703 |

At 691 the winner fixes two released errors and breaks two
previously correct released bits, with eight new errors across the
shared prefix. At 703 it fixes seven and breaks three, with three
new errors across the shared prefix. The terminal path replaces
all nine original errors with three elsewhere. It is still wrong.
On 9680102 both deletions are identical and exact at release and
termination with no qualifying switch. The rolling counts reproduce
[1034](held1034-results.md). These correlated deletions give no
evidence for changing live delay or accepting playback output.

After [1033 setup](specificity1033-results.md), require exact
indices, counts and reconstruction checks.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/older1090.py "$D/obs1033"
~~~

## Next check 1091

For 9680101 omission 1, identify which committed errors are
corrected at 691 and 703, which correct bits break, and when
each of 662–664 last changes. Check whether the terminal trio
first appears together at 703 and persists. Compare omission 0
and both 9680102 controls at the same steps. Require bitwise
reconstruction and no new errors on controls. No receiver action.
