# 620 — independent 4800S file/stream false-accept mechanism

**Preliminary integrity evidence, not a verified fix.** P0 I12. [Frozen plan](file620-plan.md), [original actual Pi controller report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/89#issuecomment-8108986456), [actual pinned task](https://github.com/Alex-Pennington/greybeard-pi-cluster/blob/0501805146d4837c668eb8ac34b8dbf9572de1f8/workloads/marscom-modem/sindri-viterbi-ring-arm64/task.py), kit b27729a2a157c06c3eaf627c3638b86887f6d7db. The Pi report described two incorrect bits accepted in a 200-byte file decode, streaming exact, unchanged by the Viterbi survivor-ring candidate. Independently reconstructed on x86_64 from the exact public generator, base native source and nominal noise seed. This reproduces the reported outcome, not yet independently verifies the Pi capture SHA or actual receipt; no raw Pi receipt available. No ring mutation or production code change.

Eight distinct synthetic WAVs, ten comparisons (three chunks on one target count once). Original 16 dB target seed 173395, WAV SHA256 `bb80af9a3a8caeb35b4b066f2a26b4b446daa15c738a00a505890b6cb2ef49ab`. Four independent noise seeds (same wanted TX), one 14/18 dB same-noise-draw pair, one clean. Both paths read same WAV; native 4800S AUTO + DFE. Trace-only scratch source identity on target 3 chunks and clean (4/4; status, every non-CPU native field, native block record and exact output hashes/bit positions identical). Native mode 13, no FEC mismatch metrics (uncoded 4800S), preamble D1/D2 7/6, countdown 2, physical cut 22190 and relative start 1930 in all controls; no multipath/later-frame acquisition, no streaming fallback. All streaming results were completed early, unpaced feed. This is not real-time timed delivery.

| Waveform | noise dB | file wrong bits / ok / EOM | stream wrong bits / ok / EOM | q both | bq file / stream |
|---|---:|---|---|---:|---|
| Target (all 480/1919/4096 chunks) | 16 | 2 / yes / true | 0 / yes / true | 16.69 | 16.32 / 16.32 |
| Same noise draw lower SNR | 14 | 1600 missing / no / absent | 5 / yes / true | 14.83 | 14.83 / 14.60 |
| Same noise draw higher SNR | 18 | 0 / yes / true | 0 / yes / true | 18.52 | 17.97 / 17.97 |
| 6200101 | 16 | 0 / yes / true | 0 / yes / true | 16.64 | 16.12 / 16.12 |
| 6200102 | 16 | 0 / yes / true | 0 / yes / true | 16.61 | 16.21 / 16.21 |
| 6200103 | 16 | 0 / yes / true | 0 / yes / true | 16.66 | 16.10 / 16.10 |
| 6200104 | 16 | 2 / yes / true | 1 / yes / true | 16.83 | 16.46 / 16.46 |
| Clean | — | 0 / yes / true | 0 / yes / true | 29.12 | 26.30 / 26.30 |

All actual source EOM marker bit positions 1600 when detected, no extra bytes. Target wrong bits 564 and 1002 (LSB-first zero-based); same 2 wrongs on all three file replays, streaming exact on all. Fresh independent seed 6200104 file bits 467/1281 wrong, streaming bit 467 wrong; q 16.8306007 vs 16.8306007, bq 16.4641438 both, above exact acceptance threshold 12.5 dB. 14 dB correlated control streaming wrong bit indices 1/564/569/1002/1040; file detects no EOM, no whole interleaver blocks deemed in signal, zero bytes. Native 4800S is uncoded, source explicitly states no quality threshold makes success imply exact delivery. These are integrity observations against exactness, not a new regression in the ring patch, an unexpected claim of CRC, or a field rate.

8 waveform-deduplicated: file 5/8 exact accepted, 2 wrong accepted, 1 missed; stream 6/8 exact accepted, 2 wrong accepted, 0 missed. Paired 1 exact gain, 0 exact losses; 1 file miss→stream wrong, 1 file wrong→stream exact and 1 wrong→different wrong. Four fresh 16 dB seeds: 3/4 exact in both, one shared wrong accept. Therefore a wholesale switch to streaming is not an integrity fix. Quality cannot distinguish the target paths and fresh wrong q exceeds all three fresh exacts (16.64/16.61/16.66); a cutoff rejecting that wrong also rejects those exacts. Same probe error and reference sums bit-for-bit, same marker and quality span 912, file has 3318 eq symbols vs stream 1440–1488 (not the same observation extent); final file/stream reported foff differs, not an independent carrier estimate or proven cause (phase tracker final state measured at different endpoints). Initial stream AFC near -.45 Hz in target; file -15 Hz is final phase-track result. Distinguish actual stage divergence rather than attribute causality to final foff.

## Reproduce
Debian x86_64, GCC 14.2.0, Python 3.12.16:
```sh
git clone --single-branch -b sindri/dsp-research https://github.com/Alex-Pennington/mARScom-modem.git modem
cd modem
git fetch origin b27729a2a157c06c3eaf627c3638b86887f6d7db
mkdir /tmp/620-source
git archive b27729a2a157c06c3eaf627c3638b86887f6d7db third_party/m110-modem | tar -x -C /tmp/620-source
python3 tests/sindri/84/file620.py --source /tmp/620-source/third_party/m110-modem --out /tmp/620-replay
```
Build flags exact cluster kit -std=c++17 -O2 -pthread and include paths; native test driver prints timing (not compared). Trace driver logs acquisition, codec phase correction, judge extent/probe sums, per-result thresholds and fallback entry. Only public synthetic scratch; do not commit binary data.

**Decision:** I12 remains open. New wrong-accepted seed and correlated lower-SNR control merit separate integrity entry under this existing mechanism; no admission change, no Pi submission or breakthrough. Next immediate distinct same-waveform symbol-stage and demapper evidence [620b plan](file620b-plan.md) on only target, fresh wrong and independent exact control. Compare initial normalized raw symbol, phase corrected, equalized and final demapped first block for exact bit mismatch location, preserve native output and gates. Disambiguate later tail effects versus actual prefix state. Then W0.
