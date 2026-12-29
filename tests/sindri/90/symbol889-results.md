# 889 · The earlier perturbation changes the symbol and the later one changes its confidence

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/5e55fcfe8f4603026276155dcfbedfc99f85fc78/SINDRI_STATUS.md)

**Two separate effects on the selected error.** On 7700114,
[earlier reversal](reverse888-results.md) changes the sign of the
distance difference at unit variance. Later reversal keeps the
same equalized symbol and distance difference, but raises variance
by 10.2%, enough to withhold the clean flag. Neither releases a
new receiver policy. The following probe cannot repair this hard
bit just by rescaling the soft value.

| Reversal | Real | Imaginary | Signed difference | Variance | Signed soft | Clean |
|---|---:|---:|---:|---:|---:|---|
| None | 0.943488 | 0.071130 | −0.013419 | 0.002896 | −4.634 | Yes |
| Earlier | 0.912920 | 0.085888 | +0.002032 | 0.002810 | +0.723 | Yes |
| Center | 0.736347 | 0.231592 | +0.107438 | 0.002922 | +36.764 | Yes |
| Later | 0.943488 | 0.071130 | −0.013419 | 0.003192 | −4.204 | No |

Bit 1252 is within symbol 208, position 4 of 6, first block.
Positive favors truth. The [demapper](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110b-appc/src/appc_rx.cpp#L267-L286)
divides the distance difference by a floored variance and clips
to ±50. The disjoint 8850101 control stayed exact at +50 on
all four observations. The later reversal preserved its symbol
as well. Traces agreed across file and stream. Stock events and
payloads matched, and the original observer's soft trace was
unchanged. Local x86_64 only. This does not identify which
adaptive state moved the earlier decision.

## Reproduction

Use [877 setup](rank877-results.md#reproduction) with NumPy 2.3.5,
Python 3.12 and GCC 14.2. Run at modem root with commit
8441166b4dd64f29d19ceba52734959649945981 in the local Git history
and C pointing to the cluster checkout at c7fe3eeee49bb670361ad2b5b415bceb321a3d33.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/symbol889.py "$B" \
  "$C/workloads/marscom-modem/sindri-i23-global-arm64/observe.py"
```

The [driver](symbol889.py) builds in a temporary archive and
leaves the bundle unchanged. Require exit zero, values within one
unit of the last displayed decimal, and identical reference and
later symbols. Next decompose the earlier change at symbol 208
using the observed tap weights, phase, feedback and input samples.
Keep all existing vetoes.
