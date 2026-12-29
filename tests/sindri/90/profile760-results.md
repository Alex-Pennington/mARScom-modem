# 760 · Joint energy fit detects every intact input as a fade

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/c685a155f01578d6369807d956223dc1f162307e/SINDRI_BACKLOG.md)

**Reject the trigger.** All 20 retained fades were found, but all
eight intact controls also triggered at the maximum modeled floor.
On 7580102 at .03 the timing error fell from +103 to +5 samples.
No candidate bytes were decoded in this localization test.

| Actual minimum | Estimated minimum range | Signed center errors by seed, samples |
|---|---:|---|
| 0 | 0–0 | 0, +1, 0, 0 |
| .01 | .0025–.015 | −1, +3, 0, −3 |
| .03 | .02–.04 | −2, +5, +1, −2 |
| .06 | .045–.075 | −3, +12, +2, −1 |
| .30 | .2925–.3275 | −21, +15, +20, +8 |

The [fit](profile760.py) compares 64-sample mean power with both
720-sample flanks. The lowest ratio below .24 determines a search
window. Evaluate every integer center within ±240 and minimum from
zero through .4 by .0025. On the same 2880 samples minimize Gaussian
negative log likelihood after fitting a common signal power. A small
variance term represents four counts at 8000 RMS. This working model
ignores temporal correlation. Check the best cost by direct summation
to 1e−6. Next compare against constant power before accepting a fit.

## Reproduction

Use [759](depth759-results.md#reproduction) including the optional cache.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/profile760.py "$d/cache759"
```

Require 28 rows, eight controls at .4 and the table above. Only the
scorer uses known locations. Keep observations outside Git.
