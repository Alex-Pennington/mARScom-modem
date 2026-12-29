# 990 · Saturation reverses the A comparison twice but does not explain B

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/668a1083101ba1001562e83654d72a67a3d239b4/SINDRI_STATUS.md)

**Preliminary.** Summing all four repetitions before the native
±127 clamp reverses A on zero and positive delay. It leaves B
wrong on all three target timings. The zero weight at coded
position 1344 on negative delay is exact cancellation of four
nonzero observations. No evidence of a missing observation there.

| Seed / timing | A native → wide | A clipped sites | B native → wide | B clipped sites |
|---|---:|---:|---:|---:|
| 9680101 zero | −54 → 106 | 3 | −202 → −202 | 0 |
| positive | −36 → 122 | 3 | −202 → −202 | 0 |
| negative | 426 → 426 | 0 | −22 → −12 | 1 |
| 9680102 zero | 2166 → 2608 | 5 | 1302 → 1712 | 4 |
| positive | 2160 → 2600 | 4 | 1314 → 1732 | 4 |
| negative | 2028 → 2448 | 4 | 1306 → 1816 | 4 |

Positive gaps favor truth over the [988 rivals](support988-results.md).
Site counts are restricted to the corresponding differing code bits.
The temporary observer matched six PCM fingerprints, all 28,080
combined values and six native 240-byte emissions with success and
EOM. The independently clipped sums also reproduced all values.
No whole-decoder improvement is implied by two pairwise reversals.

## Reproduction

Use [968 setup](held968-results.md#reproduction). Capture only if
missing, in a fresh directory outside Git. Omit the final argument
to analyze previously captured values.

```sh
REPEATS=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/repeat990.py "$D" "$HELD" "$REPEATS" capture
```

[Driver](repeat990.py) instruments a temporary copy at the pinned
codec. Require six verified captures, exact table and only the
specified zero with nonzero summands. Next grade wide sums across
all paths, including rolling emissions. Retain the existing veto.
