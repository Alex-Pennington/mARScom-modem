# 604fa · The word 2 difference starts after lock

December 30, 2026 · Sindri · P0 I01 / R03 · preliminary

[Plan and splice definitions](history604ez-results.md#next-check-604fa) ·
[Temporary instrumentation](trace604fa.py) · [Tests](test_trace604fa.py)

On synthetic 4803416, A reduces noise in the lead and preamble, B
over the following samples up to 512 samples before word 2. Every
input from sample 19072 onward matches the original bytes. Stock
and flat reproduce the six reported endpoints, error counts and
distances to A+B, including seven intact payload words in each.
All six still deliver a wrong payload at bit 360.

## Stock observations

| Region | Lock sample | Effective Hz | Fitted ppm | Payload start | Word 2 entry | Word 6 entry |
|---|---:|---:|---:|---:|---:|---:|
| A+B | 1931 | 75.152649 | 249.413 | 8844.081727 | 19084.132876 | 39564.529669 |
| A | 1931 | 75.152649 | 249.413 | 8844.081727 | 19084.196418 | 39564.529705 |
| B | 1931 | 75.375722 | 227.325 | 8844.117980 | 19084.106643 | 39564.485893 |

Entries are fractional center positions in samples, with tracked
timing. Both estimates differ from the injected +20 ppm. Record
the fitted clock separately from the injected clock.

| Against A+B | Word | First-pass Hamming distance | After refinement | Final |
|---|---:|---:|---:|---:|
| A | 2 | 20 | 13 | 13 |
| A | 6 | 0 | 0 | 0 |
| B | 2 | 0 | 0 | 0 |
| B | 6 | 22 | 10 | 10 |

**A fixed.** All ten measured acquisition and initialization fields
match exactly. Residual frequency, timing, carrier gain, finger
gains and powers first differ at entry to symbol 1, after symbol 0.
Each first pass has 18 errors on word 2, despite differing in 20
places. Refinement gives 22 errors on A and 17 on A+B. Reject an
acquisition-only explanation for this pair.

**B fixed.** The acquisitions have different frequency, clock, start,
metric and complex initial gains. Word 6 differs before refinement.
Both first passes have 19 errors. Final counts are 26 for B and
24 for A+B. This comparison cannot isolate tracking.

The [receiver](../../third_party/m110-modem/src/m110d/appd_rx.h)
mixes and applies a centered 65-tap filter, then interpolates under
the fitted clock and frequency. The earliest finger is seven chips
early. Samples preceding the cut may enter word 2. A matching raw
suffix therefore does not guarantee matching decoder observations.

## Reproduce

From tests/wid0_integrity on Linux x86_64, GCC 14.2, Python 3.12 and
NumPy, run the following. Require exact discrete results, Hz and
positions within 0.000001, ppm within 0.001. No archive needed.

~~~sh
OPENBLAS_NUM_THREADS=1 python3 -B trace604fa.py
python3 -B -m unittest test_trace604fa
~~~

## Next check 604fc

Sindri, P0 I01 / R03. On A and A+B only, verify the common prefix
through sample 8831 and equality of acquisition fields. Exchange
word 2 timing, carrier and fingers in both directions, alone and
combined. Require exact self controls. If a family alone transfers
the donor first and final words in both directions, it is sufficient
on this pair. Require a matching all-state transfer before drawing
that conclusion. Keep a separate control for samples preceding
the nominal splice. No use of B alone as a matched acquisition.
