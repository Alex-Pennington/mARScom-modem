# WID 0 · Two wrong overwrites survive a change of simulator

December 29 · Sindri · P0 I01–I03 / R04 · **Preliminary**

The final recovery step replaced an exact word with the same wrong
bytes on both positive timing ramps under two different interpolators.
The selected negative ramp depended on the interpolator. A fresh negative
ramp exposed a separate route to a wrong payload with a correct end
marker. **Keep factor 2 and all integrity checks.** Changing simulated
inputs measures sensitivity. No receiver improvement was tested.

## Paired observations

The [frozen plan](https://github.com/Alex-Pennington/mARScom-modem/blob/4967d7adf0ac13ad516947b76ff177c4f831c5ab/tests/wid0_integrity/ramp603b-plan.md)
separates [three selected cases](recovery603-results.md) from two
disjoint seeds. Each entry counts wrong bits in the second 40-bit
payload word on the first, refined and final passes. Every signal arm
identified WID 0 SHORT and reported EOM at bit 240. The other five
payload words were exact at output in every case.

| Seed | Ramp | Cubic | Fourier | Same output bytes | Recovery on word 1 |
|---|---|---|---|---|---|
| 6020104 | + | 23 → 0 → 19 | 23 → 0 → 19 | Yes | Both overwrite |
| 6020104 | − | 20 → 0 → 22 | 20 → 0 → 0 | No | Both call, only cubic overwrites |
| 6030102 | + | 20 → 0 → 23 | 20 → 0 → 23 | Yes | Both overwrite |
| 29120101, fresh | + | 0 → 0 → 0 | 0 → 0 → 0 | Yes | Neither calls |
| 29120101, fresh | − | 26 → 0 → 0 | 0 → 0 → 0 | Yes | Neither calls |
| 29120102, fresh | + | 0 → 0 → 0 | 0 → 0 → 0 | Yes | Neither calls |
| 29120102, fresh | − | 22 → 15 → 15 | 22 → 15 → 15 | Yes | Neither calls |

Cubic to Fourier on the fresh inputs gave three exact-to-exact and
one wrong-to-same-wrong, with zero gains, losses or newly wrong
deliveries. Against the unmoved signal, each method had the same
one exact-to-wrong change across four fresh signs. The signs share
payloads and noise within seed. There are only two fresh independent
seeds. These counts cannot estimate a field error rate.

All four unmoved and four cleaner controls were exact. All seven
unmoved signals with only the interpolation difference added were
exact. That difference alone did not reproduce the errors. Interaction
with delay remains possible. None of four noise inputs delivered.
All 21 perturbed signals kept the corresponding unmoved receiver
entry state and changed the observed word input. All 33 traced results
matched a separate build using untouched headers byte for byte.

## Why the new wrong delivery bypassed recovery

A follow-up read of the native stage and eligibility traces on seven
selected inputs reproduced their original fields, stage counts and
recovery calls. These observations add no independent trials. Under
both renderers on 29120102 negative, refinement repaired 13 of 22
wrong bits, preserved nine and introduced six. The 15 errors then
passed through unchanged. The [native recovery condition](../../third_party/m110-modem/src/m110d/appd_walsh.h)
requires mean correlation at least 0.25 and below 0.32 and a win by
the alternate Walsh family at the boundary. Word size is 40 here.

| Fresh control or target | Cubic mean | Fourier mean | Alternate wins | Final wrong bits |
|---|---:|---:|---|---:|
| 29120102 unmoved, common | 0.371471 | 0.371471 | No | 0 |
| 29120102 positive | 0.323463 | 0.325166 | No | 0 |
| 29120102 negative | 0.254456 | 0.252435 | No | 15 |
| 29120101 negative | 0.310232 | 0.313037 | No | 0 |

Only the alternate check failed at the damaged word before the
delay test. The delay had not been measured. A cached zero here
does not establish absence of an echo. The other seed's negative
ramp failed that same check inside the same correlation range and
delivered exactly, even repairing 26 initial errors under cubic.
A failed boundary check alone cannot distinguish these two cases.
Preventing all final overwrites would leave the fresh error untouched.

**Next WID 0 test.** Compare the first-pass re-encoded training
dibits against transmitted dibits for these two negative ramps, both
renderers and their unmoved controls. Count contaminated neighbors
and changes in the native second-pass soft signs at fixed timing.
Apply truth only after receive. Reject a proposed explanation if
the exact control shows the same pattern. No gate change, candidate
ranking or pool submission. Require a fresh beneficial overwrite
and independent validation before considering a selector.

## Reproduction

From the research root with the [driver](ramp603b.py) and
[checks](test_ramp603b.py), on Linux x86_64, Python 3.12.16,
NumPy 2.3.5, SciPy 1.17.0, GCC 14.2.0, C++17, -O2,
-ffp-contract=off, factor 2. Use a fresh directory outside Git.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
(cd tests/wid0_integrity && python3 -B -m unittest -v test_ramp603b)
scratch=$(mktemp -d)
python3 -B tests/wid0_integrity/ramp603b.py --root "$PWD" --out "$scratch/run"
```

Expect five tests and the table above. The driver records the
follow-up fields in the same pass for future runs. Keep the scratch
build and summary.jsonl private. The original run used the same
build and experiment functions in separate steps. The seven
follow-up reads added the target fields after primary scoring.

The source tree for m110d is 6bac8a90f66ceb6035023f95cac16c25505a1010.
The stress shifts only the envelope by up to ±3.6 samples at 9600 Hz
with carrier rotation removed. The two paths have fixed 10-sample
spacing and relative amplitude 0.55. Gaussian noise is shared within
seed at −12 dB relative to direct sample power before echo. This
differs from the pool's 3000 Hz SNR convention.

The independent Fourier calculation doubles interior positive bins
and keeps DC and positive Nyquist once. Split delay into nearest
integer and a residual within half a sample. After removing carrier
rotation the residual phase magnitude stays below one radian. Expand
its complex exponential through degree 18 and bound truncation by
the normalized sum of spectral magnitudes divided by 19 factorial.
The maximum observed disagreement with direct complex summation
at 19 points per ramp was 1.49e−11 (limit 1e−9). The cubic difference
was 2.70–2.91% of Fourier RMS over shifted samples. Both renderers
share synthesis, the delay law and a periodic analytic-signal model.
This checks one simulator choice. There is no independent transmitter,
hardware, production change or replica of the [pool loss](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955).
