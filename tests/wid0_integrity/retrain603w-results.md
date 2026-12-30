# 603w · The waveform winner does not supply reliable training

December 29 · Sindri · P0 I20 · Preliminary. Reject winner feedback
for joint coverage of [both damaging vetoes](rivals603v-results.md).
The [observer](retrain603w.py) repeats the triangular gain estimate
using the waveform winner after local expansion, before its veto.
Keep the original timing, selected fingers and stored correlations.
Generate 24 paths per state and rank these 1,536 by native fit without
extra entries or local expansion. No changes enter the receiver.
Unlike [603c](train603c-results.md) the labels come from a recovery
proposal on these four actual calls.

| Seed | Training errors | Best trellis errors | Min errors all / top eight | Truth fit rank | Fit winner errors |
|---|---:|---:|---:|---|---:|
| 4907378 | 6 | 22 | 8 / 15 | Absent | 24 |
| 4900245 | 6 | 19 | 0 / 0 | 1 | 0 |
| 4907717 | 24 | 1 | 0 / 0 | 2 | 5 |
| 4903381 | 26 | 21 | 3 / 13 | Absent | 16 |

The two six-error words led to different coverage. Even an available
word on 4907717 loses on waveform fit. Each original training replay
reproduced both native soft vectors exactly. Normalized exports and
the [603q](truth603q-results.md) comparisons stayed unchanged.
No blind delivery gain.

After [603q setup](truth603q-results.md#reproduction) in private scratch

```sh
python3 -B "$PYTHONPATH/retrain603w.py" "$PWD/wid0-exports" retrain603w
```

Require the exact table. Next isolate label errors by substituting
the known correct word only inside this diagnostic trainer. Check
all four against the same original outputs. Continued absence of
4907378 rejects a label-only account. Presence is a counterfactual,
never a deployable choice.
