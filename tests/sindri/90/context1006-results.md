# 1006 · All eight waveform-preferred edits add errors in stock context

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/f10d3f68ac9816e471c61c97d0e5ecb23e816308/SINDRI_STATUS.md)

**Preliminary. Reject direct edits.** The 25 distinct rival masks
from [1005](common1005-results.md) all increase waveform residual
when applied to the correct payload of the corresponding noisy seed.
On the actual rolling payload eight edits reduce residual. Every one
damages previously correct bits. Seven also fail to reduce total
errors. No intact control favors a change.

| Seed and input | Masks | Preferred on truth | Preferred on rolling | Errors before → lowest residual | Fixed / damaged |
|---|---:|---:|---:|---:|---:|
| 10030101 intact | 20 | 0 | 0 | 0 → 0 | 0 / 0 |
| 10030101 noise | 20 | 0 | 7 | 25 → 38 | 8 / 21 |
| 10030102 intact | 5 | 0 | 0 | 0 → 0 | 0 / 0 |
| 10030102 noise | 5 | 0 | 1 | 14 → 16 | 12 / 14 |

The best edits reduce residual by 23488154193 and 985605973
respectively. A large waveform margin in a wrong neighborhood
does not guarantee better bytes. The masks use answer-derived
paths, the same two seeds and one simulator. No receiver decisions
changed. Keep the wrong EOM cases open.

## Reproduction

Use the [1005 inputs](common1005-results.md#reproduction), including
the [1003 scratch cache](fresh1003-results.md#reproduction). Reuse
the witness log if saved.

```sh
export OPENBLAS_NUM_THREADS=1
P=tests/sindri/90
LOG=$(mktemp)
python3 -B "$P/common1005.py" "$HELD" "$REPEATS" "$FRESH" > "$LOG"
python3 -B "$P/context1006.py" "$D" "$FRESH" "$LOG"
```

[Driver](context1006.py) deduplicates masks per seed, regenerates
the four pinned PCM inputs, fixes timing from the stock template
and fits one nonnegative gain per full template. Require the table
and residual changes within one unit with the tested solver.
Next ask whether any combination can even express each correction.
