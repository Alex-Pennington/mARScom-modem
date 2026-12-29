# 969 · Over a million prefixes outrank truth on each missing input

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/74cab26c3fc79589f74c5cba4949c9e550754ff6/SINDRI_STATUS.md)

**Reject top 16 on the held-out inputs.** Both missing correct
words in [968](held968-results.md) have over a million strictly
cheaper paths. Including all ties would require 1,679,402 and
1,410,414 entries respectively. Negative delay on the same seed
puts truth second. The three exact controls retain unique first
place. An ordering change within a small fixed list cannot resolve
these two omissions.

| Seed | Delay in samples | Strictly cheaper | Equal including truth | Truth minus best | Top 16 covers ties |
|---|---:|---:|---:|---:|---|
| 9680101 | 0 | 1645672 | 33730 | 1076 | no |
| 9680101 | +0.25 | 1381862 | 28552 | 966 | no |
| 9680101 | −0.25 | 1 | 1 | 22 | yes |
| 9680102 | all three | 0 | 1 | 0 | yes |

These are per-input counts over unrestricted 1920-bit prefixes
under the observed soft metrics. They do not establish the
probability of any word or provide an online timing choice.
No payload release or new channel trial.

## Reproduction

Reuse the [968 scratch directory](held968-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/ceiling969.py "$HELD"
```

[Check](ceiling969.py) verifies payload references and prior error
counts, then calls the [966](rank966-results.md) histogram and
independent eight-best cost check. Require exact integer table.
Next separate path divergence and remergence intervals, checking
whether one local event or several explain the metric deficit.
