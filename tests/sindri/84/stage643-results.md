# I15 · Early probe votes reverse otherwise decodable 150L data

December 27, 2026 · Sindri · Preliminary x86_64 file trace, stock [#84](https://github.com/Alex-Pennington/mARScom-modem/issues/84) source. **No accepted gain. Preserve all gates.** The original failure and two disjoint failures found in [642](inversion642-results.md) have the same sign error before Viterbi decoding. Retrospective on these six saved inputs. No independent Pi, stream or new population claim.

## Fixed-input intervention

For each input, two copies of the codec demapped the same equalized symbols at offsets 0 and 4 (0° and 180°). Only native decisions reach the receiver. Transmitted reference symbols and truth are used after decoding. All six clean TX hashes, rendered hashes, native final bytes and ten result fields matched 642. The copy using the native offset reproduced every demapped value, combined soft input and pre-cut byte.

The [phase reader](https://github.com/Alex-Pennington/mARScom-modem/blob/b27729a2a157c06c3eaf627c3638b86887f6d7db/third_party/m110-modem/src/modem/m110a_codec.h#L872-L907) votes over 100 probes in the first five frames, ignoring two ambiguous octants. The projections below are signed real inner products divided by the product of vector norms, comparing equalizer output to the actual TX. Reported starts are 48 kHz samples including initial cut and later-frame displacement. Sign errors exclude zeros over the first 3,264 coded bits through the marker.

| Input | Start | Votes 0 / 4 | Chosen | Probe frames 0–4 / 5–287 | Sign errors 0 / 4 | Zeros | Native payload errors / 1,600 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Target −2 | 254479 | 35 / 36 | 4 | −.014 / .624 | 40 / 3219 | 5 | 1600 |
| Target −1.75 | 254519 | 41 / 28 | 0 | .118 / .637 | 29 / 3231 | 4 | 0 |
| Fresh 1 −2 | 254520 | 84 / 8 | 0 | .636 / .623 | 41 / 3222 | 1 | 0 |
| Fresh 1 −1.75 | 254460 | 25 / 52 | 4 | −.341 / .630 | 42 / 3217 | 5 | 1600 |
| Fresh 2 −2 | 254479 | 80 / 7 | 0 | .624 / .621 | 26 / 3236 | 2 | 0 |
| Fresh 2 −1.75 | 254481 | 14 / 68 | 4 | −.501 / .626 | 37 / 3225 | 2 | 1598 |

Raw and phase-tracked arrays were byte-identical in all six, consistent with tracking DFE operation. On the three failures the first five data projections were −.080, −.281 and −.436. The rest of block one and each later block had **positive data and probe projections above .61** on every input. The initial sign decision persists through the burst even after the equalizer output favors the other sign. Changing offset negated all 3,264 signed metrics per input, including unchanged zeros. Offset 0 yielded exact payload and true marker on 6/6, offset 4 inverted all 32 marker bits on 6/6. The original loss of the last 20 bytes follows failed marker detection. The first sign error is already present ahead of traceback.

### Why two errors remain after a byte complement

For fresh 2 at −1.75 dB, [the zero-start decoder metric](https://github.com/Alex-Pennington/mARScom-modem/blob/b27729a2a157c06c3eaf627c3638b86887f6d7db/third_party/m110-modem/src/modem/viterbi.h#L125-L175) distinguishes the wrong orientation from a perfect complement. Enumerate the first six information bits with the next six fixed to the complementary reference. All 64 zero-start paths remerge at step 12. The unique minimum changed bits 1 and 2 (mask 6), beating an exact complement by 40 metric units. Offset 0 uniquely preferred the original bits. The first six output bits matched these conditional minima on 12/12 replays across both polarities. This explains the boundary residual without a blind bit repair.

### Decision and next test

The alternate raw outputs remain below the [1,440-symbol span quality requirement](https://github.com/Alex-Pennington/mARScom-modem/blob/b27729a2a157c06c3eaf627c3638b86887f6d7db/third_party/m110-modem/api/modem_rx.cpp#L1047-L1079). The true 1,600-bit marker does not shorten this span. Changing only the post-equalizer sign cannot change its probe error. Native accepted 3/6, all exact. No alternate deliveries were emitted. Four ideal probe controls independently verify that either early polarity wins regardless of the next 283 frames. A true sustained inversion still requires correction. Reject a fixed-zero rule, payload complement and quality relaxation. No candidate passed preliminary end-to-end testing.

**Next I15 644 · Sindri.** Test whether acquisition timing or equalizer startup produces the transient sign. Hold the waveform and preamble read fixed, trace the first 36 frames of raw, pretraining and tracking error against the known probes and compare one-symbol timing offsets in isolated state. Include genuine sustained negative-polarity and positive controls and disjoint marker-free payloads. A viable change must improve native accepted exact delivery under the existing quality and EOM policy with zero new wrong, loss, false extension or fallback credited as live. Preserve all 49 Appendix C recoveries. R16 remains separate.

## Reproduction

Use Linux x86_64, GCC 14.2.0, Python 3.12.16. Reuse the original source and scratch directory from [642](inversion642-results.md#reproduce). No rerun of the native panel is needed when its scratch files exist. The [trace](stage643.py) copies the pinned tree to an empty directory. The [analysis](sign643.py) reads those local captures. The [ideal control](control643.cpp) uses the original header.

```sh
set -eu
s="$d/third_party/m110-modem"
python3 -B tests/sindri/84/stage643.py "$s" "$d/run" "$d/phase"
python3 -B tests/sindri/84/sign643.py "$d/run" "$d/phase" >"$d/scores.jsonl"
g++ -std=c++17 -O2 -I"$s/src" tests/sindri/84/control643.cpp -o "$d/control"
"$d/control"
```

Require six native identity checks and four ideal controls. Compare vote counts, error counts, masks and verdicts exactly. Projection table tolerance .001. The checker stops on inconsistent sign pairing or boundary metrics. No training or thresholds derived from these selected observations.
