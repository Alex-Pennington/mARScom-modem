# WID 0 SHORT · preamble spacing and candidate admission

December 24, 2026. **Keep stock factor 2.** A preamble fit fixed the reproduced loss on 4806902. Adding the refined candidate list repaired three archived dual-path regressions and one new payload on the same channel as 4806902. Two single-path regressions remained. A fallback recovered stock behavior there but suppressed genuine repairs elsewhere. No variant qualifies for promotion.

## Evidence boundary

The [frozen study](https://github.com/Alex-Pennington/mARScom-modem/blob/5aecb54b4ee1d018245d029f54ecff6ba612c144/tests/wid0_integrity/POOL_ENDPOINT.md), [controller report](https://github.com/Alex-Pennington/greybeard-pi-cluster/pull/37#issuecomment-8020588955) and [paired counts](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39#issuecomment-8020589229) still support rejection of L. See [previous audit](order523-results.md) for queue IDs, requeues and cost. The controller reported 709/709 per target, 59 differing decodes among 144 shared checks, 108 gains and one exact-to-wrong loss among 20,720 primary pairs. The private exports remain unavailable for pool_gate.py. All evidence below is local synthetic x86 replay. No native ARM verification or new workload.

## 1. Can the known preamble resolve the one-sample ambiguity?

[Capture](capture524.py) retained the same accepted fixed fields, receiver clock and frequency correction. All nine replay audio hash prefixes matched the prior diagnostic. [Fit](fit524.py) formed a nominal transmit and receive SRRC pulse (rolloff 0.35, four samples per chip, ±8 chips per filter) and cubic interpolation. It trimmed 26 chips from both ends of 288 known chips. For each frame it fit complex gains on three of four contiguous 59-chip sections, skipping eight chips next to the test section. It optimized common timing on training data for each candidate spacing. Both grids cover ±1 sample in quarter steps. Summed held-out squared error selects the spacing across frames. Folds used to choose spacing are tuning data. A noiseless two-tap check recovered the known grid point. A noiseless one-tap signal gave zero residual within numerical tolerance under either model.

The [paired screen](pair524.py) uses the resulting spacing only when every quarter beats the one-path model across frames. Otherwise it retains the original spacing. It interpolates the delayed template for both gain training and evaluation of the same two words, with fixed observation times and guard. It leaves candidate generation alone. The Python and C++ held-out margins agreed within 1e−10 on paired checks. A positive margin accepts the proposal.

| Replay | Measured → selected samples | Change in held-out preamble error¹ | Integer / parabolic / joint proposal margin | Decision |
|---|---:|---:|---:|---|
| 4806902 | −20 → −19.5 | +0.09349 | −0.002368 / −0.000185 / +0.000278 | All three frames agreed. Restored 17 bits |
| 4701004 single | −20 → −19 | −0.01001 | −0.003559 / +0.000261 / +0.003761 | Fall back to −20 |
| 4700083 marker | +21 → +20 | −0.00736 | −0.010795 / −0.009595 / −0.008432 | Keep veto |
| 4700096 | +8 → +9 | +0.00659 | +0.009570 / +0.010277 / −0.001797 | Prevent 9 errors. Raw exact, endpoint fallback missing |

¹ One-path error minus two-path error divided by observation energy. The joint column precedes the safeguard. The four-score rule from [523](agree523.py) restored 4806902 and left the other original decisions intact. All five previous partial-repair regressions had negative margins at integer, parabolic and joint spacing. Linear gain drift gave +0.001579 on 4806902 but +0.016285 on 4700096, which would accept its destructive proposal. The estimate is a predictive fit, not a physical delay measurement.

Frozen at a915e824af7d9761069d247f2a4d48db8492af14. On 5240101–5240112 five of six dual bursts were exact, one missed, all three singles missed and all three nulls stayed silent. No overwrite was proposed. These twelve paired controls provide no efficacy evidence.

## 2. Which failure survives the delay correction?

[Change the payload](payload524.py) while keeping the 17-byte length, fade seed, noise stream and real-first sequence of 4806902. Noise power can vary with the signal normalization. These are conditional tests on one channel. Six payloads 5240201–5240206 gave three exact and three wrong. The spacing rule changed none of the three proposed overwrites. [Block 2 trace](trace524.py) maps all errors to payload bits 80–119. [List diagnostic](list524.py) separately forces the quality test open on block 2 and compares two sources of additional candidates at integer spacing.

| Payload | Quality | Stock errors | Spacing only | Diagnostic result |
|---|---:|---:|---:|---|
| 5240202 | 0.32703 | 20 | 20 | Above 0.32. Forcing entry gave 3 errors, adding the refined list gave 0 |
| 5240203 | 0.29707 | 17 | 17 | Refined word had 11 errors. First-pass list missed truth by at least 6 bits, best eight by 17. Refined list gave 0 |
| 5240204 | 0.31327 | 0 | 0 | Preserved the 12-bit repair |
| 5240205 | 0.29626 | 13 | 19 | First-pass list missed truth by at least 7 bits, best eight by 13. Refined list gave 0 |

For 203 and 205 even a two-bit neighborhood around the eight parents could not reach truth. At all three integer delays the diagnostic reference beat the stock proposal on both fit and held-out score. The reference entered through the refined list at rank one by fitted waveform score. Independent per-Walsh two-column projections instead left 19 errors on 203. Reject that alternative. Keep the normal quality trigger.

## 3. Paired tests with the original quality gate

[Expanded list](union524.py) adds previously unseen refined closed paths at the same width of 24 per start before ordinary ranking. Retain the eight parents, two-bit search, preamble shift, predictive veto and whole-output stock fallback on EOM disagreement. Only simulator diagnostics access labels. Compare identical audio within each pair.

- Restored 4806902 and payloads 5240203 and 5240205. Kept 5240204 exact. On 4700083 and 4700096 the expanded raw arm was exact, but both final decisions remained missing because stock missed EOM.
- On dual-path 4700182, 4700202 and 4700784 the stock / spacing-only / expanded error counts were 4/17/0, 19/23/0 and 18/24/0. Single-path 4700985 and 4701030 remained 22/28/28 and 21/22/22. **Reject the unrestricted expansion.**
- Frozen at 143f9b52b3e8bc5e9ebdfe6e06c29f7059d245e8. The six new conditional payloads 5240301–5240306 included four proposed changes. One changed the delivered word. On 5240301 it corrected all 20 errors. Five retained exact. In six independent full bursts 5240401–5240406 one dual was exact, one dual and both singles missed, both nulls stayed silent. No proposal occurred. No independent gain is established.

[Require two-path support before departing from stock](guard524.py) even when the selected shift is zero. This removes both single-path regressions and keeps all three dual-path repairs. On a separate archive of four known gains it kept 4710175, 4710420 and 4710436 but reverted 4710365 to 18 errors. The endpoint constraint still suppresses the genuine restoration on 4710427. Expanded recovery there also missed EOM before the fallback.

[Close-path test](close524.py) searched signed spacings of magnitude 4 to 7.75 samples excluded by the native detector. Each fold selected delay and common timing on training only. On 4710365 the native lag was −27 despite 0.5 ms simulated spacing. The short model selected +6.5 or +6.75 and reduced normalized error by 0.02577 overall, with one quarter slightly worse. On single-path 4701030 the short model also improved by 0.01360 and hit the search edge. Aggregate improvement alone is unsafe.

[Conditional transfer](transfer524.py) accepts additional evidence only for a positive aggregate improvement and interior lags spanning at most 0.25 sample. It controls eligibility only. On new payloads 5240501/503/505 using channel 4710365, all three qualified. Errors went 20→20, 11→0 and 15→0. On 5240502/504/506 using channel 4701030 none qualified. That forfeited two exact repairs (16→0 and 18→0) and a 19→18 reduction where the original veto would have given 13. **Reject path count as a sufficient indicator of whether the refined word is correct.** [Direct-only scores](direct524.py) still favored the refined word in all nine comparisons. The direct margin on the original 4701030 was −0.015346, versus −0.020627 and −0.021734 on two beneficial vetoes. Sign alone cannot separate them.

## 4. Why 5220002 lost its best waveform

[Survivor trace](prune524.py) on the [fixed 523 lock](lock523.py) counts all strictly better closed paths within the true start using a separate meet-in-the-middle calculation. Trellis steps and interval indices are zero-based. Comparisons to the correct state are offline attribution only.

| Noise | First / refined true-state rank | Refined path |
|---|---:|---|
| 5220002 | 6,070 / 2,035 | First overtaken at step 17. Rank 13 to 37 at step 27 before width-24 pruning |
| 5220003 | 9,978 / 12 | First overtaken at 19. Survives through step 39 |

[First rival](cross524.py) on 5220002 differed at input positions 1, 4, 8 and 11. Its advantage of 5.39 changed to −84.29 on the other draw. The cutoff rival at step 27 led by 12.72. Intervals 27 and 29 contributed +30.31 and +13.61. Neither the equal normalized first/refined blend nor erasing or transplanting any one or two intervals from 5220003 admitted the reference on 5220002 (40 singles and 780 pairs per intervention). A perfect constraint at 27 still left 103 ahead. Perfect constraints on both 27 and 29 left three ahead.

[Rebuilt lists](bound524.py) enumerate all 16 dibit assignments at those two positions while keeping the original waveform penalty fixed for each timing. Truth ranked first at both timings on 5220002 and 5220003 among 49,126 and 48,875 unique paths respectively. This is a retrospective bound. The pair was selected with labels. A roughly sixteenfold list expansion and an oracle choice of positions are unsuitable for promotion.

## Reproduce

Start from [523](order523-results.md) on the pinned cfe6fb9130ac96556e3358390fef26f396f9be6f source, with research scripts through 1a6da45e1e20b4cfd34f712fa769085f345cde72. Linux x86_64, g++ 14.2, C++17 static -O2 -ffp-contract=off, Python 3.12, NumPy 2.3.5 and SciPy 1.17.0. The predictive bench, Walsh and channel header hashes matched 523. Use private scratch with PYTHONPATH pointing to tests/wid0_integrity. Prepare predictive, order523, lag523-fixed and the lock523 fixtures as in 523. The endpoint probes use SHORT synthetic audio at 9600 Hz, −3 dB before filtering in 3000 Hz, 0.5 Hz two-sigma fading, paired ±75 Hz and ±20 ppm. The 4806902 channel uses equal paths 2 ms apart with 450–2550 Hz filtering. The separate 522 lock uses block 5, +4 dB single path as in 523. Keep native draws on the archived 470 and 471 panels, explicit real-first on 4806902 and the new full bursts. Use clean output directories. No private captures in Git.

```sh
set -e
export OPENBLAS_NUM_THREADS=1
for name in capture524 fit524
do
  python3 "$PYTHONPATH/$name.py"
done
python3 "$PYTHONPATH/pair524.py" check
python3 "$PYTHONPATH/pair524.py" fresh
python3 "$PYTHONPATH/payload524.py"
python3 "$PYTHONPATH/trace524.py"
python3 "$PYTHONPATH/list524.py" 4806902 5240202 5240203 5240204 5240205
python3 "$PYTHONPATH/union524.py" check > check.private
python3 "$PYTHONPATH/union524.py" fresh > fresh.private
python3 "$PYTHONPATH/guard524.py" archive > archive.private
cat check.private fresh.private archive.private | python3 "$PYTHONPATH/guard524.py" apply
for name in close524 transfer524 direct524 prune524 cross524 bound524
do
  python3 "$PYTHONPATH/$name.py"
done
```

The first transfer run stopped after decoding 5240501 because the assertion lacked a module qualifier. Commit 711b8903a58c3812a785479f8f27dc2116bb71d9 fixed that reference. The check resumed from the captured preamble, then ran 502–506 once. No rule or label changed. These Python fits, multiple decodes and diagnostic output do not measure deployable CPU cost.

## Handoff

When private exports arrive, verify both #39 digests, receipts, carried batches and shared differences before interpreting the study. Until then, compare block 1 on 4701030 with new payloads 5240502, 5240504 and 5240506 on the same channel. Verify the affected block from the trace first. Use union524.py with the frozen stock, spacing-only and expanded-list arms. Trace both pass ranks, the first divergent survivors and the selected words. Compare the single-path waveform score of the unchanged refined word, stock proposal, expanded winner and offline reference on identical samples. Determine whether the correct candidate is absent or loses scoring when stock makes a partial repair. On 5240504 isolate the change from 13 to 18 errors. Test an independent receiver-only check using agreement on held-out portions of the block before changing the veto. Retain the 4806902 repair, cases 4700083 and 4700096, all five regressions, the four 471 repairs and 4710427. Require independent activated gains without exact loss, newly wrong delivery, worsened block or null acceptance. Keep labels diagnostic and reserve large panels for Sindri.
