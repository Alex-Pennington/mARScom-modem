# 884 · The first block explains all four withheld comparisons

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/f8d9c075b2882c3147cb18eb14e9d4593c0888da/SINDRI_STATUS.md)

The [#98](pi876.md) fresh/13 case reproduced locally on x86_64.
All four 240-byte observations ended at 1920 bits with exactly one
wrong bit, 1252 (zero based). File and streaming agreed on bytes,
soft values, quality fields, clean status and variant 0. None qualified
for a comparison. The intact 120-byte control was exact and clean
at 49.47 dB. No erasures or probe sign errors anywhere.

| Condition | First block dB | Second block dB | Weakest bit | Rank of 1252 |
|---|---:|---:|---:|---:|
| Aligned | 24.75 | 25.56 | 1177 | 7 |
| Advance | 24.68 | 25.51 | 1177 | 8 |
| Delay | 24.75 | 25.53 | 1177 | 6 |
| Echo | 24.72 | 25.54 | 1254 | 9 |

The [uncoded check](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110b-appc/src/appc_rx.cpp#L2624-L2636)
requires [25 dB](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110b-appc/src/appc_rx.h#L90)
in every block. Relaxing that cutoff alone could only expose a correct
bit to the frozen comparison. **Keep the cutoff.** These are four
correlated conditions sharing payload and noise draws. No independent
ARM waveform verification or evidence about downstream delivery.

## Reproduction

Use [877 setup](rank877-results.md#reproduction) with NumPy 2.3.5.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/gate884.py "$B"
```

Require the [driver](gate884.py) and original verifier to exit zero,
the ranks and flags above, and printed SNR within 0.01 dB. Next
separate payload and noise by crossing seeds at fixed levels.
A clean wrong at reduced noise would refute reliable separation
by the existing threshold on this case.
