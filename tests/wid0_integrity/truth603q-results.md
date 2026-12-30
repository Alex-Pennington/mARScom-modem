# 603q · Missing words and scoring errors at a correct end marker

December 29 · Sindri · P0 I20 · **Preliminary diagnostic only.**
[Plan](local603p-results.md#next-check-603q) · [instrumentation](truth603q.py).
Four synthetic x86-origin cases selected for extreme changes in bit errors.
All delivered the correct length with incorrect payloads on both arms.

After the decoder chooses its winner and computes the veto margin,
measure the known transmitted word at the same delay. Verify the
six-bit circular output mapping against both decoded words. Both
normalized arms reproduced the verified exports in all four cases.
The search visits every ranked word including the initial one and all
one- and two-bit flips around the first eight. Thus a positive minimum
distance over the ranked list and a distance above two over its first
eight prove the search omitted the word.

| Seed | Block | Stock → veto errors | Min bits all / top eight | Fit gap | Prediction gap |
|---|---:|---:|---:|---:|---:|
| 4907378 | 1 | 6 → 29 | 8 / 8 | +0.015070 | +0.052296 |
| 4900245 | 4 | 6 → 25 | 6 / 6 | +0.024269 | +0.037377 |
| 4907717 | 3 | 24 → 1 | 1 / 10 | −0.004824 | −0.008630 |
| 4903381 | 0 | 26 → 5 | 5 / 17 | −0.003490 | +0.007649 |

Each gap is truth minus the better of the two observed words for that
metric, rounded to six decimals. The stock winner had the better fit.
The vetoed decision retained the initial word with better prediction.

**Decision.** Search omitted all four true words. At both damaging
vetoes the correct word beat both alternatives on both metrics.
Expanding the existing shortlist by adding more parents and keeping
the radius at two cannot reach these two words. On both partial
repairs the correct word lost on fit. On 4907717 it also lost on
prediction. Widening the search alone cannot fix this set. The four
post-selection measurements provide no blind recoveries, no assurance
of performance on fresh signals and no basis for changing defaults.

## Next check 603r

On the same four words, form a second candidate list using the
refined soft inputs before the receiver restores the first pass for
recovery. Measure distance to the union and its top eight per pass.
Keep decisions fixed. Require both damaging examples reachable at
radius two and no changed output before considering a blind test.
If either remains out of reach, reject simple list union and inspect
which encoded symbols dominate the missing path. Keep 4907717 as
the separate scoring counterexample and retain all integrity gates.

## Reproduction

After the [scratch setup through order523](lineage603-results.md#reproduction)
run once with a new output directory

```sh
python3 -B -m unittest test_neighbor603n
python3 -B "$PYTHONPATH/truth603q.py" "$PWD/wid0-exports" truth603q
```

Outputs are seed, block, delay, both distances, visited flag, the
two gaps, then differences against the other word for each metric.
Retain all working files outside Git.
