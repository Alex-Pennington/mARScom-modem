# WID 0 SHORT · what survives the delivery gates

**December 25, 2026.** Keep the native decoder, factor 2 and all delivery guards. The smooth fallback added no eligible change in the retained archive. Filtered-noise weighting with linear path gains solved a previously unstable ranking at fixed block entry. All labels, synthetic channel information and exact coordinates were confined to retrospective diagnostics.

## Original messages

[Scan](scan544.py) froze 53 private receiver records and checked their audio digests. Thirty lacked a complete delivery. Nine had no dispute, four had adjacent disputes and three had separated disputes. Of the seven remaining single disputes, none failed the interior, neighbor or nonzero-lag conditions. Guarded541 already proposed four changes and preserved two final words. These are decisions, not four new gains.

Only 5411503 B5 reached the smooth fallback after an unstable guarded score. The proposed word was correct and lost the native comparison by 0.43233 per thousand. Zero eligible changes means no new parser intervention. The stock recovery had overwritten two agreeing correct passes with a 16-bit error. The sign of the native test matters even when a different predictor is stable. The archive scan took 8.79 parent CPU seconds. Restrict conclusions to these selected records.

## Why 5426024 lost the correct word

This is a different noise realization on the same B5 lock. The transmitted word was in both corrected lists among 646 unique candidates. Freeze all candidates, center timing and +1.125 Hz residual rotation. [Swaps](swaps544.py) trained each gain estimate once per interval on either clean or observed samples and evaluated both tests. Each entry is the one-based rank of truth. The final column is the bit error count of the observed winner.

| Predictor | Both clean | Only test noisy | Only training noisy | Both noisy | Winner errors |
| --- | ---: | ---: | ---: | ---: | ---: |
| Common | 1 | 2 | 1 | 36 | 23 |
| Per word | 1 | 7 | 1 | 22 | 11 |
| Equal mixture | 1 | 8 | 1 | 21 | 9 |

Against those three fixed rivals the clean leads were 73.128, 53.007 and 46.509 per thousand of observed energy. Test noise alone subtracted 66.933, 56.008 and 44.764. Training noise alone subtracted 13.518, 5.852 and 4.612. Interactions contributed +1.506, +2.496 and −1.657. Combined leads were −5.817, −6.358 and −4.523. Each clean and noisy diagonal matched the prior implementation within 1e−8. Both old control lists, 5425041 and 5425008, retained rank one throughout. Test noise displaced truth even with clean training. The noisy training further depressed its rank.

[Channel diagnostic](geometry544.py) checked the original audio hash, linear symbol expansion, reconstructed center grid and impulse response against the same synthetic noise. With the actual channel and original white audio before passband filtering, truth beat all 645 alternatives. Its nearest margin was 19.4403 nats. At the actual locked grid, ordinary scoring with perfect templates retained just 0.2408 per thousand. Clean gains fitted using the known word already dropped truth to second. These energy margins use each transformed observation's energy and cannot be compared directly with likelihood units.

| Covariance diagonal loading | Exact channel rank | Clean labelled gains | Noisy labelled gains | Clean common gains | Noisy common gains |
| --- | ---: | ---: | ---: | ---: | ---: |
| Unweighted | 1 | 2 | 15 | 2 | 36 |
| 0.1 | 1 | 1 | 6 | 1 | 9 |
| 0.01 | 1 | 1 | 4 | 1 | 4 |
| 0.001 | 1 | 1 | 1 | 1 | 3 |

The full-grid calculation uses privileged positioning and the [538 covariance model](noise538-results.md). Even the strongest tested loading correction left two rivals ahead with noisy common gains. No receiver decision uses this calculation.

## Receiver-only alternative

[Weighting](weight544.py) approximates the complex covariance within each Walsh interval using the nominal 450–2550 Hz filter impulse, integer phase, receiver frequency plus the adjacent-word rotation and circular complex noise. Ignore cross-interval covariance. Use the inverse Cholesky factor of the unit-diagonal covariance plus 0.001 times identity. Fit on retained samples only. Weighting both training and testing with an entire adjacent interval excluded on either side gave quadratic ranks 2, 2 and 1. Every leader failed score deletion. Loading 0.01 also failed.

[Order comparison](order544.py) restored the original guard, rebuilding covariance separately on each clipped span. The ordinary quadratic calculation reproduced smooth543. Only weighted linear gains won all three nominal comparisons and passed all score deletions on 5426024.

| Per-path gain | Weighting | Common rank | Per-word rank | Mixture rank |
| --- | --- | ---: | ---: | ---: |
| Quadratic | None | 36 | 22 | 21 |
| Linear | None | 21 | 7 | 10 |
| Quadratic | Both | 1 | 2 | 1 |
| Linear | Both | 1 | 1 | 1 |

[Nested refit](nested544.py) requires one common winner supported by both families and positive leads above 1e−7 for all three predictors after removing each score and after removing the omitted interval and guard from every other fit. The same fixed proposals participate throughout. The sparse training mask handles overlapping guards. Direct least squares independently checked representative edge, overlap and separated masks. On 5426024 the worst refit leads were 0.27781, 1.20589 and 1.99543 per thousand. Original 5420605, protected 5425041 and beneficial 5425008 all stayed correct. On 5426002, truth was absent and disagreement blocked a pick. These five cases informed selection and are excluded from validation.

## Independent target noise at fixed acquisition

[Paired check](paired544.py) was frozen at c69bb5aeed588cffa6979f5461a7c05ca6850f5c before drawing 5441001–08. Each pair of seeds uses one original lock in order, 5420505 B1, 5411503 B5, 5420502 B5 and 5410501 B4. Odd seeds use the original scale. Even seeds multiply noise amplitude by 10^0.1 for 2 dB additional noise power. Each observation has a matched noise-only grid. Rebuild eight width-two lists without stock passes. Compare union542 followed by paired543 against adding the weighted decision only on abstentions. Record standalone predictions separately. Require an additional correct selection and zero losses, wrong selections or null picks. This conditional test reuses four fades and neighbor estimates. It measures neither fresh acquisition nor EOM integrity.

The prior selected four correct words and abstained on four. The weighted rule alone and the fallback both selected six correct words. The extra selections were 5441002 and 5441006, both stressed. There were no losses or wrong picks and no accepts on the eight nulls. On 5441004 the predictors split. On 5441008 the winner lacked support from both families. All eight signal lists included truth. Two informative pairs are insufficient to infer a general improvement. Close the check.

Across 16 grids the prior scorer cost 8.17 CPU seconds and the weighted scorer 49.02 seconds. The weighted subset after abstention cost 39.90 seconds, excluding proposal generation and including numerical checks. The full process took 72.65 seconds elapsed with 270,956 KiB peak parent RSS. This implementation evaluates every nested fit even on early disagreements. It is an offline reference.

## Did either gain transfer to a complete delivery?

[Full-burst attribution](acquisition544.py) regenerated the two stress gains at their corresponding synthetic SNRs and their nominal counterparts with the original fade and payload. It let acquisition, carrier, clock, neighbors, lag and all passes respond to the new noise. The second probe matched the first on audio digest and receiver output after accounting for extra instrumented search calls. These four observations were selected after the screen and use the same noise seeds. They add no validation trials.

| Noise | Payload and target | SNR | Block quality | First / refined / final candidate errors | Stock result |
| --- | --- | ---: | ---: | --- | --- |
| 5441001 | 5420505 B1 | −5 dB | 0.28009 | 3 / 0 / 0 | 472 exact bits |
| 5441002 | 5420505 B1 | −7 dB | 0.21949 | 26 / 23 / 23 | Missing after 40 correct bits |
| 5441005 | 5420502 B5 | −3 dB | 0.31024 | 22 / 0 / 0 | 424 exact bits |
| 5441006 | 5420502 B5 | −5 dB | 0.24643 | 21 / 26 / 26 | Missing after 200 correct bits |

Both stress bursts acquired and identified the waveform. At the target, quality fell below 0.25 and the first and refined words disagreed. Both stopped before the next neighbor could be observed. A post-delivery fallback has no eligible change here. The stopped words did not enter the committed prefix.

## Native recovery sensitivity

[Shadow comparison](native544.py) included actual native passes. Weighted scoring chose truth on 5411503 B5, 5410501 B4 and 5420502 B5. The first still faced the native veto, the second repeated a guarded correction and the third preserved the correct output. Removing one of 26 native 96-sample segments and maximizing over timing again reversed the first comparison on six deletions. Neither control reversed.

[Counterexamples](influence544.py) reject treating a reversal as evidence of damage. Checkpoint e0e7534dd9c00cf44565d2c526dff3a9236a1a2c specified a retrospective comparison of refined versus final on every changed full payload word. These comparisons differ from shadow versus native above. Beneficial 5410501 B4 improved from 18 to five errors yet reversed on deletion 19. Harmful 5350501 B4 went from 17 to 27 errors with no reversal. On the incomplete 5370503 prefix B3 went from 14 to 18 without reversal. The exact 4806902 B2 repair and partial 5420505 B1 repair both stayed stable. Keep the native veto.

## Can the previous agreed word restore admission at the stop?

[Previous-word profile](previous544.py) used just the preceding agreed word at its own clock, a quadratic two-path fit and a ±3 Hz sweep in 0.125 Hz steps. The previous word and preceding preamble are available before the stopped block. Keep all native passes and six original lists. Recompute the corrected center for each family. This is a post hoc shadow measurement. No pending word was inserted.

| Seed | Estimated correction | Coverage without correction | Coverage with correction | Weighted decision |
| --- | ---: | --- | --- | --- |
| 5441002 | +2.25 Hz | Absent from 486 words | Both corrected lists in 703 words | Correct, worst refit lead +2.072 |
| 5441006 | −1.125 Hz | Absent from 478 words | Both corrected lists in 673 words | All three leads reverse under deletion, abstain |

[Entry check](entry544.py) ran the original mix535 entry gate on isolated capture directories. Both stress cases failed the preamble criterion before candidate selection. On 5441002 the four training complements chose integer spacings 19, 18, 18, 18 samples and one held-out dual advantage was negative (−0.592 per thousand). On 5441006 the choices were −19, −19, −19, −18 and all dual advantages were positive. Both nominal controls selected the correct word with and without adjustment. The two gains at fixed entry yield zero authorized delivery changes. Keep the preamble, native, prefix, pending, full-word, suffix and natural EOM guards. Reject any rule that treats correct admission alone as sufficient.

## Reproduction and handoff

Start with [the previous private setup](interval543-results.md) at 840e1680571dd8051e6d194119e59cf99c996a91, the pinned cfe6fb9130ac96556e3358390fef26f396f9be6f harness, the exact 53 SHORT caches named in scan544, and the five freeze543 grids. Use the original capture530, clock537, noise537, channel538, delivered538 and channel542 probes. The acquisition544 directory isolates records by noise seed so the original lock records are read-only. All waves, inputs, private exports, traces and executable caches stay outside Git. Set PYTHONPATH to the absolute tests/wid0_integrity directory and work in private scratch. AMD EPYC 9V74 x86_64, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and GCC 14.2.0. Use the previous static C++17 probe flags, factor 2 and no floating-point contraction. For reproduction only, run the scripts in this order.

```bash
set -e
umask 077
export OPENBLAS_NUM_THREADS=1
for step in scan swaps geometry weight order nested paired native influence acquisition previous entry
do
    python -m "${step}544"
done
```

The published cell sums still give 10,368 ARM64 and 10,352 x86 primary pairs, 108 gains and one exact-to-wrong loss. The [controller](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) reports 709 accepted tasks on each target and 59 disagreements among 144 shared cases. The [private task exports](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) are still needed for independent pool_gate verification. No new pool work was requested.

Next isolate integer-spacing sensitivity on the two stored stress stops and their nominal controls. Freeze the previous-word frequency and union of all per-fold proposals, then vary only the delay used for scoring across the observed integer and fractional fits. Log the closest deletion rival on 5441006 and compare exact synthetic distance, robust ranking and candidate coverage separately. On 5441002 decompose the negative preamble fold against the single-path fit. Require consistency across folds before proposing a new estimator. Keep both stops closed, never train on the suffix, and reserve fresh paired message trials for a distinct candidate that actually survives the guards. Leave large panels to Sindri.
