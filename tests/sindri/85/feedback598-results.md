# 598 — Stage-local decision feedback and current Appendix C residuals

2026-12-26 · Preliminary matched offline mechanism test. **No accepted receiver change. Two additional research-baseline wrong clean firsts observed.**

## Frozen question and scope

594's fixed input-A feedback removed most first B-stage hard errors in same-start replay 5910301 B0, but later iterations brought the errors back. Test whether that is directly attributable to within-stage feedback rather than only subsequent CIR changes. Starting from 597's prepared public diagnostic source, enable only for 6400S: native (mask 0), freeze the input decisions locally within B stage 1 (mask 1), stage 2 (mask 2), stage 3 (mask 4), or all three independently (mask 7). At a frozen stage the feedback history uses its actual incoming decisions, not decoded truth, while new decisions and soft values still feed the next stage's CIR and DFE. No pass mixing or change to gates, estimation rules or production defaults. The three stages retain normal cubic interpolation. Trace the actual per-stage pre/post LLR plus variance fingerprints, actual per-segment CIR/noise/FFE/DFE coefficient fingerprints and difference of feedback energy to stage-input history, with no raw trace publication. A coincident output state is not assumed if earlier stages differ. Require input/design identity before comparing the earliest changed stage, no paired exact/raw/clean/following loss, new wrong/extra or shifted following, and improvement on disjoint controls; full acceptance separately.

Three targeted long/true-short twins (5910301, 5970101, 5970201), and three new fixed disjoint seeds: 5980001 36 dB AWGN 3200 boundary, 5980101 30 dB Poor 6400 quiet64, 5980201 36 dB Poor decoy quietblock null successor. 12 unique waveforms, not a population rate. All paired arms match waveform/reference/join fingerprints. 6/6 target baseline rows match prior experiments outside CPU, 5910301 stage1 matches 594 fixed; 6/6 fresh trace-only arm off/on outputs match. 594 common frame-stage observations per mask, all 198/396/594/198 matched-history observations respectively have identical incoming LLR/sigma and filter coefficient fingerprints against native; for the same earliest changed stage not a CIR difference. All frozen-stage feedback comparisons have zero changed terms and zero difference to input history, 198/198/198/594 frame-stage observations. 112 distinct truth-side block/arm observations; 100 exact full B words independently reproduce native count and soft from encoded synthetic reference. FNV-style coefficient/fixture fingerprints not cryptographic identity proofs; LLR digest SHA-256.

## Target replay 5910301 B0

| Mask (frozen stages) | Hard coded errors before / after B1 / B2 / B3 | B0 payload errors | B1 payload errors | B1 final soft |
|---|---|---:|---:|---:|
| 0 | 0 / 351 / 515 / 646 | 397 | 0 | .00004749 |
| 1 | 0 / 6 / 505 / 693 | 645 | 0 | .00006791 |
| 2 | 0 / 351 / 325 / 498 | 0 | 0 | .00016090 |
| 4 | 0 / 351 / 515 / 529 | 137 | 0 | .00005602 |
| 7 | 0 / 6 / 19 / 34 | 0 | 0 | .00137843 |

Native frame 3/4 feedback-to-stage-input difference ratio (energy relative to feedforward): B1 .37585/.38603; B2 .20457/.28150; B3 .15901/.11753. Mask 2 instead yields exactly zero B2 and .15447/.25002 in B3. Mask 7 all zero. Thus directly manipulating within-stage feedback **at the same input and coefficient design** substantially changes hard corruption; it is not solely a consequence of earlier CIR changes. Stage 2 alone and all frozen stages repair the full B0 payload in this replay, but subsequent B0 soft (.004066/.001423) remains much worse than frozen .00015, and A1 retains 18 wrong payload bits in every arm. B1 soft also fails in mask 2 and 7. Native selected A replay/guard still fails; all initial reports remain wrong clean 400/8504. No delivery improvement or safe guard change.

## Additional residual provenance

- 5970101 replay A0 exact, A1 55 wrong payload bits and no final marker; B0/B1 exact, B1 .000933045 baseline soft above gate. Mask 7 increases B1 hard errors 54→255 and soft to .00194418. Baseline and all ablation arms still wrong clean 1680/7136. Feedback freezing is not generally beneficial.
- 5970201 initial A has 8784 marker but B only 1464. Baseline extended replay: A0 2109 payload errors, A1 exact, B0/B1 exact and clean. Guard 128 is real payload disagreement, not a false veto from metadata. All masks now withhold clean status of the initial wrong first, not repair it; the selected-extent diagnostic replay no longer appears in those arms. Following exact unclean remains identical; do not interpret missing replay as error-free.
- Two **fresh baseline** wrong clean firsts in every arm: 5980101 1608/8664 bits, following missing, replay A1 888 wrong payload bits, B1 56 wrong payload bits (soft .00683404); 5980201 288/7496 bits, null successor, replay A1 306 wrong payload bits/no marker, B1 exact, soft .00000939692. True-short twins exact first (5980101 unclean). These are additional instances of existing truncation/quality/independent agreement mechanisms, not candidate regressions. Fourteen tracked research residuals (thirteen wrong + one veto), original seven separately frozen.

## Delivery controls

| Group | Mask | Exact first / clean | Exact following / clean | Wrong clean first | Paired exact/clean gains and losses |
|---|---:|---:|---:|---:|---|
| Enriched targets (6) | 0 | 3 / 2 | 5 / 4 | 3 | — |
| Targets (6) | each of 1,2,4,7 | 3 / 2 | 5 / 4 | 2 | 0/0 in each category |
| Disjoint (6) | 0 | 4 / 3 | 2 / 2 | 2 | — |
| Disjoint (6) | each of 1,2,4,7 | 4 / 3 | 2 / 2 | 2 | 0/0 in each category |

No new wrong-clean following, extra clean, exact following shift, or new candidate wrong in any arm. Target wrong-first change is one veto only. Both null-successor rows produce no clean following. Six disjoint waveforms insufficient for a generalized integrity/rate claim; all four masks fail to transfer a delivery gain.

## Decision and follow-up

Reject all stage-freeze masks as receiver policies. Preserve the causal matched feedback observation: it explains a substantial portion of B0 corruption, but does not fix A1 corruption, generalize to 5970101 or clear native clean and agreement. Do not weaken guards or claim recovered payload when delivery remains wrong. Next W0 I02 timing-innovation/curvature controls; next C85 isolate actual pass-A channel/timing/phase residual provenance on 5970201 A0, 5970101 and 5980201 A1 (and 5980101 where both wrong), independently known synthetic symbol error alignment with pre-update/known pilot residuals, compare genuine short twins and holdouts; no truth in RX or new candidate score. Check earlier A-tracing findings and avoid repeating pilot-edge/noise studies. Full acceptance requires zero wrong firsts in original seven and all tracked residuals, preserve all 49 probe, 25 direct and 21 stock identities, no regressions, independent transmitter/architectures, live/interoperability and cost. No breakthrough.

## Reproduction

Linux x86_64, g++ 14.2 C++17 -O3, Python 3.12.16; pin preceding research checkpoint 1c5fbf66aece902e966ec8830558c3cdbf95adb7. Existing public kit and deterministic synthetic fixtures. Full prepared-from-source path:
```sh
python tests/sindri/85/feedback598.py --root . --out /tmp/feedback598 --phase run
python tests/sindri/85/feedback598.py --root . --out /tmp/feedback598 --phase summarize
```
Executed using the verified 597 prepared copied source, freshly compiled, paired and independently compared against 594/597 retained synthetic results using optional --old594 and --old597. No raw/private traces or payload bytes in Git. Not a full fresh-clone acceptance run.
