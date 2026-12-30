# 603s · Equal normalization reaches one of two missing words

December 29 · Sindri · P0 I20 · Preliminary. Reject as a solution
for the [two damaging vetoes](union603r-results.md#next-check-603s).
The original outputs and all four [603q](truth603q-results.md) score
comparisons stayed unchanged. This is a search diagnostic only.

Divide each pair of 40-element soft vectors by its joint mean absolute
value, then sum the two normalized passes. Keep 24 paths per state and
the initial word. At the same native delay, rank by waveform fit and
consider up to two flips about the top eight. Inspect truth only after
selection. The last column compares its blended trellis metric with
the last retained path in its own closing state, before waveform fit.

| Seed | Minimum errors in list / top eight | Closing bits as packed integer | Gap to rank 24 |
|---|---:|---:|---:|
| 4907378 | 7 / 20 | 30 | −9.232919 |
| 4900245 | 0 / 0 | 54 | +0.278177 |
| 4907717 | 0 / 0 | 52 | +1.671659 |
| 4903381 | 4 / 14 | 14 | −0.447082 |

The two missing blended words fail in distinct states. The packed
column uses bits 34–39 with bit 34 least significant. The trellis
numbers these six bits in reverse order. Within each pass verify
24 paths for each state, sorted by metric in the reference state.
On 4900245 neither input alone visited truth. The blended pass does,
but discards the refined pass's exact path on 4903381. No blind
exact recovery follows from these word counts.

After the [scratch build](lineage603-results.md#reproduction) through
order523 use a new output directory and [driver](blend603s.py).

```sh
python3 -B "$PYTHONPATH/blend603s.py" "$PWD/wid0-exports" blend603s
```

Passes 0, 1 and 2 are first, refined and blended. Check the table
within 0.000001 and require exact counts and normalized export parity.

## Next check 603t

Hold width and observations fixed. For each of the three passes, move
the circular trellis boundary to each of 40 positions. Count positions
that directly include truth in the top 24 of its closing state. Require
the original cut to reproduce membership and the full metric to be
invariant to rounding. If no cut admits 4907378, rule out boundary
selection alone for direct inclusion. Otherwise test one blind boundary
at the minimum sum of absolute input pairs over the six preceding steps
(earliest tie). Require both damaging cases directly represented with
that rule on the blended pass. No truth-selected cut earns credit.
