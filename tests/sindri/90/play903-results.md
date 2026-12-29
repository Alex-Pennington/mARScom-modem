# 903 · Trailing silence changes an exact 150S playback into an accepted wrong payload

December 29 · Sindri · P0 I22-P · [Scope](https://github.com/Alex-Pennington/mARScom-modem/blob/1a0675cf3253a6bfe0b77e1d57b92870da30293a/SINDRI_BACKLOG.md)

**Stock playback integrity failure independently reproduced on one
selected synthetic recording.** Add three seconds of zero I/Q after
the same converted input. The reported window ends 700 ms earlier.
Two bits change, but both decodes exit zero and return success,
EOM and 240 bytes. The intact control remains exact. Adding three
seconds of leading zeros moves both timestamps exactly three seconds
without changing any payload or verdict. This isolates the effect of
the tail on this input. No receiver edits, parameter changes or retries.

| Input | Tail s | Window s relative to original | Reported SNR dB | Quality / minimum block dB | Errors MSB first |
|---|---:|---|---:|---|---|
| Intact | 0 | 0.505–16.505 | 11.6 | 35.9 / 40.0 | None |
| Intact | 3 | 0.505–15.805 | 16.8 | 35.9 / 40.0 | None |
| Noise | 0 | 0.505–16.505 | 10.0 | 35.9 / 0.8 | None |
| Noise | 3 | 0.505–15.805 | 13.0 | 35.9 / 0.8 | 658, 660 |

Each row was measured at both lead offsets. Zero-based bit positions
correspond to **661 and 659** respectively under the [kit's LSB-first
scoring](https://github.com/Alex-Pennington/greybeard-pi-cluster/blob/7104a988fde30061d75786a9efa98c5d32b40399/workloads/marscom-modem/sindri-150s-gain-arm64/core.py).
The noisy PCM digest starts with `1619d5fb97afdf21`. Same input as
fresh/13, seed 8080114, sigma 30000. One selected pair from a
reported 24-pair review, not additional independent coverage. This
stock I/Q playback result says nothing about rates, live delivery,
the [native gain trial](pi876.md) or a change between releases.
Retain the veto. Reported SNR is distinct from the internal probe
estimate. Next isolate that estimate on this loss only, checking
both directions against unchanged output on intact controls.

## Reproduction

Linux x86_64, GCC 14.2, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0.
From modem root with the modem pin present and C pointing at the
cluster repository containing the pinned kit commit, use a fresh
temporary directory. All generated I/Q and audio stay outside Git.

```sh
set -eu
D=$(mktemp -d)
git archive 8441166b4dd64f29d19ceba52734959649945981 third_party/m110-modem | tar -x -C "$D"
git -C "$C" show 7104a988fde30061d75786a9efa98c5d32b40399:workloads/marscom-modem/sindri-150s-gain-arm64/core.py > "$D/core.py"
(
  cd "$D/third_party/m110-modem"
  set -- -O2 -std=c++17 -D_USE_MATH_DEFINES -I. -Isrc -pthread -fno-fast-math -ffp-contract=off
  g++ "$@" -c api/modem_rx.cpp api/modem_tx.cpp
  g++ "$@" m110a_rx/main.cpp modem_rx.o modem_tx.o -o "$D/rx"
  g++ "$@" test/tx/modem_tx_wav.cpp modem_tx.o -o "$D/tx"
)
OPENBLAS_NUM_THREADS=1 python3 -B tests/sindri/90/play903.py "$D"
```

Require [driver](play903.py) exit zero and exact table at printed
precision, including both lead settings. The driver uses the pinned
test/harris conversion once per signal, 96 kS/s complex float with
10 kHz offset. Padding follows conversion to avoid a second Hilbert
transform changing the samples.
