# WID 0 SHORT · downstream repair and noise in the remaining block

December 23, 2026. Retain stock factor 2. In the selected 5107032 / 5106103 / 5113003 example at +8 dB the two additional probes repaired 24 bits but did not recover a message. Fresh controls contained no wrong deliveries or split votes. They provide no evidence of general repair efficacy. No fleet results are included.

## Endpoint test

[adjacent511.py](adjacent511.py) first records stock EOM and bytes. Both instrumented runs must reproduce those, the header fields and block traces before offline edits. Limit both searches to complete payload blocks before that stock EOM. Use the [four-score rule](grid510-results.md) as comparison. In the extension, only a conflict at an originally eligible block opens the next two positions, without changing the anchor. Extra probes cannot extend the window. They bypass the alternate boundary and pass disagreement tests but still require nonweak quality and zero delay. Edit only on four unique identical winners. Neither shadow rule changes acquisition or missing outcomes.

| Payload / noise | Stock errors | Original replay | Extended replay | Extra probes / edits |
|---|---:|---:|---:|---:|
|5107032 / 5113003|34|34|10|2 / 2|
|5107189 / 5108004|23|15|15|0 / 0|
|4790011 / 4790011|16|16|16|2 / 0|
|4793197 / 4790011|15|15|15|2 / 0|

All four EOMs were 360, all deliveries remained wrong. The original rule probed 4 of 36 blocks, the extension 10 of 36. On the target, block 4 split the vote. Blocks 5 and 6 each lost 12 errors. The historical examples kept blocks 7 and 8 unchanged. On 5107189 the same wrong block 5 winner persisted. Thread CPU totals were 5.05, 10.39 and 15.43 seconds for stock, original and extended. The extra checks cost about 5.04 s across these four selected cases.

**Disjoint controls.** Choose the four closest of 128 new simulated fades by RMS magnitude difference across blocks 4–6 from fade 5106103 alone. Payload / fade / noise triples were 5115016 / 5114069 / 5116001, 5115066 / 5114033 / 5116002, 5115096 / 5114098 / 5116003 and 5115109 / 5114124 / 5116004. Each group paired +8 and +3 dB single-path cases and a +8 null. All three arms had six exact, zero wrong, two signal misses (both on 5114069) and four null misses. No new wrongs, losses, increased errors or null accepts. Both replays skipped 53 of 54 delivered blocks. The only eligible block, 5115109 block 4 at +3, kept its correct word unanimously. CPU totals 15.97 / 17.20 / 16.91 s. The small timing reversal without any extra probes illustrates run variation. Fixed order, instrumented timings only. No promotion or larger run.

## Why block 4 still fails

Use the previous 18 cached synthetic grids, not additional trials. The reference row is separate from the decoder list. [phase511.py](phase511.py) projects each guarded Walsh interior onto its strongest of four templates, normalizes summed energy by grid energy and votes separately on even and odd bins. This is independent of candidate ranking but shares the waveform. Even bins favored center (early/center/late 0.035986 / 0.039181 / 0.038336), odd favored early (0.043515 / 0.042734 / 0.040625). Neither supported the late-only radius-four repair. With central timing, clean training alone left two words ahead at radius 4 and none at 12. Clean evaluation alone restored truth at both radii. This is an offline intervention only.

[smooth511.py](smooth511.py) tested central, energy-normalized Walsh projections with Gaussian gain correlation at 0.25 Hz sigma and an empirical noise scale. The constant-gain comparison destroyed two of eight initially exact blocks. Gaussian smoothing kept all eight but ranked four alternatives above truth on the target, changing ten errors to 14. It also worsened 5112060 from 20 to 22. Reject either as an override.

[common511.py](common511.py) held the gain common to all candidates. The top 16 smoothed candidates agreed on just seven usable dibits for the target. A gain fit on these interiors put 112 words ahead of truth. Reject. Even estimating one complex gain per Walsh bin from the clean reference and its true template left three words ahead on the noisy observations. That diagnostic fit recovered the other five selected blocks. It is an approximate scalar channel with unweighted residuals, not an optimal receiver bound.

| Rival errors | Clean score gap vs truth | Added noise contribution | Noise amplitude at tie |
|---|---:|---:|---:|
|9|−0.022478|+0.024172|0.92992|
|14|−0.030771|+0.031912|0.96427|
|20|−0.026390|+0.027450|0.96137|

Under fixed gains and normalization the pairwise gap is affine in the noise amplitude. No wrong word beats truth at zero noise. These three overtake it near the observed amplitude of one. This isolates the noise contribution for this locked trace only. It does not establish an SNR threshold or prove irrecoverability.

## Next experiment

Test whether correlated noise after filtering changes the three rankings. First estimate a short stationary covariance from independent filtered nulls passed through the same front end with the target lock frozen, without target residuals or labels. Check on separate nulls that whitening reduces lag correlation. Compare whitened and unweighted residual gaps with identical fixed gains, lists and endpoints on blocks 4–6 and the eight exact controls. If that helps, repeat using estimated gains without truth before disjoint endpoint controls. Reject any new wrong, loss, increased errors or null acceptance. Keep the count retry disabled. Prioritize verified private exports for #39 when available.

## Reproduction

Base d8fcde6faa3f3b549f4a383ca9407ac28d0eb1b6, scripts through 0fc824e345259fbdfdfff7cbfb55a3d454d18dba. Follow [grid510 reproduction](grid510-results.md) for the private scratch build and existing cache. Reuse those artifacts if present. No need to rerun the previous endpoint panel. Linux x86_64, GCC 14.2.0 -O2 C++17, Python 3.12, NumPy 2.3.5 with assertions. WID 0 SHORT, 9600 Hz, −75 Hz, −20 ppm, 0.5 Hz two-sigma Gaussian spread, 300–2700 Hz audio filtering, SNR referenced to 3000 Hz before filtering. Run from private scratch with the test directory on PYTHONPATH. Preserve only scripts and summaries in Git.

```sh
python3 "$PYTHONPATH/adjacent511.py"
python3 -c 'from adjacent511 import panel,fresh; panel(fresh())'
OPENBLAS_NUM_THREADS=1 python3 "$PYTHONPATH/phase511.py"
OPENBLAS_NUM_THREADS=1 python3 "$PYTHONPATH/smooth511.py"
OPENBLAS_NUM_THREADS=1 python3 "$PYTHONPATH/common511.py"
```

The first logging build failed to separate diagnostic lines. The corrected build produced the paired results above. Replay fields are job, EOM, full block count, then stock/original/extended label, errors, CPU ns and shadow details (index, original eligibility, split, edit, bits changed). No raw recordings, exports or private cache in Git.
