# 991 · Removing saturation leaves every best payload unchanged

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/04d601d3e9ae743f02dcc1ae65ff5ef45a48057d/SINDRI_STATUS.md)

**Preliminary.** Reject uncapped four-copy sums. Despite the two
pairwise reversals in [990](repeat990-results.md), each unrestricted
best path still gives the same payload. Rolling traceback repairs
11 bit decisions and damages 13 on the three target timings.
No paired exact gains or losses, three persistent wrong payloads,
three retained exact controls. These are two seeds with correlated
timings in 150S Playback. No new receiver or EOM test.

| Seed and delay | Rolling errors stock → wide | Fixed / damaged | Full errors both | Truth cost above best stock → wide | Runner-up gap stock → wide |
|---|---:|---:|---:|---:|---:|
| 9680101 zero | 29 → 33 | 3 / 7 | 32 | 1076 → 1172 | 56 → 56 |
| positive | 30 → 32 | 4 / 6 | 32 | 966 → 1062 | 2 → 50 |
| negative | 8 → 4 | 4 / 0 | 6 | 22 → 12 | 22 → 12 |
| 9680102 zero | 0 → 0 | 0 / 0 | 0 | 0 → 0 | 314 → 314 |
| positive | 0 → 0 | 0 / 0 | 0 | 0 → 0 | 332 → 332 |
| negative | 0 → 0 | 0 / 0 | 0 | 0 → 0 | 246 → 246 |

## Reproduction

Reuse the [990 traces](repeat990-results.md#reproduction).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/wide991.py "$D" "$HELD" "$REPEATS"
```

[Driver](wide991.py) checks native rolling baseline, exact controls,
clipped sums and an independent reverse-numbered 8-best trellis
over all 1920 payload bits with free end state. Wide replay uses
Python integers throughout. Require the table and empty full-path
change lists. Costs depend on weight scale. Compare ranks within
each decoder. Next isolate the contribution of each copy to B.
