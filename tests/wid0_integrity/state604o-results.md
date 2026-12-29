# 604o · The audio matches late in word 11 but receiver states already differ

December 29 · Sindri · P0 I03 / I01 · preliminary, stock WID 0.
[Plan](marker604n-results.md#next-diagnostic-604o) · [Observer](state604o.py).
Compare four-region masks 3 (A/A) and 7 (B/A) on 4804433 at +8 dB.
Only the additive draw on samples 60031–65150 before band filtering
changes. Original order523 replay agreed on both arms and audio digests.
All 17 wrong payload bits remained in zero-based word 9 in both cases.

The 72190-sample records differ first at 60031 and are bitwise equal
from 66472 onward. The nominal 5120 samples of word 11 start at 65151.
Residual RMS there is 0.00751652, peak 0.209355. Excluding its first
512 samples leaves a peak of 3.15e−10. At zero timing offset the
front end differs at 326 of 1280 chips, peak complex distance 0.0369202.
The peak after the first 128 chips is 8.84e−11.

| Word 11 | A/A | B/A |
|---|---:|---:|
| Timing offset, samples | −0.556217 | −0.154016 |
| Frequency, rad/chip | −0.013365 | −0.002596 |
| Channel gain, real | −0.195824 | 0.131812 |
| Channel gain, imaginary | 0.034337 | 0.168453 |
| First / refined marker errors | 0 / 19 | 0 / 0 |
| Verdict | Missing | Wrong at 432 |

At word boundaries timing, carrier and finger states first differ
at word 10. At entry to word 11 the largest absolute difference over
finger gain components and powers is 0.628650. Between observations
0/80 first-pass soft signs and 20/80 refined signs differ in word 11.
Both the local input and incoming state differ. No causal separation yet.

From [604n scratch](marker604n-results.md) use a fresh private destination

```sh
OPENBLAS_NUM_THREADS=1 python3 -B "$PYTHONPATH/state604o.py" "$PWD/wid0-exports" state604o
```

Append `cached` to analyze without replay. Require exact counts and
offsets and table values within 0.000001. Keep outputs outside Git.

## Next test 604p

On the two saved recordings only, exchange timing, carrier (frequency
and complex gain) and all finger gains and powers at word 11 entry.
Require both marker outcomes to follow the donor with unchanged 17
payload errors, exact first pass and zero recovery calls. Include
self transfers with identical metrics and grid. Test individual families
and complements for both directions. Reject any sole explanation that
fails either direction. No decision rule or release change.
