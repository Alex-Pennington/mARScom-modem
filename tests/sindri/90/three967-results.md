# 967 · Matched PCM selects the third word on both agreed errors

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/79beef9ff2be04c219bd75b2ff6509fbddd9c854/SINDRI_STATUS.md)

**Preliminary in-sample diagnosis.** On both wrong timings of
9450102 the three full paths contain 13, one and zero errors.
The [958 score](sample958-results.md) selects the third on each.
Each of the five distinct exact controls keeps its first word.
The list size was chosen on these cases. They represent three
seeds with correlated timing variants. No receiver or release test.

| Seed | Index | Errors by rank | Selected rank | PCM margin |
|---|---:|---|---:|---:|
| 9400101 | 0 | 0,1,1 | 1 | 16191371393 |
| 9400101 | 2 | 0,1,6 | 1 | 13881609502 |
| 9450101 | 0 | 0,8,4 | 1 | 9790554514 |
| 9450101 | 1 | 0,8,5 | 1 | 12566364588 |
| 9450101 | 2 | 0,5,4 | 1 | 9857503946 |
| 9450102 | 0 | 13,1,0 | 3 | 16392937011 |
| 9450102 | 1 | 13,1,0 | 3 | 16317023855 |

## Reproduction

Use [958 setup](sample958-results.md#reproduction). Run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/three967.py "$D" "$QUARTER"
```

[Driver](three967.py) keeps three paths per state and checks
costs independently. It uses truth to generate and grade fixtures
only. The known delay measures timing error after scoring.
Require exact ranks and counts, margins within one unit, maximum
endpoint error 0.001932 sample within 0.000002. Treat cutoff ties,
unavailable windows and unresolved scores as failures. Assumes
matched transmitter, known 240 bytes, no multipath and buffered
input. Test on disjoint seeds before any wider claim.
