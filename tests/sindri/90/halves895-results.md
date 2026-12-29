# 895 · The first half changes the decision without an earlier hard error

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/f3ab90dd1555743ae03f7ccb397eadce04fd84eb/SINDRI_STATUS.md)

Split the [890 reversal](state890-results.md) at the midpoint.
Reversing only the first 240 samples moved bit 1252 to the correct
side with little margin. The second half alone left it wrong.
On the first half and full reversal the first changed output fed
an adaptive update at symbol 128. Hard decisions first differ at
208 itself. Reject propagation from an earlier changed hard decision
in this frame. The receiver could still respond to different errors
or to different choices about when to update its coefficients.

| 7700114 | First changed output with adaptation | Changed update flags | Signed distance | Signed soft |
|---|---:|---|---:|---:|
| Base | None | None | −0.013419 | −4.634 |
| First | 128 | 152, 158, 166, 186, 196 | +0.000686 | +0.242 |
| Second | 141 | 166, 180, 187 | −0.015636 | −5.483 |
| Both | 128 | 152, 158, 166, 186, 196 | +0.002032 | +0.723 |

All outputs were clean. Both paths matched on traces and payloads.
Control 8850101 remained exact at +50, despite three, two and
two changed flags respectively through symbol 208. Indices start
at zero. These are diagnostic comparisons of synthetic recordings
with known transmitted symbols, not an independent recovery screen.

## Reproduction

Use [889 setup](symbol889-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/halves895.py "$B" \
  "$C/workloads/marscom-modem/sindri-i23-global-arm64/observe.py"
```

Require [driver](halves895.py) exit zero, matching indices,
distance within 0.000001 and soft values within 0.001. Next
exchange only the adaptation flags before 208 between reference
and first reversal. Check the entire pre-target schedule to catch
secondary changes. Keep the observation separate from any policy.
