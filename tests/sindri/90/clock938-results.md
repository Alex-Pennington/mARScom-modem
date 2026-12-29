# 938 · Correct starting lag still permits wrong preferences on intact signals

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/c0cfc78589610bd13bda187dcb8bf3282a25cb60/SINDRI_STATUS.md)

**Reject one constant lag.** All 48 eight-sample template correlations
from [937](shift937-results.md) are negative, explaining the zero-gain
ties. Preamble timing removes every tie for pure shifts. At either clock
sign the initial lag remains correct, yet both directions favor the
wrong rival on intact 9240102 and both intact 8080114 cuts. These
12 wrong preferences involve only two source payloads. This is a
scoring failure on fixed lists, with no receiver release.

| Clock ppm | Noisy correct | Intact correct | Worst noisy margin | Worst intact margin |
|---:|---:|---:|---:|---:|
| 0 | 12/12 | 12/12 | 10967594638 | 156667617916 |
| −10 | 12/12 | 6/12 | 3315400904 | −3173633787 |
| +10 | 12/12 | 6/12 | 3405956424 | −3874893012 |

Each row includes delays −8 and +8 at 48 kHz. Their paired
margins match exactly at printed precision. All 72 estimated lags
match the injected integer. Margins are rival minus true residual
energy. No ties. At 10 ppm the clock accumulates nearly eight
samples of drift over the 792240 samples.

Use linear interpolation at (t−delay)/(1+ppm/1000000) with zero
extension. Search normalized correlation over ±16 samples on the
first 200 ms after the lead, using a fixed zero-payload transmission.
An initial bitwise preamble check failed. The [transmitter](https://github.com/Alex-Pennington/mARScom-modem/blob/8441166b4dd64f29d19ceba52734959649945981/third_party/m110-modem/test/tx/modem_tx_wav.cpp#L102-L104)
scales by whole-signal RMS. On the first list the reference differs
by up to two PCM units. Every template correlation to this reference
exceeds 0.99999. Crop 32 samples per end. Next estimate a clock slope
using two separated regions shared by both hypotheses.

## Reproduction

Use [937 setup](shift937-results.md#reproduction) and run

```sh
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/clock938.py "$D" "$FRESH" "$CACHE" "$SHORT" "$PAIRS"
```

Require [driver](clock938.py) exit zero, exact lags, counts and
affected cuts, and margins within one squared PCM unit of the minima.
