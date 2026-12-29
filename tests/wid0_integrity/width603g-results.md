# WID 0 · Wider search repaired one known case and changed no fresh output

December 29 · Sindri · P0 I01 / I03 / R03 · Preliminary. **Do not advance width 32.**

[Before testing](https://github.com/Alex-Pennington/mARScom-modem/blob/279c1ed18161e7bdde3ce44d390d77e478a1cb49/tests/wid0_integrity/state603f-results.md#frozen-603g-preliminary-screen)
the screen required an independent gain. The [paired driver](width603g.py)
changed only the scratch K=7 visitor width. On positive 29120105 it
restored the full payload from 17 errors. The five-bit overwrite on
29120103 persisted and 29120106 remained exact. The selected gain
cannot estimate performance on fresh inputs.

| Fresh, seeds 29120107–110 | Pairs | Exact / wrong / missing, both widths | Gains / losses / new wrong |
|---|---:|---:|---:|
| Unmoved | 4 | 4 / 0 / 0 | 0 / 0 / 0 |
| Positive Fourier | 4 | 2 / 0 / 2 | 0 / 0 / 0 |
| Negative Fourier | 4 | 3 / 1 / 0 | 0 / 0 / 0 |
| Noise | 4 | 0 / 0 / 4 | 0 / 0 / 0 |

All 16 fresh result records were identical. Four independent seed
clusters, with shared payload and noise within each. CPU time summed
over all 19 receives, including anchors, was 25.664 s vs 25.771 s.
Peak process high-water marks were both 5,064 KiB. One local Linux
x86_64 pass with alternating order. Costs are descriptive only.

## Why width could not help the fresh wrong delivery

On negative 29120107, [stage tracing](follow603g.py) found 20 → 28 → 28
wrong bits in word 1, all other words exact and EOM at 240. Refinement
repaired 9, retained 11 and introduced 17. Mean correlation was 0.258090,
the alternate family lost and no recovery search ran. Keep the gates.

A [post hoc offset check](offset603g.py) used first-pass training to
compare adjacent fingers. Predict each complex coefficient from the
other symbols within eight places with the same triangular weighting
as native rescoring. Compare reduction in squared error versus zero
at −1 and +1 chip, normalized by their combined energy. Positive favors
−1. No transmitted labels enter this contrast. Reuse four earlier
seeds and check 29120107 unmoved and both signs. These are selected
word-level observations before delivery, not an independent trial.

| Negative ramp | Contrast | Native refined errors | With −1 | With +1 |
|---|---:|---:|---:|---:|
| 29120101 Fourier | 0.54188 | 0 | 0 | 0 |
| 29120102 Fourier | 0.12731 | 15 | 0 | 26 |
| 29120103 Fourier, stopped | 0.05927 | 19 | 3 | 27 |
| 29120104 Fourier | 0.04440 | 15 | 0 | 23 |
| 29120107 Fourier | 0.05276 | 28 | 0 | 19 |

The contrast favored +1 on all three observed positive ramps. On
29120107 positive, adding −1 instead would introduce 17 errors to
an exact refined word. All five unmoved controls stayed exact in
both ablations. The contrast sign varies on unmoved signals. It
cannot establish when to intervene. No weak stop was overridden.

## Reproduce

From the [603c environment](train603c-results.md#reproduce) at root,
use fresh scratch paths. For the offset check point OLD and FRESH at
the existing [603c](train603c-results.md) and [603d](mirror603d-results.md)
trace directories. Commands below build from source. Measurements reused
the same 603b transmitter, plain baseline for tracing and 603c observer.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -B tests/wid0_integrity/width603g.py
python3 -B tests/wid0_integrity/follow603g.py
python3 -B tests/wid0_integrity/offset603g.py "$OLD" "$FRESH" "$NEW" capture
```

Require exact counts, contrast within 0.00001 and positive resource
readings. No raw trace enters Git.

## Frozen next screen 603h

Sindri · P0 I01 / R04. In scratch only, retain width 24 and factor 2.
For 40-symbol nonweak words below mean 0.32 without an alternate win,
add the adjacent finger with greater leave-one-out improvement only
when positive and unique. No known direction, transmitted data or seed
in receiver. No other gate, carry, search or ranking change. Test full
receivers on negative 29120102, 103, 104, 107, positive 103 and 107,
then disjoint 29120111–114 unmoved, both Fourier signs and noise.
Require repair on at least one known wrong and one fresh exact gain,
unchanged safe stop, zero paired exact losses, newly wrong deliveries,
changed wrong bytes or noise accepts. Stop on first integrity failure.
No fresh gain is inconclusive. Only a pass qualifies for ARM submission.
