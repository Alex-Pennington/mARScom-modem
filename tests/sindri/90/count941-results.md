# 941 · Correct payloads fall below 97 and 23 cheaper paths

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/edc80b81adea7873f0dd12e60e55735a7db40462/SINDRI_STATUS.md)

**Reject eight paths.** On [940](native940-results.md) neither
accepted wrong payload can be recovered even by perfect scoring of
the eight cheapest prefixes. All four exact controls have a unique
correct minimum. A larger list alone offers no integrity guarantee.

| Signal | Strictly cheaper | Equal including truth | Truth ranks | Best minus truth | Eighth minus truth |
|---|---:|---:|---:|---:|---:|
| 9240101 noise | 97 | 4 | 98–101 | −450 | −238 |
| 9400101 noise | 23 | 3 | 24–26 | −330 | −102 |
| 9400102 noise | 0 | 1 | 1 | 0 | 362 |
| Each intact | 0 | 1 | 1 | 0 | 1016 |

Start at state zero. Use exactly 3840 combined values and no marker
or flush constraint. Generalize [805](list805.py) to keep all
possible terminal states. Count histories by cost and state, dropping
a history only if its cost plus its cheapest possible suffix exceeds
the reference cost. Separately compute the first eight costs using
reversed state numbering and explicit parity taps. Compare all
first-eight costs at or below reference. Exhaustive enumeration of
three 1024-path fixtures checks both methods including an all-way tie.

No additional native trials. The [unshifted 9240101 rank](list935-results.md)
was two. Separate sample delay from clock slope on these same inputs
before attributing the change. This is a diagnostic on selected seeds,
not a proposed list size.

## Reproduction

Use the [940 captures](native940-results.md#reproduction).
Python 3.12.16 and NumPy 2.3.5 from modem root.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/count941.py "$CLOCK"
```

Require [driver](count941.py) exit zero and exact integer table.
