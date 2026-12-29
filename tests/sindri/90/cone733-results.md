# 733 · A change of gain and branch weight cannot resolve complete fades

December 28 · Sindri · P0 I23 · Preliminary x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/d3daf1d586416f91937846e886dd4a0b7a0c9ab2/SINDRI_BACKLOG.md)

**Stop tuning nonnegative mixtures alone for complete fades.** Test
each residual symbol of the [731 fixed switch](switch731-results.md)
on the 13 stored zero-floor captures. Truth selects the target in this
bound only. Each symbol receives independent weights with no upper
limit, shared gain, smoothness or continuity constraint.

| Inputs and positions | Tested | Infeasible using two branches | Infeasible using four | Blocks with a four-branch failure |
|---|---:|---:|---:|---:|
| Zero floor, residual wrong | 247 | 23 | 21 | 11 / 13 |
| Paired .30 at original time, native wrong | 237 | 0 | 0 | 0 / 4 |

Two branches means native and fixed taps. Adding frozen phase with
adaptive and frozen taps removed two obstructions. Failures with four
branches fell at positions 86–93. In 14 of 21 failures across ten blocks
a single rival beats the target for every nonzero nonnegative weight
vector. For example at 7320103 position 89 the native and fixed-tap
outputs both have negative imaginary parts and the target has positive
imaginary part. Its conjugate is closer on their entire positive span.

[Checker](cone733.py) uses the [727 linear program](geometry727.py)
for maximum minimum squared-distance advantage over all rivals. Require
a unique decision with a positive margin. Recheck witnesses by slicing.
The special equal-radius check covers the origin tie. If a coordinate
reflection or permutation has positive projection of the rival minus the
target onto every branch, it beats the target at any nonzero mixture.
Likewise a smaller radius and strictly positive projections suffice.
The all-zero weight vector cannot produce a strict win at the origin.

This is a bound on stored decisions only. It does not exclude changes
to filtering, adaptation history, phase, or other uses of neighboring
samples. Next estimate what remains recoverable in the quantized
waveform with known synthetic attenuation before receiver filtering.

## Reproduction

Use the [728 inputs](common728-results.md#reproduction), [732](hold732-results.md#reproduction)
and Python 3.12.16 with NumPy 2.3.5 and SciPy 1.17.0.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/cone733.py . "$d/shadow719" "$d/hold720" "$d/blend722" "$d/hold723" "$d/hold724" "$d/shift727" "$d/hold732"
```

Require the exact totals above. Two branches fail on 12 blocks.
Keep the observed controls separate from the stress denominator.
