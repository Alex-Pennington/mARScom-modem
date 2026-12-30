# 604cu · Five feasible starts, none accessible by timing weights in 64

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

On 32126442/1 at −4 dB, **five of seven eligible starting words per
arm admit strict improvements to truth**. Even the best placed feasible
start trails 166 distinct words at all three offsets in the native arm
and 167 in the flat arm. No nonnegative nonzero weighting of those
three scores can put a feasible start in the top 64. This bound applies
to this list and these moves, with each step scored by the original
maximum over offsets.

[Plan](shadow604ct-results.md#next-check-604cu) · [observer](reach604cu.py)
· [exact path test](bound604cq.py). Both waveform and result records
matched baseline. Checked 9,342 distinct query words per arm after
native selection. Include temporary errors where the remaining steps
allow them. For every reachable row a shortest path exists using only
corrections. Dominance requires a strict margin above 1e−10 on each
offset. Ranks are one based, native / flat.

| Rank | Initial distance | Minimum steps up to five | Distinct dominators |
|---|---:|---:|---|
| 282 / 283 | 10 | None | 112 / 113 |
| 356 / 357 | 8 | 4 | 166 / 167 |
| 430 / 431 | 10 | 5 | 256 / 257 |
| 633 / 633 | 9 | 5 | 360 / 361 |
| 653 / 653 | 7 | 4 | 389 / 390 |
| 684 / 684 | 10 | None | 435 / 436 |
| 1282 / 1282 | 10 | 5 | 1100 / 1100 |

The arms are paired, not independent trials. Truth defines which
states to query. The calculation proves path existence without
pruning, with no claim that a practical search finds the path or
retains other deliveries.

## Reproduce

Run [604ct](shadow604ct-results.md#reproduce) first and retain its
scratch directory. Then run from the same shell.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B "$P/reach604cu.py" "$D"
(cd "$P" && python3 -B -m unittest test_bound604cq)
~~~

## Next check 604cv

Sindri, I01 / R03. Compare the first 64 native positions with 64
distinct starts selected by maximum minimum Hamming distance to
previous selections. Begin with the native leader, break ties by
native rank and select without reference bits. Use the saved five
604cq blocks and 32126442/1 separately. Count blocks with any
five-step feasible start and losses by arm. Require better coverage
on both cohorts and arms without losing a covered block to pursue
this ordering. It would still need a bounded practical search and
disjoint exact and negative controls.
