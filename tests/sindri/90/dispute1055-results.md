# 1055 · Disagreement alone locates the improving pair

December 29 · Sindri · I22 Playback · Preliminary [frozen check](coupled1054-results.md#next-check-1055).
Deduplicate the stock rolling and top three paths at each timing.
Require a common strict winner at all three timings. Propose each
adjacent pair where both positions vary in the pool. Score a single
flip of both bits against the winner at the same three timings.
No true bits or half-feedback input enter selection.

| Seed | Pairs available | Initial errors | Strict improvements | Result |
|---|---:|---:|---:|---|
| 10030101 | 53 | 7 | 1 | 668 and 669, five errors remain |
| 10030102 | 44 | 0 | 0 | unchanged |
| 10500101 | 10 | 0 | 0 | unchanged |
| 10500102 | 19 | unresolved | untested | no common winner |

The localization check passed on saved evidence. Repeated pair flips
preserve error parity, so the seven-error word cannot reach zero by
this operation alone. These are synthetic, correlated observations
and the rule was designed after observing the error positions. No
release change or receiver gain.

Follow [1050](fresh1050-results.md) and [1048](pool1048-results.md).
The [driver](dispute1055.py) needs the Harris module on its import
path for cached timing reads. An initial missing import was fixed
before scoring. Run from the modem root and require exact table.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/dispute1055.py "$D" "$FRESH" "$MORE" "$D/cache1050"
```

## Next check 1056

After the unique pair move on 10030101, try disputed single bits
from the original 12 words, capped at 96. Require a unique strict
improvement at all three timings and fewer than five errors. Test
the unchanged exact 10030102 and 10500101 winners for false moves.
No alternate choice on abstention. If stuck, test whole contiguous
disagreement runs instead of greedy flips.
