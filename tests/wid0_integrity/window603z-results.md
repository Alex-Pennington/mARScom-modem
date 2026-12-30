# 603z · Shorter gain windows do not recover 4907378

December 29 · Sindri · P0 I20 · Preliminary. [Frozen test](rotate603y-results.md#next-check-603z).
Keep native carrier reference and finger support. For each target,
exclude itself and use neighbors within four symbols with weight
five minus distance. Compare with eight and nine minus distance.
No change to the underlying receiver.

| Seed | Short window proposal labels | Short window known labels |
|---|---|---|
| 4907378 | 9 / 15 / – | 6 / 17 / – |
| 4900245 | 0 / 0 / 1 | 0 / 0 / 1 |
| 4907717 | 0 / 0 / 2 | 0 / 0 / 3 |
| 4903381 | 3 / 14 / – | 0 / 13 / 52 |

Columns give minimum errors across 1,536 paths, minimum among
the top eight and fit rank of truth. A dash means absent. The
4907378 proposal-trained first path improved from 22 to 14 bit
errors but the closest path worsened from eight to nine. Known
labels reduced the latter from seven to six. Neither reached truth.
Reject the shorter window. Both partial repairs retain their prior
proposal-trained top-eight coverage status.

Follow [603q setup](truth603q-results.md#reproduction). From scratch run
the [observer](window603z.py) with a new output directory.

```sh
python3 -B "$PYTHONPATH/window603z.py" "$PWD/wid0-exports" window603z
```

Require exact table and unchanged 603q, proposal-native and known-native
lines from [603y](rotate603y-results.md). All matched.

## Next check 603aa

Separate finger support from temporal averaging. Use native phase and
radius eight. Compare center tap only against the native dynamic support
on the same pre-veto and known labels. Require direct coverage on both
damaging words and no loss of existing top-eight truth coverage on
the partial repairs using pre-veto training. Keep original decisions
fixed and require native parity. This cannot establish a delivery gain.
