# WID 0 SHORT · harmful agreement despite correct timing

December 23, 2026. Keep factor 2. Reject using timing agreement alone or extending the two-method vote unconditionally across payload blocks. A change can lower message bit errors while damaging an adjacent block. Check every proposed block separately.

## List reuse and fresh search

[Trace](trace515.py) and [comparison](compare515.py) apply the [previous study](timing514-results.md) to selected synthetic captures. Both methods retain the original word when blind, previous and midpoint timing estimates span more than one sample. Otherwise each requires one winner across all three advances. The original list uses three fitted gain modes per word. The expanded search generates 512 paths per advance from a common gain over three blocks. The latter can generate different words from the original list. Gaps below are the minimum winner minus runner-up divided by observation energy, specific to each search. Reference labels enter only the audit.

| Payload / noise, block | Stock errors | Original list errors / gap | Expanded errors / gap |
|---|---:|---:|---:|
|5136108 / 5137003, 8|19|0 / 0.007440|0 / 0.004085|
|5136108 / 5138004, 8|26|26 / veto|26 / veto|
|5142094 / 5143002, 8|23|0 / 0.001644|0 / 0.001965|
|4790011 / 4790011, 6|16|25 / 0.000212|28 / 0.001321|
|4793197 / 4790011, 6|15|15 / veto|15 / veto|
|5115109 / 5116004, 4|0|0 / 0.007818|0 / 0.003991|
|5101117 / 5102001, 6|0|0 / 0.014185|0 / 0.014452|
|5107175 / 5108003, 6|0|0 / 0.010885|0 / 0.002601|

The last three exact controls had 24, 18 and 28 first/refined bit disagreements and all reached scoring. On the two historical −1 dB messages, blocks 7 and 8 stayed exact. Both went through scoring on 4790011 and both hit the timing veto on 4793197. Final words matched between methods on 11/12 comparisons counting vetoes. Both failed on 4790011. The two historical inputs share fade and noise 4790011. Selector thread CPU across all 12 was 10.642 s for list reuse and 5.779 s for expansion, including 2.171 and 2.015 s timing preparation. Single ordered runs, excluding native capture. The existing list was costlier to rescore in this implementation.

## Why the two 22-error rivals won

[Walsh interval decomposition](bins515.py) reproduces the 5138004 oracle comparison at fixed midpoint timing and clean fitted gain. For each winner subtract the reference waveform to form d. The normalized rival advantage is the sum over sample intervals of −|d|² plus twice the real projection of the clean model mismatch and additive noise onto d, divided by observed energy. Group by received sample position after each transform. Quartiles use mean fitted gain power. Whitened intervals can mix adjacent input samples. The two winners differ by **16 payload bits**.

| Weight | Changed dibits | Difference energy | Mismatch | Signed noise | Net advantage | Weakest quarter's share of difference energy |
|---|---:|---:|---:|---:|---:|---:|
|Raw|21|0.0395922|0.0001153|0.0420517|0.0025748|20.34%|
|Whitened|14|0.0240396|0.0008700|0.0257417|0.0025721|18.80%|

Raw lower-half gain intervals favored truth by 0.0013154, upper-half intervals favored the rival by 0.0038902. With whitening the weakest quarter alone contributed +0.0038993. Removing only the transformed noise in any one of bins 7, 14 or 17 would reverse the whitened pair. Raw reversals occurred individually at 0, 7, 22, 27, 28 or 32. These are selected fixed-rival counterfactuals. Low gain alone fails to explain both rankings.

## First disjoint test

[Freeze 1f618ba](agree515.py) required identical words across both methods and all three advances after the timing veto. Probe only the selected block at a nonweak first/refined disagreement with zero measured delay and stock EOM 360. Closest four of 128 magnitude profiles around 4790011 at block 6 (−1 dB) and around 5141021 at block 8 (+3 dB). Payload / fade / noise triples follow. Each has a filtered null using payload seed stream 1.

- 5152126 / 5151061 / 5153001, 5152164 / 5151030 / 5153002, 5152182 / 5151006 / 5153003, 5152245 / 5151045 / 5153004.
- 5152425 / 5151237 / 5153005, 5152458 / 5151186 / 5153006, 5152573 / 5151219 / 5153007, 5152585 / 5151157 / 5153008.

Stock and candidate each delivered four exact, two wrong and two missing signals, with zero of eight nulls accepted. Zero edits, no qualifying gain. Only 5153003 reached timing and was vetoed. 5153004 had a split without a zero-delay list. Stock CPU 22.635 s, two extra native traces 4.048 s and selector 0.159 s. Child RSS high-water marks tracked the Python parent's earlier allocations, so these logs cannot establish stand-alone modem memory cost.

## Diagnosing the two misses

[Counterfactuals](miss515.py) at the observed endpoints. All three lists contained truth. On 5153003 the blind −1 sample advance gave a 54.8% clean residual and winners with 30 and 24 errors. Midpoint +1.464 and previous +1.583 reduced clean residual to 1.24% and 2.34%. Both searches were exact at both predictions. Stock had 20 errors.

On 5153008 the target block 8 was correct. Blocks 6 and 7 had 11 and 18 errors. All six votes repaired block 6. All six backed the same **20-error** replacement on block 7. Even at the best clean advance on the eighth-sample grid, +1.25, one candidate beat truth by 0.0007136. Applying both changes lowers the total from 29 to 20 while increasing block 7 errors by two. [Adding original-list whitening](neighbor515.py) at both neighboring predictions still chose the harmful word. Reject.

[Single-interval deletion](influence515.py) refits the top 16 midpoint paths after omitting each Walsh interval, holding the penalty fixed. Direct refits verified the smallest gap to 1e−10. On 5153008 block 7, only deletion of bin 19 reversed the winner, taking the gap from +0.00075489 to −0.00045072. The correct block 6 repair retained at least +0.00970621. The correct repair on 5153003 retained +0.00577724. All three exact controls were stable. The check also vetoes a known good 5143002 edit on deletion of bin 28. It measures sensitivity to a single interval within the shortlist and can sacrifice genuine gains.

## Paired follow-up and interval attribution

[Freeze 0c50be9](stable515.py) examines every interior payload block 1–8 with a nonweak first/refined split, zero measured secondary delay and stock EOM 360. Require the same word from both raw methods at the previous and midpoint timing predictions. Compare this with adding positive margins after all 40 midpoint deletions. Arm decisions see only receiver observations, candidate dibits, template geometry and stock state. Thresholds were frozen before these inputs. The earlier discoveries remain calibration.

- Disjoint trials used the closest two of 128 profiles each to 5151006 over block 6 at −1 dB and 5151157 over blocks 6–7 at +3 dB. Triples were 5155010 / 5154001 / 5156001, 5155043 / 5154017 / 5156002, 5155084 / 5154135 / 5156003 and 5155126 / 5154200 / 5156004. One exact and three missing in each arm, zero of four matched nulls accepted. The exact case exposed a 21-bit disagreement at block 5. Both methods kept the correct word, with minimum deletion gap +0.0045213.
- Conditional fresh draws 5156005 and 5156006 retained the two earlier payloads, fades and SNRs. One miss and one exact in every arm. On 5156006 block 6 stayed correct with minimum gap +0.0049316. The methods split on block 7. Across these ten trials, stock CPU was 12.859 s, extra traces 4.199 s and selector thread CPU 3.519 s. Neither candidate made an edit. No fresh gain, loss, new wrong or increased errors. No basis for promotion.

[Attribution](split515.py) fixes the correct path and best wrong rival at each timing, compares the penalized residual with and without interval 19 at the full-data gain, then refits both gains on the retained samples. Positive favors the rival.

| Noise / timing | Rival errors | Full gap | Drop 19, fixed | Drop 19, refit |
|---|---:|---:|---:|---:|
|5153008 midpoint|20|+0.00075489|−0.00049511|−0.00045072|
|5153008 previous|20|+0.00058083|−0.00088182|−0.00084560|
|5156006 midpoint|11|+0.00378388|+0.00375198|+0.00374849|
|5156006 previous|11|+0.00464732|+0.00461912|+0.00461587|

On 5153008 the evaluation samples in interval 19 alone reversed the ranking at both advances. Refitting changed the midpoint gap by just +0.00004439. On the matched exact 5156006 delivery, the original-list 11-error winner survived **all 40 deletions** with minimum gap +0.00025907. Expanded search instead produced 19 and 17 errors. Their disagreement protected the correct stock word. Reject deletion stability as a stand-alone correctness test. Both methods reuse the same noisy samples.

## Reproduction and next action

Base fe925111b05104202c29ac55aec3ed5dbd124a4f through 3865f47a1a7da3b4409aeb516f40222bf1649801. Use [the previous setup](timing514-results.md), including private timing514 and bypass513 grids, auditshift510, replay512 and null512. Linux x86_64, GCC 14.2.0 C++17 -O2, Python 3.12.16, NumPy 2.3.5. WID 0 SHORT, three preamble frames, 9600 Hz, synthetic single path, −75 Hz, −20 ppm, 0.5 Hz two-sigma Gaussian fading and 300–2700 Hz eighth-order edges. SNR referenced to 3000 Hz before filtering. The passband model assumes the simulated filter and carrier offset. No recording or interoperability inference. Keep captures out of Git.

From fresh private scratch with test scripts on PYTHONPATH, use the following sequence. Reuse cached captures when present. The initial trace comparison included instrumentation counters and stopped on their expected change. The corrected comparison verifies header, EOM, bytes, block traces and the exact increment in recovery calls for captured lists. An initial deletion check stopped on a missing width attribute, corrected using the stored bin edges. Only verified complete results are reported.

```sh
set -e
export OPENBLAS_NUM_THREADS=1
for name in trace515 bins515 compare515 agree515
do
    python3 "$PYTHONPATH/$name.py"
done
python3 -c 'from miss515 import last,capture;capture(last)'
for name in miss515 neighbor515 influence515 stable515 split515
do
    python3 "$PYTHONPATH/$name.py"
done
```

**Next diagnostic.** Reuse trace515/private grids for block 7 of 5153008 and 5156006. Rank the full stock word, strongest rival and correct word at both neighbor advances. Separate first/refined evidence, held-out residual and differences in fitted gain. Cross the two fitted gains and noise contributions in absolute sample coordinates, with clean references only for attribution. Test whether stock-trained and candidate-trained scores disagree on the harmful 11-error proposal. Check 5153003, 5153008 block 6, 5143002, both historical regressions and three exposed exact controls. Reject any new wrong, exact loss, block deterioration or null acceptance. Validate survivors on disjoint inputs. Prioritize verified [#39](https://github.com/Alex-Pennington/greybeard-pi-cluster/issues/39) exports when available. The controller record still contains only queue confirmation for this study.
