# 937 · Eight samples of misalignment erase every preference

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/0d82ecd649daf2d2479dfec5040b09ef370ef723/SINDRI_STATUS.md)

**Reject fixed timing.** At 48 kHz an error of eight samples
(167 microseconds) ties both words on every [936](rank936-results.md)
cut, including the intact controls. Neither direction favors a wrong
word. A tie gives no evidence for choosing either payload.

| Template lag in samples | Correct | Tie | Wrong | Smallest rival cost minus correct cost |
|---:|---:|---:|---:|---:|
| −8 | 0 | 12 | 0 | 0 |
| −4 | 12 | 0 | 0 | 1560952853 |
| −1 | 12 | 0 | 0 | 10037047784 |
| 0 | 12 | 0 | 0 | 10967594638 |
| +1 | 12 | 0 | 0 | 9144811364 |
| +4 | 12 | 0 | 0 | 2250327382 |
| +8 | 0 | 12 | 0 | 0 |

Positive lag compares y[t] with x[t−lag]. Drop eight samples at both
ends of y for every test. Fit each nonnegative scalar independently.
The explained energy is max(0, dot(x,y)) squared divided by dot(x,x).
When both correlations are negative, both fits return zero gain.
Check this mechanism directly before attributing all ties to it.
The zero-lag margins reproduce 936. Twelve correlated cuts from
five seeds, no new decode or change in delivered bytes. Next measure
lag from the common preamble and test whether phase drift still
defeats a single delay estimate.

## Reproduction

Use the [936 inputs and environment](rank936-results.md#reproduction).
Run from modem root with Python 3.12.16 and NumPy 2.3.5.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/shift937.py "$D" "$FRESH" "$CACHE" "$SHORT" "$PAIRS"
```

Require [driver](shift937.py) exit zero, exact counts and rounded
minima within one squared PCM unit. No timing search.
