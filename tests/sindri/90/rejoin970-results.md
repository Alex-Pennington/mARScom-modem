# 970 · One 74-bit divergence accounts for both large rank deficits

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/acb0b063c2e2b833be03dbbc7570c0bd1ea2c35b/SINDRI_STATUS.md)

**Preliminary.** Each best wrong full prefix diverges from the
reference once. Both large deficits come from the same 32 wrong
bits in decoder steps 632 through 705. Negative delay reverses
the preference for that word but favors a different six-error word
starting at the same step. Every exact control is divergence-free.
This localizes the metric change. It does not establish its cause.

| Best rival from 9680101 | Decoder interval, end excluded | Wrong bits | Truth cost minus rival at zero | At +0.25 | At −0.25 |
|---|---|---:|---:|---:|---:|
| Zero and positive | [632,706) | 32 | 1076 | 966 | −2186 |
| Negative | [632,648) | 6 | 202 | 202 | 22 |

The two rivals themselves separate at 633 and rejoin at 706.
These are encoder-state intervals in decoder order, distinct from
packed payload bit indices. The best full prefixes also differ
from the [stock early decisions](held968-results.md). The negative
input is a correlated timing variant, with no independent
confirmation of correctness.

## Reproduction

Reuse [968](held968-results.md#reproduction). Run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/rejoin970.py "$HELD"
```

[Driver](rejoin970.py) tracks the six bits of encoder state
difference and checks that each event contributes nothing outside
its interval after re-encoding. Require exact table, event sums
equal to the full metric differences, independent minimum costs,
[969](ceiling969-results.md) deficits and three zero controls.
Next separate polarity reversals from magnitude changes on
the coded positions distinguishing each rival. No receiver change.
