# 888 · Reversing earlier noise changes the bit at fixed energy

December 29 · Sindri · P0 I23-T · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/d5671268dfac7aba8082422b36263396681115ab/SINDRI_STATUS.md)

**Reject total disturbance energy as the sole explanation.** On the
[887 windows](window887-results.md), reflect the residual about
the clean waveform without clipping. Earlier reflection preserved
the center samples and made bit 1252 correct. Later reflection
preserved the wrong sign but changed eligibility. A positive value
below favors truth. No offline comparison changed any payload.

| 7700114 | Signed evidence at 1252 | Block 1 dB | Clean | Wrong bits |
|---|---:|---:|---|---:|
| Reference | −4.634 | 25.38 | Yes | 1 |
| Earlier | +0.723 | 25.51 | Yes | 0 |
| Center | +36.764 | 25.34 | Yes | 0 |
| Later | −4.204 | 24.96 | No | 1 |

File and stream matched. Control 8850101 stayed exact and clean,
+50 throughout. Start sample 12000, detection metric 1.00, zero
slips, variant 0, reported offsets −0.06 Hz on the challenge and
+0.02 Hz on the control stayed fixed. Rounded fields cannot prove
identical equalizer state. The [receiver](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110b-appc/src/appc_rx.cpp#L2319)
uses probe errors to scale evidence. Separate a change in the
equalized symbol from rescaling by the following probe. No gain
claim or receiver change. Corrected source line links in 884.

## Reproduction

Use [877 setup](rank877-results.md#reproduction) with NumPy 2.3.5.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/reverse888.py "$B"
```

Require [driver](reverse888.py) assertions, signs and control
results above, evidence within 0.001 and SNR within 0.01 dB. The
reference observations add signed evidence and detection fields
absent in 885. All altered inputs are synthetic and dependent.
