# 979 · Neither substitution recovers a payload on disjoint controls

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/5044c450fe0b60b0b87969cbdff878b7722eeaef/SINDRI_STATUS.md)

**Reject both directions.** The [978](force978-results.md)
trigger requires two unique winners, both different from the
emitted pair. Choosing the earlier toggles the second bit only.
Choosing the later toggles the first only. Score each separately.

| 968 or 924 input | Original errors | Trigger positions | Earlier errors / fixed / new | Later errors / fixed / new |
|---|---:|---|---|---|
| 9240101 delay | 2 | none | 2 / 0 / 0 | 2 / 0 / 0 |
| 9240101 clock | 13 | 659,662,665,673 | 13 / 2 / 2 | 17 / 0 / 4 |
| 9240101 joint | 13 | 643 | 14 / 0 / 1 | 12 / 1 / 0 |
| 9680101 zero | 29 | 661,668,673 | 28 / 2 / 1 | 30 / 1 / 2 |
| 9680101 positive | 30 | 636,665,668 | 29 / 2 / 1 | 31 / 1 / 2 |
| 9680101 negative | 8 | none | 8 / 0 / 0 | 8 / 0 / 0 |

All four 934 and three 9680102 exact controls stay untouched.
Both choices miss all six wrong payloads. Across 11 triggers
earlier fixes six bits and adds five errors. Later fixes three
and adds eight. Five source seeds disjoint from 957, correlated
timings, no receiver change.

## Reproduction

Reuse [934](coverage934-results.md#reproduction),
[940](native940-results.md#reproduction),
[942](factor942-results.md#reproduction) and
[968](held968-results.md#reproduction). Run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/split979.py "$D" "$PAIRS" "$CLOCK" "$FACTORS" "$HELD"
```

[Driver](split979.py) selects without truth and verifies all
triggering pair costs and native replay. Require exact table and
seven untouched controls. Next check whether a forced choice
damages already-correct pairs.
