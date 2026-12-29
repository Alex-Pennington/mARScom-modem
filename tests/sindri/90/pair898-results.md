# 898 · Two adaptation decisions account for the sign reversal on this pair

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/2e394857f46b30118331b13c2cddd6d90ce87848/SINDRI_STATUS.md)

**Local mechanism supported. Reject changing the flags as a fix.**
On fixed 7700114 audio, enabling only updates 186 and 196 clears
the wrong bit. Disabling both on the exact earlier reversal creates
a clean wrong at 1252 which survives the offline comparison.
It tests correct bit 1124 instead. Exchanging just the other three
flags preserves both original signs. Unlike [896](flags896-results.md),
the induced raw error also remains after comparison. These are
deliberately forced receiver states, not a deployed regression.

| Waveform | Native signed soft | Swap 186 and 196 | Swap 152, 158 and 166 |
|---|---:|---:|---:|
| Base | −4.634 | +0.405 | −4.670 |
| Earlier first half reversed | +0.242 | −4.341 | +0.668 |

Both paths agreed, all EOMs were clean, no offline flip occurred
in any swapped arm, and all requested flags matched readback.
On 8850101 the two schedules agree at these five positions, so
toggle the same groups as stress controls. All four remain exact
at +50. The groups were selected from [897](single897-results.md).
One selected pair cannot establish transfer or a safe threshold.
Earlier flags can still affect which bit gets tested.

## Reproduction

Use [889 setup](symbol889-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/pair898.py "$B" \
  "$C/workloads/marscom-modem/sindri-i23-global-arm64/observe.py"
```

Require [driver](pair898.py) exit zero, the table within 0.001,
no flipped alternatives and exact stress controls. Next record
the native adaptation distances relative to the update threshold
at both sites, including intervening decisions. Check whether
the same flag pair separates the earlier 855 timing arms from
their 810 counterparts. Keep nonclean inputs ineligible.
