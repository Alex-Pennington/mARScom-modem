# 603l · Held waveform scores do not identify the exact neighbor

December 29 · Sindri · P0 I01 / I03 / R04 · preliminary.
Reject the [predeclared test](transfer603k-results.md#next-diagnostic-603l).
No adjacent proposal beats the native winner at all three offsets.
All four exact proposals lose at the central offset.

| Selected word 1 | Full proposal / winner | Held −1 | Held 0 | Held +1 |
|---|---|---:|---:|---:|
| 29120114 positive | .096378 / .100555 | −.030223 | −.026615 | +.015806 |
| 29120114 negative | .114002 / .110794 | +.010448 | −.021541 | −.020498 |
| 29120211 positive | .103086 / .109067 | −.002407 | −.014634 | −.019367 |
| 29120211 negative | .104186 / .102723 | +.018577 | −.006404 | −.012227 |
| 29120107 positive control | .108035 / .108035 | 0 | 0 | 0 |

Held margins subtract winner from proposal on the same alignment.
Full scores maximize independently. For both negative shifts the full
score favors the absent exact word. For both positives it favors
the wrong winner. Dividing the 20 ms intervals into training and
prediction halves does not resolve both failure modes. Candidates
already depend on all samples. No transfer or delivery claim.

[Observer](prediction603l.py) proposes from received correlations only,
scores after native ranking, checks both complete outputs against
stock traces, and checks the known word separately. It leaves native
selection and timing unchanged. The measured run reused the 107 and
114 observations. With the [603c toolchain](train603c-results.md#reproduce)
run `OPENBLAS_NUM_THREADS=1 python3 -B tests/wid0_integrity/prediction603l.py`.
Require scores within 0.000001 of the table and exact control equality.

Next isolate timing-model error using residual delay from observations
outside the tested word, with the scored word excluded from fitting.
Require support on both shift directions plus unchanged unmoved and
beneficial recovery controls. Keep the 107 positivity failure separate.
