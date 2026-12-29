# 915 · Both fresh exact payloads contain unsaturated local ties

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/e70081bab427664c92045ecf0f64ab56210604de/SINDRI_STATUS.md)

**Reject equality alone as a warning.** In 640 symbols, 59 have
both positions 0 and 1 below saturation in magnitude. Of these, 28
have equal absolute values, including six positive-positive pairs
like the [selected wrong pair](tie907-results.md). All bits are
correct. No tie reaches the global minimum. There is no evidence
here for a threshold or against the [global counterexamples](arms911-results.md).

| Aligned 855 | Excluded | Unequal | ++ | +− | −+ | −− | Global minimum bit |
|---|---:|---:|---:|---:|---:|---:|---:|
| 9150101 | 289 | 17 | 3 | 3 | 5 | 3 | 706 |
| 9150102 | 292 | 14 | 3 | 3 | 6 | 2 | 386 |

Both native paths agreed, returned clean 1920-bit EOMs and stayed
exact after frozen comparison. Exclude either magnitude at 50.
Counts are clustered within two independent inputs. No incidence
estimate. Next compare the joint waveform direction on all six
positive-positive ties with known exact stock. Reject a direction
check if any would change a correct pair.

## Reproduction

Use [877 setup](rank877-results.md#reproduction). From modem root run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/ties915.py "$B"
```

Require [driver](ties915.py) exit zero, exact table and no errors or
changes. Minimum magnitudes 5.945816 and 5.728657 within 0.000001.
