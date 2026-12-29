# 921 · The same competing point supplies both soft magnitudes on symbol 155

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/1de79e192aac0d85b0639d75b9e556a7adc54fe6/SINDRI_BACKLOG.md)

**Do not count the pair as independent evidence.** With payload
9060101 and draw 9010104 the nearest alternative for each of the
first two bits is the very same point. The true scrambled label
is 52. The [919](map919-results.md) mask 48 exchanges 52 and 4.
Timing and echo change which point wins. Equality survives on both
sides of the boundary.

| Condition at 855 | Winner | Other point for both bits | Signed soft value for both |
|---|---:|---:|---:|
| Aligned | 52 | 4 | −2.952817 |
| Advance | 52 | 4 | −2.922553 |
| Delay | 4 | 52 | +0.630397 |
| Echo | 4 | 52 | +1.080061 |

On all four independent-control arms of 9070101 the winner is 50
and the two competitors are 18 and 42. The second magnitude clips
at 50. Eight observed sites, two source seeds. Exact match to native
events, payloads and original soft trace, with independent distance
reconstruction. No gate. Next test whether all six [917](positive917-results.md)
exact ties share this same mask or involve more label differences.

## Reproduction

Use [889 setup](symbol889-results.md#reproduction). Run from modem root

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/observed921.py "$B" \
  "$C/workloads/marscom-modem/sindri-i23-global-arm64/observe.py"
```

Require [driver](observed921.py) exit zero, exact labels and absolute
soft error below 0.00001 on both native paths.
