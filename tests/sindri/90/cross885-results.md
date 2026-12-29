# 885 · Reducing noise exposes a clean wrong at bit 1252

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/f08458c496613bdd9d36341cec3395f0505270cc/SINDRI_STATUS.md)

**Reject reliable separation by block SNR.** On the aligned
7700114 payload and disturbance, reducing broad noise by 5% moved
both blocks above 25 dB while leaving exactly the same wrong bit.
The frozen offline comparison tried correct bit 1177 and retained
the wrong payload. At 10% reduction the error became the unique
minimum and the comparison corrected it. Stock still returned the
wrong bytes with a clean EOM. No new algorithm or delivery claim.

| Broad sigma | SNR by block, dB | Clean | Rank of 1252 | Tested | Wrong bits before / after |
|---|---|---|---:|---|---|
| 900 ([884](gate884-results.md)) | 24.75 / 25.56 | No | 7 | None | 1 / 1 |
| 855 | 25.38 / 26.12 | Yes | 3 | 1177 | 1 / 1 |
| 810 | 25.84 / 26.49 | Yes | 1 | 1252 | 1 / 0 |

At all three levels, switching just the payload, just the noise
seed, or both to disjoint seed 8850101 yielded nine clean exact
outputs before and after comparison. Both intact inputs were also
exact. The error did not follow noise alone. This is one selected
seed pair and correlated variants on local x86_64, outside the
[ARM study](pi876.md). No extrapolation to a rate or to ARM.

## Reproduction

Use [877 setup](rank877-results.md#reproduction) with NumPy 2.3.5.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/cross885.py "$B"
```

The [driver](cross885.py) checks byte equality of rendered samples
against pinned aligned generation at sigma 900. Hold fine noise
fixed and scale broad draws before rounding and clipping. Require
file and stream agreement, table results within 0.01 dB, and no
control errors. Reuse the aligned 900 result from 884.
Next test transfer to timing and echo conditions at the same two
reduced levels. Retain the clean gate and prior regression vetoes.
