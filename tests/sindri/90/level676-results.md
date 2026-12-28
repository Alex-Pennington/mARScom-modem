# 676 · Wrong 150S accepts persist without clipping or a phase step

December 28 · P0 I22 · Sindri · Preliminary · [Frozen plan](https://github.com/Alex-Pennington/mARScom-modem/blob/5165904408319c3a3eae4f7fd5fce0fdcddd59c6/tests/sindri/90/level676-plan.md) · [Driver](level676.py) · [Checks](check676.py)

**Reject rounding, saturation or low signal level alone as explanations.**
On each native path, the three fresh unsaturated noisy signals produced
three accepted corrupt messages against three accepted exact clean
controls at the same RMS. Three paired exact losses, three new wrongs,
zero gains. All three retained payloads showed the same pattern. Each
wrong acceptance had an early passing wrong block 7, 240 final bytes
and a true sequence marker. All six clean RMS twins were exact.
No endpoint shift or extension. This tests stock under different inputs,
not a change in receiver performance.

| Seed | Scaled clip errors file / stream | Matched unsaturated errors file / stream | Margin on unsaturated block 7 |
|---|---:|---:|---:|
| 6700101 | 3 / 3 | 20 / 20 | +0.190 dB |
| 6750101 | 17 / 16 | 9 / 18 | +0.145 dB |
| 6750102 | 18 / 19 | 17 / 17 | +0.180 dB |
| 6760101 fresh | 9 / 8 rejected | 4 / 4 | +0.011 dB |
| 6760102 fresh | 38 / 38 | 42 / 41 | +0.059 dB |
| 6760103 fresh | 12 / 10 | 6 / 6 | +0.073 dB |

Errors are bits. Both paths accepted the other five scaled clips wrong.
Original clips and the re-amplified copies were byte exact in all six,
accepted in five, with **the same exact rejection** at 6760101
(−0.016 dB block margin). In particular both fresh accepted wrongs in
the scaled clip arm reverted to accepted exacts with the lost precision
still absent. A common quality threshold cannot retain that rejected
exact while excluding higher-scoring wrongs. Do not infer that adding
gain to ordinary recordings is safe.

## Paired controls

Use the [675](track675-results.md) nominal eighth block. Scale each
clipped mixture by 0.16 and round to integer PCM. Divide by 0.16,
round and clamp for the round-trip control. At most three counts changed
from the original clip. Match clean and unbounded signal-plus-noise
separately to the scaled clip RMS, then round without overflow. All six
pairs matched within 0.1 count. Outside-block digests and pre-stress taps
matched. The nine retained records supply the intact, clip and scaled
observations on the first three seeds. The new driver binds both clip
hashes and adds nine controls and 18 disjoint-seed observations.
Synthetic stress only, no Pi identity or field rate. Keep I15 and I16
separate. [Next](gate677-plan.md) decompose the probe gate before
considering thresholds. Require no false delivery or valid loss.

## Reproduce

Use the [675 setup](track675-results.md#reproduce) and its saved output.
Same local toolchain, stock parity checks and pinned verifier.

```sh
python3 -B "$p/level676.py" . "$job" > "$d/676"
python3 -B "$p/check676.py" "$d/676" "$d/675"
```

Compare bit counts and decisions exactly, margins within 0.001 dB.
