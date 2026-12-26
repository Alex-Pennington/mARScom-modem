# 594 — First B-stage channel/feedback isolation (Appendix C / #85)

2026-12-26 · Preliminary bounded offline ablation; **one targeted clean repair, not an accepted fix**. No production/default or integrity-guard change.

## Falsifiable experiment

592 identified first B-iteration hard corruption in same-start replay 5910301 frames 3/4. Test whether cubic CIR interpolation, neighbor decision-directed CIR contamination, or newly generated feedback decisions explain it. Freeze four branches in a copied experimental receiver, all using unchanged native selection/quality/replay safeguards:

- Cubic baseline, all original decisions (instrumented).
- Linear only in B stage 1, later stages unchanged.
- Pilot-only CIR windows in B stage 1 (exclude neighboring decoded data, keep native known sync/mode/mini-probe and ridge/previous estimate). Later native stages unchanged.
- Fixed input-A decisions for feedback in stage 1, still generate actual B1 decisions for subsequent stages; CIR estimator unchanged. Later stages unchanged.

Only 6400S, stage 1 is perturbed in the ablations. None is truth-aided. Measure actual native weighted CIR difference, training valid-symbol counts, predicted beta, feedforward/feedback and difference to fixed-A feedback, plus existing independently held known-probe forecast (fit earlier probe, score next; not the same samples). Relative CIR difference is sum squared cubic-linear difference over sum squared linear norm. Relative feedback delta is summed squared native-minus-A feedback over feedforward energy. These are diagnostic ratios, not receiver admission features. The prior-only probe is a short-model corroboration, not independent truth of a payload. Compare separately the actual synthetic encoded hard signs, soft errors and delivered outcomes. Require no mismatched input A trace; no paired clean-exact, following or integrity loss. To claim a fix also require all known residuals, frozen 49 primary identities, independent architectures/TX, regression/interoperability/live and cost gates; those are not this bounded experiment.

Targeted identical public twin groups 5910301, 5840301, 5860101 plus disjoint seed groups 5940001 (36 dB AWGN boundary), 5940101 (30 dB Poor, quiet64), 5940201 (36 dB Poor, quietblock, decoy/noise successor). Each seed group has two true-short/long waveforms with shared settings, not independent per-block observations. Fresh cubic trace-off/on comparator. No old large panel repeated.

## Input and trace evidence

All six target cubic delivery rows identical to 592 outside CPU; all six fresh cubic off/on rows identical outside CPU. Across four arms, 189/216 distinct union initial/same-start-replay frame observations present in every arm, 27 incomplete (18 target 5860101, 9 fresh 5940101), zero mismatching input A LLR+variance fingerprints among all matched observations. Missing replay frames are not treated as zero errors. Inherited truth-side trace scorer obtained 85 distinct block observations, 70 independently known full exact B words verify actual final native bit/count/soft. Same transmitter implementation, not independent interoperability.

At 5910301 long/replay B0:
    
| First-stage perturbation | Pre-B / B1 / B2 / B3 hard errors | B1 frame 3 / 4 | Final B0 payload errors | Final B1 payload errors |
|---|---:|---:|---:|---:|
| Cubic | 0 / 351 / 515 / 646 | 185 / 166 | 397 | 0 |
| Linear | 0 / 302 / 560 / 658 | 192 / 110 | 401 | 0 |
| Pilot-only | 0 / 819 / 793 / 665 | 313 / 314 (+192 frame 2) | 373 | 0 |
| Fixed A feedback | 0 / 6 / 505 / 693 | 5 / 1 | 645 | 0 |

Cubic and fixed-A first-stage inputs and CIR metrics match. Both frame 3 and 4 have 95 valid training symbols at each adjacent estimate, only 31 known probe symbols. The actual cubic-vs-linear relative squared difference is .00027/.00023, whereas native vs fixed-A feedback delta is .37585/.38603 of feedforward energy. Native changed feedback terms 1542/4096 and 1440/4096, zero in fixed-A. Held prior-probe training fit .18590/.22610, forecast .19735/.32119, both below the prior .40 floor; physically weak support. Fixed A feedback removes 345/351 (98.29%) first-stage hard errors on this matched state but subsequent stages reintroduce errors. Final B0 is still wrong (645 vs 397 payload errors); no first-delivery correction. This supports feedback error propagation as an important first-stage mechanism, not a complete explanation of the final corruption; native CIR quality/decision coupling remains implicated. Pilot-only training makes that first stage worse (819), so removing all DD training does not isolate an universally better estimate. No permission to use correct truth or combine exact A0 with B1.

For 5840301 same-start replay B1 all final decoded B words exact; actual/native final soft .000175312 baseline exceeds .00015. Linear final hard signs 13 vs 43, soft about .000066; pilot-only 6, .000041; fixed A 172, .000800. Both linear and pilot now yield exact **clean** length 7,784 instead of the 216-bit wrong clean first, with no following there (null). Native guard unchanged. 5860101 pilot B1 final hard/soft zero but still selects wrong clean 304/8496 and loses ordinary short twin clean status; B0 A incorrect by 2,973 payload bits. Linear and fixed arms withhold that wrong first, not repair; no matching replay in those arms, so missing B1 trace not interpreted as gain.

## Paired delivery outcomes

Clean-exact means both exact payload and native clean. These are three intentionally enriched target twins and only three fresh independent seed groups, not a rate estimate or acceptance.

| Group (6 waveforms each) | Arm | Exact clean first | Gains / losses | Exact clean following | Wrong-clean rows | New / removed wrong rows | Extra clean |
|---|---|---:|---:|---:|---:|---:|---:|
| Target | Cubic | 2 | — | 2 | 3 | — | 0 |
| Target | Linear | 3 | 1 / 0 | 2 | 1 | 0 / 2 (1 veto) | 0 |
| Target | Pilot | 2 | 1 / 1 | 2 | 2 | 0 / 1 | 0 |
| Target | Fixed A | 2 | 0 / 0 | 2 | 2 | 0 / 1 (1 veto) | 0 |
| Fresh | Cubic | 4 | — | 3 | 0 | — | 0 |
| Fresh | Linear | 4 | 0 / 0 | 3 | 0 | 0 / 0 | 0 |
| Fresh | Pilot | 4 | 0 / 0 | 3 | 0 | 0 / 0 | 0 |
| Fresh | Fixed A | 4 | 0 / 0 | 3 | 0 | 0 / 0 | 0 |

No paired clean exact following gain/loss. Fixed A changes one fresh unclean prefix extent from 1192 to 8328 but does not make it exact or clean; neither arm counts as delivery. No new baseline wrong-clean row. No statistical claim from 6 fresh waveforms. No performance benchmark (trace CPU not representative).

## Recorded decision and next test

Reject first-stage-only elimination of cubic, all DD or adaptive feedback as a sufficient solution of the residual integrity problem. Pilot-only loses a known exact clean short; fixed A merely delays feedback propagation and worsens B0 final decoded errors. First-stage linear has a **preliminary** one-target repair and one veto, retains the bounded exact/following controls, but still has one target wrong; no fresh gain, no full frozen acceptance, no candidate publication. Keep linear route as distinct unresolved candidate; follow up with predeclared full-stage/inter-stage feedback diagnostic on 5910301 and disjoint true-short/long controls (no truth splice), and independent linear transfer test only on disjoint public seeds with known correct/incorrect boundaries, paired with default cubic. Require zero new wrong/clean exact/following losses; even a bounded pass does not replace the frozen acceptance/regression/interoperability matrix. Preserve every 49 primary identity and all integrity guards; no accepted fix or issue. W0 I02 next in ranked rotation.

## Reproduction

Public source pins and prerequisites: [592](stage592-results.md), [591](dfe591-results.md), [85 kit](../README.md). Linux x86_64 g++ 14.2 C++17 -O3, Python 3.12.16. From repository root:

```sh
python tests/sindri/85/cir594.py --root . --out /tmp/cir594 --phase run
python tests/sindri/85/cir594.py --root . --out /tmp/cir594 --phase summarize
```

Observed build reused verified prepared 592 copied source via --prepared, then newly compiled the 594 binary. Native root and prerequisite script blobs compared to public SHA 1cb3bacbaec65e209711645b97cbe72fb14c7015. Optional --baseline points to the prior 592 output for target row identity. Default complete preparation from scratch not yet rerun on fresh public clone. No private evidence, raw bits/LLR/audio or binaries committed.
