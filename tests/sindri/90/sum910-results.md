# 910 · Limiting the repeated-bit sum alone reproduces the accepted playback loss

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/fc6529d913603c5a6e983fbf8a52e9d4819d2779/SINDRI_BACKLOG.md)

**The second limit suffices on this recording.** With the long window
and its lower estimate fixed, applying the shorter window's equivalent
limit after combining repeats reproduces exactly the [903](play903-results.md)
wrong bytes. It does so with either first limit. Keeping the original
second limit left both earlier arms exact. All eight conditions
return success, EOM and 240 bytes, including the two wrong returns.

| First cap | Repeat sum cap | Noise changed sums / 4680 | Noise errors MSB first | Intact changed sums / 4680 | Intact errors |
|---|---|---:|---|---:|---|
| 127 | 127 | 0 | None | 0 | None |
| Reduced | 127 | 0 | None | 0 | None |
| 127 | Reduced | 4291 | 658, 660 | 4433 | None |
| Reduced | Reduced | 4291 | 658, 660 | 4431 | None |

First two rows reuse [908](cap908-results.md). Counts measure
extra clipping by the second cap relative to the same first stage,
aggregated over 26 calls of 180 values, including padding. They do
not measure distinct information bits. Reduced means 96 on noise
and 89 on intact using [905](estimate905-results.md) estimates.
The [four-repeat sum](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/src/modem/m110a_codec.h#L962-L990)
already clips at ±127. Lowering its bound represents earlier
saturation in low-gain units. No estimate or window changed.
Reported SNR, quality and minimum block still read 10.0, 35.9 and
0.8 dB on noise, 11.6, 35.9 and 40.0 dB on intact.

**Limit.** This intervention proves sufficiency on one selected
synthetic input. It cannot prove necessity, rule out integer rounding
or justify changing a limit. Next apply the second constraint only
inside block 7 (zero-based, bits 630–719) versus only outside it.
Require the exact errors on the inside arm alone and intact parity.
Keep the veto.

## Reproduction

Use [903 setup](play903-results.md#reproduction) and retain the
[908 controls](cap908-results.md). From modem root run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/sum910.py "$D"
```

Require [driver](sum910.py) exit zero, exact second-stage counts
and outcomes, estimates within 0.00001 dB. Temporary build only.
