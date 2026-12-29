# 945 · Timing agreement preserves eleven wrong bits on a fresh input

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/fa1f7e772058d50cd8d4c3f27d8c32d9673cb966/SINDRI_STATUS.md)

**No held-out gain.** Each shift produced zero exact gains and
zero exact losses on two new noisy pairs. The same seed passed
wrong at all three timings. The positive shift reproduced the
same wrong bytes. The negative shift removed six errors but
introduced ten. Five wrong positions persist in all three
decodes. Neither majority agreement nor a unanimous bit proves
correctness. Full-word unanimity would abstain on this wrong
triplet. No admission rule was changed.

| Seed and signal | Unshifted errors | +0.25 errors | −0.25 errors | Intersection of all three error sets |
|---|---:|---:|---:|---|
| 9450101 noise | 0 | 0 | 0 | Empty |
| 9450102 noise | 11 | 11 | 15 | 639, 642, 647, 651, 655 |
| Both intact, each | 0 | 0 | 0 | Empty |

First count is the unshifted bit error count. Positions are LSB
first from zero. Every call returned 240 bytes, success and EOM at
0.505–16.505 s with zero input clips. The [944](fourier944-results.md)
losses still exclude either direction as a safe replacement.
Keep those selected cases separate. Next isolate changes in the
combined decoder input on the two 942 exact-to-wrong pairs.

## Reproduction

Use the [903 setup](play903-results.md#reproduction) through
compilation with the [944 environment](fourier944-results.md#reproduction).
From modem root run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/hold945.py "$D"
```

Require [driver](hold945.py) exit zero, exact table and verdicts.
Noisy PCM SHA-256 prefixes in zero, positive, negative order

- 9450101 — 3b25f3d9f6255e74, f56cad9a22966c10, e3cb1ed24478e7d2
- 9450102 — 531b7384f58d1557, 23a1a64129946634, 93caa68250b404d8
