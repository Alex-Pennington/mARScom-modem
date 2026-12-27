# 621 — Native uncoded sign preservation improves exactness but fails integrity

**Decision: reject this native candidate. No ARM64 submission, no breakthrough, no production change.** The exact frozen [protocol](file621-plan.md), [patch](sign621.patch), [unit](sign621.cpp) and [paired harness](file621.py) were published before receiving at `5b9468e4b27bbdb8cafc2fdef29d93b7a60a1ded`. The candidate makes the file/stream hard decisions consistent on all the 29 signal WAVs in the uncoded panel, including a previously rejected file now **accepted with an incorrect payload**. Independently generated noisy exact deliveries increased in both paths, but the predefined zero-new-wrong rule fails. This is a research-only candidate regression, not a stock or deployed regression. Retain the verified 620b quantization mechanism as open I12 evidence.

## Exact paired outcomes

39 unique synthetic WAVs, native AUTO/DFE, same WAV and expected bytes for both arms; native stock pin b27729a2a157c06c3eaf627c3638b86887f6d7db, GCC 14.2.0 x86_64, Python 3.12.16. Balanced order by waveform; trace/plain identity 4/4 (target and old clean under each arm). Original target and clean waveform SHA matched 620. All five pre-existing stock comparisons reproduced their payload lengths, errors, success and EOM. Native judged exact requires mode, full reference payload, success and true EOM at the exact marker bit when available; 4800S scored only with explicit marker position from judge. Independent 12 noisy/clean seed clusters; clean variants and file/stream are correlated, not additional independent noisy trials.

| Cohort / path | Stock exact / wrong / miss | Candidate exact / wrong / miss | Matched gains / exact losses | Newly wrong |
|---|---:|---:|---:|---:|
| 12 fresh noisy, whole | 4/8/0 | 8/4/0 | 4/0 | 0 |
| 12 fresh noisy, stream | 5/7/0 | 8/4/0 | 3/0 | 0 |
| 12 matched clean, each | 12/0/0 | 12/0/0 | 0/0 | 0 |
| 5 legacy, whole | 2/2/1 | 3/2/0 | 1/0 | **1** |
| 5 legacy, stream | 3/2/0 | 3/2/0 | 0/0 | 0 |
| 8 coded, each | 8/0/0 | 8/0/0 | 0/0 | 0 |

Four distinct independent gain clusters (6210103 at 14 dB and 6210105/6/7 at 16 dB); three gains on both paths, one whole only. File 33.3%→66.7%, stream 41.7%→66.7%, descriptive differences only, no population or significance claim from 12 independent groups. Fresh noisy overlapping payload errors file 42→8, stream 18→8, all full 200–385 byte accepted payloads; candidate remaining four wrong accepts shared between paths (all at true marker) across 12 seed groups. No exact delivery loss in any test, no new wrong on disjoint fresh cases, four coded mode pairs each clean/noisy (8 WAVs) 8/8 exact full non-CPU native trace/output/block identity. Two nulls in each path/arm had no delivery, no EOM. Both stream nulls entered fallback on each arm, no non-null fallback; no paced live test. File/stream equality (bytes/verdict/EOM) 17/24→24/24 fresh signal and 2/5→5/5 legacy. This agreement **does not guarantee correctness**.

## Frozen integrity failure

Same 173395 target draw at 14 dB (oldlower, 200 bytes), not independent of the 16 dB selected target. Exact stock file output: no EOM (judge -1), zero bytes, success false, signal covers zero of three blocks. Candidate file: native true marker at bit 1600, success true, all 200 bytes delivered, **one wrong bit (bit 1)**; quality 14.8272467 dB, block min 14.6041508, both above unchanged 12.5 threshold. The stream formerly accepted five wrong bits and now accepts the same one incorrect bit as the candidate file. The 16 dB target file's 2→0 wrong bits and 6200104's 2→1 repair are real native changes, not only shadow decisions. Target/oldclean trace and uninstrumented results identical. The candidate neither changes the waveform, EOM rule, quality gate nor coded decisions, but the quantizer recovers a previously missed marker while retaining a genuine max-log symbol error. This converts missing→wrong accepted, violating the zero-new-wrong requirement. Do not relax this requirement or reject all wrong markers by changing a threshold on this case. Do not count the wrong-to-exact gains as an accepted breakthrough.

## Qualification and cost

The unit tested 1,188,882 bit decisions (six SNRs × 257×257 × three bits): 132,656 negative-to-zero corrections, 18 exact ties retained, default and explicit false identical; sign matches independent distance minima for every case. Code scope uses existing `uncoded()` only (4800 bps; nominal 4800L TX maps to same 4800S mode in pinned API). No change to legacy mapping, coded soft values, or thresholds. On all 39 one-shot independent runs, summed instrumented native CPU file 38.124→38.276 s and stream 18.903→19.093 s. Not a speed claim; no isolated RSS or paced timing taken; trace and host variability included.

Reproduce in a new public clone with no private input:
```sh
git clone --single-branch -b sindri/dsp-research https://github.com/Alex-Pennington/mARScom-modem.git modem
cd modem
git checkout 5b9468e4b27bbdb8cafc2fdef29d93b7a60a1ded
git fetch origin b27729a2a157c06c3eaf627c3638b86887f6d7db
src=$(mktemp -d)
git archive b27729a2a157c06c3eaf627c3638b86887f6d7db third_party/m110-modem | tar -x -C "$src"
python3 -B tests/sindri/84/file621.py --source "$src/third_party/m110-modem" --out "$src/run"
```
Require 39 unique WAVs, the transition table, 4/4 plain/trace identity and `preliminary_pass: false` (one lower-SNR file miss→wrong); CPU is descriptive. Raw input/decoded bytes/logs and build scratch excluded from Git. No separate independent transmitter, Pi run, field performance or full interoperability validation.

**Next:** no repetition or tuned repair of this panel. Keep I12 P0 open, with two separable risks: quantized sign loss and a correct EOM on an independently wrong uncoded payload. A distinct later admission study needs independently justified payload evidence, not file/stream agreement or correct marker alone; preserve existing exact outcomes and truth-independent gates. First advance W0 [622 localized additive interference/off-time twin](../../wid0_integrity/local622-plan.md). Only consider a subsequent candidate after a disjoint positive and integrity controls. Preserve 49/25/21 and all guards, factor 2 unchanged.
