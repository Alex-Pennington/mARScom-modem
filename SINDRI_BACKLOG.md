# Sindri research backlog

**Owner: Sindri** · Updated 2026-12-26 · [Research status](SINDRI_STATUS.md) · [Reproduction kits](tests/sindri/README.md) · [Evidence checkpoint](https://github.com/Alex-Pennington/mARScom-modem/commit/84b642ba6910e115645fd53d646ae07572fbb8f0)

## Before starting a study

Sindri maintains this queue on `sindri/dsp-research`. Check the [live copy](https://github.com/Alex-Pennington/mARScom-modem/blob/sindri/dsp-research/SINDRI_BACKLOG.md) and linked issues before launching a test. **Active** and **next** work is owned by Sindri. For overlapping work, reference the ID and identify the distinct input, hypothesis or validation gap in the relevant issue or PR. Check existing results before repeating a panel. A queued entry does not mean a test is running.

## Current work

| ID | Priority and state | Scope and next test | Decision criteria or blocker |
|---|---|---|---|
| C85 | P0 · Active · Sindri | [#85](https://github.com/Alex-Pennington/mARScom-modem/issues/85) · [577/579](https://github.com/Alex-Pennington/mARScom-modem/blob/88d0ad65b777fa9450c0eac0b254d50d8806ec60/tests/sindri/85/pilotedge577-results.md) known-only pilot edges and local ridge rejected. Test independent mode-blind F7/F8 fixed-probe phase reference for F9–14 signs and enumerate native mode-code ambiguity, disjoint held pilot edges; alternate sign, equal-energy wrong mode, fading discontinuity, short/long/decoy/noise. | Six residual cases remain open. No guard relaxation. Abstain if identity/geometry cannot be supported; quantify model error before mixed edges. Preserve 49 probe-assisted, 25 direct and 21 stock exact identities. No new wrong, lost or extra reports. |
| W0 | P0 · Next · Sindri | [580](https://github.com/Alex-Pennington/mARScom-modem/blob/d80527a7af1c4b5e84659738e3c22a3758844552/tests/wid0_integrity/geometry580-results.md) native component operator checks pass, prospective single earlier window geometry selector rejected. Compare separated multi-window known-prefix training and independent validation/held windows on disjoint fixed/close/off-grid/weak/null; then advance I01/I02/I03 if still unsafe. | Preserve nearest/factor two; one active off-grid control regressed a held direction despite improved RMS/NLL. Same exact covariance and strict gate; no disputed targets. |
| W39 | P0 · Blocked | WID 0 endpoint study 01 · Reconcile both architectures, then trace the first divergent input or decoded field. See R01. | Awaiting verified exports. Controller reported 709/709 tasks per target, 108 gains, one exact-to-wrong change and 59 unexplained differences in 144 shared cases. Candidate failed. No repeat submission. |
| C85-V | P1 · Depends on C85 | Validate following-burst recovery on independent transmitters, modulated decoys and different feed boundaries. Measure live timing, CPU and peak memory. | Preserve first-burst integrity and all 49 identities. Separate offline fallback from on-time delivery. The historical 32 → 56 and current 25 → 49 direct-to-probe comparisons are distinct. |
| A84 | P1 · Queued | [#84](https://github.com/Alex-Pennington/mARScom-modem/issues/84) · Trace the shared 1200S exact rejection and 2400S missing EOM at +8 dB Poor. Compare full receiver cost with identical input boundaries. | All 30 ring comparisons matched. Require identical decisions, no new losses and measured whole-receiver latency and memory before claiming a system benefit. |
| A31 | Evidence blocked | Four-core M110A comparison · Reconcile both x86 runs, replacement coverage and the 4,752-input historical panel per profile and architecture. | Need terminal records and matching case evidence. Separate file and live delivery, interrupted tasks, invalid inputs and fallback. Avoid duplicate submissions. |

**Latest C85 decision.** The original seven incorrect first accepts shared an embedded end marker. An experimental correction repaired two and withheld five. [Guarded-window tests](tests/sindri/85/coverage571-results.md) showed that missing observations can leave distinct words indistinguishable. Two perfectly modeled pilot edges recovered 12/12 synthetic cases, but phase and sign errors lost correct cases. This is diagnostic evidence only. Do not relax the guard. 577: final B2 F18 qualified 6/8 fresh two-block cases, all 52 signed observed B2 rows also pass the 15° held perturbation. 579: ridge adds 0 paired qualified gains or losses across 56 observed true-long B2 rows; 50/56 pass both, and all 50 tolerate +15°. Negated chip/complex taps give exact identical waveform, no independent sign. [Report](https://github.com/Alex-Pennington/mARScom-modem/blob/88d0ad65b777fa9450c0eac0b254d50d8806ec60/tests/sindri/85/pilotedge577-results.md). Missing lock/probe is unknown, not delivery evidence.

## Ranked findings

The 32 entries below break down open investigations. Related entries share tests with the work above. P0 covers integrity risks, P1 covers recovery and verification, and P2 covers deferred efficiency and transfer questions. Unless marked blocked, P0 and P1 entries are queued and P2 entries are deferred. All are owned by Sindri unless an alternative owner is recorded. Historical evidence is summarized where no public fixture exists. No production changes are implied.

### P0 · Integrity

| ID | Investigation | Next test and completion criteria |
|---|---|---|
| I01 | [W0 · Correct endpoint, corrupt payload](https://github.com/Alex-Pennington/mARScom-modem/blob/7d34e5b426fb8565bacaba00c886dbaf5e55ff42/tests/wid0_integrity/predictive-results.md) | Audit preceding and bypassed blocks before restoring the marker. Require complete exact payloads and no accepted nulls. |
| I02 | [W0 · Adjacent errors and split markers](https://github.com/Alex-Pennington/mARScom-modem/blob/cf491dc8b5fff6a41a936b2e5d66099f3c6e5b11/tests/wid0_integrity/delay535-results.md) | Compare joint and separate edits at block boundaries. Preserve both neighbors, marker and suffix without shifting damage. |
| I03 | [W0 · Exact first pass damaged by rescoring](https://github.com/Alex-Pennington/mARScom-modem/blob/3ef6f75c2cf4703afcfc56c91f723feffa147a9e/tests/wid0_integrity/rescore-results.md) | Isolate scoring from admission at +8 dB and under weak fades. Preserve every previously exact delivery. |
| I04 | [W0 · False agreement](https://github.com/Alex-Pennington/mARScom-modem/blob/eeaece4f9b1810e26ada343f50b98a9e76566ed5/tests/wid0_integrity/consensus540-results.md) | Separate training and scoring samples. Require stability across rivals, timing offsets and nested omissions without training on the suffix. |
| I05 | W0 · Confident wrong LONG deliveries | Test evidence independent of sign agreement under both clock signs and carrier offsets. Reduce wrong messages without discarding correct ones. |
| I06 | 110A 600S · Incorrect or incomplete success | Separate decoder failures from confidence decisions on truncated, complete and null inputs. No added wrong or incomplete acceptances. |
| I07 | 110A 600L · Short error events | Test local evidence at equal traceback horizons. Include actual wrong accepts and preserve correct deliveries. Aggregate margins alone were inconclusive. |
| I08 | C85 · Confidence calibration | Separate false endings from corruption using soft disagreement, SNR and erasures. Global relaxation added wrong accepts. Require clean gains without lost following bursts. |
| I09 | C85 · Overlap and terminal fill | Test 17, 29 and 31-bit overlaps, octet boundaries, short fills and concatenation. Verify allowed fill semantics independently. Require exact length and bytes, with no following losses. |
| I10 | 110A 600L · Unconfirmed starts | Corroborate low countdowns across frames with intact, erased and false anchors. Score prefixes separately from complete EOM. Reject wrong or incomplete successes without losing correct ones. |

### P1 · Recovery and verification

| ID | Investigation | Next test and completion criteria |
|---|---|---|
| R01 | [W39 · Architecture mismatch](https://github.com/Alex-Pennington/mARScom-modem/blob/31662915bf35350319958e913b5b9e69227d9eb1/tests/wid0_integrity/order523-results.md) | Changing fade draw order reproduced a loss locally. Compare generation hashes and identical waveform replay on both builds before attributing bridge differences. Blocked on paired evidence. |
| R02 | WID 0 · Earlier primary study | Blocked on independent receipts. Reconcile 384 matched cases, 16 cells per receiver and smoke results. Explain all discrepancies. The earlier stability veto remains rejected. |
| R03 | [W0 · Candidate coverage or ranking](https://github.com/Alex-Pennington/mARScom-modem/blob/fc26aad619230c91dc573e238701581e90a8229c/tests/wid0_integrity/prune548-results.md) | Locate first exclusion and measure search cost. Inject truth only for diagnosis. Require blind gains without new wrongs or losses. |
| R04 | [W0 · Weak secondary paths](https://github.com/Alex-Pennington/mARScom-modem/blob/0738db90ee0cb911cae3a4e56c269fc9d7ead836/tests/wid0_integrity/delay-results.md) | Coordinate with W0 now: prospective earlier-known-prefix native operator geometry on fixed/single/close/weak/null. No disputed rivals before calibrated held transfer. Require exact gains without false paths, unstable timing or changed null results. |
| R05 | [W0 · Zero-block exits](https://github.com/Alex-Pennington/mARScom-modem/blob/2834b219d6222682ba2b4c560b1d80041c0af652/tests/wid0_integrity/lock479-results.md) | Separate checksum failures, late locks and bad payload origins. Verify countdown, interleaver, mode and block zero without false starts. |
| R06 | 110D · Tone-sensitive mode selection | Sweep tone phase with matched clean and noise controls. Require correct WID and interleaver, better exact recovery and no false payload attempts. |
| R07 | W0 · Oscillator sensitivity | Separate carrier and clock errors. Measure common-bit errors and added coverage independently. A prefix gain alone cannot establish payload integrity. |
| R08 | 110D · Independent reference payloads | Blocked on authorized complete SHORT, MEDIUM and LONG vectors. Check bit mapping, carrier detection and EOM including −1 dB Poor before making full BER claims. |
| R09 | 110A 600S · Post-sync failures | Trace payload onset versus quality refusal after correct sync. Separate report latency, finish cost and continuous CPU. Predefine null exposure and limit false alarms. |
| R10 | 110A 600L · Countdown and polarity | Cross misleading anchors with fast echoes and Appendix E Poor. Require complete clean gains across channel families, preserving correct and null outcomes. |
| R11 | 110A 600L · Extent and memory | Compare continuous and segmented runs with known lengths, early EOF and long noise tails. Verify extent with held-out probes, bounded memory and no lost correct reports. |
| R12 | C85 · In-busy confidence | After C85, compare scoped and stock gates on disjoint continuous pairs. Three gains came from only two seed groups. Require replication without changing first reports or losing following bursts. |
| R13 | [C85 · Selected pass extent](https://github.com/Alex-Pennington/mARScom-modem/blob/274e64612178e073a90205f22399e18e63499bf4/tests/sindri/85/physical560-results.md) | Coordinate with C85. Compare selected payload extent with processed-frame metadata and held sync on true short and longer twins. Extent alone cannot authorize a different payload. |

### P2 · Transfer and efficiency

| ID | Investigation | Next test and completion criteria |
|---|---|---|
| D01 | 110A 600S · Equalizer adaptation | Separate initialization, probe updates and decision-directed adaptation. Require fading gains without AWGN losses, wrong accepts or added acquisition dependence. |
| D02 | 110A 600S · Traceback horizon | Compare depths 35 and 128 at fixed storage and boundaries. Require clean gains inside a frozen latency budget. Separate from A84. |
| D03 | 110A 75S · Correlated fingers | Compare tap dependence and local-floor fallback with uniform weighting. Preserve hard decisions and eliminate the observed AWGN loss. |
| D04 | Appendix C · Feedback variance | Separate carrier and clock effects from confidence rejection in 6400 and 8000 short and long modes. Require held-out clean gains without cost or integrity regressions. |
| D05 | Appendix C · Channel interpolation | Test tracking near the clean threshold. Require delivered benefit and 3200L/VL compatibility. Independent reference bits remain unavailable for the recorded pair. |
| D06 | W0 · Symbol reliability in fades | Isolate reliability in short fades. Require independent gains over unweighted factor 2 without high-SNR losses. Quadratic weighting did not transfer. |
| D07 | W0 · Interference suppression | Compare blind tracking with bypass, fixed tones, chirps and clean inputs. Require delivery gains, preserved sync and bounded false activation. Field attribution needs labeled sessions. |
| D08 | [W0 · Training contamination](https://github.com/Alex-Pennington/mARScom-modem/blob/6f3de7b42fc25814071f40568221a8dac0e7bed1/tests/wid0_integrity/position-results.md) | Separate position, timing and gain-training effects without known error locations. Require replication beyond selected examples. |
| D09 | Field evidence · Session independence | Check source-session separation, provenance and reference coverage before replay. Report unknowns and aggregate results only. Independent field claims require ground truth. |

## Decision log

- **2026-12-26 · 580** · [Native known-chip component fixture](https://github.com/Alex-Pennington/mARScom-modem/blob/d80527a7af1c4b5e84659738e3c22a3758844552/tests/wid0_integrity/geometry580-results.md): all four component equivalence checks <3.4e-10 absolute, 10 independent synthetic sequences; validation-gated geometry 5/10 strict vs nominal 4/10 but off-grid held direction regression, rejected. No native acquisition/delivery or production change. W0 next broader separated earlier anchor span, C85 active independent fixed-sign reference.

- **2026-12-26 · 577–579** · [C85 held-edge and ridge](https://github.com/Alex-Pennington/mARScom-modem/blob/88d0ad65b777fa9450c0eac0b254d50d8806ec60/tests/sindri/85/pilotedge577-results.md) rejected as admission; [W0 rotating-frame covariance](https://github.com/Alex-Pennington/mARScom-modem/blob/84b642ba6910e115645fd53d646ae07572fbb8f0/tests/wid0_integrity/calibration578-results.md) strict 4/10 vs nearest 9/10; tail threshold exceedances 18 vs 13, same mean. No source/production/default change or breakthrough. C85 next independent mode/phase reference; W0 active bounded native geometry preparation/validation, not repeat panels. All underlying mechanisms open.

- **2026-12-26** · Published the ranked queue through experiments 575–576. Keep the current guards and factor 2. Skip repeats of the completed phase-transfer and guarded-inversion panels. Use disjoint controls for new hypotheses.
