# 603h · Blind adjacent finger · December 29

Sindri · P0 I01 / R04. Passed the [frozen preliminary screen](https://github.com/Alex-Pennington/mARScom-modem/blob/2b33e5b6b38c84699af039ccdba7703db857b7ee/tests/wid0_integrity/width603g-results.md#frozen-next-screen-603h).
Advance only to ARM64 validation. No production changes.

Use Linux x86_64, GCC 14.2, Python 3.12 and NumPy 2.3.5 at the commit
containing this report. From a clean checkout run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/wid0_integrity/adjacent603h.py
```

[Driver and insertion](adjacent603h.py) · [paired build](width603g.py) · [generator](ramp603b.py).
The screen reused the unchanged 603b transmitter. The command builds it
in scratch. Both receivers use width 24 and factor 2. Only the candidate
adds the unique positive best adjacent finger by leave-one-out prediction
for 40-symbol nonweak words below 0.32 with no alternate win. No seed,
direction, payload or truth enters that decision. Identical input per pair.

| Group | Pairs | Stock exact / wrong / miss | Candidate | Gains / losses / new wrong |
|---|---:|---:|---:|---:|
| Selected | 6 | 1 / 4 / 1 | 3 / 2 / 1 | 2 / 0 / 0 |
| Fresh signal | 12 | 5 / 3 / 4 | 6 / 2 / 4 | 1 / 0 / 0 |
| Fresh noise | 4 | 0 / 0 / 4 | 0 / 0 / 4 | 0 / 0 / 0 |

Negative 29120102 and 29120104 each went from 15 bad bits to exact.
29120103 negative stayed stopped. Positive 103 and negative 107 remain
wrong by 5 and 28 bits. Positive 107 stays exact. Across 29120111–114
only negative 113 changed, from 22 errors to exact. Both signs of 114
remain wrong by 19 and 16 bits. No changed wrong bytes. Receiver CPU
sums 28.423 / 28.330 s and peak RSS 5064 / 5056 KiB across all 22 pairs
are descriptive. One discordant fresh pair gives two-sided sign p = 1.
Arms share seeds. No statistical or cross-platform claim.

## Frozen ARM64 check

Separate clean smoke 29120200, the 22 reproduction pairs and 16 independent
seeds 29120201–216 with unshifted, positive, negative and noise arms.
Require valid complete paired receipts, exact smoke, reproduce selected
repairs and the fresh repair, unchanged weak stop and at least one independent
exact gain. Flag any platform divergence. Reject on any exact loss, new
wrong, changed wrong bytes or noise delivery. No independent gain is
inconclusive. Report by seed and arm, with paired uncertainty and task costs.
Residual wrong accepts remain open even if the screen passes. Diagnose
negative 107 and both 114 signs separately before considering a wider study.
