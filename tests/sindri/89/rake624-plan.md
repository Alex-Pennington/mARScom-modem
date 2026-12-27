# 624 — selected native 75L RAKE, Walsh and excision evidence

I13 · Sindri · frozen before outcomes. [623](trellis623-results.md) established that the two old accepted wrong payloads do not result from finite traceback sign contradiction: the full global maximum-metric decisions prefer those same 14 wrong bits. Test whether that support begins before quantization, and whether it is attributable to physical word energy, per-tap selection/weighting or earlier excision. This is an instrument-only test, not a receiver candidate.

Source c742cd545d02e58e4d5e42a8aeceaa887a60440d, 75L, 450 bytes, +10 dB SNR, native file receiver/deterministic synthetic voice. Two selected old wrongs and matched exact (11499/10083, 11524/10070, SIR −25), as in 623. Actual native full voice with excision on versus off on bit-identical float audio. Keep separately the native no-excise miss, not an improvement or a usable paired energy comparator. After all old instrumentation identities pass, two disjoint prospective seed groups 6240101 (−25 dB SIR), 6240102 (−33 dB SIR), full speech vs clean same wanted/noise, native excise on/off on each. In total eight distinct waveforms, 16 paired receiver arms, trace-on/off identity explicitly checked (32 decodes, not rate/acceptance panels). No seed expansion.

## Instrumentation and falsifier

- Isolated copy of pinned source; trace only. Record actual selected Profile::finish output and its native physical soft/energy trajectory (no selection changes). For each set retain pre-update noise, tap weights, profile/loser energy and four per-tap word energies, four summed energies, actual coherent retry metric if selected, scale and native decision. Use native selected path pointer, never choose on known bits. Recompute actual weights, energies, quantized soft bits, code order via independently reconstructed interleave permutation, native p and worst block p. Exact native trace-off/on output/code reencode/truth/audio hashes; all four old reported fields match. Reject/mark missing any invalid evidence. Coherent selected paths are distinct.
- Trace in-band FFT pre/post power and the exciser floor in actual weighted frames (spectral input is wanted + noise + interferer, cannot attribute removed energy to wanted alone). Compare excised and unexcised per-set metrics only if full true marker/scored extent, exact acquisition start/carrier and entire physical set geometry and profile class match. Otherwise report alignment failure, not gain or causality. Frame-local overlap associations are not causal proof.
- After capture, compare true vs selected codeword on full true EOM extent only. Signed continuous max-log bit support before quantization; wrong selected codeword locations split into supported, opposed, tied, saturated. Compare fixed uniform-tap and strongest-weight-tap energy support as observational shadows (not alternate native deliveries). On coherent retry do not equate raw energy with coherent metric. Establish whether wrong support is already present before quantization; reject quantizer-only explanation when positive margins are present. A threshold or global excision disable is not justified. Need new independent exact gain with no newly wrong, lost exact, false/null, EOM or guard regression before a receiver candidate. If no independent positive, do not tune; consider distinctly justified C85/I12 work or bounded I13 pilot/reference temporal test.

## Reproduce

Linux x86_64, GCC C++17 14.2, Python 3.12, NumPy. No private data required. 
```sh
git fetch origin c742cd545d02e58e4d5e42a8aeceaa887a60440d 8441166b4dd64f29d19ceba52734959649945981
mkdir /tmp/rake624-src
git archive c742cd545d02e58e4d5e42a8aeceaa887a60440d third_party/m110-modem | tar -x -C /tmp/rake624-src
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B tests/sindri/89/rake624.py --source /tmp/rake624-src/third_party/m110-modem --root "$PWD" --out /tmp/rake624-run
```
Expect all eight trace-off/on pairs validated across both modes of the exciser, native old report identity, 2 independent fresh same wanted/noise controls, complete soft/weight/metric identity on all actual scored extents. Raw diagnostics remain outside Git; summarize counts, explicit limits and decisions.
