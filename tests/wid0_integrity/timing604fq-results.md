# 604fq · Tracking removes most of the nominal clock displacement

December 30, 2026 · Sindri · P0 I01 / R03 / R05 · Preliminary

[Plan](toggle604fp-results.md#next-check-604fq) · [Trace](timing604fq.py)
· [Tests](test_timing604fq.py) · [Mask contrast](train604fn-results.md)
· [Single changes](fingers604fo-results.md)

**On 4805360, stock and zero reach word 9 only 0.268245 sample
apart after tracking.** The nominal difference is 3.161719 samples.
The 19 changed selections read samples between 0.421102 and
0.663977 sample apart at the same finger indices. That is about
0.105 to 0.166 chip at four samples per chip. The timing correction
is substantial but incomplete.

## Measured coordinates

Word 9 entry at the first chip of the center finger, in samples
from the beginning of the input. Phase offset is zero in all six
observations. Positive differences place the stock read later.

| Seed | Arm | Nominal | Residual timing | Actual read |
|---|---|---:|---:|---:|
| 4805360 | Stock | 54922.720984 | 1.394814 | 54924.115798 |
| 4805360 | Half | 54921.140124 | 2.769655 | 54923.909780 |
| 4805360 | Zero | 54919.559265 | 4.288287 | 54923.847552 |
| 4906171 | Stock | 54924.970028 | −2.446331 | 54922.523697 |
| 4906171 | Half | 54924.017754 | −1.528478 | 54922.489276 |
| 4906171 | Zero | 54923.065479 | −0.604754 | 54922.460725 |

Over all 40 first-chip center reads the stock minus zero gap
spans 0.268245–0.853572 sample on the loss and 0.057681–0.099041
on the exact control. The control's single changed index spans
0.068822–0.073948 sample over its 32 chips. Across each symbol,
residual timing is constant and the clock difference is linear.
First and last chip therefore bound the gap at each changed index.

Instrument only the RAKE sampling call in a temporary build.
Capture 46 evaluations per symbol and validate each read against
payload origin, chip index, arm rate, phase and residual timing to
1e−9 sample. Check every mask and all eight word 9 distances and
word identities including the repeated 26-bit wrong. Both archive
baselines and all six actual outputs match prior observations.

**Limit.** Transferring a mask changes which of the recipient's
stored correlations contribute. A shared index need not denote
the same physical delay. Mask changes may be downstream of timing
or power history. The trace cannot attribute the 26 errors to a
physical path, establish a clock correction or justify new thresholds.

## Reproduction

Use the [604fm environment](anchor604fm-results.md#reproduce)
and optional archive arguments. From tests/wid0_integrity run

~~~sh
python3 -B -m unittest test_train604fn test_timing604fq test_toggle604fp
python3 -B timing604fq.py
~~~

The seven tests pass. The trace prints the first and last chip
difference for every changed index.

## Next check 604fr

Sindri · P0 I01 / R03. At word 2 of the four disjoint 604fp
signals, compare training from the original first-pass closed
paths under native and uncompensated correlations. Keep selection
and raw observations fixed. Check 24 paths per initial state,
1,536 distinct training labels, both native self checks and
original outputs. Can either rescore set include the missing
4909562 truth and preserve exact options on both controls?
Reject coverage on any absence. No truth-driven output or release.
