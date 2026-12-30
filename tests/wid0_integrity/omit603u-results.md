# 603u · One Walsh symbol cannot account for the missing path

December 29 · Sindri · P0 I20 · Preliminary [test](cut603t-results.md#next-check-603u).
Reject single-symbol omission for direct inclusion of 4907378.
At the original boundary count higher scoring paths among all
2^34 paths closing in the transmitted state. Add one for rank.
The three columns are first pass, refined pass and equal blend.
Each cell shows **baseline rank / number of single-symbol omissions
that admit the correct path**, out of 40. These are dependent
perturbations of each observation.

| Seed | First | Refined | Blend |
|---|---:|---:|---:|
| 4907378 | 13915 / 0 | 16588 / 0 | 1467 / 0 |
| 4900245 | 178 / 0 | 117 / 0 | 18 / 20 |
| 4907717 | 2277 / 0 | 3 / 40 | 10 / 37 |
| 4903381 | 79894 / 0 | 18 / 15 | 31 / 6 |

Pair the two coded observations by their transmitted Walsh symbol
using the native increment 11. Zero both after normalization and keep
width 24. Check exact baseline rank against the native top 24 and
the independent [603f](state603f-results.md) count, including its
short exhaustive tests. The best score agreed within 1e−11 times
the absolute input sum and truth was unique within that tolerance.
All four normalized receivers stayed unchanged.

On 4903381 the blend admitted the correct word by omitting symbol
11, 17, 18, 27, 37 or 38. Even when present, this word loses on
[waveform fit](truth603q-results.md). No direct inclusion on
4907378 even with hindsight. This does not test two-symbol erasure,
retraining or local expansion. No blind correction or new delivery.

## Reproduction and next check

Use [603t scratch](cut603t-results.md) with NumPy 2.3.5 and the
[diagnostic](omit603u.py) in a new directory. Require exact table.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/omit603u.py" "$PWD/wid0-exports" omit603u
```

Next bound distributed error on the 4907378 blend. For every
stronger same-state rival, sum the two largest favorable contributions
to its advantage by transmitted symbol. If 24 rivals still outrank
truth even after their individually best two removals, rule out all
two-symbol omissions at once. Otherwise test whether one common
pair can remove enough rivals. Preserve direct-list and delivery
claims separately. Playback 1045 proceeds independently of this bound.
