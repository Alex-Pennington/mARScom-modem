# 626 — pilot-only raw observation repeats genuine uncoded 4800S wrong signs

**Decision: reject pilot-only agreement as independent payload certification; I12 remains P0.** [Frozen plan](stage626-plan.md), [driver](stage626.py), [shadow](stage626.cpp) published at `59587b7e0bf1c9c698ab66e0a4ecaa7ae70a4448` before outcomes. Actual source b27729a2a157c06c3eaf627c3638b86887f6d7db. Seven unique synthetic waveforms; seven plain/native trace identities, all 14 native path results unchanged. 7/7 identical file/stream raw, phase and DFE first-block vector pairs (30,240 complex pairs). 13/13 full-length native output hashes reconstructed exactly from actual stock signs; the remaining file is native missing, not an output identity. All 14 path vectors match every nonzero actual quantized sign to the unquantized DFE sign. Two disjoint fresh clean/noisy same-wanted pairs, distinct waveform hashes.

| Case | Native file / stream payload wrong bits | Unquantized DFE | Pre-DFE phase | Known-probe-only raw |
|---|---:|---:|---:|---:|
| 6200104 oldwrong | 2 / 1 | 1 | 1 | 1 |
| 6200101 oldexact | 0 / 0 | 0 | 0 | 0 |
| 173395 oldlower 14 dB | missing / 5 | 1 | 2 | 2 |
| 6260101 noisy 14 dB | 7 / 4 | 8 | 7 | 8 |
| 6260101 clean | 0 / 0 | 0 | 0 | 0 |
| 6260102 noisy 16 dB | 1 / 0 | 0 | 0 | 0 |
| 6260102 clean | 0 / 0 | 0 | 0 | 0 |

Stock oldlower's raw first-block quantized file signs have six wrong payload bits and one wrong marker bit; native file does not deliver. DFE unquantized sign restores marker and leaves wrong bit 1, precisely the rejected 621 result; oldwrong leaves bit 467. Both of these residual wrong bits are also wrong at pre-DFE phase and known-probe-only raw observations. Thus decision-directed equalizer feedback alone cannot explain either selected genuine wrong. No new admission inference. All 7 × 1,632 relevant bits had available pilot estimate (no abstention); shadow marker exact on all seven. Native delivered EOM true at bit 1600 for all 13 accepted length-200 paths.

Fresh 6260101 demonstrates the same failure on an independently generated payload: actual DFE unquantized eight wrong signs, pilot-only eight wrong signs. Six shared wrong positions (68,488,677,1208,1223,1365); two repaired (1093,1569) and two newly wrong (323,752) relative to unquantized DFE. Both clean controls and fresh 6260102 preserve all payload/marker bits. Fresh 6260102 stock file bit 683 disappears in all sign observations; stream already exact, consistent with known quantization mechanism, **not** a new independent integrity-safe candidate. Unquantized sign worsens fresh 6260101 native errors 7/4→8, confirming not universally beneficial even at bit level. Across all seven, raw pilot never yields a DFE-wrong→full exact, adds three genuine wrong bits (one oldlower, two fresh), repairs two, leaves eight shared wrong bits on three noisy groups. The estimates avoid data decisions but share physical samples/noise. Agreement cannot certify an uncoded payload.

No native changes, no new EOM, no candidate, no ARM or breakthrough. File/stream here unpaced, one-shot x86_64 GCC14.2/Python3.12. No field, independent transmitter, latency, or rates inferred. Reproduce from plan; raw files remain outside Git. Next W0 selected 6220104 weak-word/termination branch attribution without bypass; then C85 independent mechanism, no repeat 621.
