# 603t · A circular boundary cannot recover 4907378 directly

December 29 · Sindri · P0 I20 · Preliminary. Reject the
[frozen boundary rule](blend603s-results.md#next-check-603t).
Count cuts with the transmitted path among the best 24 in its own
state. Each denominator is 40 boundary positions on the same word.
The blind cut minimizes total absolute evidence on the six preceding
trellis steps, earliest tie. Ranks start at one.

| Seed | Original | Refined | Blend | Blind blend cut | Rank at that cut |
|---|---:|---:|---:|---:|---:|
| 4907378 | 0 | 0 | 0 | 37 | Absent |
| 4900245 | 0 | 1 | 30 | 39 | 18 |
| 4907717 | 0 | 40 | 40 | 21 | 6 |
| 4903381 | 0 | 36 | 15 | 33 | Absent |

Even an oracle choosing among the 120 combinations on 4907378
cannot put truth directly in this list. This does not rule out
subsequent local expansions. The diagnostic visits just the
transmitted state because all 64 searches are independent.
Undoing rotation preserved the metric to 1e−7 on all 11,520
visited paths. Cut zero matched membership and the 24th metric
in the full search. All normalized receiver outputs stayed fixed.
No fresh or independent delivery evidence.

After the [603s setup](blend603s-results.md), run the
[driver](cut603t.py) in private scratch with a new directory

```sh
python3 -B "$PYTHONPATH/cut603t.py" "$PWD/wid0-exports" cut603t
```

## Next check 603u

At the native cut, use [603f](state603f-results.md) to count
strictly better closed paths in the same state for each soft input.
Check whether suppressing the two interleaved coded observations of
any single Walsh symbol admits 4907378 directly at width 24. Hold
normalization fixed. Check all four words, preserve native outputs,
and never promote a hindsight choice. If none succeeds, this bounds
single-symbol erasure and motivates examining distributed errors.
