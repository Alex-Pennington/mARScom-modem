# 1084 · The repeated penalty falls entirely before the scaled interval

December 30 · Sindri · P0 I22 Playback · Preliminary [trace check](extra1083-results.md#next-check-1084).
Word B differs from truth at zero-based bits 632, 633, 636–639,
641 and 642. It differs bytewise from projection 01's rolling
word despite the equal error count. On half feedback without
repeat 1 at n=1, 2 and 8 the [observer](release1084.py) reconstructs
all 1,920 rolling and terminal decisions at each level.

The 14 coded differences are at 1264, 1265, 1266, 1268, 1279,
1281, 1283, 1286, 1287, 1289, 1292, 1295, 1296 and 1297.
Their respective cost contributions are 80, −2, −12, −74, −56,
−118, −4, 104, 154, 128, 194, 66, 248 and 84. Total 792 at each
level, zero inside 1314–1327. This explains the invariant cost.
The first wrong rolling decision at bit 632 is released at step
666 and the last winning prefix wrong there is at 676. Prefix
competition can still depend on later rows. No delivery claim.

After [1050 setup](fresh1050-results.md#reproduction), require exact
positions, history checks and sums.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/release1084.py "$D/cache1050"
~~~

## Next check 1085

Compare constrained costs for bit 632 at steps 666–677 under the
same three settings, with full half feedback as the matched control.
Check whether each wrong release is a strict preference or tie.
Reconcile the last wrong prefix with the constrained cost ordering
and report any later tie. No tuning.
