# 620b — locate 4800S file/stream divergence: quantized negative LLR becomes zero

**Verified local mechanism on four previously generated public synthetic waveforms; no validated receiver fix.** [620](file620-results.md), [frozen stage plan](file620b-plan.md), native source pin b27729a2a157c06c3eaf627c3638b86887f6d7db. 4800S uncoded. The first differing stage is the SNR-weighted demapper quantization, not acquisition, phase tracking, DFE, hard decoder, or final reported carrier offset.

Actual pinned default enables SNR-weighted demapping & estimation from probes (`api/modem_config.h`). Whole-file `decode_locked/run_codec` estimates over all equalized symbols, including post-EOM samples; streaming `stream_feed_block` estimates over the first complete block (1,440 symbols). `M110ACodec::estimate_snr_from_probes` averages over probe slots for its provided extent (a distinct metric from the native DFE reported quality). `SNRWeightedDemapper8PSK::demap` computes max-log LLR proportional to inverse noise variance, then clamps and casts to int8 (truncates toward zero). `M110ACodec::hard_bits` decides 1 only at negative soft values; exact int8 zero becomes 0. A small negative floating LLR can therefore be lost; differing positive scale factors can change hard bits even with exactly identical complex inputs.

## Evidence

4/4 replay identities (all non-CPU fields, exact output hashes/bit errors, block records and previous trace fields; no new RX choices). Compare 1,440 complex symbols each at normalized raw, phase-corrected and DFE output on each file/stream pair: **17,280/17,280 bit-identical complex pairs**, zero stage error. Native 180-degree phase offset 0, no interleaver permutation (actual `block_viterbi_input` identity verified), weighted demap and same amplitude input. Full first block decoded 2,880 soft bits; native replay of first 1,600 hard bits reproduced every native output hash for both paths.

| Waveform | estimated demapper SNR file / stream, dB | changed quantized soft values (of 2880) | changed hard signs | within payload |
|---|---:|---:|---:|---|
| 173395 target | 1.04527628 / 2.97984552 | 2737 | 28 | 564, 1002 |
| 6200104 fresh wrong | 1.004251 / 2.92782974 | 2765 | 23 | 1281 |
| 6200101 exact | 1.03507042 / 3.00939751 | 2666 | 35 | none |
| Clean | 1.07689071 / 3.05484724 | 2808 | 20 | none |

**106/106** sign mismatches are file int8 0 vs stream -1. All three payload path differences accounted for exactly; no marker difference (bit 1600 through 1631), remaining differences after marker. The separate native quality q/bq reported equal in 620 is not the soft demapper's SNR. Causal divergence is now resolved to loss of negative subunit soft values. Do not attribute it to the file's final -15 Hz phase tracker diagnostic.

Research-only sign shadow `sign620b.cpp` consumes the existing same equalized prefix, computes the native MAX-log min squared distance sign before scaling/quantizing, exact zero stays 0, checks 4800S actual hard pass-through mapping, scores only after. No parser, EOM or decoder admission mutation, no truth during sign calculation. In target file 2→0 wrong bits, fresh wrong 2→1 (shared bit 467 still wrong), exact/control 0→0. All four native streaming payloads unchanged (including its wrong bit). All four retain exact expected marker D2 A6 A5 4D at bit 1600. Native file vs sign shadow first-block sign differences 61/73/115/52, stream vs shadow 33/50/80/32, payload changes only the same three already identified errors. Thus removing the quantization bias from these selected inputs corrects three file payload bits, but does not correct genuine wrong max-log decisions. A shadow output is **not** a native delivered result or an independent improvement panel.

## Reproduction and qualification

Run 620 first, then:
```sh
python3 tests/sindri/84/file620b.py --source /tmp/620-source/third_party/m110-modem --prior /tmp/620-replay --out /tmp/620b-replay
g++ -std=c++17 -O2 -I/tmp/620-source/third_party/m110-modem/src tests/sindri/84/sign620b.cpp -o /tmp/620b-replay/sign
/tmp/620b-replay/sign /tmp/620b-replay/{target,fresh4,fresh1,clean}.file_eq.bin
```
`file620b.py` emits 4 rows and native payload/marker sign differences, verifies the native hashes and previous diagnostics. The sign files contain signed int8 decisions, exactly 2880 values; compare first 1600 signs LSB-first against public deterministic wanted bytes and next 32 against the native EOM. Scratch only; no raw files in Git. Initial shadow qualification failed because the frozen plan described the legacy demapper, but actual pinned default is weighted. Corrected observation to exact native options, then corrected trace log comparison to ignore only newly labeled instrumentation, reran all four and required exact output and earlier trace parity. No tuning or RX changes. GCC 14.2.0 x86_64, Python 3.12.16.

**Decision:** I12 remains P0 with a specific causal mechanism now verified. No production change, no candidate qualified for Pi submission/public breakthrough yet: only retrospective four cases, one full correction, incomplete fresh repair; no independent native patch tested, no new-noise or code-mode regression, ARM or paced-live evidence. Next [621](file621-plan.md) freeze restricted uncoded sign-preserving candidate and independent native mixed payload/noise/CRC-free integrity controls, then W0 (localized additive interference remains open).
