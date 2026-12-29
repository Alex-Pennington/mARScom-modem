# 1013 · Block 7 alone contains 98.12% of the strictly better wrong paths

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/64035ca8b5fd13d448a4138507d5a4e55da31fb1/SINDRI_STATUS.md)

**Preliminary · reject exterior state correction as sufficient.**
Even if a receiver knew the correct entry and exit encoder states
of block 7 and every bit outside it, 128588 wrong payloads still
beat the correct one on noisy 10030101. That accounts for 98.12%
of the [131053 strictly better paths](native1009-results.md).
The best rival has the same cost advantage of 734. The difference
is list coverage inside the damaged block, not just uncertainty
at its edges.

| Noisy 10030101 allowed changes | First truth rank | Last tied rank | Strictly better paths |
|---|---:|---:|---:|
| Block 7 only, 630–719 | 128589 | 131757 | 128588 |
| Blocks 6–7 | 130899 | 134127 | 130898 |
| Blocks 7–8 | 128589 | 131757 | 128588 |
| Blocks 6–8 | 130899 | 134127 | 130898 |
| Whole payload, unrestricted end | 131054 | 134285 | 131053 |

Adding block 6 admits 2310 more strictly better paths. Adding
block 8 admits none in either comparison. Another 155 require
the broader unrestricted search. On noisy 10030102 truth ranks
third without a tie and the minimum excess is −18 on every local
window. Both intact controls rank first with minimum wrong-path
excess +2540 on all four windows. These are correlated offline
contrasts of two seeds. No acceptance, decoding or gain claim.

## Reproduction

Use [1003 cache](fresh1003-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/closed1013.py "$FRESH"
```

[Driver](closed1013.py) counts nonpositive excess costs on XOR
paths that start and end at zero relative to truth. It tests three
small exhaustive examples, including ties, and cross-checks minima
with the separate nonzero path search. Require the table and all
controls. Keep the [three-word rejection](replay1010-results.md).
Return first to the [WID 0 training question](../../wid0_integrity/ramp603b-results.md).
No repeated ramp panel.
