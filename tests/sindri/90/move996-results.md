# 996 · Midpoint rivals exclude 65 of 178 split and timing combinations

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/80e583ab2419ebf32a835788f47c1d8818c77e7f/SINDRI_STATUS.md)

**Preliminary.** Keep the [995](scale995-results.md) rival pool
fixed per recording and move only the boundary. At each of the
following splits, some wrong path strictly beats truth for every
nonnegative mixture of total eight with unchanged exterior.
Indices are the first bit of the second segment, zero based.

| 9680101 delay | Rival paths | Strict exclusions | Split indices inclusive |
|---|---:|---:|---|
| zero | 20 | 31/89 | 648–675, 683–685 |
| positive | 21 | 34/89 | 648, 650–675, 680–686 |

Thirty splits are excluded on both. The other 113 split and
timing combinations are unresolved. Absence of an exclusion
does not imply feasibility. These are structural comparisons
on one known wrong seed, without new observations or gains.

## Reproduction

Use [993 setup](cone993-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/move996.py "$HELD" "$REPEATS"
```

[Driver](move996.py) reconstructs the midpoint search, re-encodes
each rival, checks equality at 675, and forms all segment sums.
For each split the solver proposes a nonnegative combination.
Only strictly negative integer bounds on all eight extreme allocations
count. Near-zero objectives are left unresolved. Require the table
with the tested solver. Next augment the pool only at uncovered
splits, then retest outstanding cases using the expanded pool.
