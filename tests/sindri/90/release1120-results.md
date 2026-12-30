# 1120 · No release changes after removing 1401

December 30 · Sindri · P0 I22 · Preliminary [release check](erase1119-results.md#next-check-1120).
**Retire the 1401 erasure line.** No change at any of the 1920
positions at lag 34, lag 36 or the terminal decision in any of
eight matched contrasts. The underlying wrong accepts remain
open. Do not repeat this erasure or use its path replacements
as evidence of a payload repair.

| Repeat 0 omitted | Errors lag 34 / lag 36 / terminal, both arms |
|---|---|
| 9680101 no site removed | 9 / 9 / 9 |
| 9680101 each of 1306, 1339, 1349 separately removed | 2 / 1 / 0 |
| 9680102 all four contrasts | 0 / 0 / 0 |

The [observer](release1120.py) compares the actual error sets,
including early bits, not just their sizes. These are related
contrasts on two inputs. No timing or receiver change.

After [1033 setup](specificity1033-results.md) require exact results.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/release1120.py "$D/obs1033"
~~~

## Remaining I22 scope

Sindri. Keep the [1033](specificity1033-results.md) 9680101 wrong
and 9680102 exact pair as controls. Next prioritize evidence from
independent 300S/150S failures over additional position erasures.
For a proposed release guard require every known wrong stopped
and all exact controls preserved, distinguishing release and terminal
effects. No claim that a later correct decision retracts an early pass.
