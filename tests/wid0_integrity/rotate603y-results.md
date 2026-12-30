# 603y · Removing rotation does not restore the missing path

December 29 · Sindri · I20 P0 · Preliminary offline attribution.
[Predeclared check](labels603x-results.md#next-check-603y). Use the
same 40 symbols, path mask, timing, gain window and scoring. Keep a
copy of the rake correlations before phase compensation. Change the
phase reference for both training and target symbols in the shadow
pass alone. The proposal comes from the original pre-veto winner.
Known labels are an offline diagnostic only.

Each entry gives the minimum bit errors over 1,536 paths, the
minimum over the top eight and the truth rank by waveform fit.
A dash means absent.

| Seed | Proposal native | Proposal raw | Known native | Known raw |
|---|---|---|---|---|
| 4907378 | 8 / 15 / – | 8 / 15 / – | 7 / 18 / – | 8 / 18 / – |
| 4900245 | 0 / 0 / 1 | 0 / 0 / 1 | 0 / 0 / 1 | 0 / 0 / 1 |
| 4907717 | 0 / 0 / 2 | 0 / 0 / 2 | 0 / 0 / 3 | 0 / 0 / 3 |
| 4903381 | 3 / 13 / – | 3 / 13 / – | 0 / 13 / 42 | 0 / 13 / 40 |

Reject removing rotation as a sufficient repair. The proposal-trained
fit winner on 4907378 improved from 24 to 18 errors but the true word
remained absent. On 4907717 the true word still loses on fit. Both
damaging cases must be covered. No new receiver decisions, delivery
credit or inference about [604ab](flat604ab-results.md) on ARM.

## Reproduction

Use [603q setup](truth603q-results.md#reproduction) and a fresh scratch
directory. Run the [paired observer](rotate603y.py).

```sh
python3 -B "$PYTHONPATH/rotate603y.py" "$PWD/wid0-exports" rotate603y
```

Require exact 603q lines and native training rows matching
[603w](retrain603w-results.md) and [603x](labels603x-results.md).
All three comparisons passed here. The original receiver output
must match the archived pair on every seed.

## Next check 603z

Test short channel coherence at fixed native phase, finger support
and pre-veto labels. Halve the triangular gain radius from eight to
four, keeping the target excluded. Repeat with known labels only to
attribute failure. Require direct truth coverage for both damaging
words with proposal labels and no loss of current top-eight coverage
on the two partial repairs. Verify unchanged production observations.
If rejected, separate path support from temporal averaging before
any blind intervention.
