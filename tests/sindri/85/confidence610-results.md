# 610 — Native Appendix C pass confidence under physical channel inputs

**Decision (December 26, 2026): I08 remains open.** Actual native pass-A to B1/B2/B3 traces confirm that B1 can report very low predicted variance and clear the lost flag while wrong on over a quarter of the transmitted symbols. Later native iterations generally recover; do not equate the intermediate flag with correct feedback, or veto a pass solely because it was initially distressed. Three fresh native-stock clean incorrect first lengths on deliberately embedded EOM fixtures reproduce the known C85 mechanism, not a new software-induced regression. None is solved here. No receiver change or candidate.

## Frozen bounded test

Exact public native appc_rx.cpp at 659831a575bc556664cedd377f28f8a37d95c6bb (no experimental delivery/continuation patches), default RxConfig, 3 native SecondPass iterations. Six disjoint seed/channel groups 6100101–6100106: AWGN 36/27, Moderate 32, Poor 36/30/22 dB configured channel settings. Each has synthetic 6400S true-short, true-long, earlier-marker-long (prefix intentionally contains native 32-bit EOM and quiet block fill) and standalone filtered white-noise null matched to total long-waveform RMS. All non-null have actual 3200S following 64-byte payload. Same deterministic seed and data generation, not assumed identical noisy samples between different lengths. Null uses independent seeded Gaussian samples, matched total RMS rather than signal SNR. Compare trace-off/on **all delivered bits and fields, waveform fingerprint, reference symbols**: 24/24 same. No earlier primary panel rerun.

Native TX symbols from the same public implementation, exact constellation membership and nibble reconstructed with actual scrambler; never feed truth or extent to receiver. Output frame trace before native A/B choice (not shadow reprocessing), after all three actual passes finished. Compare only a matching initial 6400S acquisition within ±120 samples of generated sync, nominal first-burst frame grid and common stage coverage; exclude slipped/mismatched/erased frames and post-first samples. Missing frame is missing evidence, not wrong symbol. Actual residual mean = mean squared complex error to transmitted symbol, predicted mean = native variance used for LLRs; count nearest-decision symbol errors and sign/weight of actual 4 native LLRs per symbol. Diagnostic comparisons frozen at >=64 wrong symbols/frame and actual/predicted residual >=4, not admission thresholds.

## Endpoint outcomes (matched native stock, 6 seeds per family)

| Physical input | Exact first | Clean exact first | Wrong clean first | Exact clean following |
|---|---:|---:|---:|---:|
| True-short | 4/6 | 4/6 | 0 | 3/6 |
| True-long | 6/6 | 3/6 | 0 | 3/6 |
| Embedded-long | 0/6 | 0/6 | 3 | 5/6 |
| Filtered noise-only | — | — | 0 | — |

All six nulls return no bursts; no wrong clean following or extra clean reports. Three clean early accepts on 6100101, 6100102, 6100105: native outputs 760, 1,192 and 1,376 bits rather than complete transmitted messages. Their true-short twins are exact clean at the respective same lengths. These are three new independent synthetic seeds of the already known embedded-marker mechanism; output changes are **physical fixture differences**, not a candidate-induced loss. Do not infer over-the-air rate or cross-architecture agreement. No integrity criteria modified.

## Actual frame evidence

270 nominal true first frames across 18 signal inputs; two short inputs lack matching initial 6400S (18 frames), 36 additional nominal frames absent from at least one native stage; 216/270 matched across all stages, no slipped/erased exclusions in the 216. Of these, 72 AWGN, 36 Moderate, 108 Poor. 55,296 symbol decisions and 221,184 nonzero code-bit LLRs per stage. Same frames, not 4 independent observations.

| Actual stage | Native lost frames /216 | Wrong symbols /55,296 | Wrong hard bits /221,184 | >=64 wrong symbols but not lost | True residual >=4x predicted, not lost |
|---|---:|---:|---:|---:|---:|
| A | 45 | 7,955 | 12,009 | 13 | 4 |
| B1 | 0 | 2,853 | 3,865 | 25 | 7 |
| B2 | 0 | 1,248 | 1,559 | 3 | 1 |
| B3 | 0 | 677 | 826 | 1 | 0 |

All 45 native A-lost frames clear by B1; 18 of these still have >=64 wrong symbols at B1, one at B3. Summed true/predicted residual ratios 1.030, 1.821, 1.020, .979 respectively; aggregate averages hide severe local underestimation. Max B-stage frame variance vs per-symbol mean difference 5.22e-9, so no evidence of 606 failed-segment mean accounting on these matched observations. AWGN controls have zero wrong symbols at all four stages. Moderate 506→191→99→36; Poor 7449→2662→1149→641. Relative to A, B1 reduces 5,128 wrong symbols across improved frames but adds 26 across worsened frames; B2 reduces 6,707 and B3 7,278 without any frame worse than A. This is why a blanket A retention or B1-based veto is unjustified.

Three illustrative *actual physical* rows:

| Seed / frame (zero-based) | A→B1→B2→B3 symbol errors /256 | Actual/predicted residual at A→B1→B2→B3 | Final first |
|---|---|---|---|
| 6100105 long /15 | 186→115→147→107 | 1.38→20.71→2.98→2.10 | Exact, unclean |
| 6100106 embedded /16 | 164→177→63→14 | 1.51→194.55→1.00→.85 | Truncated, unclean |
| 6100106 long /16 | 190→194→62→19 | 1.39→189.79→.96→1.14 | Exact, unclean |

6100105 long frame 15 stays >25% wrong at B3, yet the native message is exact and unclean: a frame's hard or soft truth error is not a delivery verdict. Native B1 estimate is severely overconfident on held physical inputs. Later iterative use of actual decoded-but-uncertain decisions often repairs this; no linkage to an actual DFE-factorization failure established. The older 608 observation supplied synthetic FrameRecs, whereas 610 traces real native A and B states and actual delivery; distinguish them.

Next I08: held independent known-symbol residual predicted from prior/adjacent probes on disjoint actual native frames; compare its predictive value for the B1-underestimated cases versus rescued B2/B3 and correctly decoded controls, including wrong-clean embedded inputs. Preserve each exact recovery and the 49 probe/25 direct/21 stock primary identities; no global threshold retune or truth-derived gate. Keep I11 conditional. W0 single retained 585 changed-to-exact block provenance is next ranked alternation if available.

## Reproduce

Linux x86_64 GCC 14.2.0 C++17 -O3 Python 3.12.16. Public native source and generated fixture; only script/report committed. First build attempt failed at compile time (Mode vs Rate argument and unsupported BusyRecovery field); no simulation executed. Corrected harness to use tx.mode.rate and stock RxConfig; reran from new scratch directory. Simulation draw-order portability not independently validated.

```sh
python -B tests/sindri/85/confidence610.py --root . --out /tmp/confidence610 --phase run
python -B tests/sindri/85/confidence610.py --root . --out /tmp/confidence610 --phase summarize
```

No public-clean-clone independent acceptance, ARM Pi, independent transmitter, live or regression panel; no verified breakthrough or ARM submission.
