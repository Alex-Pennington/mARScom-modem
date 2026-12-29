# 1035 · The full stock sum prefers one incorrect rival

December 29 · Sindri · P0 I22-P · preliminary Playback diagnostic.
[1034 question](held1034-results.md#next-diagnostic-1035). Compare each
distinct half-feedback path to the full half path on the same four
repeats. Positive cost differences favor the full path. Clip the summed
metric to ±127 per coded position only for the last column. Score the
paths before grading against the fixture.

| 9680101 rival | Metrics | Repeat 0 | 1 | 2 | 3 | Sum | Clipped |
|---|---|---:|---:|---:|---:|---:|---:|
| Omit 0 | stock | 560 | 178 | −454 | −560 | −276 | −234 |
| Omit 0 | half | 518 | 300 | −142 | −188 | 488 | 488 |
| Omit 1 | stock | 604 | 1912 | −130 | 274 | 2660 | 2188 |
| Omit 1 | half | 696 | 1598 | 264 | 590 | 3148 | 2990 |

Omitting 0 and 1 gives distinct nine-error rivals with four shared
errors. Omitting 2 or 3 gives the exact full path. Omitted repeats 0
and 1 individually prefer the full path against both rivals. Together
stock repeats 2 and 3 overturn that preference against the first rival,
even after clipping the sum. Half metrics give a unique exact winner
within this set. On control 9680102 all five paths coincide and are
exact. Reject unambiguous support across metrics. Overlapping inputs
and a restricted path set cannot certify delivery integrity.

After [1033](specificity1033-results.md) run
`OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/rival1035.py "$D/obs1033"`.
[Driver](rival1035.py) checks sums against joint scoring. Require
exact table, error counts and path identities. No new decoding panel.

## Next diagnostic 1036

For the omit-0 rival, hold paths fixed. Substitute one half repeat
at a time into stock and reverse each substitution from full half.
Test if any single repeat is both necessary and sufficient for the
positive gap with and without clipping. Also remove each differing
coded position singly to test sign stability. Keep omit-1 and 9680102
as controls. No selector or threshold tuning.
