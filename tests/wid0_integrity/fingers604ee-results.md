# 604ee · Two wrong words lead on both active taps

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject fixed tap omission on 4803416.** Removing the center
improves the block 6 reference rank from 176 to 7 and keeps the
exact block 2 leader. Six wrong words still score higher. Two
outscore the reference separately at each active tap. Any nonzero
sum of those scores with nonnegative weights must favor both rivals,
even if weights could be chosen separately for each block.

[Plan](merge604ed-results.md#next-check-604ee) ·
[diagnostic](fingers604ee.py) · [tests](test_fingers604ee.py)

| Offset omitted | Block 2 rank | Margin | Block 6 rank | Margin |
|---|---:|---:|---:|---:|
| None or any inactive on both | 1 | 476.337653 | 176 | −978.579024 |
| −2 | 88 | −633.395696 | 176 | −978.579024 |
| −1 | 1 | 476.337653 | 2342 | −1544.638771 |
| 0 | 1 | 177.613109 | 7 | −301.010842 |

Rank is one plus the number of distinct wrong words ahead. Margin
is reference minus best rival in prediction units. There were no ties
within 1e−9. Offsets range from −7 through +7. Summing the 40
symbol contributions across active offsets reproduces the original
scores (absolute tolerance 1e−9, relative 1e−12). The rival with the
largest minimum advantage on block 6 differs in 22 bits and leads by
301.010842 on −1 and 98.999789 on 0. Block 2 has no such rival.

The block 6 reference was scored separately as a diagnostic.
It remains absent from the 4,609 proposals. These two blocks
share a signal. No wider validation, delivery change or ARM candidate.

## Reproduce

Use B from [604ed](merge604ed-results.md#reproduce). Match counts
and ranks exactly and margins within 1e−6.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/fingers604ee.py" "$B"
(cd "$P" && python3 -B -m unittest test_fingers604ee)
~~~

## Next check 604ef

Sindri, I01 / R03. Can fixed coherent mixing of the two active taps
overcome the block 6 deficit? Keep the same lists and prediction
kernel. Recover the Hermitian two-tap score matrix for each word
and verify its diagonal against this decomposition. A positive
definite rival-minus-reference matrix or convex combination of
such differences rules out any fixed complex projection. Also
compare the largest eigenvalue per word on both blocks. Require
strict reference leads on both for that rule. Keep proposal coverage
separate and leave 32126442 and all wider controls untouched.
