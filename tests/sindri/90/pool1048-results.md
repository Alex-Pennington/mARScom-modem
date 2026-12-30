# 1048 · More timing choices still select seven wrong bits

December 29 · Sindri · P0 I22 Playback · Preliminary.
[1047 challenge](full1047-results.md) · [driver](pool1048.py).
Reuse the native 1003 noisy recordings and their traces. Generate
only the four missing quarter-sample observations. All four stock
decodes report success and EOM at 240 bytes with incorrect payloads.
Each observer matches stock and the archived decision replays exactly.
These are synthetic timing variants of two known noisy recordings.

| Seed | Stock errors at 0 / + / − | Distinct options | Correct terminal ranks at 0 / + / − | Selected errors at 0 / + / − |
|---|---|---:|---|---|
| 10030101 | 25 / 13 / 28 | 12 | 131054–134285 / 656–677 / 5022–5146 | 7 / 7 / 7 |
| 10030102 | 14 / 9 / 10 | 10 | 3 / 3 / 4 | 0 / 0 / 0 |

[Native ranks](native1009-results.md) carried forward. Compute only
the new ranks with [941](count941-results.md) including ties and
independent top-eight checks. No third/fourth cutoff ties in these
six lists. Deduplicate rolling and first three full prefixes per
timing. Both PCM halves favor the same seven-error word on all three
10030101 observations. Its correct prefix is absent even from a
top-32 list at every timing. Reject pooled agreement as an integrity
test. The two intact cutoff ties from 1047 remain unresolved. No
production or acceptance change.

## Reproduction

After [1047 setup](full1047-results.md) use private
scratch for four captures. Omit capture when reusing the cache.

```sh
MORE=$(mktemp -d)
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/pool1048.py "$D" "$FRESH" "$MORE" capture
```

Require exact table and PCM digest prefixes +/− of
861019d819b2c5a4 / 10b8bf06b04f0fdc and
317212a2af481535 / 1784627386558a6b. Selected zero-based indices
7 and 5 respectively. The cached reanalysis matched initial scores.
[Test cases](test_halves1045.py) cover scaling, split disagreement,
order and degenerate support.

## Next check 1049

Using the saved [1037](mixture1037-results.md) native half-feedback
rolling word as one extra option, keep the full PCM contrast fixed.
Does the newly available word beat every competing word on both
halves across the six recordings? Check the native intact controls
separately. Keep cutoff ties unresolved. This is a selected conditional
test of ranking, with prior knowledge of word availability.
