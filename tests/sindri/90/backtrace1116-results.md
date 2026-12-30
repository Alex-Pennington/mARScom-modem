# 1116 · The path that survives at 701 was behind at release

December 30 · Sindri · P0 I22 · Preliminary [backtrace](survive1115-results.md#next-check-1116).
On 9680101, neither tied wrong path at 700 was optimal when
655 was released at 691. For 659–661, the optimal wrong prefix
at release belongs to the path that loses at 701. The other
path was 42 behind. All four site contrasts give the same costs.

| Released bit | Release step | Excess at release, later discarded / surviving | Excess at 701 |
|---|---:|---|---|
| 655 | 691 | 104 / 106 | 84 / 0 |
| 659 | 695 | 0 / 42 | 84 / 0 |
| 660 | 696 | 0 / 42 | 84 / 0 |
| 661 | 697 | 0 / 42 | 84 / 0 |

Excess is relative to the best wrong path at that step. The
[comparison](backtrace1116.py) also checks the wrong-minus-correct
gap. For none, 1306, 1339 and 1349 omitted after repeat 0, it
is −136, −38, −52 and −32 at 655 and −72, 26, 12 and 32
at each later bit. Thus a best wrong path need not win overall.
On 9680102 the two ties at 660 (none or 1306 omitted) have
release excess 10 on both paths, gap 970 and both survive.
Retain the original delay and tie behavior.

After [1033 setup](specificity1033-results.md) require exact costs.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/backtrace1116.py "$D/obs1033"
~~~

## Next check 1117

I22, Sindri. Find the last step at which the actual winning
wrong prefix from 691 remains optimal for 655. Compare the
excess against the two eventual 700 winners, including 9680102.
Test whether the loss of prefix optimality and bit correction
coincide. Preserve the no-site control and report any ties.
