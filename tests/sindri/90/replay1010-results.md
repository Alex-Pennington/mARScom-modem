# 1010 · An absent truth and two unresolved cutoffs defeat three-word scoring

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/b49ff3f135ae799794c2303d3449a1c059d42a6b/SINDRI_STATUS.md)

**Preliminary. Keep the [967 rule](three967-results.md) rejected.**
On the two noisy 150S inputs one selected word is correct and
one is still wrong. Both intact inputs have exact native first
words but ties across the third-place cutoff. Per the frozen rule
both count as failures. No fallback was credited.

| Input | Stock rolling errors | Errors by native rank | Chosen rank | Residual margin | Timing error, samples |
|---|---:|---|---|---:|---:|
| 10030101 intact | 0 | 0, 1, 1 | unresolved | — | — |
| 10030101 noise | 25 | 25, 24, 22 | 2 | 5027640450 | 0.000724 |
| 10030102 intact | 0 | 0, 1, 2 | unresolved | — | — |
| 10030102 noise | 14 | 26, 8, 0 | 3 | 22299219140 | 0.000721 |

On the first noisy recording [truth was unavailable](native1009-results.md).
Even among wrong options the waveform minimum has two more bit
errors than the least damaged alternative. On the second, the
third word repairs all 14 rolling errors. Among resolved scores
there is one wrong-to-exact, one persistent wrong and no stock
exact cases. Across all four inputs only one exact selection is
established versus two stock exacts. This is a post hoc replay
of the prior fixed rule using matched synthetic inputs and known
length. No receiver, release, ARM or breakthrough claim.

## Reproduction

Use [1003 setup](fresh1003-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/replay1010.py "$D" "$FRESH"
```

[Driver](replay1010.py) verifies all four PCM hashes and applies
the original selection function unchanged. Require the table with
margin tolerance one and timing tolerance 0.000002 sample. Next
measure how many competitors actually share each cutoff before
considering tie handling. Do not override the veto.
