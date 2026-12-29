# 1042 · Survivor consensus discards exact messages or admits wrong ones

December 29 · Sindri · P0 I22-P · preliminary [1041 test](whole1041-results.md#next-diagnostic-1042).
For each state keep a deterministic best prefix and the bitwise AND
and OR over every tied minimum-cost prefix. Propagate both masks
through equal-cost transitions. At commitment inspect all 64 states.
Require every bit unanimous to count a payload as unanimous.

| Seed | Disputed bits at lag 34 | At lag 68 |
|---|---|---|
| 9400101 | 0, 41, 9 | 0, 2, 0 |
| 9400102 | 33, 32, 19 | 0, 0, 0 |
| 9450101 | 17, 17, 40 | 0, 0, 6 |
| 9450102 | 62, 62, 37 | 19, 19, 0 |
| 9680101 | —, 76, 50 | —, 20, 6 |
| 9680102 | —, 23, 20 | —, 0, 0 |

Order 0, +0.25, −0.25 samples. Same counts with one survivor per
state and with ties included. At 34 only one of eight exact payloads
and zero of eight wrong payloads are unanimous. At 68 seven of eight
exact and three of eight wrong are unanimous. The wrong cases are
9400102 positive and negative and 9450102 negative with 6, 9 and 15
errors. Reject both operating points. These are correlated replays
on six seeds with no independent gain or EOM test.

Run `OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/consensus1042.py "$CACHE957" "$CACHE968"`
after [1041](whole1041-results.md). [Driver](consensus1042.py) checks
best-path parity and terminal consistency. Require table and counts.

## Next diagnostic 1043

On the three wrong and seven exact unanimous outputs at lag 68,
compare the minimum cost among disagreeing constrained paths to the
best cost for the same state at commitment. Take the weakest such
gap over bits and states per payload. Test strict ordering of every
exact above every wrong score. Cross-check an interior minimum by
direct forced-bit replay. No fitted cutoff or policy change.
