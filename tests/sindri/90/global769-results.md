# 769 · Both blocks improve the fresh one-bit comparison

December 28 · Sindri · P0 I23-T · Preliminary Linux x86_64 · [Frozen test](https://github.com/Alex-Pennington/mARScom-modem/blob/b9225acc77e649aed6789be370d58dc8fbb36360/SINDRI_BACKLOG.md)

**Advance to ARM64 validation only.** On the disjoint group, the
comparison recovered two of four clean wrong payloads with no loss.
Both gains are on 7690101, bit 1760, aligned and delayed. Advance
and echo each retained one error. In both, the unique weakest bit
707 was correct. The single alternate cannot repair a different bit.
One seed gained out of four, with four correlated conditions per seed.
This provides little precision (two-sided exact paired sign test at
seed level p=1). No receiver event changed. No interoperability,
production regression or general safety conclusion.

| Seeds | Stock exact | Proposed exact | Gains / losses | New wrong bits | Residual clean wrong |
|---|---:|---:|---:|---:|---:|
| 7610104 | 1/4 | 4/4 | 3 / 0 | 0 | 0 |
| 7660101–104 | 12/16 | 16/16 | 4 / 0 | 0 | 0 |
| Fresh 7690101–104 | 12/16 | 14/16 | 2 / 0 | 0 | 2 |

All 36 had one clean 1920-bit EOM and a unique global minimum.
File and stream observations matched. The 20 prior inputs matched
the cache. All three [767](taps767-results.md) corrections survived.
Use only the selected variant's first 1920 likelihoods. Keep ties.
Re-render the original and the unique weakest bit flipped. Choose
the alternate only for strictly lower held-out squared residual
with the same 49-tap least squares fit on unchanged windows.

## Reproduction

Use [766](stress766-results.md#reproduction) and its prerequisites,
Linux x86_64, GCC 14.2, Python 3.12 and NumPy 2.3.5. Baseline
[8441166](https://github.com/Alex-Pennington/mARScom-modem/tree/8441166b4dd64f29d19ceba52734959649945981/third_party/m110b-appc).
Keep the cache and logs in private scratch.

```sh
export OPENBLAS_NUM_THREADS=1
p=tests/sindri/90/global769.py
python3 -B "$p" . "$job" "$d/cache766" > "$d/global769"
python3 -B "$p" check "$d/global769"
```

The [driver](global769.py) reuses the [observer](rank768.py),
[channel](stress766.py) and [score](taps767.py). Require the table
and zero displaced gains. Tally after seed group is inputs, clean,
unique, stock exact, selected exact, gains, losses, added errors,
removed errors, wrong minima and displaced corrections.

## ARM64 validation freeze

One separate smoke, nine bridge seeds above, 24 independent seeds
7700101–7700124, four conditions per seed and one clean short
control per task. Each task compares native file and stream with
the observer. No release on ties, missing or inconsistent evidence.
Require all bridge paired outcomes, all short controls exact, no
added wrong bits, newly wrong payloads or exact losses, a fresh
exact gain and complete coverage. Count residual wrongs separately.
Flag disagreements and missing receipts. Keep linked conditions
together for uncertainty. No pooling of smoke or bridge with fresh.
The protected 49 and full integrity and interoperability checks
remain separate gates before any integration.
