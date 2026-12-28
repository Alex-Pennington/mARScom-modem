# I15 · A unique marker and its zero tail can select inverted data

December 28, 2026 · Sindri · Preliminary codec evidence · Linux x86_64 · [Frozen test](endpoint649-plan.md) · [Sign evidence](majority648-results.md)

**Reject changing sign on end-marker evidence alone.** On two fresh unmarked messages the opposite sign produced the only marker and 144 following zeros, with 319 wrong bits in the proposed 320-bit prefix. Moving the decoy into the final block on two more payloads left all 1,424 proposed bits wrong. These false markers exist only in the alternate decode. No receiver behavior changed.

## Retrospective file replay

Use the stored whole-file equalizer capture from each of the [24 previous inputs](persist647-results.md). The [reader](endpoint649.cpp) uses the file's probe SNR for both offsets, compares the native offset against the public codec byte for byte and scans both raw bitstreams for the first exact marker. The file observer also writes on fallback, so the last stored file array is used on those two inputs. The streaming block captures are separate.

| Native outcome in 647 | Inputs | Native raw marker at bit 1600 | Opposite raw marker at bit 1600 |
|---|---:|---:|---:|
| Exact success, including two file fallbacks | 9 | 9 | 0 |
| Accepted inverted | 6 | 0 | 6 |
| Rejected inverted | 3 | 0 | 3 |
| Rejected with exact bytes | 2 | 2 | 0 |
| Marker-free and cut | 4 | 0 | 0 |

For each of the 20 full marked captures the sign with the marker had zero payload errors and 144 following zeros. Neither sign had any marker in the other four. The full marked arrays decode to 360 raw bytes before length judgment, the unmarked to 270 and cut to 180. The [receiver](../../../third_party/m110-modem/api/modem_rx.cpp#L422-L451) can trim and rerun without EOM. Do not equate these raw lengths with deliveries. No early streaming block is protected by a later file result. No gain or acceptance is claimed.

## Disjoint controls

For each 200-byte payload, cross the two transmitter endings with three payload patterns. Use ordinary bytes, the inverse marker alone, or the inverse marker followed by 18 bytes of ones. The two ending types share the same payload within each pair. Native sign returned the correct first 200 bytes in all 24 codec controls and the true bit-1600 marker only in the 12 marked messages.

| Seed group | Inverse marker location | Wrong sign prefix errors | Ones in next 144 bits, inverse marker alone | With 18 bytes of ones inserted |
|---|---:|---:|---:|---:|
| 6490101 / 6490102, frozen | byte 40 | 319 / 320 | 72 / 78 | 0 / 0 |
| 6490201 / 6490202, exploratory | byte 178 | 1,424 / 1,424 | 74 / 71 | 0 / 0 |

All eight ordinary controls had no opposite marker. Among unmarked messages, eight decoys produced a unique opposite marker and four also passed the zero-tail check. With true endings, those four patterns instead gave two plausible orientations. The late decoy plus marker and tail occupies 200 bytes, the actual marked ending occupies 222, and either needs three 90-byte blocks. Even knowing the block count would leave ambiguity. The manipulation is deterministic and does not estimate how frequently it occurs.

## Reproduce

GCC 14.2, Python 3.12.16. From this checkout run the [assertions](test649.py) without any previous files.

```sh
set -eu
d=$(mktemp -d)
p=tests/sindri/84
g++ -std=c++17 -O2 -Wall -Wextra -Werror -isystem third_party/m110-modem/src "$p/endpoint649.cpp" -o "$d/test"
python3 -B "$p/test649.py" "$d/test"
```

Expect 12 planned and 12 additional controls. For the retrospective check append the existing 647 capture root as a second argument. Expect 24 file arrays. The binary prints seed, ending, pattern and native offset, then for each sign raw byte count, marker bit, ones in the following 144 bits, overlapping truth errors and errors before the marker. Missing marker or insufficient tail is recorded as −1.

**Next I15 650 · Sindri · P0.** Test coded padding after the marker and encoder flush at both signs before Viterbi. Compare the 649 late decoy against fresh marked, legacy, clipped and zero-padding-length boundaries. Treat missing evidence as indeterminate. Require zero false endings, accepted corruption, wrong releases, extensions or exact losses. Preserve all gates, marker-free support and all 49 Appendix C recoveries. Independent transmitter evidence remains open.
