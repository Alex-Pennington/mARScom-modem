# 604dc · Two-step search damages the disjoint wrong control

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

**Reject the two-step search as an unconditional replacement.** Both
exact words in the disjoint signal survive, but its wrong word worsens
from 16 errors to 20 native and 21 flat. The prior changed wrong on
29126415/4 also persists. These are shadow results only. No production
change, new wrong delivery or independent ARM result.

[Plan](prune604db-results.md#next-check-604dc) ·
[replay](challenge604dc.py) · [tests](test_challenge604dc.py).
Keep all 64 additions, start from the best 32 and expand eight
distinct improving children at the next step as in 604db. Each replay
matches waveform digest and both normalized records against 604ab.
Previously computed scores are reused only for visited words. The
reference never enters selection. Original winners are reconstructed
from native visits, excluding the diagnostic suffix. For 30126424
use the same two list sources, native exclusions and ordered search.
Both arms share each input. Counts are per 40-bit word.

| Seed / block | Baseline errors | Shadow native / flat | Winning margin native / flat |
|---|---:|---:|---:|
| 29126412 / 3 | 24 | 0 / 0 | +0.000839925 / +0.000839925 |
| 29126415 / 0 | 23 | 23 / 23 | 0 / 0 |
| 29126415 / 4 | 27 | 22 / 27 | +0.001644233 / 0 |
| 29126416 / 2 | 16 | 16 / 16 | 0 / 0 |
| 30126424 / 3 | 0 | 0 / 0 | 0 / 0 |
| 30126424 / 4 | 0 | 0 / 0 | 0 / 0 |
| 30126424 / 8 | 16 | 20 / 21 | +0.000406211 / +0.002077805 |

All zero margins retain the identical original winner. The last
three rows share one previously studied signal disjoint from 604db
and the four original failing signals. They provide two exact words
in a damaged message, not two independent exact messages. The
[604db discovery](prune604db-results.md) stays separate. No fresh
32126442 challenge under this failed rule.

## Reproduce

Use D from [604cw](regenerate604cw-results.md#reproduce) and B and N
from [604cz](score604cz-results.md#reproduce), preserving the training
observer in D and score604cz in B. Require counts, identities and
margins within 1e−8.

~~~sh
P=tests/wid0_integrity
OPENBLAS_NUM_THREADS=1 python3 -B "$P/challenge604dc.py" "$B" "$N" "$D"
(cd "$P" && python3 -B -m unittest test_challenge604dc)
~~~

## Next check 604dd

Sindri, I01 / I04 / R03. Reconstruct 604db and 604dc from the cached
queries. Check whether both arms change to exactly the same packed
word, rather than merely sharing an error count. Require both
repairs retained and all changed wrongs rejected for further study.
Measure paired search overlap and score differences on shared words.
Attribute divergences to proposals or scoring. Common scores cannot
supply independent corroboration. No new signal or delivery change.
