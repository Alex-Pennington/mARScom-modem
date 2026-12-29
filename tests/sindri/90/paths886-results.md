# 886 · The clean wrong survives both timing shifts and echo

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/3c803a8b3ed92e8ce9ad609b0e599ed9ee4df6f9/SINDRI_STATUS.md)

**Reject timing diversity as confirmation of bit 1252.** At sigma
855 all four paths including [aligned](cross885-results.md) agree
on the same wrong bit before and after the frozen comparison.
At 810 the delayed case is exact even before comparison, and echo
remains wrong. Every returned EOM was clean. File and streaming
matched. These are correlated offline variants of one payload and
noise realization, outside the frozen ARM64 panel.

| 7700114 | First block dB | Rank of 1252 | Tested | Wrong bits before / after |
|---|---:|---:|---:|---|
| 855 advance | 25.42 | 3 | 1177 | 1 / 1 |
| 855 delay | 25.38 | 2 | 1177 | 1 / 1 |
| 855 echo | 25.34 | 4 | 1254 | 1 / 1 |
| 810 advance | 25.87 | 1 | 1252 | 1 / 0 |
| 810 delay | 25.93 | 1 | 1252 | 0 / 0 |
| 810 echo | 25.79 | 2 | 1254 | 1 / 1 |

On disjoint 8860101 all six conditions and the intact control
were exact before and after. No loss observed. Prior vetoes stand.

## Reproduction

Use [877 setup](rank877-results.md#reproduction) with NumPy 2.3.5.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/paths886.py "$B"
```

The [driver](paths886.py) changes only the broad standard deviation
in the pinned channel function and checks the aligned samples against
885. Require the table within 0.01 dB and exact controls. Next remove
a short segment of disturbance at the known location, compare equal
length off-target removals and test the converse isolated disturbance.
This requires transmitter truth and cannot serve as a receiver rule.
