# 914 · Only the first half reproduces the accepted playback loss

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/e70081bab427664c92045ecf0f64ab56210604de/SINDRI_BACKLOG.md)

**Narrow to sums 0–89 of zero-based block 7.** With the long window,
original gain and first cap fixed, limit the repeat sums in each
half separately. Only one half reproduces the [stock window
loss](play903-results.md). Each run returns success, EOM and 240 bytes.
All reported fields and all 4680 original soft values match between
interventions on each input. The counts sum to [912](block912-results.md).

| Input | Interval | Bound | Changed | Wrong bits MSB first |
|---|---|---:|---:|---|
| Noise | 0–89 | 96 | 33 | 658, 660 |
| Noise | 90–179 | 96 | 38 | None |
| Intact | 0–89 | 89 | 90 | None |
| Intact | 90–179 | 89 | 90 | None |

One selected synthetic seed 8080114. These are interventions, not
new losses in production. No proposed change to the decoder.
Next compare the two re-encoded paths at every differing coded
position, then replay only the predicted contributors and their
complement through the pinned decoder.

## Reproduction

Use [903 setup](play903-results.md#reproduction) through the build.
From modem root run the [driver](half914.py).

```sh
CACHE=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/half914.py "$D" "$CACHE"
```

Require exit zero and the exact table. The optional empty directory
outside the repository retains two temporary inputs for replay.
Each contains 240 truth bytes then 26 × 180 signed bytes before
extra limiting. Keep these files out of Git.
