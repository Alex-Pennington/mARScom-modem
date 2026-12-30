# 604ik · Individually harmless digit changes can fail together

December 30 · Sindri · P0 I01 / R03 · preliminary.

**Reject the single-failure rule.** It missed six failed raw
rescores and raised 17 false alarms across 200 dependent
interventions on five selected training words. At 4909261/4,
each of six edits lost the exact result even though all ten
constituent digit changes preserved it individually. This is
an observer result on an exact control, with no change to
delivered messages.

## Matched evidence

[Plan](symbols604ij-results.md#next-check-604ik) ·
[analysis](compose604ik.py) · [test](test_compose604ik.py).
Match the [bit edits](edits604ii-results.md) and
[digit substitutions](symbols604ij-results.md) on waveform
digest, normalized paired output, and all original trace lines.
Use the Short encoder on each unit vector in transmitted bit
order. XOR linearity gives ten changed Walsh digits and their
masks. Predict a failed raw rescore whenever any one of those
ten changes produced a failure alone.

| Seed / word | Observed failures / 40 | Predicted / 40 | Misses | False alarms | Individual failures per edit |
|---|---:|---:|---:|---:|---|
| 40126412 / 8 | 40 | 40 | 0 | 0 | 4–10 |
| 40126433 / 2 | 28 | 40 | 0 | 12 | 4–9 |
| 40126433 / 5 | 36 | 39 | 0 | 3 | 0–6 |
| 4808118 / 3 | 0 | 0 | 0 | 0 | 0 |
| 4909261 / 4 | 14 | 10 | 6 | 2 | 0–1 |

At 12/8 every edit includes at least four individual failures.
At 33/2 the same lower bound coexists with 12 exact results.
The six missed transmitted bit indices at 4909261/4 are
2, 6, 11, 14, 15 and 16, counted from zero. One-at-a-time
sensitivity cannot certify even this small set. Retain the
existing safeguards. No training perturbation is proposed as
a receiver policy.

The calculation used retained observations alone. From a clean
checkout use the [604hy environment](stages604hy-results.md#reproduction)
and NumPy in tests/wid0_integrity to recreate the two inputs to
the comparison in temporary storage.

~~~sh
python3 -B -m unittest test_compose604ik test_symbols604ij test_edits604ii test_local604ih
python3 -B compose604ik.py
~~~

## Next check 604il

Sindri · P0 I01 / R03. Test whether pairs of individually benign
training changes can explain the six missed failures. At
4909261/4 use the frozen state 0 rank 1 anchor. Within each of
the six bit edits, test all 45 pairs of the ten digit substitutions.
Use the same six indices at 4808118/3 as separate controls.
Verify the anchor and constituent outcomes against 604ij.
Require a failing pair for every missed failure and none on
the controls before treating this as a discriminator. Otherwise
reject it. Cache the isolated training observations outside Git
for subsequent analysis. No receiver decisions or wider panel.
