# WID 0 SHORT · why a correct refined path loses recovery

December 24, 2026. **Keep stock factor 2. Reject the multi-width vote and the averaged replacement.** The reference survived the refined list in every primary diagnostic. A fresh payload on the same single-path channel showed a nine-bit regression when voting fell back to the previous veto. The averaged rule also proposed a worse word than stock.

## Pool evidence

[PR #37](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) and [issue #39](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) still contain the December 24 04:32 UTC report. I summed the 240 posted cells against the [frozen design](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md). Excluding smoke, bridge and the x86 pilot, ARM64 gave 62 gains and one exact-to-wrong loss in 10,368 primary pairs. x86 gave 46 gains and zero losses in 10,352. Nulls were 0/192. The controller reports 709/709 accepted per target, 59/144 different shared decodes, 32 outcome differences, 18.30/7.15 CPU hours and 27.4/22.6 MiB peak task RSS in ARM/x86 order. See [queue history](order523-results.md). [#34](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/34) remains at 25/25 per target. Private receipts and exports were unavailable. Independent verification with pool_gate.py remains pending.

## 1. Admission, selection and veto

The [capture](capture525.py) uses the [previous union experiment](fit524-results.md) on a single-path fading burst at −3 dB, 450–2550 Hz, −75 Hz and −20 ppm. Payloads share the 4701030 channel seed, noise stream and 104-bit length. Each was decoded on identical audio by stock, the spacing-only predictive veto and the expanded list. The final endpoint rule keeps stock unless EOM presence and position agree. Each error fell in zero-based block 1, starting at symbol 1856, with a measured secondary lag of −25 samples despite the simulated single path.

The [audit](audit525.py) independently regenerated the two width-24 lists and checked their combined membership against C++. It reproduced the native waveform fit for each winning proposal and checked the local predictive residuals by least squares. True-state ranks count all closed paths within the correct start. Rank one in that state can still lose to a different starting state. The reference is available only to the logger and post-hoc attribution.

| Payload seed | True-state rank first / refined | First pass overtaken / pruned at step | Expanded waveform entries ahead of truth | Bit errors stock / spacing / expanded |
|---|---:|---:|---:|---:|
| 4701030 | 618 / 15 | 23 / 30 | 32 | 21 / 22 / 22 |
| 5240502 | 439 / 1 | 17 / 34 | 9 | 16 / 0 / 0 |
| 5240504 | 193 / 1 | 9 / 23 | 181 | 19 / 13 / 18 |
| 5240506 | 608 / 1 | 13 / 23 | 94 | 18 / 0 / 0 |

Steps start at zero. First-pass rivals differed from the correct prefix at positions {8,9,12,13,14,17}, {8,10,11}, {0,3} and {0,1,4,5,6,7} respectively. The first refined rival on 4701030 overtook at step 23 and differed at {8,10,11,17}. In the other three refined searches the reference stayed first within its own state throughout.

On 5240504 both proposed words were already the highest-scoring parents in their lists. The stock proposal had 19 errors. Its held-out margin of −0.019120 made the predictive check retain the 13-error refined word. Adding refined paths made an 18-error word the winner, with a fitted score of 0.121433 versus 0.120671 for the previous proposal and 0.113344 for truth. The held-out margin became +0.006573, so recovery applied it. The correct candidate was 14 bits from the nearest of the eight expanded parents. The two-bit local search could not reach it. A single-path held-out score gave 0.075571 for truth, 0.074648 for the refined word and 0.065380 for the new winner. Across all 3,029 distinct candidates, two other words still beat truth.

## 2. Held-out agreement and falsification

[Ranking](rank525.py) holds out groups of 1, 2, 4 or 10 consecutive Walsh symbols. Fit a direct complex gain from up to two neighboring symbols per side, retaining the original guard. The [frozen vote](vote525.py) keeps the existing expanded rule when the two-path preamble safeguard passes. Otherwise, on a proposed stock overwrite, it accepts a unique winner supported by at least two widths. Each supporting width must improve both 20-symbol halves against the refined word or vote to retain that word. Ambiguity returns to the original predictive decision. The same observations generate and rank candidates, so held-out gain fitting does not guarantee independence.

- The eight targeted end-to-end replays used the unsupported-path branch. On 4701030, widths 2, 4 and 10 chose the same 12-error word. Widths 2 and 4 improved both halves. On 4700985, widths 1 and 4 restored all 22 stock errors. Payloads 5240502/504/506 gave 0/13/0 errors. The 4710365 repair survived. The 4701004 endpoint stayed missing. On 4700083 the raw arm was exact, including the protected marker. Stock confirmation withheld that delivery.
- I verified the two-path routing predicate from the cached preambles on 4806902, 4700182, 4700202, 4700784, 4700096, 4710175, 4710420, 4710436 and 4710427. These use the existing expanded arm. Their previously measured outcomes in [524](fit524-results.md) carry forward by construction. This is a routing check only.
- The vote was frozen at 544b4fbdac6a88820de98680b837603813909ed3. For six new conditional payloads 5250101–106 on alternating 4701030 and 4700985 channels, stock gave 3 exact, 2 wrong and 1 missing. The spacing and vote arms both gave 4 exact, 1 wrong and 1 missing. The existing veto already accounted for the gain. The six independent 5250201–206 bursts kept two single and two dual deliveries exact, with both nulls missing. No proposal activated on these independent bursts. These are small diagnostics.
- On fresh payload 5250103 the true-state ranks were 77 and 1. The direct held-out waveform ranks were 2, 2, 7 and 1 in width order. No repeated winner emerged. The final word retained 23 errors against 26 for stock.
- [Moving the fold origin](phase525.py) through every offset yielded 17 overlapping assessments. The original vote's chosen word won 6/17 on 4701030 and only 3/17 on 4700985. The 4700083 payload repair won all 17. The 17 assessments reuse one waveform.

On the eight targeted cases, stock used 9.927 thread seconds and the experimental decoder used 12.020. Preamble analysis added 0.455 Python process seconds. On the twelve fresh cases the corresponding numbers were 14.495, 14.910 and 0.392 seconds. Maximum process RSS was 76,792 KiB targeted and 76,228 KiB fresh. RSS includes the shared process high-water mark. These timings exclude capture, signal generation and the extra stock decode needed by endpoint confirmation. Fixed order, local host and cached inputs limit cost inference.

## 3. New counterexample and alternate gain fit

[Average](average525.py) gives every offset equal weight within a width, then each width equal weight. It proposes a change only when the unique overall winner also leads its own refined trellis state and improves both halves. Averaging put truth first on 5240504 and 5250103. The rule was frozen at 7e19b069eb067bd71538a3a5b24646f0d3e1970d before the following six new conditional payloads.

- On 5250107–109, channel 4701030, the only averaged change was 5250108. On the same audio, stock delivered 13 errors, the refined word contained 22 and the averaged shadow proposed 19. The full vote fell back to the veto and delivered 22, a nine-error worsening versus stock. This was wrong-to-wrong at the same EOM. The 19-error result is a block proposal only.
- On 5250108 the true-state ranks were 105 and 1. The reference was 50th by ordinary expanded fit and 258th by average. Both the first-pass and expanded proposals had 13 errors. The predictive checks rejected them at −0.005742 and −0.008633. The four direct widths chose different words. Each beat the refined word in both halves. Agreement on a positive advantage alone is insufficient.
- On 5250110–112, channel 4710365, the averaged shadow suggested one beneficial change on 5250111, from 21 to 9 block errors. The other two produced no change, including one burst with no recovery trace. No rule met the integrity criteria.
- [Projection](project525.py) tested a separate hypothesis that candidate-dependent gain estimates explain the ranking errors. In each five-interval window, remove from the mean template the span of differences between the four Walsh options. The remaining vector has identical inner product with every modeled candidate. Fit a direct gain using that vector and score all candidates. This removed candidate labels from gain estimation, but retained observation noise. It placed truth first on 5250103 and 4700083 block 4, ranked it 22nd on 5250108 and would replace correct words with 27 errors on 5240502 and 4710365. Reject the unconditional projection. The computed retained energy fraction of about 0.982 refers to the mean template only.

## Reproduction and handoff

Use Linux x86_64, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0 and g++ 14.2, C++17 -O2 static -ffp-contract=off. Start from the [524 preparation](fit524-results.md) with modem source cfe6fb9130ac96556e3358390fef26f396f9be6f, synthetic 9600 Hz SHORT, 0.5 Hz two-sigma fading and 3000 Hz reference bandwidth. Use private scratch outside Git with the generated union524-pre and union524-post and PYTHONPATH set to the absolute tests/wid0_integrity directory at a1bb585b359f179c56bd671fd56c5ef75c9855d3. The fresh control modes, offset signs and draw orders are in vote525.fresh. Pre files are keyed by payload. Use the recorded channel mapping for each seed. The trace logger was extended after the first screen to flag blocks past the simulated bit array and map additional draws. A rebuild initially stopped on the existing scratch directory. The corrected build allows the directory and uses fresh source subdirectories. All reported blocks fit within the reference.

```sh
set -e
export OPENBLAS_NUM_THREADS=1
python3 "$PYTHONPATH/capture525.py"
python3 "$PYTHONPATH/capture525.py" 4700985 4701004 4710365 4700083
python3 "$PYTHONPATH/audit525.py"
python3 "$PYTHONPATH/rank525.py" 4701030 5240502 5240504 5240506 4700985 4701004 4710365 4700083
python3 "$PYTHONPATH/vote525.py" check
python3 "$PYTHONPATH/vote525.py" fresh
python3 "$PYTHONPATH/capture525.py" 5250103
python3 "$PYTHONPATH/phase525.py"
python3 "$PYTHONPATH/capture525.py" 5250107 5250108 5250109 5250110 5250111 5250112
python3 "$PYTHONPATH/average525.py"
python3 "$PYTHONPATH/project525.py"
python3 - <<'PY'
from vote525 import check, setup
from audit525 import read, audit
from rank525 import inspect
check(*setup(5250108),5250108)
for n in (5250103,5250108):
    z=read(n)
    audit(z)
    inspect(z)
PY
```

Selected post-filter audio SHA-256 prefixes for 4701030, 5240504, 5250103 and 5250108 were 6750889450742cbb, 85e77604cf284445, b3febdeb0969c7f7 and faa1b15985e7a8dc. The latter two matched their separate full decoder runs. Keep captures private. No pool submission or default change.

When the private task exports arrive, check both digests and run pool_gate.py on the verified directories before interpreting individual outcomes. Until then, start with 5250108 and 5240504 on the 4701030 channel, with 5240502, 5250109, 4700985 and 4710365 as controls. Use capture525.py and the clean-signal capture method in native516.py. At the original receiver lock, collect clean and added-noise samples on the exact block grid. Verify their sum against the archived noisy observation before comparing scores. Hold each candidate list fixed. Cross clean versus noisy training of the projected gain in project525.py with clean versus noisy evaluation. Test whether the correct word loses even on the clean waveform. If so, compare nominal templates with the same passband response applied to the templates. If the loss requires noise, isolate gain-estimation error from evaluation noise using disjoint draws. Keep clean waveforms and reference words diagnostic. Retain the 4806902 repair, marker controls, five regressions, four 471 repairs and 4710427. Require fresh independent activated gains without exact loss, newly wrong delivery, worsened block or null acceptance. Reserve large panels for Sindri.
