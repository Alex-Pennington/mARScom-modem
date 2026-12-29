# 986 · Joint fitting still changes five correct bits to wrong

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/c82a9437608659b72fc534fbe65caa33057746d2/SINDRI_STATUS.md)

**Reject.** Hold the exterior at the stock emission. For each
pair minimize over six preceding and six following bits and include
six further unchanged bits to rejoin the original encoder state.
Five of eleven central pairs are correct, compared with four
under [985](soft985-results.md). Six errors are corrected but
five previously correct bits become wrong. Only the central two
bits are scored. No overlapping neighborhood edits are combined.

| Input | First bits | Truth XOR | Minimizing XOR |
|---|---|---|---|
| Clock | 659,662,665,673 | 1,0,1,0 | 2,1,3,0 |
| Joint | 643 | 2 | 2 |
| Zero | 661,668,673 | 3,0,1 | 1,2,2 |
| Positive | 636,665,668 | 1,3,0 | 1,3,0 |

All optima are unique even including the nuisance bits. A low
metric for an estimated context does not substitute for the actual
context. Check whether exterior state errors account for the failure.

## Reproduction

Use [984 setup](parity984-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/fit986.py "$FIXED" "$PAIRS" "$CLOCK" "$FACTORS" "$HELD"
```

[Driver](fit986.py) enumerates 16,384 XOR patterns per interval
using independent shift numbering. It checks all 44 conditional
minima with a constrained trellis and requires a single return
state. Require the table and one best word per interval.
These inputs are selected diagnostics, no new receiver trial.
