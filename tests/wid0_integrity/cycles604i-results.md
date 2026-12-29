# 604i · Four wrong words stabilize

December 29 · Sindri · P0 I03 / I01 · preliminary.
Reject both a further unconditional pass and stability as an
integrity test. [Frozen check](masks604h-results.md#next-check-604i)
on [saved correlations](cycles604i.py) with no new receiver decisions.

| Seed / block | Bit errors from native refinement through first repeated word |
|---|---|
| 4804433 / 1 | 16 → 14 → 14 |
| 4800410 / 1 | 24 → 18 → 24 → 24 |
| 4809969 / 7 | 22 → 22 |
| 4905104 / 0 | 21 → 22 → 19 → 17 → 0 → 0 |
| 4905104 / 2 | 21 → 0 → 0 |
| 4904157 / 4 | 18 → 0 → 0 |
| 4903969 / 0 | 22 → 0 → 10 → 10 |

Compare full words for repetition. All 65 eligible words reached
period one, including four incorrect fixed points. All 58 initially
correct words stayed exact throughout. After one update 4904157
and 4903969 have exact shadow payloads, but three wrong payloads
changed bytes and 4809969 stayed wrong. All eight first marker
positions held. Iterating longer sacrifices 4903969 and recovers
both blocks on 4905104. No release change or ARM submission.

In [604h scratch](masks604h-results.md#reproduce) run
`OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/cycles604i.py" "$PWD/wid0-exports" coverage604g`.
Require the integer sequences and period counts. Next determine
whether the initially exact and incorrect fixed points have
independent support from the received samples. Avoid selection
on convergence alone.
