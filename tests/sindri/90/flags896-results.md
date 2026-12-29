# 896 · Swapping the five update flags reverses the bit in both directions

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/43b66375eabff3db224ced1d4ceeded781dcb480/SINDRI_STATUS.md)

**The decision follows the borrowed schedule. Reject schedule
substitution.** On each [895 waveform](halves895-results.md),
force only the 208 earlier adaptation flags from the other
recording. Keep received samples, initial state and target decision
logic unchanged. Five flags differ at 152, 158, 166, 186 and 196.
One direction clears the raw bit. The reverse creates a clean wrong
on an exact reference, failing the no-added-error requirement.

| 7700114 waveform | Native signed soft | Swapped | Raw errors before → after | After offline comparison on swap |
|---|---:|---:|---:|---:|
| Base | −4.634 | +0.329 | 1 → 0 | 0 |
| Earlier first half reversed | +0.242 | −3.999 | 0 → 1 | 0 |

The one error is bit 1252. On the induced error the separate
[769 comparison](pi876.md) tested and flipped it. Do not credit a
repair of an artificial error as a gain. The disjoint 8850101
control differs at flags 190 and 195. Both swaps stayed exact at
+50. All EOMs were clean, all observed schedules matched the
requested flags and both receiver paths agreed. Original and
self-replayed observations matched on each input. No production
change or external validation. These are forced interventions on
one selected pair and one control, without a deployable selector.

## Reproduction

Use [889 setup](symbol889-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/flags896.py "$B" \
  "$C/workloads/marscom-modem/sindri-i23-global-arm64/observe.py"
```

Require [driver](flags896.py) exit zero, identical indices and
outcomes, signed soft within 0.001. Next exchange one flag at
a time while fixing the others to their observed values. Test
whether any single exchange reproduces both signs.
