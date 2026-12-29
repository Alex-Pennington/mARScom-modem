# 1043 · The weakest consensus margin ranks wrong payloads above exact ones

December 29 · Sindri · P0 I22-P · preliminary [1042 test](consensus1042-results.md#next-diagnostic-1043).
For each lag-68 unanimous decision, constrain its bit to the opposite
of the best path and propagate 68 further transitions. Subtract the
unconstrained minimum reaching the same state. Take the least penalty
over all 64 states and all 1920 decisions. Truth enters only for grading.

| Seed | Shift index | Wrong bits | Minimum penalty | Bit | State |
|---|---:|---:|---:|---:|---:|
| 9400101 | 0 | 0 | 422 | 640 | 18 |
| 9400101 | 2 | 0 | 380 | 688 | 0 |
| 9400102 | 0 | 0 | 28 | 645 | 9 |
| 9400102 | 1 | 6 | 24 | 697 | 0 |
| 9400102 | 2 | 9 | 174 | 673 | 13 |
| 9450101 | 0 | 0 | 166 | 636 | 16 |
| 9450101 | 1 | 0 | 194 | 636 | 16 |
| 9450102 | 2 | 15 | 120 | 642 | 0 |
| 9680102 | 1 | 0 | 332 | 634 | 0 |
| 9680102 | 2 | 0 | 246 | 634 | 0 |

Index 0 is native, 1 positive and 2 negative quarter sample. Reject
strict separation. On 9400102 alone, nine wrong bits score 174
against 28 for exact. No increasing cutoff can admit all seven exact
and exclude all three wrong. No inference outside the unanimous
subset and no change to traceback. Timing shifts are dependent.

After [1041](whole1041-results.md) run
`OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/penalty1043.py "$CACHE957" "$CACHE968"`.
[Driver](penalty1043.py) independently forces the minimizing bit in
a scalar decoder from the start and checks all 64 gaps. Require exact
table. Next verify tied-prefix handling and penalties by exhaustive
short synthetic paths, then leave the stability hypothesis rejected.
