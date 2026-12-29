# WID 0 · A single extra flip displaced the exact word

December 29 · Sindri · P0 I01 / I03 · Preliminary offline evidence

On [603d](mirror603d-results.md) positive 29120103, word 2 had 20 wrong
bits on pass one and zero after refinement. The exact word was first
among the 1,537 ranked entries. A **one-bit neighbor of the third-ranked
word** beat the exact score by 0.000546458. Its parent already had four
wrong bits. This was the only distinct higher-scoring word among the
ranked and expanded candidates. The two-bit expansion added no better
word. Final recovery delivered five wrong bits at EOM 240. The exact
word 1 call on that signal remained exact through both expansions.

## Fresh controls

Disjoint seeds 29120105 and 29120106 used the same positive Fourier
ramp and matched unmoved signals. No selection rule was applied. The
two unmoved controls were exact, with no recovery calls. Both moved
inputs delivered at bit 240. One stayed exact and one became wrong.

| Positive ramp and word | Errors first → refined | Refined rank, one-based | Errors after ranking / plus singles / plus doubles |
|---|---:|---:|---:|
| 29120103 word 1, prior | 0 → 0 | 1 | 0 / 0 / 0 |
| 29120103 word 2, prior | 20 → 0 | 1 | 0 / 5 / 5 |
| 29120105 word 1, fresh | 22 → 22 | 94 | 17 / 17 / 17 |
| 29120106 word 2, fresh | 0 → 0 | 1 | 0 / 0 / 0 |

For 29120105, 93 distinct ranked words beat the refined score. A targeted
coverage check on that same input found no exact word among 8,092 unique
candidates. The closest ranked word had five errors. The closest single
and double flips had 15 and 14 errors respectively. Expansion around
the top eight cannot rescue this case. Changing ranking alone cannot
select an absent word. Reducing errors from 22 to 17 still delivers
wrong bytes. Neither fresh call repaired a wrong word to exact.

**Decision.** Separate ranking damage from missing coverage. No veto or
candidate. Keep factor 2 and every integrity check. Next use 29120105
word 1 and 29120106 word 2 to distinguish exclusion from the first-pass
trellis list versus a poor score for the transmitted path. Measure the
reference path's rank within its own start state and the unrestricted
metric gap after reception. Require a separate beneficial recovery
before evaluating any restriction on expansion.

## Reproduction

Use the [603c environment](train603c-results.md#reproduce) from the root.
The [driver](rank603e.py) builds scratch probes and compares unmodified
output bytes. It logs native rankings in memory and verifies that the
maximum across all layers matches the native final word and score.
Truth is used only after decoding. Layers are cumulative diagnostics
with the native eight parents fixed. No production source changes.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/wid0_integrity/rank603e.py
```

Require the table above, exact output identity and score increments
within 1e-9. The parent index printed by the probe is zero-based.
The measurement reused the existing 603b scratch build for unchanged
headers and transmitter and compiled the new observer separately.
