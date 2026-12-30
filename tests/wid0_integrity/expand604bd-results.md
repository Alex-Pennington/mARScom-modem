# 604bd · Even separate static energy weights fail on all three missing words

December 30 · Sindri · P0 I01 / I04 · Preliminary [expanded test](static604bc-results.md#next-check-604bd).
**Reject raw energy with nonnegative weights fixed over the word
for these three targets.** Even a different weight vector for each
target leaves at least one valid wrong word with strictly greater
energy. The smallest certified advantage is over 0.90% of weighted
truth energy. The earlier individual feasibility depended on the
limited rival set. All three controls remain inconclusive.

| Seed / block | Truth in blind lists | Additional rivals | Total | Lower / upper advantage | Witness rows |
|---|---|---:|---:|---|---:|
| 4803830 / 9 | No | 2045 | 2871 | +0.01799749 / +0.01799750 | 11 |
| 4802302 / 4 | No | 2045 | 2870 | +0.02709939 / +0.02709940 | 5 |
| 4905275 / 1 | No | 2046 | 2872 | +0.00903183 / +0.00903184 | 8 |
| 4803156 / 1 | No | 2170 | 2996 | −0.05704413 / −0.05704411 | 8 |
| 4904881 / 0 | Yes | 2169 | 2995 | −0.05504982 / −0.05504981 | 5 |
| 4906350 / 9 | Yes | 2153 | 2978 | −0.11936456 / −0.11936456 | 2 |

The [expanded library](expand604bd.py) adds two paths per trellis
start from each singleton, the union and all 15 fingers. These
lists use bit metrics only to generate valid words. Compare their
raw four-way energies. On each finger divide by the positive
energy of truth. Each positive lower bound is the smallest relative
advantage across fingers of one fixed mixture of wrong words,
checked by direct sums after rounding mixture weights. For any
nonzero nonnegative weighting, the mixture still exceeds weighted
truth by at least that fraction, so some constituent must too.
The upper bound applies only to the finite rival set. A negative
value does not establish recovery. No result about coherent or
time-varying scores, prevalence or actual delivered gains.

After [604ax capture](source604ax-results.md) use SciPy 1.17.0.
Require exact counts and bounds within 1e−5. The number of rows
in one optimal mixture may vary with solver tie handling.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/expand604bd.py" source604ax
~~~

## Next check 604be

Sindri, I01. Independently reconstruct the digit mapping and verify
positive witnesses with integer arithmetic on stored binary64
samples. Restrict rivals to the blind lists alone. Test transfer
to the five separate −3 dB native [604ao](labels604ao-results.md)
words and their +8 dB counterparts. Require a strict positive
witness on every discovery target to retain the narrower claim.
Report every disjoint outcome without pooling the two words of
29126415 as independent trials. No new waveform or mask tuning.
