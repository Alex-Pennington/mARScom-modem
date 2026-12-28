# I15 · 150L phase at the start of data

December 27, 2026 · Sindri · Preliminary x86_64 file diagnosis. **Keep all gates. Reject unconditional context rotation.** [Timing plan](start644-plan.md) · [prior sign trace](stage643-results.md) · [Pi source report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/89#issuecomment-8108986456).

Seven native accepts were exact. Five rejections inverted the entire end marker. Both fresh H2 rejections missed 20 bytes after 1,594 of 1,600 payload bits were wrong before cutting. H1 was exact at both levels. Each pair shares its noise draws. These are ten noisy inputs from five payloads plus two clean controls, with six noisy cases selected from earlier work. No field rate or Pi inference.

## Where the sign changes

The native 11-tap feedforward fit on common preamble symbols was held fixed and evaluated without feedback or adaptation on known symbols only. Use the interior 278 common symbols, 22 preceding known symbols and ten probes per frame, excluding five samples at either edge of each interval. The phase is the angle of the complex inner product with the known symbols. On all twelve inputs the common phase was within 2° of zero. On all five failures the frozen filter was already over 120° off in the last known segment. It stayed misaligned on later probes. The adapting equalizer recovered a positive projection after frame five on all twelve, too late to change the vote.

Raw and equalized columns are signed normalized projections over all probes in frames 0–4 and 5–35. Quality is over all 36 frames in dB. Offset 4 flips the payload. T, G1, G2 are the prior cases. H1 and H2 are new.

| Case | Context / first / later phase ° | Raw | Equalized | Offset | Native quality | Aligned replay quality |
|---|---:|---:|---:|---:|---:|---:|
| T −2 | 129 / 132 / 134 | −.010 / −.023 | −.014 / .611 | 4 | 1.483 | 2.289 |
| T −1.75 | 117 / 124 / 123 | −.496 / −.591 | .118 / .641 | 0 | 1.776 | 2.442 |
| G1 −2 | 4 / 24 / 29 | .056 / −.010 | .636 / .632 | 0 | 2.186 | 2.196 |
| G1 −1.75 | 131 / 144 / 146 | −.042 / −.075 | −.341 / .595 | 4 | 1.205 | 2.329 |
| G2 −2 | 16 / 6 / 9 | −.016 / −.007 | .624 / .633 | 0 | 2.180 | 2.172 |
| G2 −1.75 | 175 / 165 / 178 | .036 / −.020 | −.501 / .567 | 4 | .954 | 2.267 |
| H1 clean | 0 / 0 / 0 | 1 / 1 | 1 / 1 | 0 | 36.002 | 36.002 |
| H1 −2 | 105 / 96 / 94 | −.063 / −.026 | .263 / .615 | 0 | 1.671 | 2.077 |
| H1 −1.75 | 7 / −1 / −8 | .635 / .666 | .610 / .639 | 0 | 2.207 | 2.222 |
| H2 clean | 0 / 0 / 0 | 1 / 1 | 1 / 1 | 0 | 36.167 | 36.167 |
| H2 −2 | 161 / 154 / 168 | −.047 / .027 | −.371 / .586 | 4 | 1.103 | 2.250 |
| H2 −1.75 | 156 / 149 / 162 | −.051 / .024 | −.364 / .599 | 4 | 1.182 | 2.369 |

- Moving both context and data one symbol earlier **or** later restored offset zero and quality above 1.5 on all five failures. The dominant tap was at +2, +3 or −2 on those failures. Neither shift uniquely explains them. Clean quality fell from 36 dB to 9–12 dB. Timing replays stop at 36 frames.
- Removing context retained all five reversals, reversed T −1.75 and pushed H1 −2 below threshold. Reject this change.
- Exploratory fixed-timing alignment rotated both context and data by the negative context angle. All 12 raw payloads and first markers were exact. Opposite rotation gave 10/12, a fixed half-turn 7/12. This isolates an initialization mismatch. The source of the phase evolution remains open. No alternate output went through admission.
- A synthetic half-turn on data alone after the context produced 7/12 exact raw prefixes with native startup and **0/12** with alignment. On both clean step controls even the unmodified startup returned completely inverted raw payloads and markers at about 2.50 dB. This tests a symbol-domain discontinuity. Whether a full waveform passes the receiver's other checks is the next integrity question.

## Reproduce

Use little-endian Linux x86_64, GCC 14.2 and Python 3.12.16. From this research checkout with the #84 pin fetched, use an empty external scratch directory. The [capture](start644.py) copies source for tracing. The [replay](replay644.cpp) accesses private state through a scratch header. The [scorer](score644.py) reads truth after replay.

```sh
set -eu
d=$(mktemp -d)
git archive b27729a2a157c06c3eaf627c3638b86887f6d7db third_party/m110-modem | tar -x -C "$d"
s="$d/third_party/m110-modem"
p=tests/sindri/84
python3 -B "$p/start644.py" "$s" "$d/run"
sed 's/^private:/public:/' "$s/src/equalizer/frame_dfe.h" > "$d/run/frame644.h"
g++ -std=c++17 -O2 -Wall -Wextra -I"$d/run" -isystem "$s/src" "$p/replay644.cpp" -o "$d/run/replay"
python3 -B "$p/score644.py" "$d/run" > "$d/scores.jsonl"
```

Require 12 records, exact verdicts and counts, projections and dB within .001, phases within 1°. All stock and traced bytes and ten final fields agreed. Check the first 34,520 equalized symbols bytewise, float quality, votes, 24 sustained sign controls and first 204 native pre-cut bytes. Three captured blocks use zero lookahead at EOF, so only compare through the marker. Legacy demapping failed prefix identity on G2 −1.75 during development. The published replay uses the native probe-weighted demapper throughout. No raw files belong in Git.

**Next · I15 645 · Sindri** · [paired native waveform challenge](step645-plan.md). Preserve all 49 Appendix C recoveries, existing quality and EOM checks and separate fallback accounting.
