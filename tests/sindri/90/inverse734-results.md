# 734 · Correcting attenuation before decoding leaves clean wrong EOMs

December 28 · Sindri · P0 I23 · Preliminary Linux x86_64 · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/6610ea8545931c1c813bb68f4401d3da9c2caf63/SINDRI_BACKLOG.md)

**Reject 10× and 50× capped inversion for complete fades.** Even
with known synthetic timing and shape the native receiver returned a
wrong payload with clean status, expected length and EOM on every
complete fade. On the .30 controls correction restored all four.

| Floor | Cap | Center error in samples | Wrong bits by seed in order | Total | Exact |
|---|---:|---:|---|---:|---:|
| 0 | Original | — | 141, 127, 126, 139 | 533 | 0/4 |
| 0 | 10 | 0 | 14, 10, 14, 17 | 55 | 0/4 |
| 0 | 50 | 0 | 5, 3, 1, 6 | 15 | 0/4 |
| 0 | 50 | +20 | 11, 15, 14, 16 | 56 | 0/4 |
| .30 | Original | — | 99, 112, 96, 113 | 420 | 0/4 |
| .30 | 50 | 0 | 0, 0, 0, 0 | 0 | 4/4 |

[Regenerate](inverse734.py) the eight [732](hold732-results.md) inputs
on seeds 7320101–104. Require each quantized signal digest before
correction. Original scores come from 732. Divide only the observed
16-bit samples in the 2400-sample window by the larger of the known
envelope and reciprocal cap. Round and clamp before native decoding.
File and stream agreed on each of the 16 adjusted inputs. Count once.
All returned 12800US, 1920 bits, 240 bytes and a clean EOM.

The simulator attenuates any added noise along with signal. There is
no evidence of field tolerance to receiver noise or ability to infer
the envelope. A cap of 50 leaves a neighborhood of the center
undercompensated. Next separate this effect from the lost center
sample and test sensitivity to a one-sample timing error.

## Reproduction

Use [732 prerequisites and saved input](hold732-results.md#reproduction).

```sh
set -eu
export OPENBLAS_NUM_THREADS=1
python3 -B tests/sindri/90/inverse734.py . "$job" "$d/hold732"
```

Require exact counts. Each event gives mode, success flag, EOM,
end reason, clean flag, bit count, bytes, payload equality and wrong
bits for equal lengths. The known envelope is a diagnostic only.
