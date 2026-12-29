# 1008 · Waveform scoring selects truth when the 32-word terminal set includes it

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/a0c6822dea1131e07409b9ffc5c7aa1df0ef87e2/SINDRI_STATUS.md)

**Preliminary diagnosis only.** At 10030102 the correct payload
ranks first on both the intact and noisy input using the 32
[answer-derived alternatives](masks1007-results.md). The lists
contain the same 32 distinct payloads in different orders.
The score uses timing fitted to the stock rolling word and one
nonnegative gain per template. No knowledge of the correct index
enters scoring. List construction still depends on known answers.

| Input | Winning subset as integer | Errors | Runner-up minus minimum |
|---|---:|---:|---:|
| Intact | 0 | 0 | 344198815583 |
| Noise | 4 | 0 | 36481261148 |

Subset 4 selects mask index 2 only. The noisy terminal start has
26 errors. The rolling start has 14 and its separate list contains
no exact option. This controlled comparison cannot establish a
receiver improvement. Stock still delivers wrong bytes on the
noisy case. No candidate or new validation submission.

## Reproduction

Use the [1006 setup](context1006-results.md#reproduction) and the
same pinned source, cache and witness log.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/rank1008.py "$D" "$FRESH" "$LOG"
```

[Driver](rank1008.py) verifies PCM hashes, deduplicates templates
and reports rank after sorting. Require both unique winners and
the tabulated residual gaps within one unit. Next check whether a
32-word list based solely on the native costs could include truth.
