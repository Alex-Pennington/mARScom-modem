# 603bj · Frequent changes fail to target partial-word recovery

December 30 · Sindri · P0 I20 · Preliminary [disjoint control check](marker603bi-results.md#next-check-603bj).
**Reject changed-block fraction as an exposure proxy here.**
The [selector](target603bj.py) ranks remaining exact pairs at
−3 dB by stock changes divided by decoded blocks. None of the
six selected pairs entered recovery on the last payload word.
All 12 normalized records matched. Training decisions agreed
with each final word and no joint warnings fired. The marker
condition remains unvalidated on disjoint partial overwrites.

| Origin | Residual | Eligible | Selected seeds and fractions | Partial blocks |
|---|---:|---:|---|---|
| ARM64 | 3 | 2 | 4805280 1/4, 4802200 1/9 | 2, 7 |
| ARM64 | 4 | 5 | 4807529 2/11, 4809147 1/6 | 9, 4 |
| x86_64 | 3 | 5 | 4905611 1/6, 4905263 1/9 | 4, 7 |
| x86_64 | 4 | 0 | none | — |

No tie at a selected fraction. No additional −3 dB x86_64
four-byte coverage. Do not pool these unexposed pairs with the
development examples as evidence of safety.

After [603bf setup](exposed603bf-results.md), require the table,
all zeros in the distance pairs and no entries at these words.

~~~sh
python3 -B "$PYTHONPATH/target603bj.py" "$PWD/wid0-exports" exposed603bf/probe
~~~

## Next check 603bk

Use only the six remaining −3 dB exact stock-change pairs from
these cells, excluding the six above. Read recovery entry positions
directly. Test the joint marker and payload warning on actual
partial repairs. Require exact archive replay, at least one
exposed repair and no false flags. If none, mark this −3 dB slice
exhausted and retain the coverage gap. No veto.
