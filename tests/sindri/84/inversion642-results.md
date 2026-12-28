# 150L · The inverted marker can conceal a damaged payload

December 27, 2026 · Sindri · I15 P0 open, R16 linked. **Keep both quality and end-marker checks.** Never treat complementing the marker as proof that the payload is correct. Preliminary local x86_64 stock diagnosis. No proposed receiver change.

## Original target and matched controls

[Pi report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/89#issuecomment-8108986456) · [task generator](https://github.com/Alex-Pennington/greybeard-pi-cluster/blob/8fb3853e083572c7bc054b5d9f94e4e9a23a83b9/workloads/marscom-modem/sindri-viterbi-ring-arm64/task.py) · [amended freeze](https://github.com/Alex-Pennington/mARScom-modem/blob/1932fef047fcca37c75f23b0ab928f8ec15fc805/tests/sindri/84/inversion642-plan.md).

The first plan miscounted the length of `150L`. I corrected the seed before the target decode. The public panel 26 generator through its audio digest line gave identical local payload and WAV bytes to the corrected driver (173208). Rendered SHA-256 `66375dce2701781b8dde951e6875b7ca489ef481e82dcddebdd769092ee3f068`. Both 173201 sensitivity arms were exact, excluded from the target and fresh comparisons. No original Pi file or private receipt was available for independent identity checks.

Each row compares the same 200-byte payload and underlying Gaussian draws at two amplitudes within group. Clipping is part of the generator. Whole-file and streaming API final bytes and verdicts agree in each row. The tests are unpaced. The margin uses unrounded quality minus the 1.5 dB requirement. Error totals cover overlapping bits only.

| Input | dB | Accepted | Returned bytes | Wrong bits / overlap | Margin dB | Streaming path |
|---|---:|---|---:|---:|---:|---|
| Original | −2 | No | 180 | 1,440 / 1,440 | −0.017053 | Offline fallback |
| Original | −1.75 | Yes | 200 | 0 / 1,600 | +0.276264 | Stream |
| Fresh 1 | −2 | Yes | 200 | 0 / 1,600 | +0.685946 | Offline fallback |
| Fresh 1 | −1.75 | No | 270 | 1,600 / 1,600 | −0.295125 | Stream |
| Fresh 2 | −2 | Yes | 200 | 0 / 1,600 | +0.679940 | Offline fallback |
| Fresh 2 | −1.75 | No | 270 | 1,598 / 1,600 | −0.546443 | Stream |

Both fresh pairs lost exact delivery with **less** injected noise, while the selected pair gained it. The acquisition also changed, so do not interpret this as an SNR curve. Both fresh −2 dB cases recovered by processing the recording at finish. Neither is a live success. All three clean controls delivered 200 exact bytes with the true end marker. No incorrect accept on either path. Two independent fresh groups cannot bound the field risk. The ring and production defaults were untouched.

## Evidence before and after the cut

- For the original −2 dB case, the first 360-byte decode inverted all 1,600 payload bits and the entire marker. The bytes at the true marker position were `2d595ab2`, the complement of `d2a6a54d`. With the marker absent, the [whole-block rule](https://github.com/Alex-Pennington/mARScom-modem/blob/b27729a2a157c06c3eaf627c3638b86887f6d7db/third_party/m110-modem/api/modem_rx.cpp#L425-L449) retained 576 frames from 854 observed (288 per block, four frames tolerance). The result is two 90-byte blocks with **20 bytes missing**. The −1.75 dB twin also saw 854 frames on file but read the real marker at bit 1,600 and retained the full message.
- Quality was 1.48294675 dB with minimum block quality 1.56728601 above 0.5. The [native decision](https://github.com/Alex-Pennington/mARScom-modem/blob/b27729a2a157c06c3eaf627c3638b86887f6d7db/third_party/m110-modem/api/modem_rx.cpp#L1073-L1110) rejected on span quality. All three wrong inputs also had multipath acquisition, countdown −1 and no EOM. The separate EOM requirement would still prevent success if span quality alone passed. No threshold was changed.
- Both fresh −1.75 dB failures carried the exact same inverted marker with 70 extra bytes. Complementing the first 200 bytes leaves **two errors on fresh 2**, at zero-based LSB-first bits 1 and 2. A marker-only polarity repair is unsafe. Changing whole-waveform sign exactly in float32 preserved all returned bytes and rejections on both fully inverted cases (four path comparisons). No int16 saturation was introduced.
- All three offline fallbacks showed no normal sync, no incremental stream feed and whole-file decode inside finish, with every block emitted at 20.705 s. The target used later frame 2, fresh cases 22 and 6. The two fresh wrongs instead synced at 1.119 s and fed three blocks. See [finish](https://github.com/Alex-Pennington/mARScom-modem/blob/b27729a2a157c06c3eaf627c3638b86887f6d7db/third_party/m110-modem/api/modem_rx.cpp#L572-L595) and [fallback](https://github.com/Alex-Pennington/mARScom-modem/blob/b27729a2a157c06c3eaf627c3638b86887f6d7db/third_party/m110-modem/api/modem_rx.cpp#L2606-L2609). R16 still needs search-stage costs, matched nulls and original board receipts.

## Why a low mismatch count can coexist with inversion

The [rate-1/2 encoder](https://github.com/Alex-Pennington/mARScom-modem/blob/b27729a2a157c06c3eaf627c3638b86887f6d7db/third_party/m110-modem/src/modem/m110a_codec.h#L1078-L1095) uses two five-tap masks. Complementing all seven register bits reverses each parity for every one of the 128 states. An even-weight mask gives the opposite control result. For a 1,632-bit word with zero start and six tail bits, sign reversal of the coded bits disagrees with encoding the complemented information on only 12 of 3,276 bits, six at each boundary. This isolated calculation excludes interleaver padding, channel errors and actual decoder state. It explains a possible ambiguity and cannot locate its origin.

## Reproduce

Linux x86_64, GCC 14.2.0, C++17 O2 and Python 3.12.16. From the research checkout with the original object available, use a fresh directory outside Git. [Driver](inversion642.py) reuses [629 tracing](adverse629.py). [Checker](check642.py) inspects the saved measurements and tests the encoder relation.

```sh
set -eu
d=$(mktemp -d)
git archive b27729a2a157c06c3eaf627c3638b86887f6d7db third_party/m110-modem | tar -x -C "$d"
python3 -B tests/sindri/84/inversion642.py --source "$d/third_party/m110-modem" --out "$d/run"
python3 -B tests/sindri/84/check642.py "$d/run"
```

11 original and control waveforms plus two sign reversals passed native versus trace identity for bytes, status, block reports and non-CPU fields. Exact local target digest required. Investigate render or compiler differences before comparing other hosts. The sign controls use only the fully inverted arms. No production or Pi conclusions from elapsed time.

**Next · I15 643 · Sindri.** Separate acquisition phase and symbol alignment from decision feedback and decoder initialization. On the three wrong inputs and their exact twins, align known transmitted symbols and probes by block. Trace signed projections before and after DFE, then soft decisions before traceback. Require native identity, find the first persistent change in sign and check whether fresh 2 errors precede traceback. Do not feed truth back into the receiver. Preserve every valid marker, exact payload and the 49 Appendix C recoveries. No new candidate from a diagnosis.
