# 619: localized 75L speech timing — no fresh false-accept repair

2026-12-27, owner Sindri. [Frozen plan](local619-plan.md), actual PR86 source `c742cd545d02e58e4d5e42a8aeceaa887a60440d`. This is a bounded mechanism check, not an acceptance panel or a delivery candidate. The only source mutation is in a scratch copy of the test/m75/ber.cpp generator. No change to modem RX, thresholds, source defaults or transmitter. No raw captures in Git.

## Reproduction
On Debian x86_64, GCC 14.2.0, Python 3.12.16:
```sh
git clone --single-branch -b sindri/dsp-research https://github.com/Alex-Pennington/mARScom-modem.git modem
cd modem
git fetch origin c742cd545d02e58e4d5e42a8aeceaa887a60440d
mkdir /tmp/619-source
git archive c742cd545d02e58e4d5e42a8aeceaa887a60440d third_party/m110-modem | tar -x -C /tmp/619-source
python3 tests/sindri/89/local619.py --source /tmp/619-source/third_party/m110-modem --out /tmp/619-replay
```
The initial build-only attempt had ambiguous global PI (native namespace contains another PI). Replaced it with the existing generator's exact double literal, no cases executed before correction. The output path must be new. Output scratch contains raw synthetic traces and per-case records; do not commit. Native decode reports success, exact payload + EOM, named mode, q, SNR, offset. Native trace is scored in code order, not selected against truth. Existing clip617 additionally computes other caps, but only frozen 127/96 were extracted/analyzed; no selection or tuning.

## Results

4 disjoint seed clusters, 16 actual receiver arms all successful, 16/16 exact 450 bytes and native EOM, all sync and correct mode. All have 7,552 scored coded bits with identical truth extent. Within each cluster all 4 inputs shared identical wanted+noise FNV64, lead, extent, signal power; early/late segment samples hash, total unscaled power × length, and 4.8s extent exactly equal; shift 1,152,000 samples. All four mixed inputs distinct. SIR -25/-28 is keyed-signal over interference averaged over the full capture, so local instantaneous interference is stronger than diffuse; full and local arms each normalize to the same total added energy within a cluster.

| seed | SIR | native hard errors clean / full / early / late | early block 2 / spill | late block 7 | native quality clean / full / early / late, dB |
|---|---:|---:|---:|---:|---|
| 6190101 | -25 | 0 / 267 / 37 / 39 | 37 / 0 | 39 | 40.0 / 13.8 / 23.0 / 22.7 |
| 6190102 | -25 | 0 / 223 / 25 / 24 | 25 / 0 | 24 | 40.0 / 14.6 / 24.5 / 25.0 |
| 6190103 | -28 | 0 / 357 / 42 / 33 | 42 / 0 | 33 | 40.0 / 12.8 / 22.4 / 23.5 |
| 6190104 | -28 | 0 / 341 / 54 / 41 | 52 / 2 | 41 | 40.0 / 12.9 / 21.3 / 22.5 |
| Total | | 0 / 1188 / 158 / 137 | 156 / 2 | 137 | |

Nonzero soft hard-decision errors: 293/295 localized errors in the intentionally exposed code-order block (2 preceding-block spill), 137/137 late, 156/158 early. Nominal 4.8s preamble + 4.8s per 360 sets of 32 symbols at 2400 symbols/s, so the predeclared physical mapping is supported. Full-duration speech errors distributed over blocks. Quality and soft saturations are timing dependent even on all exact arms: localized early/late saturated at magnitude 127 range 1 to 7,221 of 7,552; diffuse 3,399–3,428; clean 0. No saturated hard error observed in any of the 16 traces. This does not demonstrate a causal saturated-wrong mechanism on these fresh cases or a usable gate.

16/16 cap127 replay identical native reencoded word; 16/16 cap96 zero native/truth difference and same EOM bit 3600. Zero new wrong-good positive; zero shadow gain/loss, no native wrong/loss on these 16, no inference on the prior 8/2000 or field rate. All four clean and all 12 interference controls exact; no claim of efficacy or rate estimate beyond this selected four-cluster design.

## Decision
Stop cap96 branch for now: frozen requirement for an independent wrong-good changed to exact NOT met. 617's old single corrected codeword remains retrospective. I13 unresolved; next distinct investigation should be causal demapper/phase/exciser state on a hash-verified old wrong-good plus prospectively frozen independent envelope/frequency or realistic syllable-onset transition conditions. Do not retune caps, repeat this placement or 2,000-case panel. No new candidate, submission, default or issue. Advance I12 4800S uncoded file vs streaming on pinned #84 single case and distinct nearby exact controls; then W0 localized additive interference.
