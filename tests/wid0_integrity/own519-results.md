# WID 0 SHORT · one disjoint 17-bit repair and an unresolved partial correction

December 23, 2026. **Retain factor 2.** With independent gain estimates for the two words, a frozen offline check repaired 5193006 block 8 at EOM 360. One fewer neighbor on each side would have vetoed the edit. The independent follow-up offered no erroneous delivery to repair. On reused payload and fade with new noise, the check also accepted a 24 → 16 error change. That payload is still wrong. Keep the check experimental.

## What gain training changes

Use the [518 checkpoint](noise518-results.md) at 41198d468515d09f6b48b09fa71b0d4de580e215. Preserve native timing and per-interval finger masks. For each word d and interval i, predict the four complex Walsh correlations by placing the gain in bin dᵢ and zeros in the other three. Estimate the gain from the selected dibits of the same word in neighboring intervals, weighted by 9 minus distance up to ±8, excluding i and renormalizing. Fit every finger using the same neighbors as the native decoder. Score only active fingers. These are errors in correlation space. Overlapping fingers can be correlated.

[Word-specific scoring](own519.py) compares the squared residual of stock s to that of proposal d. Divide stock minus proposal by the total energy of the observed four-bin vectors. Positive values favor the proposal. With a and b the selected observations and g and h the respective fitted gains, each contribution is 2 Re(h* b − g* a) + |g|² − |h|², where * denotes conjugation. Also score both words with g alone and h alone. Check the expansion against direct residuals with absolute tolerance 1e−12 and swap the words to check antisymmetry. Repeat after dropping each of 40 intervals from evaluation, training or both. Keep the same normalization.

| Noise / block | Errors | Stock fit only | Proposal fit only | Correlation | Gain energy | Separate fits | Worst omission |
|---|---:|---:|---:|---:|---:|---:|---:|
| 5183001 / 6 | 22 → 0 | .079750 | .074270 | .158187 | −.076990 | .081197 | .058643 |
| 5186005 / 6 | 18 → 0 | .037108 | .041325 | .080376 | −.042637 | .037740 | .012880 |
| 5183005 / 8 | 19 → 23 | .016897 | .009830 | .027949 | −.007047 | .020903 | −.016349 |
| 5153008 / 7 | 18 → 20 | .011713 | .024034 | .035074 | −.014476 | .020598 | .011224 |
| 5183008 / 7 | 19 → 0 | −.030959 | .032544 | .002018 | .007725 | .009743 | .000514 |
| 5156006 / 7 | 0 → 11 | −.022255 | −.027024 | −.052727 | .024097 | −.028630 | −.036917 |
| 4790011 / 6 | 16 → 25 | −.029470 | .004544 | −.024330 | .016978 | −.007353 | −.023396 |

Training can change the sign. Using the proposal for both fits favored the historical 4790011 regression, while using stock for both rejected the 5183008 repair. Independent fits handled both. They still favored both 5183005 and 5153008 before omissions. On 5183005, deleting interval 28 from evaluation or jointly reversed the choice. On 5153008 the separate unpenalized least-squares (LS) check at the previous-block timing was necessary. The combination kept all ten exposed exact block repairs, including 5143002, both 5163008 blocks and 5173004. It rejected both historical deteriorations, kept four unchallenged exact blocks, protected 5156006 and declined the partial 26 → 18 repair on 5138004. These 20 blocks supplied the development comparisons.

## Disjoint validation

[First freeze 45a3c57](trial519.py) uses the two timing predictions and original list from [ridge518.py](ridge518.py). Require one common raw leader different from stock, then positive separate-fit margin. Add positivity under every single omission, then positive LS margin over all 15 other shortlisted words at each timing as primary. Compare each stage against stock. Use [gate516.py](gate516.py) at explicit 360-bit EOM on nonweak interior blocks 1–8 with first/refined disagreement and a zero-delay list. Require stock bytes to match the traced word. Reject any exact loss, new wrong, block deterioration or null delivery. Require a disjoint gain. Scoring sees only noisy observations and candidate paths. Ground truth supplies retrospective labels and endpoint checks.

To concentrate a small diagnostic on difficult fades, choose the nearest two of 160 complex fading trajectories per group before generating audio. Minimize weighted squared distance after a common phase rotation, using weight 1 over target intervals and .025 elsewhere. Use the existing 61,000-sample profile proxy and Walsh midpoint grid. Pair every fresh burst with a filtered noise-only control on payload stream 1. Seeds below are payload / fade / noise.

| Reference | SNR in dB | Seeds | Stock → primary |
|---|---:|---|---|
| 5181023 block 6 | −1 | 5192081 / 5191074 / 5193001 | exact → exact |
| 5181023 block 6 | 0 | 5192115 / 5191021 / 5193002 | exact → exact |
| 5151157 blocks 6–7 | 3 | 5192141 / 5191271 / 5193003 | missing → missing |
| 5151157 blocks 6–7 | 4 | 5192164 / 5191194 / 5193004 | exact → exact |
| 5181429 block 8 | 2 | 5192290 / 5191428 / 5193005 | exact → exact |
| 5181429 block 8 | 3 | 5192291 / 5191425 / 5193006 | wrong → exact |

Stock exact / wrong / missing was **4 / 1 / 1**. Each experimental stage produced **5 / 0 / 1**. The only edit removed all 17 errors. The earlier proposal-trained rule with single omissions would have vetoed it. The simpler native bit check also accepted it. The two-sided paired exact sign p is 1 for one discordance. No incremental gain established for the omission or LS checks.

[Second freeze 54cd683](repeat519.py) retained the rule. Match block 8 around 5191425 with 5195042 / 5194146 / 5196001 at +2 and 5195048 / 5194147 / 5196002 at +3 dB. Match 5181429 with 5195069 / 5194186 / 5196003 at +2 and 5195105 / 5194251 / 5196004 at +3 dB. All arms gave **3 / 0 / 1**, missing 5196003. The first signal had no eligible list, the second had two stock decisions and the last had no eligible split. No independent replication of the gain. Across both checks there were zero exact losses, newly wrong deliveries, worsened blocks or accepts on ten nulls. Sample sizes and deliberate profile selection preclude a population performance claim.

Exclude two conditional draws. At +3 dB 5192291 / 5191425 / 5196005 was missing. At +2 dB 5182388 / 5181429 / 5196006 all three edit arms left 16 of 40 block bits in error by count, down from 24. The 518 rule also accepted this edit. Full payload status stayed wrong.

## Why waveform improvement can damage the payload

[Reconstruct the payload](distance519.py) of each word by closed trellis inversion. Require re-encoding to match each dibit vector and the exact word to unpack to the synthetic fixture. Verify the separately counted payload errors against the original grid. Fixed loss is the excess squared residual over the exact word when every candidate uses the same instantaneous clean correlation in the true bin as its predicted amplitude. Divide by total clean correlation energy. These four cases used the center finger only.

| Noise / block | Payload errors | Payload bits fixed / broken | Coded bit errors | Dibits fixed / broken | Fixed loss before → after |
|---|---:|---:|---:|---:|---:|
| 5153008 / 7 | 18 → 20 | 9 / 11 | 30 → 22 | 7 / 0 | .28297 → .18515 |
| 5183005 / 8 | 19 → 23 | 10 / 14 | 22 → 20 | 5 / 4 | .55932 → .51399 |
| 5196006 / 8 | 24 → 16 | 19 / 11 | 22 → 22 | 6 / 3 | .72215 → .50803 |
| 5193006 / 8 | 17 → 0 | 17 / 0 | 20 → 0 | 15 / 0 | .46178 → 0 |

On 5153008, the 14 remaining erroneous dibits occupy only 9.12% of the clean reference-bin energy. A smaller coded distance does not impose a smaller decoded payload distance. Both harmful proposals improved the clean residual even when gain fitting was held fixed. This rules out noisy gain estimation as the sole cause of the pairwise preference. The LS veto protected 5153008 and the omission test protected 5183005. The receiver cannot use the clean values or known payload distances.

[Window check](boundary519.py) on the disjoint 5193006 repair found a full margin +.02439224. The smallest margin came from jointly dropping interval 35. The correlation contribution −.00648158 and gain-energy contribution +.00650018 nearly canceled, giving +.00001859 before rounding the components. Restricting the triangular fit to ±7 made the minimum −.00225268. Using ±9 gave +.00131291. The earlier direct Walsh rule had a minimum of −.002333 with its own normalization. Treat the narrow decision as sensitive to the window. The width remains 8 for the frozen comparison.

## Where the correct word lost

[Full-list audit](rank519.py) scored 66,507 candidate entries across 22 blocks, including earlier controls. Exclude the appended reference. On 5196006 the exact word was present among 3,072 paths. It ranked fifth at both timing predictions and fourth under separate gain fits. The same 16-error word won all three. On 5153008 block 7 the exact word ranked second throughout. On 5183005 the exact word ranked tenth, tenth and seventeenth. Directly replacing waveform ranking with the native score also lost the exact winner on 5163008 block 7 and 5143002 block 8, selecting words with 23 and 19 errors. Reject that replacement. Neither historical regression nor 5138004 had an exact original candidate.

[Clean correlation overlay](clean519.py) captures missing per-finger evidence at the noisy receiver's exact timing and phase on four synthetic inputs. Before analysis require every original block record to match its prior bytes, including both decoder outputs, soft inputs, correlations and masks. Only the extra clean correlations enter the counterfactual. Positive values favor the correct word against the specified rival. Keep the original noisy power denominator throughout each row.

| Noise | Rival errors | Observed | Clean training | Clean evaluation | Both clean |
|---|---:|---:|---:|---:|---:|
| 5196006 | 16 | −.011316 | +.044292 | +.134996 | +.105607 |
| 5183005 | 23 | +.020917 | +.052922 | +.120051 | +.097001 |
| 5193006 | 17 | +.024392 | +.037652 | +.121361 | +.110039 |
| 5153008 | 20 | −.002637 | +.012473 | +.063901 | +.065252 |

On 5196006, replacing a single evaluation interval by its clean counterpart reversed the pair at indices 16, 21, 23, 25, 27 or 31. Index 31 gave +.026341. No single training swap reversed it. The best was −.007087 at 31. On 5153008 two training swaps individually sufficed, at 2 or 28, and seven evaluation swaps sufficed. These are pairwise changes with frozen tracking and paths. They do not establish a full-list victory.

Two alternatives failed. [Fitting an independent variance per interval](scale519.py) within the raw top 16 plus stock pushed the exact 5196006 word to ranks 10 and 11 and selected a 24-error word on 5193006 at both timings. [Projecting onto the direction common to all four bins](common519.py) separated shared and contrast errors. For 5196006 exact versus partial, the shared component contributed +.004858 while the contrasts contributed −.016174. For 5193006 exact versus stock the respective signs reversed (−.005854 and +.030246). Fitting only from the sum of bins gave a negative margin on 5143002. Neither component alone supports the full repair set.

## Reproduction and handoff

Use the private scratch setup and prior fixtures from [518](noise518-results.md). Scripts through cdfe051553f8d61c291521d6df10ac269d1e388d on sindri/dsp-research. Linux x86_64, GCC 14.2.0 C++17 -O2, Python 3.12.16, NumPy 2.3.5. WID 0 SHORT, 360 bits, three preamble frames, 9600 Hz, −75 Hz, −20 ppm, 0.5 Hz two-sigma single Gaussian fading path and eighth-order 300–2700 Hz filtering. SNR referenced to 3000 Hz before filtering. Use the test directory as PYTHONPATH. Retain private output outside Git. Run the two trials only in a fresh setup, skipping them where their captures already exist.

```sh
set -e
export OPENBLAS_NUM_THREADS=1
for name in own519 trial519 repeat519 boundary519 rank519 clean519 scale519 common519 distance519
do
    python3 "$PYTHONPATH/$name.py"
done
```

Stock CPU across 12 and 10 inputs was 11.215 and 9.426 s. Extra list capture used 6.420 and 4.962 s, and selector thread CPU was 2.463 and 1.795 s for four and three blocks respectively, including comparison instrumentation. Builds, attribution and native correlation capture are separate. Child peak RSS includes parent allocations. These timings cannot qualify deployment.

**Next experiment.** Test whether other plausible closed paths support each changed payload bit. Start with 5153008 block 7 and 5183005, 5196006 and 5193006 block 8. Reconstruct the 40 payload bits of each original candidate and verify re-encoding. Exclude the appended reference, stock and proposal from the voters. Form a consensus using the remaining top 16 at each neighboring timing and compare expected Hamming loss of stock and proposal on their differing bits. Check for duplicate paths and sensitivity to list depth 8 and 32. Test against the known repairs, regressions and exact controls with the LS and omission checks held fixed. Treat correlated list votes as a diagnostic. Freeze survivors before disjoint validation with paired nulls. Require an exact gain and reject any exact loss, newly wrong delivery, block deterioration or null acceptance. Reserve large panels for Sindri.

**Controller evidence as of December 23.** [PR #37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37) merged at 54bc5aa50022c6ae585dfbeae5081875f9fc6aae. [#39](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-7948546509) recorded ARM64 1797937986617265973-6dc3cc6b7c90 and x86_64 1797937986260701209-0c1c1c0382b5. The controller [reported an x86 start](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/64#issuecomment-7999086633) and [routed its end report to #37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/64#issuecomment-8008740187). The latest ARM64 evidence is queue registration. [#34](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34#issuecomment-7946673599) covers the earlier 25-task replay only. No verified endpoint exports available. When received, prioritize [pool_gate.py](pool_gate.py) under the [frozen design](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md). Check 709 receipts and digest per target and 144 shared cases before interpreting 20,720 fresh primary pairs, gains, losses, new wrongs, nulls, CPU, elapsed time and RSS. Exclude smoke, bridge and x86 pilot from primary inference.
