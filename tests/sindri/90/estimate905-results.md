# 905 · The final probe estimate switches the accepted playback bytes both ways

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/eb0c71f6a40f51a9588757d0d4dc6a26f98b6528/SINDRI_BACKLOG.md)

**Isolated on the [903 stock loss](play903-results.md).** Holding
each I/Q input and its own window fixed, exchanging the last internal
estimate alone reproduces the opposite bytes on both noisy passes.
The lower estimate restores the exact payload in the shorter window.
The higher estimate causes the same two wrong bits in the longer
window. Both intact controls stay exact. This is a forced diagnostic
on one selected input. It supplies no rule for choosing a safe value.

| Input | Final symbols | Internal dB | Forced dB | Errors before → after | Reported SNR dB |
|---|---:|---:|---:|---|---:|
| Noise | 36959 | 7.382826 | 8.560935 | None → 658, 660 | 10.0 |
| Noise + tail | 35280 | 8.560935 | 7.382826 | 658, 660 → none | 13.0 |
| Intact | 36959 | 8.154928 | 9.659885 | None → none | 11.6 |
| Intact + tail | 35280 | 9.659885 | 8.154928 | None → none | 16.8 |

All eight passes accepted 240 bytes with EOM. Positions are zero-based
MSB first. The unforced observations matched 903 at both lead-free cuts
in bytes, acceptance, window, quality, block minimum and reported SNR.
All parsed message fields stayed fixed within each intervention.
The first 44159-symbol attempt on padded inputs was untouched.

The [probe calculation](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/src/modem/m110a_codec.h#L765-L798)
includes every complete pattern in the supplied span. Its
[decoder input](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/api/modem_rx.cpp#L492-L499)
is separate from the reported SNR. The [BPSK demapper](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/src/modem/soft_demapper.h#L273-L290)
scales, clips and converts soft values to integers. Whether clipping
alone explains this transition remains open. Retain all vetoes.

## Reproduction

Use [903 setup](play903-results.md#reproduction) through the build,
including the stock transmitter object. Reuse the stock measurements.
From modem root run the [temporary observer](estimate905.py).

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/estimate905.py "$D"
```

Require exit zero, estimates within 0.00001 dB, exact table and four
true byte comparisons. No production edits. Next hold the lower
estimate fixed on the longer cut and cap only the magnitudes that
would saturate at the higher gain, preserving other integer values.
Compare with a no-op and intact controls. Reject sufficiency if the
same two-bit outcome does not reproduce or a control changes.
