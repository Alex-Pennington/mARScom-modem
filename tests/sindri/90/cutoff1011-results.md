# 1011 · Both intact cutoffs contain exactly five paths through the tie

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/4f07a68d112804c0ee1b1eb0e813fe0b641f8802/SINDRI_STATUS.md)

**Preliminary.** The two unresolved intact controls in
[1010](replay1010-results.md) each have a unique correct first
word, a cheaper second alternative than the cutoff, and three
paths at the third cost. Five places would include each entire
tie group. Neither noisy input has a tie across the cutoff.
This cannot repair the omitted noisy truth.

| Input | Third cost above minimum | Strictly ahead | At third cost | Total through cutoff | Truth present |
|---|---:|---:|---:|---:|---|
| 10030101 intact | 762 | 2 | 3 | 5 | yes |
| 10030101 noise | 36 | 2 | 1 | 3 | no |
| 10030102 intact | 762 | 2 | 3 | 5 | yes |
| 10030102 noise | 18 | 2 | 1 | 3 | yes |

## Reproduction

Use the [1003 cache](fresh1003-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/cutoff1011.py "$FRESH"
```

[Driver](cutoff1011.py) counts unrestricted paths through the
third cost with exact suffix bounds and checks all costs through
the cutoff against the independent eight-best pass. Require the
table. No control delivery is inferred from list membership.
The frozen three-word test remains rejected.
