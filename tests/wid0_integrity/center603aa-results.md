# 603aa · Center-only training loses the other damaging word

December 29 · Sindri · P0 I20 · Preliminary. [Frozen comparison](window603z-results.md#next-check-603aa).
Use only the central rake finger for shadow gain estimation and
rescoring. Keep the native eight-symbol radius, phase correction,
proposals and waveform fit. The table gives minimum bit errors in
the full 1,536 paths. A zero is followed by the fit rank in parentheses.

| Seed | Proposal native | Proposal center | Known native | Known center |
|---|---:|---:|---:|---:|
| 4907378 | 8 | 10 | 7 | 10 |
| 4900245 | 0 (1) | 7 | 0 (1) | 4 |
| 4907717 | 0 (2) | 0 (2) | 0 (3) | 0 (3) |
| 4903381 | 3 | 6 | 0 (42) | 9 |

Reject center-only training. Both damaging words are absent even
with perfect labels. Removing auxiliary paths destroys direct coverage
of 4900245 and moves the closest 4907378 path farther away. On
4907717 the correct word remains available but loses on fit. Retain
native support as the control. This measures proposal availability,
with no altered payload, veto, EOM or production decision.

Follow [603q scratch setup](truth603q-results.md#reproduction) then
run the [observer](center603aa.py) with a new destination.

```sh
python3 -B "$PYTHONPATH/center603aa.py" "$PWD/wid0-exports" center603aa
```

Require exact table and unchanged 603q and both native 603y lines
for every seed. All comparisons passed.

## Next check 603ab

Test whether support changing within the block discards relevant
observations. Freeze the union of the native finger masks over the
40 symbols. Apply that same mask to each target, keeping phase,
radius and labels fixed. Measure mask sizes and require native parity,
direct proposal-trained coverage of both damaging words and no loss
of existing top-eight truth coverage on the partial repairs. A
constant native mask excludes this mechanism for that block. Do not
search individual finger subsets by truth.
